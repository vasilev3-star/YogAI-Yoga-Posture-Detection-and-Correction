"""Posture angle checks and clear, stable yoga coaching suggestions.

The detector compares ten joint angles with the reference CSV row for a pose.
Messages intentionally stay deterministic: live_detection.py uses their text to
recognize the same correction and suppress repeated announcements.
"""
import math

# Increase for fewer corrections; decrease for stricter detection.
ANGLE_TOLERANCE_DEGREES = 20

# Set to True only if your reference CSV's left/right columns were recorded
# opposite to the angles returned by calc_angles.rangles().
MIRROR_REFERENCE_SIDES = False

JOINTS = (
    "armpit_left", "armpit_right", "elbow_left", "elbow_right",
    "hip_left", "hip_right", "knee_left", "knee_right",
    "ankle_left", "ankle_right",
)


def init():
    """Maintain original public mapping for backwards compatibility."""
    return {joint: index for index, joint in enumerate(JOINTS)}


def error_margin(control, value):
    """True if the measured angle is within tolerance of the reference."""
    try:
        control, value = float(control), float(value)
        return (math.isfinite(control) and math.isfinite(value)
                and abs(value - control) <= ANGLE_TOLERANCE_DEGREES)
    except (TypeError, ValueError):
        return False


def _instruction(joint_name, too_open):
    joint, side = joint_name.split("_")
    side = side.lower()
    if joint == "armpit":
        return (f"Bring your {side} upper arm a little closer to your body."
                if too_open else
                f"Move your {side} upper arm a little farther from your body.")
    if joint == "elbow":
        return (f"Bend your {side} elbow a little more."
                if too_open else f"Straighten your {side} elbow slightly.")
    if joint == "hip":
        return (f"Close the angle at your {side} hip slightly."
                if too_open else f"Open the angle at your {side} hip a little.")
    if joint == "knee":
        return (f"Bend your {side} knee a little more."
                if too_open else f"Straighten your {side} knee slightly.")
    if joint == "ankle":
        return (f"Decrease the angle at your {side} ankle slightly."
                if too_open else f"Increase the angle at your {side} ankle slightly.")
    return None


def check_joint(angles, joint_name, threshold, body_position=None):
    """Return one instruction or None; retains the original call signature."""
    if joint_name not in init():
        return None
    try:
        actual = float(angles[init()[joint_name]])
        target = float(threshold)
    except (IndexError, KeyError, TypeError, ValueError):
        return None
    if not (math.isfinite(actual) and math.isfinite(target)):
        return None
    if error_margin(target, actual):
        return None
    return _instruction(joint_name, too_open=(actual > target))


def check_pose_angle(pose_index, angles, df):
    """Return corrections ordered by largest angle error, not arbitrary joint order.

    Uses the existing reference CSV; no retraining or changed model is needed.
    """
    results = []
    try:
        row = df.loc[pose_index]
    except (KeyError, TypeError, ValueError):
        return results

    for joint_index, joint_name in enumerate(JOINTS):
        joint, side = joint_name.split("_")
        if MIRROR_REFERENCE_SIDES:
            side = "right" if side == "left" else "left"
        reference_name = f"{joint}_{side}"
        try:
            target = float(row[reference_name])
            actual = float(angles[joint_index])
        except (KeyError, IndexError, TypeError, ValueError):
            continue
        if not (math.isfinite(target) and math.isfinite(actual)):
            continue
        delta = abs(actual - target)
        if delta <= ANGLE_TOLERANCE_DEGREES:
            continue
        suggestion = _instruction(joint_name, actual > target)
        if suggestion:
            results.append((delta, joint_index, suggestion))

    # Stable order avoids corrections jumping around from random shuffling.
    results.sort(key=lambda item: (-item[0], item[1]))
    return [message for _, _, message in results]


def get_pose_angle_measurements(pose_index, angles, df):
    """Measurements for all valid joints, including those within tolerance.

    Fields: joint, actual, target, error (absolute degrees), correction.
    Return order is largest error first, matching check_pose_angle.
    """
    try:
        row = df.loc[pose_index]
    except (KeyError, TypeError, ValueError):
        return []
    result = []
    for index, joint_name in enumerate(JOINTS):
        joint, side = joint_name.split("_")
        ref_side = ("right" if side == "left" else "left") if MIRROR_REFERENCE_SIDES else side
        try:
            actual = float(angles[index])
            target = float(row[f"{joint}_{ref_side}"])
        except (KeyError, IndexError, TypeError, ValueError):
            continue
        if not (math.isfinite(actual) and math.isfinite(target)):
            continue
        error = abs(actual - target)
        result.append({
            "joint": joint_name, "actual": actual, "target": target,
            "error": error,
            "correction": (_instruction(joint_name, actual > target)
                           if error > ANGLE_TOLERANCE_DEGREES else None),
        })
    result.sort(key=lambda item: -item["error"])
    return result
