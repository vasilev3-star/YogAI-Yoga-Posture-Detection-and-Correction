
import cv2
import time
import pickle as pk
import mediapipe as mp
import pandas as pd
import subprocess
import threading
import queue
import asyncio
import tempfile
import os
import random
from collections import deque

from pathlib import Path

from recommendations import check_pose_angle, get_pose_angle_measurements
from landmarks import extract_landmarks
from calc_angles import rangles
from detailreport import SessionReporter


# ==========================================
# CONFIGURATION
# ==========================================

CAMERA_INDEX = 0

# Lower threshold for testing
POSE_CONFIDENCE = 0.50

# Seconds between feedback messages
FEEDBACK_INTERVAL = 7
SAME_CORRECTION_COOLDOWN = 15
CORRECTION_STABILITY_SECONDS = 0.8
SUCCESS_STABILITY_SECONDS = 2.0
SUCCESS_MIN_VALID_FRAMES = 8
# Progress is measured in degrees against the same joint's reference angle.
PROGRESS_MIN_DEGREES = 7.0
PROGRESS_MIN_FRACTION = 0.20
PROGRESS_STABILITY_SECONDS = 1.5
PROGRESS_MIN_VALID_FRAMES = 8
ANGLE_SMOOTHING_FRAMES = 7
EDGE_VOICE = "en-US-JennyNeural"
EDGE_RATE = "-5%"

# Seconds between terminal updates
DEBUG_INTERVAL = 2

feedback_queue = queue.Queue(maxsize=1)
stop_event = threading.Event()


# ==========================================
# VARIED LOCAL COACHING (NO GEMINI)
# ==========================================

import re

recent_messages = deque(maxlen=18)
last_spoken_for_correction = {}

# Short, low-pressure cues. No claim that posture improved unless measured.
BREATHING_CUES = [
    "Take a slow, comfortable breath.",
    "Keep your breathing steady and relaxed.",
    "Let your shoulders relax as you breathe.",
    "Move at a pace that feels comfortable.",
    "Stay focused on a calm, steady breath.",
    "Take your time. There's no need to rush.",
    "Keep breathing naturally as you hold the position.",
    "If anything feels uncomfortable, ease out of the pose.",
]

# Different introductions are a fallback, not the main source of variety.
FEEDBACK_OPENERS = [
    "{c}.",
    "Try this: {lc}.",
    "Take your time and {lc}.",
    "Here's one thing to focus on: {lc}.",
    "For this pose, {lc}.",
    "When you're ready, {lc}.",
    "A small alignment adjustment: {lc}.",
    "Let's work on this: {lc}.",
]

# Only substitute words in recognized instructional forms. We do not
# improvise a body-part or direction the detector did not identify.
ACTION_ALTERNATIVES = {
    "raise": ["lift", "bring up"],
    "lift": ["raise", "bring up"],
    "lower": ["bring down"],
    "straighten": ["extend"],
    "extend": ["straighten"],
    "bend": ["softly bend", "add a little bend to"],
    "relax": ["soften"],
    "keep": ["maintain"],
}

# Specific rewrites preserve the original joint and direction, rather than
# simply wrapping every repeated correction in a generic introduction.
JOINT_REWRITES = [
    (r"^Bring your (left|right) upper arm a little closer to your body\.$",
     ["Ease your {0} upper arm in toward your torso.",
      "Draw your {0} upper arm slightly closer to your side."]),
    (r"^Move your (left|right) upper arm a little farther from your body\.$",
     ["Move your {0} upper arm gently away from your side.",
      "Give your {0} upper arm a little more space from your torso."]),
    (r"^Bend your (left|right) elbow a little more\.$",
     ["Soften your {0} elbow by bending it slightly more.",
      "Try adding a small bend to your {0} elbow."]),
    (r"^Straighten your (left|right) elbow slightly\.$",
     ["Extend your {0} elbow a little more.",
      "Gently lengthen through your {0} arm."]),
    (r"^Bend your (left|right) knee a little more\.$",
     ["Add a little more bend to your {0} knee.",
      "Soften your {0} knee just a bit more."]),
    (r"^Straighten your (left|right) knee slightly\.$",
     ["Extend your {0} knee a little more, comfortably.",
      "Gently reduce the bend in your {0} knee."]),
    (r"^Close the angle at your (left|right) hip slightly\.$",
     ["Bring your {0} hip into a slightly more closed position."]),
    (r"^Open the angle at your (left|right) hip a little\.$",
     ["Give your {0} hip a little more opening."]),
    (r"^Decrease the angle at your (left|right) ankle slightly\.$",
     ["Make the angle at your {0} ankle a little smaller."]),
    (r"^Increase the angle at your (left|right) ankle slightly\.$",
     ["Make the angle at your {0} ankle a little larger."]),
]


