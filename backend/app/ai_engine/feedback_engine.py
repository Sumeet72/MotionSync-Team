def generate_session_summary(
    exercise_name: str,
    category: str,
    reps: int,
    hold_seconds: int,
    avg_form_score: int,
    duration_seconds: int,
) -> str:
    """Produce a concise, non-medical coaching summary for a saved workout session."""
    if category == "Fitness" and exercise_name in {
        "Squats",
        "Lunges",
        "Bicep Curls",
        "Push-ups",
        "Shoulder Press",
    }:
        metric_text = f"{reps} rep{'s' if reps != 1 else ''}"
    else:
        metric_text = f"{hold_seconds}s good-form hold"

    if avg_form_score >= 85:
        quality = "Excellent alignment and control."
    elif avg_form_score >= 70:
        quality = "Solid effort; keep focusing on smooth range of motion."
    else:
        quality = "Good start; slow down slightly and follow posture cues for cleaner alignment."

    return (
        f"Completed {exercise_name} ({metric_text} in {duration_seconds}s, "
        f"avg form {avg_form_score}%). {quality}"
    )
