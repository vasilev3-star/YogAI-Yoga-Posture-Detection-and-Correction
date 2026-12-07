import json
import math
import html
import re
from time import time
import numpy as np
from collections import Counter


class SessionReporter:
    JOINT_NAMES = [
        "left_elbow", "right_elbow",
        "left_shoulder", "right_shoulder",
        "left_hip", "right_hip",
        "left_knee", "right_knee",
        "left_arm", "right_arm"
    ]

    def __init__(self, angles_df=None):
        self.session_report = []
        self.session_frames = []
        self.angles_df = angles_df

    def _clean_joint_key(self, key, index=None):
        """Maps numeric indices or generic joint_N labels to human-readable body part keys."""
        s = str(key).strip()
        m = re.fullmatch(r"joint_(\d+)", s.lower())
        if m:
            idx = int(m.group(1))
            if 0 <= idx < len(self.JOINT_NAMES):
                return self.JOINT_NAMES[idx]
            return None

        if s.isdigit():
            idx = int(s)
            if 0 <= idx < len(self.JOINT_NAMES):
                return self.JOINT_NAMES[idx]
            return None

        if index is not None and s.lower() in {"angle", "value", "col", "unnamed"}:
            if 0 <= index < len(self.JOINT_NAMES):
                return self.JOINT_NAMES[index]

        return s

    def _normalize_angles(self, angles):
        """Safely flattens DataFrames, nested dicts, tuples, or lists into a clean {joint: float} dict."""
        if angles is None:
            return {}

        if hasattr(angles, "iloc"):
            if len(angles) == 0:
                return {}
            row = angles.iloc[0] if angles.ndim > 1 else angles
            raw_dict = row.to_dict()
        elif hasattr(angles, "to_dict"):
            raw_dict = angles.to_dict()
        elif isinstance(angles, dict):
            raw_dict = angles
        elif isinstance(angles, (list, tuple, np.ndarray)):
            flat = [float(x) for x in np.ravel(angles) if isinstance(x, (int, float, np.number))]
            result = {}
            for i, val in enumerate(flat):
                if not np.isnan(val) and i < len(self.JOINT_NAMES):
                    result[self.JOINT_NAMES[i]] = round(val, 2)
            return result
        else:
            return {}

        clean_dict = {}
        for idx, (k, v) in enumerate(raw_dict.items()):
            if isinstance(v, dict) and len(v) > 0:
                v = next(iter(v.values()))
            if isinstance(v, (int, float, np.number)) and not np.isnan(float(v)):
                mapped_key = self._clean_joint_key(k, idx)
                if mapped_key:
                    clean_dict[mapped_key] = round(float(v), 2)

        return clean_dict

    def get_target_angles(self, pose_name):
        """Pulls target angles from angles_df if available, otherwise uses biomechanical defaults."""
        pose_to_idx = {
            "Adho Mukha Svanasana": 0,
            "Phalakasana": 1,
            "Utkata Konasana": 2,
            "Vrikshasana": 3,
        }

        if self.angles_df is not None and pose_name in pose_to_idx:
            idx = pose_to_idx[pose_name]
            if idx < len(self.angles_df):
                row = self.angles_df.iloc[idx].to_dict()
                numeric_targets = {}
                for col_idx, (k, v) in enumerate(row.items()):
                    if isinstance(v, (int, float, np.number)) and not np.isnan(float(v)):
                        mapped_key = self._clean_joint_key(k, col_idx)
                        if mapped_key:
                            numeric_targets[mapped_key] = round(float(v), 1)
                if numeric_targets:
                    return numeric_targets

        defaults = {
            "Adho Mukha Svanasana": {
                "left_elbow": 175.0, "right_elbow": 175.0,
                "left_shoulder": 170.0, "right_shoulder": 170.0,
                "left_hip": 75.0, "right_hip": 75.0,
                "left_knee": 175.0, "right_knee": 175.0,
                "left_arm": 165.0, "right_arm": 165.0
            },
            "Phalakasana": {
                "left_elbow": 175.0, "right_elbow": 175.0,
                "left_shoulder": 85.0, "right_shoulder": 85.0,
                "left_hip": 175.0, "right_hip": 175.0,
                "left_knee": 175.0, "right_knee": 175.0,
                "left_arm": 90.0, "right_arm": 90.0
            },
            "Utkata Konasana": {
                "left_shoulder": 90.0, "right_shoulder": 90.0,
                "left_elbow": 90.0, "right_elbow": 90.0,
                "left_hip": 110.0, "right_hip": 110.0,
                "left_knee": 105.0, "right_knee": 105.0,
                "left_arm": 90.0, "right_arm": 90.0
            },
            "Vrikshasana": {
                "left_shoulder": 165.0, "right_shoulder": 165.0,
                "left_elbow": 165.0, "right_elbow": 165.0,
                "left_hip": 175.0, "right_hip": 135.0,
                "left_knee": 175.0, "right_knee": 45.0,
                "left_arm": 150.0, "right_arm": 150.0
            }
        }
        return defaults.get(pose_name, {})

    def _match_joint_target(self, joint_name, targets_map):
        j_low = joint_name.lower()
        for t_key, t_val in targets_map.items():
            if t_key.lower() in j_low or j_low in t_key.lower():
                return float(t_val)
        return None

    def get_joint_comparison(self, pose_name, angles_dict):
        """Compares measured angles against target values and computes deviation."""
        targets_map = self.get_target_angles(pose_name)
        comparison = {}

        for joint, measured in angles_dict.items():
            mapped_joint = self._clean_joint_key(joint)
            if not mapped_joint:
                continue

            target = self._match_joint_target(mapped_joint, targets_map)
            if target is None:
                target = 180.0 if measured > 135.0 else (90.0 if measured > 65.0 else 45.0)

            diff = abs(measured - target)
            j_low = mapped_joint.lower()

            if pose_name == "Vrikshasana" and ("knee" in j_low or "hip" in j_low):
                alt_target = 175.0 if target < 150.0 else (45.0 if "knee" in j_low else 135.0)
                if abs(measured - alt_target) < diff:
                    target = alt_target
                    diff = abs(measured - target)

            comparison[mapped_joint] = {
                "measured": round(measured, 1),
                "target": round(target, 1),
                "diff": round(diff, 1),
                "in_target": diff <= 12.0
            }

        return comparison

    def _joint_to_sentence(self, joint, data):
        """Turns a joint's comparison data into a simple, everyday cue."""
        joint_label = joint.replace("_", " ").lower()
        measured = data["measured"]
        target = data["target"]
        diff = data["diff"]
        if measured is None or target is None:
            if data["in_target"]:
                return True, f"Your {joint_label} is within the target tolerance."
            return False, f"Adjust your {joint_label} toward the reference position."

        if data["in_target"]:
            return True, f"Your {joint_label} looks good."

        amount = "slightly" if diff < 20.0 else "a bit more"

        if joint_label in {"left arm", "right arm"}:
            if measured < target:
                action = f"Move your {joint_label} away from your side {amount}."
            else:
                action = f"Bring your {joint_label} closer to your body {amount}."
        elif "elbow" in joint_label or "knee" in joint_label:
            if measured < target:
                action = f"Straighten your {joint_label} {amount}."
            else:
                action = f"Bend your {joint_label} {amount}."
        elif "shoulder" in joint_label:
            if measured < target:
                action = f"Lift your {joint_label} {amount}."
            else:
                action = f"Relax your {joint_label} downward {amount}."
        elif "hip" in joint_label:
            if measured < target:
                action = f"Open your {joint_label} {amount}."
            else:
                action = f"Sink deeper into your {joint_label} {amount}."
        else:
            direction = "higher" if measured < target else "lower"
            action = f"Move your {joint_label} {direction} {amount}."

        return False, action

    @staticmethod
    def _number(value):
        try:
            value = float(value)
            return value if math.isfinite(value) else None
        except (TypeError, ValueError):
            return None

    def _normalize_measurements(self, measurements):
        """Accept the named-joint dictionaries produced by get_pose_angle_measurements()."""
        result = []
        for item in measurements or []:
            if not isinstance(item, dict) or not item.get("joint"):
                continue
            entry = dict(item)
            # Convert numpy scalar values so json.dump can serialize these samples.
            for key, value in entry.items():
                if isinstance(value, np.generic):
                    entry[key] = value.item()
            result.append(entry)
        return result

    def _comparison_from_measurements(self, measurements):
        result = {}
        for item in measurements or []:
            joint = self._clean_joint_key(item.get("joint", ""))
            if not joint:
                continue
            def first_number(*names):
                for name in names:
                    if name in item:
                        value = self._number(item[name])
                        if value is not None:
                            return value
                return None
            measured = first_number("measured", "angle", "actual", "current", "measured_angle", "current_angle")
            target = first_number("target", "reference", "target_angle", "reference_angle", "ideal")
            diff = first_number("error", "diff", "deviation")
            if diff is None and measured is not None and target is not None:
                diff = abs(measured - target)
            if diff is None:
                continue
            result[joint] = {
                "measured": round(measured, 1) if measured is not None else None,
                "target": round(target, 1) if target is not None else None,
                "diff": round(abs(diff), 1),
                "in_target": abs(diff) <= 12.0,
            }
        return result

    def score_measurements(self, measurements):
        """Reference-match score using the live coach's own measured joint errors."""
        comparison = self._comparison_from_measurements(measurements)
        if not comparison:
            return None
        scores = []
        for value in comparison.values():
            diff = value["diff"]
            scores.append(100.0 if diff <= 12.0 else max(0.0, 100.0 * (1 - (diff - 12.0) / 63.0)))
        return float(np.mean(scores))

    def log_pose(self, pose_name, angles=None, suggestion=None, landmark_confidences=None,
                 *, measurements=None, confidence=None):
        """Log both old-style angles and the current live_detection measurement format."""
        measured_items = self._normalize_measurements(measurements)
        joint_angles = self._normalize_angles(angles)
        target_angles = self.get_target_angles(pose_name) if pose_name != "No Pose Detected" else {}
        for joint, comparison in self._comparison_from_measurements(measured_items).items():
            if comparison["measured"] is not None:
                joint_angles[joint] = comparison["measured"]
            if comparison["target"] is not None:
                target_angles[joint] = comparison["target"]
        frame_data = {
            "timestamp": round(time(), 2),
            "pose": pose_name,
            "joint_angles": joint_angles,
            "target_angles": target_angles,
            "correction_suggestion": suggestion,
            "confidences": landmark_confidences or {},
            "pose_confidence": float(confidence) if confidence is not None else None,
            "measurements": measured_items,
            "form_score": self.score_measurements(measured_items) if measured_items else None,
        }
        self.session_report.append(frame_data)
        self.session_frames.append(frame_data)

    def _score_frame(self, pose_name, angles_dict):
        if not angles_dict:
            return None

        comparison = self.get_joint_comparison(pose_name, angles_dict)
        if not comparison:
            return None

        joint_scores = []
        tolerance = 12.0
        max_error = 75.0

        for data in comparison.values():
            diff = data["diff"]
            if diff <= tolerance:
                j_score = 100.0
            else:
                j_score = max(0.0, 100.0 * (1.0 - ((diff - tolerance) / (max_error - tolerance))))
            joint_scores.append(j_score)

        return float(np.mean(joint_scores))

    def generate_html_report(self, filename="yoga_assessment_report.html"):
        if not self.session_frames:
            return

        trimmed_frames = self.session_frames[:-30] if len(self.session_frames) > 40 else self.session_frames

        active_frames = [
            f for f in trimmed_frames
            if f.get("pose") and f["pose"] != "No Pose Detected"
        ]

        if len(active_frames) < 5:
            score = 0
            dominant_pose = "No Pose Detected"
            pose_status = "Idle / Session Too Short"
            target_frames = []
        else:
            poses = [f["pose"] for f in active_frames]
            dominant_pose = Counter(poses).most_common(1)[0][0]
            target_frames = [f for f in active_frames if f["pose"] == dominant_pose]

            frame_scores = []
            for f in target_frames:
                s = f.get("form_score")
                if s is None:
                    s = self._score_frame(dominant_pose, f.get("joint_angles", {}))
                if s is not None:
                    frame_scores.append(s)

            if not frame_scores:
                score = 50
            else:
                half = len(frame_scores) // 2
                if half > 0:
                    first_half = float(np.mean(frame_scores[:half]))
                    second_half = float(np.mean(frame_scores[half:]))
                    raw_score = (first_half * 0.30) + (second_half * 0.70)
                else:
                    raw_score = float(np.mean(frame_scores))

                score = int(round(max(0, min(100, raw_score))))

            if score >= 85:
                pose_status = "Excellent"
            elif score >= 70:
                pose_status = "Good"
            elif score >= 45:
                pose_status = "Needs Improvement"
            elif score > 0:
                pose_status = "Attempted"
            else:
                pose_status = "Incorrect Form"

        eval_frames = target_frames if target_frames else self.session_frames
        recent_slice = eval_frames[len(eval_frames) // 2:] if len(eval_frames) > 2 else eval_frames
        latest_angles = recent_slice[-1]["joint_angles"] if recent_slice else {}
        latest_frame = recent_slice[-1] if recent_slice else {}
        comparison = self._comparison_from_measurements(latest_frame.get("measurements", []))
        if not comparison and latest_angles:
            comparison = self.get_joint_comparison(dominant_pose, latest_angles)

        joint_sentences_html = ""
        for joint, data in comparison.items():
            is_good, sentence = self._joint_to_sentence(joint, data)
            badge_class = "tag-good" if is_good else "tag-improve"
            badge_label = "On Track" if is_good else "Adjust"
            joint_sentences_html += f"""
            <div class="sentence-row">
                <span class="{badge_class}">{badge_label}</span>
                <span>{html.escape(sentence)}</span>
            </div>"""

        if not joint_sentences_html:
            joint_sentences_html = """
            <div class="sentence-row">
                <span class="tag-improve">Note</span>
                <span>No pose movement was captured long enough to give joint feedback.</span>
            </div>"""

        feedback_items = ""
        if target_frames:
            sug_counts = Counter([
                f["correction_suggestion"] for f in target_frames
                if f.get("correction_suggestion")
            ])
            persistent_sugs = [
                sug for sug, count in sug_counts.items()
                if (count / len(target_frames)) >= 0.25
            ]
        else:
            persistent_sugs = []

        if not persistent_sugs:
            feedback_items = """
            <div class="sentence-row">
                <span class="tag-good">Good</span>
                <span>Your overall posture stayed consistent throughout the hold.</span>
            </div>"""
        else:
            for sug in persistent_sugs:
                is_good = "good" in sug.lower() or "correct" in sug.lower() or "steady" in sug.lower()
                tag_class = "tag-good" if is_good else "tag-improve"
                tag_text = "Good" if is_good else "Tip"
                feedback_items += f"""
                <div class="sentence-row">
                    <span class="{tag_class}">{tag_text}</span>
                    <span>{html.escape(str(sug))}</span>
                </div>"""

        html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>{html.escape(dominant_pose)} - Pose Assessment</title>
    <style>
        body {{
            background-color: #0d0d0d;
            color: #ffffff;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            margin: 0;
            padding: 40px;
        }}
        .container {{
            max-width: 760px;
            margin: auto;
            background: #141414;
            padding: 30px;
            border-radius: 12px;
            border: 1px solid #262626;
        }}
        h1 {{ font-size: 28px; margin-bottom: 4px; }}
        .subtitle {{ color: #888; font-size: 14px; margin-bottom: 30px; }}
        .metrics-grid {{
            display: flex;
            justify-content: space-between;
            margin-bottom: 30px;
            background: #1c1c1c;
            padding: 20px;
            border-radius: 8px;
        }}
        .metric-title {{ color: #888; font-size: 12px; text-transform: uppercase; }}
        .metric-value {{ font-size: 24px; font-weight: bold; margin-top: 5px; }}
        .score-val {{ color: {'#10b981' if score >= 70 else ('#f59e0b' if score >= 45 else '#ef4444')}; }}
        .section-title {{
            font-size: 16px;
            font-weight: bold;
            margin-bottom: 15px;
            border-left: 3px solid #10b981;
            padding-left: 10px;
        }}
        .sentence-row {{
            display: flex;
            align-items: center;
            gap: 12px;
            margin-bottom: 12px;
            background: #1c1c1c;
            padding: 12px 14px;
            border-radius: 6px;
            line-height: 1.45;
            font-size: 14px;
        }}
        .tag-good {{
            background: rgba(16, 185, 129, 0.15);
            color: #10b981;
            padding: 4px 10px;
            border-radius: 4px;
            font-size: 11px;
            font-weight: bold;
            flex-shrink: 0;
        }}
        .tag-improve {{
            background: rgba(245, 158, 11, 0.15);
            color: #f59e0b;
            padding: 4px 10px;
            border-radius: 4px;
            font-size: 11px;
            font-weight: bold;
            flex-shrink: 0;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>{html.escape(dominant_pose)}</h1>
        <div class="subtitle">Personalized form summary &amp; guidance</div>

        <div class="metrics-grid">
            <div>
                <div class="metric-title">Form score</div>
                <div class="metric-value score-val">{score}/100</div>
            </div>
            <div>
                <div class="metric-title">Session rating</div>
                <div class="metric-value" style="font-size: 18px; margin-top: 8px;">{pose_status}</div>
            </div>
        </div>

        <div class="section-title">How to adjust your form</div>
        {joint_sentences_html}

        <div class="section-title" style="margin-top: 28px;">Key takeaways</div>
        {feedback_items}
    </div>
</body>
</html>
"""
        with open(filename, "w") as f:
            f.write(html_content)
        print(f"\n[SUCCESS] Visual HTML report saved to {filename}!")

    def save_report(self, filename="yoga_report.json"):
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(self.session_report, f, indent=4)
        print(f"\n[SUCCESS] Raw JSON session report saved to {filename}!")
        self.generate_html_report(str(filename).rsplit(".", 1)[0] + ".html")