def coaching_options(correction):
    clean = " ".join(str(correction).strip().split())
    if not clean:
        return []
    base = clean.rstrip(".!? ") + "."
    variants = [base]

    for pattern, rewrites in JOINT_REWRITES:
        match = re.fullmatch(pattern, base, flags=re.IGNORECASE)
        if match:
            variants.extend(template.format(*match.groups()) for template in rewrites)
            break

    # A conservative fallback for other instructions.
    match = re.match(r"^(raise|lift|lower|straighten|extend|bend|relax|keep)\b(.*)$",
                     base[:-1], flags=re.IGNORECASE)
    if match and len(variants) == 1:
        verb, rest = match.groups()
        if verb.lower() != "bend":
            variants.extend(v.capitalize() + rest + "."
                            for v in ACTION_ALTERNATIVES[verb.lower()])

    messages = []
    for variant in variants:
        messages.append(variant)
        lower_variant = variant[0].lower() + variant[1:]
        messages.extend([
            f"Try this: {lower_variant}",
            f"When you're comfortable, {lower_variant}",
            f"Here's a small adjustment: {lower_variant}",
        ])
    return list(dict.fromkeys(messages))


def choose_new_message(options):
    fresh = [m for m in options if m not in recent_messages]
    chosen = random.choice(fresh or options) if options else None
    if chosen:
        recent_messages.append(chosen)
    return chosen


def generate_natural_feedback(pose_name, correction):
    """Creates speech locally, using detected correction only."""
    return choose_new_message(coaching_options(correction))


def generate_breathing_feedback():
    """General guidance, not a claim about pose correctness."""
    return choose_new_message(BREATHING_CUES)


SUCCESS_PHRASES = [
    "Nice adjustment! That looks closer to the target alignment.",
    "Good correction! You're moving toward the reference position.",
    "Well done adjusting that position. Keep breathing steadily.",
    "That's better aligned with the reference. Nice work!",
    "Great adjustment! Keep the movement comfortable.",
    "You made that correction. Nicely done!",
]


def generate_success_feedback():
    """Praise only after a previously spoken correction has cleared steadily."""
    return choose_new_message(SUCCESS_PHRASES)


PROGRESS_PHRASES = [
    "That's moving in the right direction. Keep adjusting gently.",
    "Nice, you're getting closer to the reference angle.",
    "Good progress. Keep making that small adjustment.",
    "You're getting closer. Take your time with the movement.",
    "That adjustment is helping. Keep it comfortable.",
    "Better alignment than before. You're on the right track.",
]


def generate_progress_feedback():
    """Praise only a measured, sustained reduction in joint angle error."""
    return choose_new_message(PROGRESS_PHRASES)


def correction_identity(message):
    return " ".join(str(message).strip().lower().split())


# ==========================================
# CAMERA SETUP
# ==========================================

def init_cam():

    cam = cv2.VideoCapture(CAMERA_INDEX, cv2.CAP_AVFOUNDATION)

    if not cam.isOpened():
        raise RuntimeError(
            "Camera could not be opened. "
            "Check camera permissions or CAMERA_INDEX."
        )

        cam.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cam.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    return cam


# ==========================================
# POSE NAMES
# ==========================================

def get_pose_name(index):

    names = {
        0: "Adho Mukha Svanasana",
        1: "Phalakasana",
        2: "Utkata Konasana",
        3: "Vrikshasana"
    }

    return names.get(int(index), "Unknown Pose")


# ==========================================
# LANDMARK SETUP
# ==========================================

def init_dicts():

    landmarks_points = {
        "nose": 0,
        "left_shoulder": 11,
        "right_shoulder": 12,
        "left_elbow": 13,
        "right_elbow": 14,
        "left_wrist": 15,
        "right_wrist": 16,
        "left_hip": 23,
        "right_hip": 24,
        "left_knee": 25,
        "right_knee": 26,
        "left_ankle": 27,
        "right_ankle": 28,
        "left_heel": 29,
        "right_heel": 30,
        "left_foot_index": 31,
        "right_foot_index": 32
    }

    landmarks_points_array = {
        "left_shoulder": [],
        "right_shoulder": [],
        "left_elbow": [],
        "right_elbow": [],
        "left_wrist": [],
        "right_wrist": [],
        "left_hip": [],
        "right_hip": [],
        "left_knee": [],
        "right_knee": [],
        "left_ankle": [],
        "right_ankle": [],
        "left_heel": [],
        "right_heel": [],
        "left_foot_index": [],
        "right_foot_index": []
    }

    col_names = []

    for name in landmarks_points:
        col_names.extend([
            name + "_x",
            name + "_y",
            name + "_z",
            name + "_v"
        ])

    return col_names, landmarks_points_array


