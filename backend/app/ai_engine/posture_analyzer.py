from typing import Any, Dict, List, Mapping, Optional

from app.ai_engine.angle_calculator import calculate_angle_2d, calculate_angle_3d, is_visible

EXERCISES_CATALOG: List[Dict[str, Any]] = [
    {
        "name": "Mountain Pose",
        "category": "Yoga",
        "mode": "hold",
        "description": "Improve balance and standing posture.",
        "instructions": "Stand tall, keep feet grounded, level your shoulders, and lengthen your spine.",
        "target_criteria": "Upright hip-shoulder alignment (>= 165 deg) and level shoulders.",
    },
    {
        "name": "Tree Pose",
        "category": "Yoga",
        "mode": "hold",
        "description": "Improve balance and stability.",
        "instructions": "Stand on one leg, place the lifted foot on your inner calf or thigh, and keep torso upright.",
        "target_criteria": "One supporting leg straight (>= 160 deg) and raised knee bent (< 130 deg).",
    },
    {
        "name": "Warrior II",
        "category": "Yoga",
        "mode": "hold",
        "description": "Build strength and improve flexibility.",
        "instructions": "Step wide, bend your front knee near 90 degrees, and extend both arms horizontally.",
        "target_criteria": "Front knee bent (80-125 deg) and both arms extended (>= 150 deg).",
    },
    {
        "name": "Chair Pose",
        "category": "Yoga",
        "mode": "hold",
        "description": "Strengthen your legs and core.",
        "instructions": "Bend your knees as if sitting back in a chair and reach both arms overhead.",
        "target_criteria": "Knees bent (85-135 deg) with arms raised overhead (>= 135 deg shoulder angle).",
    },
    {
        "name": "Downward Dog",
        "category": "Yoga",
        "mode": "hold",
        "description": "Stretch hamstrings, shoulders, and spine.",
        "instructions": "Press hands and heels toward the mat while lifting your hips into an inverted V shape.",
        "target_criteria": "Hip pike (65-115 deg) with straight arms and knees.",
    },
    {
        "name": "Cobra Pose",
        "category": "Yoga",
        "mode": "hold",
        "description": "Open your chest and strengthen the lower back.",
        "instructions": "Keep hips grounded, press through your palms, and gently lift your chest upward.",
        "target_criteria": "Gentle back extension (115-155 deg) with chest lifted.",
    },
    {
        "name": "Squats",
        "category": "Fitness",
        "mode": "reps",
        "description": "Strengthen your legs and glutes.",
        "instructions": "Keep your chest lifted and lower your hips until knees reach ~90-100 degrees.",
        "target_criteria": "Full flexion below 100 deg, extension above 155 deg, upright torso.",
    },
    {
        "name": "Lunges",
        "category": "Fitness",
        "mode": "reps",
        "description": "Improve leg strength and balance.",
        "instructions": "Step forward, lower until both knees bend comfortably, and keep your torso upright.",
        "target_criteria": "Lead knee flexion below 105 deg and return above 155 deg.",
    },
    {
        "name": "Bicep Curls",
        "category": "Fitness",
        "mode": "reps",
        "description": "Train your arm muscles.",
        "instructions": "Keep elbows tucked near your sides and curl forearms smoothly up and down.",
        "target_criteria": "Curl contraction below 65 deg and controlled extension above 150 deg.",
    },
    {
        "name": "Push-ups",
        "category": "Fitness",
        "mode": "reps",
        "description": "Build chest, shoulder, and core strength.",
        "instructions": "Keep your body in a straight plank line, lower until elbows reach ~90 degrees, then press up.",
        "target_criteria": "Elbow flexion below 95 deg, press above 155 deg, straight body line.",
    },
    {
        "name": "Shoulder Press",
        "category": "Fitness",
        "mode": "reps",
        "description": "Strengthen shoulders and upper arms.",
        "instructions": "Start with elbows bent near shoulder level, press overhead to full extension, and lower with control.",
        "target_criteria": "Start below 105 deg and press overhead above 155 deg.",
    },
    {
        "name": "Side Stretch",
        "category": "Fitness",
        "mode": "hold",
        "description": "Improve lateral flexibility.",
        "instructions": "Raise one arm overhead and gently lean your upper body to the opposite side.",
        "target_criteria": "Visible lateral torso bend (125-162 deg) with overhead arm extension.",
    },
]


def _pick_angle(
    points: List[Mapping[str, float]],
    a_idx: int,
    b_idx: int,
    c_idx: int,
    use_3d: bool,
) -> Optional[int]:
    if max(a_idx, b_idx, c_idx) >= len(points):
        return None
    a, b, c = points[a_idx], points[b_idx], points[c_idx]
    if not (is_visible(a) and is_visible(b) and is_visible(c)):
        return None
    return calculate_angle_3d(a, b, c) if use_3d else calculate_angle_2d(a, b, c)


def _best_side_angle(
    points: List[Mapping[str, float]],
    left_triplet: tuple[int, int, int],
    right_triplet: tuple[int, int, int],
    use_3d: bool,
    prefer_min: bool = True,
) -> Optional[int]:
    left = _pick_angle(points, *left_triplet, use_3d=use_3d)
    right = _pick_angle(points, *right_triplet, use_3d=use_3d)
    if left is not None and right is not None:
        return min(left, right) if prefer_min else round((left + right) / 2)
    return left if left is not None else right


def analyze_pose(
    exercise_name: str,
    landmarks: List[Mapping[str, float]],
    use_3d: bool = False,
) -> Dict[str, Any]:
    """Evaluate posture alignment and return form score, angle, and actionable cues."""
    if len(landmarks) < 29:
        return {
            "exercise_name": exercise_name,
            "primary_angle": None,
            "form_score": 0,
            "status": "waiting",
            "cue": "Step back so your body landmarks are clearly visible.",
        }

    cues: List[str] = []
    score = 100
    primary_angle: Optional[int] = None

    if exercise_name == "Squats":
        knee = _best_side_angle(landmarks, (23, 25, 27), (24, 26, 28), use_3d=use_3d)
        hip = _best_side_angle(landmarks, (11, 23, 25), (12, 24, 26), use_3d=use_3d)
        primary_angle = knee
        if knee is None:
            return {
                "exercise_name": exercise_name,
                "primary_angle": None,
                "form_score": 0,
                "status": "waiting",
                "cue": "Keep hips, knees, and ankles inside the frame.",
            }
        if knee > 115 and knee < 155:
            score -= 20
            cues.append("Lower your hips a bit more for deeper squat form.")
        elif knee <= 115:
            cues.append("Good squat depth!")
        else:
            cues.append("Stand tall and begin lowering smoothly.")
        if hip is not None and hip < 60:
            score -= 25
            cues.append("Keep your chest lifted and avoid leaning too far forward.")

    elif exercise_name == "Lunges":
        knee = _best_side_angle(landmarks, (23, 25, 27), (24, 26, 28), use_3d=use_3d)
        torso = _best_side_angle(landmarks, (11, 23, 25), (12, 24, 26), use_3d=use_3d)
        primary_angle = knee
        if knee is None:
            return {
                "exercise_name": exercise_name,
                "primary_angle": None,
                "form_score": 0,
                "status": "waiting",
                "cue": "Position your full legs inside the camera view.",
            }
        if knee <= 110:
            cues.append("Strong lunge depth!")
        elif knee < 150:
            score -= 18
            cues.append("Bend your lead knee slightly deeper.")
        else:
            cues.append("Step forward and lower steadily.")
        if torso is not None and torso < 75:
            score -= 20
            cues.append("Keep your upper body upright.")

    elif exercise_name == "Bicep Curls":
        elbow = _best_side_angle(landmarks, (11, 13, 15), (12, 14, 16), use_3d=use_3d)
        shoulder = _best_side_angle(landmarks, (23, 11, 13), (24, 12, 14), use_3d=use_3d)
        primary_angle = elbow
        if elbow is None:
            return {
                "exercise_name": exercise_name,
                "primary_angle": None,
                "form_score": 0,
                "status": "waiting",
                "cue": "Keep shoulders, elbows, and wrists visible.",
            }
        if shoulder is not None and shoulder > 35:
            score -= 25
            cues.append("Keep your elbows tucked close to your sides.")
        if elbow <= 65:
            cues.append("Full contraction! Lower slowly with control.")
        elif elbow >= 150:
            cues.append("Good full extension.")
        else:
            cues.append("Smoothly complete the curl range.")

    elif exercise_name == "Mountain Pose":
        torso = _best_side_angle(landmarks, (11, 23, 27), (12, 24, 28), use_3d=use_3d, prefer_min=False)
        primary_angle = torso
        if torso is None:
            return {
                "exercise_name": exercise_name,
                "primary_angle": None,
                "form_score": 0,
                "status": "waiting",
                "cue": "Stand in full view so shoulders, hips, and ankles are visible.",
            }
        if torso < 165:
            score -= 30
            cues.append("Stand taller and align shoulders directly over hips.")
        if is_visible(landmarks[11]) and is_visible(landmarks[12]):
            shoulder_tilt = abs(float(landmarks[11]["y"]) - float(landmarks[12]["y"]))
            if shoulder_tilt > 0.05:
                score -= 20
                cues.append("Relax and level both shoulders.")
        if not cues:
            cues.append("Balanced Mountain Pose alignment!")

    elif exercise_name == "Tree Pose":
        left_knee = _pick_angle(landmarks, 23, 25, 27, use_3d=use_3d)
        right_knee = _pick_angle(landmarks, 24, 26, 28, use_3d=use_3d)
        if left_knee is None or right_knee is None:
            return {
                "exercise_name": exercise_name,
                "primary_angle": None,
                "form_score": 0,
                "status": "waiting",
                "cue": "Keep both legs visible in the frame.",
            }
        standing_knee = max(left_knee, right_knee)
        lifted_knee = min(left_knee, right_knee)
        primary_angle = lifted_knee
        if standing_knee < 160:
            score -= 25
            cues.append("Keep your standing leg straight and steady.")
        if lifted_knee > 135:
            score -= 30
            cues.append("Lift one foot onto your inner calf or thigh.")
        if not cues:
            cues.append("Great balance in Tree Pose!")

    elif exercise_name == "Warrior II":
        front_knee = _best_side_angle(landmarks, (23, 25, 27), (24, 26, 28), use_3d=use_3d)
        arms = _best_side_angle(landmarks, (11, 13, 15), (12, 14, 16), use_3d=use_3d, prefer_min=False)
        primary_angle = front_knee
        if front_knee is None:
            return {
                "exercise_name": exercise_name,
                "primary_angle": None,
                "form_score": 0,
                "status": "waiting",
                "cue": "Step back so your stance and arms are visible.",
            }
        if front_knee > 130:
            score -= 25
            cues.append("Bend your front knee deeper toward 90 degrees.")
        if arms is not None and arms < 145:
            score -= 20
            cues.append("Extend both arms straight out at shoulder level.")
        if not cues:
            cues.append("Strong Warrior II stance!")

    elif exercise_name == "Chair Pose":
        knee = _best_side_angle(landmarks, (23, 25, 27), (24, 26, 28), use_3d=use_3d)
        shoulder_raise = _best_side_angle(landmarks, (23, 11, 13), (24, 12, 14), use_3d=use_3d, prefer_min=False)
        primary_angle = knee
        if knee is None:
            return {
                "exercise_name": exercise_name,
                "primary_angle": None,
                "form_score": 0,
                "status": "waiting",
                "cue": "Keep knees and raised arms inside the camera view.",
            }
        if knee > 140:
            score -= 25
            cues.append("Sit lower into your knees as if sitting in a chair.")
        if shoulder_raise is not None and shoulder_raise < 125:
            score -= 20
            cues.append("Reach both arms higher overhead.")
        if not cues:
            cues.append("Solid Chair Pose hold!")

    elif exercise_name == "Downward Dog":
        hip = _best_side_angle(landmarks, (11, 23, 27), (12, 24, 28), use_3d=use_3d)
        knee = _best_side_angle(landmarks, (23, 25, 27), (24, 26, 28), use_3d=use_3d)
        primary_angle = hip
        if hip is None:
            return {
                "exercise_name": exercise_name,
                "primary_angle": None,
                "form_score": 0,
                "status": "waiting",
                "cue": "Position your side profile fully in frame for Downward Dog.",
            }
        if hip > 120 or hip < 55:
            score -= 25
            cues.append("Lift your hips higher to form a clean inverted V.")
        if knee is not None and knee < 145:
            score -= 15
            cues.append("Gently lengthen your legs and press heels back.")
        if not cues:
            cues.append("Great Downward Dog alignment!")

    elif exercise_name == "Cobra Pose":
        torso = _best_side_angle(landmarks, (11, 23, 25), (12, 24, 26), use_3d=use_3d)
        arm = _best_side_angle(landmarks, (11, 13, 15), (12, 14, 16), use_3d=use_3d)
        primary_angle = torso
        if torso is None:
            return {
                "exercise_name": exercise_name,
                "primary_angle": None,
                "form_score": 0,
                "status": "waiting",
                "cue": "Show your torso and arms from the side for Cobra Pose.",
            }
        if torso > 162:
            score -= 25
            cues.append("Lift your chest gently off the mat.")
        if arm is not None and arm < 125:
            score -= 15
            cues.append("Press through your palms and relax your shoulders.")
        if not cues:
            cues.append("Smooth Cobra Pose back extension!")

    elif exercise_name == "Push-ups":
        elbow = _best_side_angle(landmarks, (11, 13, 15), (12, 14, 16), use_3d=use_3d)
        body_line = _best_side_angle(landmarks, (11, 23, 27), (12, 24, 28), use_3d=use_3d)
        primary_angle = elbow
        if elbow is None:
            return {
                "exercise_name": exercise_name,
                "primary_angle": None,
                "form_score": 0,
                "status": "waiting",
                "cue": "Keep your arms, shoulders, and torso visible.",
            }
        if body_line is not None and body_line < 158:
            score -= 25
            cues.append("Keep your core tight and hips in line with your body.")
        if elbow <= 95:
            cues.append("Great push-up depth! Press back up.")
        elif elbow < 150:
            score -= 15
            cues.append("Lower your chest closer to the floor.")
        else:
            cues.append("Strong plank top position.")

    elif exercise_name == "Shoulder Press":
        elbow = _best_side_angle(landmarks, (11, 13, 15), (12, 14, 16), use_3d=use_3d)
        primary_angle = elbow
        if elbow is None:
            return {
                "exercise_name": exercise_name,
                "primary_angle": None,
                "form_score": 0,
                "status": "waiting",
                "cue": "Keep your shoulders, elbows, and wrists in view.",
            }
        left_overhead = (
            is_visible(landmarks[15])
            and is_visible(landmarks[11])
            and float(landmarks[15]["y"]) < float(landmarks[11]["y"])
        )
        right_overhead = (
            is_visible(landmarks[16])
            and is_visible(landmarks[12])
            and float(landmarks[16]["y"]) < float(landmarks[12]["y"])
        )
        if not left_overhead and not right_overhead:
            score -= 20
            cues.append("Keep your hands raised near or above shoulder level.")
        elif elbow >= 155:
            cues.append("Full overhead lockout! Lower with control.")
        elif elbow <= 105:
            cues.append("Ready position — press smoothly overhead.")
        else:
            cues.append("Keep pressing steadily upward.")

    elif exercise_name == "Side Stretch":
        side_angle = _best_side_angle(landmarks, (11, 23, 27), (12, 24, 28), use_3d=use_3d)
        arm_raise = _best_side_angle(landmarks, (23, 11, 13), (24, 12, 14), use_3d=use_3d, prefer_min=False)
        primary_angle = side_angle
        if side_angle is None:
            return {
                "exercise_name": exercise_name,
                "primary_angle": None,
                "form_score": 0,
                "status": "waiting",
                "cue": "Keep your torso and raised arm visible.",
            }
        if side_angle > 165:
            score -= 25
            cues.append("Gently lean your torso sideways to feel the stretch.")
        if arm_raise is not None and arm_raise < 120:
            score -= 20
            cues.append("Lift your overhead arm higher.")
        if not cues:
            cues.append("Smooth Side Stretch alignment!")

    score = max(0, min(100, score))
    status = "good" if score >= 75 else "adjust"
    return {
        "exercise_name": exercise_name,
        "primary_angle": primary_angle,
        "form_score": score,
        "status": status,
        "cue": " ".join(cues),
    }