# ==========================================
# EDGE TTS VOICE FEEDBACK
# ==========================================

async def make_speech_file(message, path):
    import edge_tts
    communicate = edge_tts.Communicate(str(message), EDGE_VOICE, rate=EDGE_RATE)
    await communicate.save(path)


def speak_feedback(message):
    if not message:
        return
    audio_path = None
    print("VOICE STARTING:", message, flush=True)
    try:
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
            audio_path = f.name
        asyncio.run(make_speech_file(message, audio_path))
        subprocess.run(["afplay", audio_path], check=True, timeout=45)
    except Exception as exc:
        print("Edge TTS unavailable; using Mac voice:", exc, flush=True)
        try:
            subprocess.run(["say", "-v", "Ava (Premium)", str(message)],
                           timeout=45, check=True)
        except Exception as fallback_exc:
            print("Speech failed:", fallback_exc, flush=True)
    finally:
        if audio_path and os.path.exists(audio_path):
            os.remove(audio_path)


# ==========================================
# FEEDBACK WORKER
# ==========================================

def feedback_worker():

    while not stop_event.is_set():

        try:
            pose_name, correction, message_type = feedback_queue.get(
                timeout=0.5
            )

        except queue.Empty:
            continue

        try:

            print(
                "\nDetected correction:",
                correction,
                flush=True
            )

            # Generate varied phrasing locally, with no internet/API request
            if message_type == "success":
                feedback = generate_success_feedback()
            elif message_type == "progress":
                feedback = generate_progress_feedback()
            elif message_type == "breathing":
                feedback = generate_breathing_feedback()
            else:
                feedback = generate_natural_feedback(pose_name, correction)

            if not feedback:
                feedback = correction

            if not stop_event.is_set():

                print(
                    "Spoken feedback:",
                    feedback,
                    flush=True
                )

                speak_feedback(feedback)

        except Exception as e:
            print("Feedback error:", e, flush=True)

        finally:
            feedback_queue.task_done()


# ==========================================
# DISPLAY TEXT
# ==========================================

def cv2_put_text(image, message, y=60):

    cv2.putText(
        image,
        str(message),
        (30, y),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.9,
        (255, 0, 0),
        2,
        cv2.LINE_AA
    )


# ==========================================
# MAIN PROGRAM
# ==========================================

def main():

    print(
        "Starting Yoga Posture Detection...",
        flush=True
    )

    base_dir = Path(__file__).resolve().parent

    # Load trained yoga model
    with open(
        base_dir / "models" / "4_poses.model",
        "rb"
    ) as f:
        model = pk.load(f)

    # Load reference posture angles
    angles_df = pd.read_csv(
        base_dir / "csv_files" /
        "4_angles_poses_angles.csv"
    )

    reporter = SessionReporter(angles_df)
    cols, landmarks_points_array = init_dicts()

    mp_drawing = mp.solutions.drawing_utils
    mp_pose = mp.solutions.pose

    # Start background voice worker
    worker = threading.Thread(
        target=feedback_worker,
        daemon=True
    )

    worker.start()

    cam = init_cam()

    last_feedback_time = 0
    last_debug_time = 0
    last_report_sample = -1e9

    candidate_correction = None
    candidate_since = 0
    correction_last_spoken = {}
    last_breathing_time = time.monotonic()
    last_detected_correction_time = time.monotonic()
    # Only praise corrections the program actually spoke about.
    tracked_correction = None
    success_since = None
    success_valid_frames = 0
    progress_since = None
    progress_valid_frames = 0
    progress_baseline = None
    progress_last_acknowledged_error = None
    progress_samples = deque(maxlen=ANGLE_SMOOTHING_FRAMES)

    print("Camera started!", flush=True)
    print("Press Q to quit.", flush=True)

    try:

        while True:

            result, image = cam.read()

            if not result or image is None:
                print(
                    "ERROR: Could not read camera frame.",
                    flush=True
                )
                break

            flipped = cv2.flip(image, 1)

            resized_image = cv2.resize(
                flipped,
                (640, 360),
                interpolation=cv2.INTER_AREA
            )

            current_time = time.monotonic()

            debug_now = (
                current_time - last_debug_time
                >= DEBUG_INTERVAL
            )

            if debug_now:
                last_debug_time = current_time

            # ==================================
            # MEDIAPIPE DETECTION
            # ==================================

            err, df, landmarks = extract_landmarks(
                resized_image,
                mp_pose,
                cols
            )

            if debug_now:
                print(
                    "\nLandmarks detected:",
                    not err,
                    flush=True
                )

            if not err and landmarks is not None:

                prediction = model.predict(df)
                probabilities = model.predict_proba(df)

                pose_index = int(prediction[0])

                # Get predicted class probability
                class_list = list(model.classes_)

                class_position = class_list.index(
                    prediction[0]
                )

                confidence = float(
                    probabilities[0][class_position]
                )

                pose_name = get_pose_name(pose_index)

                if debug_now:

                    print(
                        "Predicted pose:",
                        pose_name,
                        flush=True
                    )

                    print(
                        "Confidence:",
                        f"{confidence:.2%}",
                        flush=True
                    )

                    print(
                        "Probabilities:",
                        probabilities[0],
                        flush=True
                    )

                # Draw skeleton on screen
                mp_drawing.draw_landmarks(
                    flipped,
                    landmarks,
                    mp_pose.POSE_CONNECTIONS
                )

                # ==================================
                # CHECK POSE CONFIDENCE
                # ==================================

                if confidence >= POSE_CONFIDENCE:

                    cv2_put_text(
                        flipped,
                        pose_name
                    )

                    cv2_put_text(
                        flipped,
                        f"Confidence: {confidence:.1%}",
                        100
                    )

                    # Calculate posture angles
                    angles = rangles(
                        df,
                        landmarks_points_array
                    )

                    # Posture checks + measurements share the SAME reference
                    # angles, so a spoken correction can be tracked by joint.
                    measurements = get_pose_angle_measurements(
                        pose_index, angles, angles_df
                    )
                    suggestions = check_pose_angle(
                        pose_index, angles, angles_df
                    )
                    # Record a one-per-second sample for the session report.
                    # Use the same named joint measurements as the voice coach.
                    if current_time - last_report_sample >= 1.0:
                        reporter.log_pose(
                            pose_name,
                            suggestion=suggestions[0] if suggestions else None,
                            measurements=measurements,
                            confidence=confidence,
                        )
                        last_report_sample = current_time
                    live_score = reporter.score_measurements(measurements)
                    score_text = f"Reference match: {live_score:.0f}/100" if live_score is not None else "Reference match: N/A"
                    cv2_put_text(flipped, score_text, 140)

                    if debug_now:
                        print("Posture suggestions:", suggestions, flush=True)

                    current_errors = {
                        item["joint"]: item for item in measurements
                    }
                    correction = suggestions[0] if suggestions else None
                    current_joint = next(
                        (item for item in measurements
                         if item["correction"] == correction), None
                    )

                    # Progress is based on improvement in the SAME joint,
                    # not the rank of the current list of corrections.
                    if tracked_correction is not None:
                        tracked_pose, tracked_joint = tracked_correction
                        observation = current_errors.get(tracked_joint)
                        if pose_name != tracked_pose or observation is None:
                            tracked_correction = None
                            success_since = None
                            success_valid_frames = 0
                            progress_since = None
                            progress_valid_frames = 0
                            progress_samples.clear()
                        else:
                            raw_error = observation["error"]
                            progress_samples.append(raw_error)
                            # Median reduces single-frame landmark jitter.
                            sorted_samples = sorted(progress_samples)
                            smoothed_error = sorted_samples[len(sorted_samples) // 2]

                            # Success requires the measured joint to be in
                            # tolerance, not just a changed suggestion text.
                            if raw_error <= 20.0 and smoothed_error <= 20.0:
                                progress_since = None
                                progress_valid_frames = 0
                                if success_since is None:
                                    success_since = current_time
                                    success_valid_frames = 0
                                success_valid_frames += 1
                                if (current_time - success_since >= SUCCESS_STABILITY_SECONDS
                                        and success_valid_frames >= SUCCESS_MIN_VALID_FRAMES
                                        and current_time - last_feedback_time >= FEEDBACK_INTERVAL
                                        and feedback_queue.empty()):
                                    feedback_queue.put_nowait((pose_name, None, "success"))
                                    print("Success: tracked joint reached reference tolerance", flush=True)
                                    last_feedback_time = current_time
                                    tracked_correction = None
                                    progress_samples.clear()
                                    success_since = None
                                    success_valid_frames = 0
                            else:
                                success_since = None
                                success_valid_frames = 0
                                baseline = progress_baseline
                                prev_ack = progress_last_acknowledged_error
                                # Only acknowledge meaningful gains beyond the
                                # last acknowledged point. Require both 7° and
                                # 20% improvement over the original error.
                                meaningful = (
                                    baseline is not None
                                    and len(progress_samples) >= ANGLE_SMOOTHING_FRAMES
                                    and baseline - smoothed_error >= PROGRESS_MIN_DEGREES
                                    and (baseline - smoothed_error) / max(baseline, 1) >= PROGRESS_MIN_FRACTION
                                    and (prev_ack is None or prev_ack - smoothed_error >= PROGRESS_MIN_DEGREES)
                                )
                                if meaningful:
                                    if progress_since is None:
                                        progress_since = current_time
                                        progress_valid_frames = 0
                                    progress_valid_frames += 1
                                    if (current_time - progress_since >= PROGRESS_STABILITY_SECONDS
                                            and progress_valid_frames >= PROGRESS_MIN_VALID_FRAMES
                                            and current_time - last_feedback_time >= FEEDBACK_INTERVAL
                                            and feedback_queue.empty()):
                                        feedback_queue.put_nowait((pose_name, None, "progress"))
                                        print(f"Progress: {tracked_joint} error {baseline:.1f}° -> {smoothed_error:.1f}°", flush=True)
                                        progress_last_acknowledged_error = smoothed_error
                                        last_feedback_time = current_time
                                        progress_since = None
                                        progress_valid_frames = 0
                                else:
                                    progress_since = None
                                    progress_valid_frames = 0

                    if current_joint is not None:
                        last_detected_correction_time = current_time
                        normalized_correction = correction_identity(correction)
                        correction_key = (pose_name, normalized_correction)
                        if correction_key != candidate_correction:
                            candidate_correction = correction_key
                            candidate_since = current_time
                        stable = (current_time - candidate_since >=
                                  CORRECTION_STABILITY_SECONDS)
                        last_spoken = correction_last_spoken.get(correction_key, -1e9)
                        repeat_ready = (current_time - last_spoken >=
                                        SAME_CORRECTION_COOLDOWN)
                        interval_ready = (current_time - last_feedback_time >=
                                          FEEDBACK_INTERVAL)
                        if (stable and repeat_ready and interval_ready
                                and feedback_queue.empty() and success_since is None
                                and progress_since is None):
                            feedback_queue.put_nowait((pose_name, correction, "correction"))
                            print("Correction queued:", correction, flush=True)
                            last_feedback_time = current_time
                            correction_last_spoken[correction_key] = current_time
                            new_tracked = (pose_name, current_joint["joint"])
                            if new_tracked != tracked_correction:
                                tracked_correction = new_tracked
                                progress_baseline = current_joint["error"]
                                progress_last_acknowledged_error = None
                                progress_samples.clear()
                            success_since = None
                            success_valid_frames = 0
                    else:
                        candidate_correction = None
                        if (current_time - last_detected_correction_time >= 20
                                and current_time - last_feedback_time >= 25
                                and current_time - last_breathing_time >= 35
                                and feedback_queue.empty()):
                            feedback_queue.put_nowait((pose_name, None, "breathing"))
                            last_feedback_time = current_time
                            last_breathing_time = current_time

                else:
                    candidate_correction = None
                    success_since = None
                    success_valid_frames = 0
                    progress_since = None
                    progress_valid_frames = 0
                    progress_samples.clear()
                    cv2_put_text(
                        flipped,
                        "No Pose Detected"
                    )

                    cv2_put_text(
                        flipped,
                        f"Best match: {confidence:.1%}",
                        100
                    )

            else:
                candidate_correction = None
                success_since = None
                success_valid_frames = 0
                progress_since = None
                progress_valid_frames = 0
                progress_samples.clear()
                cv2_put_text(
                    flipped,
                    "No Body Detected"
                )

            # ==================================
            # DISPLAY CAMERA
            # ==================================

            cv2.imshow(
                "Yoga Posture Detection",
                flipped
            )

            key = cv2.waitKey(1) & 0xFF

            if key == ord("q"):
                break

    finally:

        print(
            "Closing Yoga Detection...",
            flush=True
        )

        stop_event.set()

        cam.release()
        cv2.destroyAllWindows()

        # Save once, including on camera failure or Ctrl+C.
        # Run-specific filenames prevent overwriting earlier sessions.
        reports_dir = base_dir / "session_reports"
        reports_dir.mkdir(parents=True, exist_ok=True)
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        try:
            reporter.save_report(reports_dir / f"yoga_session_{timestamp}.json")
        except Exception as exc:
            print("Could not save session report:", exc, flush=True)


# ==========================================
# RUN PROGRAM
# ==========================================

if __name__ == "__main__":
    main()
