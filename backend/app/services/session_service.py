from datetime import datetime, timezone
from typing import Dict, List, Literal, Optional

from pydantic import BaseModel, Field

from app.ai_engine import generate_session_summary
from app.database.db import get_connection


class LandmarkInput(BaseModel):
    x: float
    y: float
    z: float = 0.0
    visibility: float = 1.0


class PoseAnalyzeRequest(BaseModel):
    exercise_name: str = Field(..., min_length=1, max_length=60)
    landmarks: List[LandmarkInput]
    use_3d: bool = False


class PoseAnalyzeResponse(BaseModel):
    exercise_name: str
    primary_angle: Optional[int]
    form_score: int
    status: str
    cue: str


class ExerciseInfo(BaseModel):
    name: str
    category: str
    mode: str
    description: str
    instructions: str
    target_criteria: str


class SessionCreate(BaseModel):
    category: Literal["Yoga", "Fitness"]
    exercise_name: str = Field(..., min_length=1, max_length=60)
    reps: int = Field(0, ge=0, le=10000)
    hold_seconds: int = Field(0, ge=0, le=86400)
    avg_form_score: int = Field(0, ge=0, le=100)
    duration_seconds: int = Field(0, ge=0, le=86400)


class SessionResponse(BaseModel):
    id: int
    category: str
    exercise_name: str
    reps: int
    hold_seconds: int
    avg_form_score: int
    duration_seconds: int
    feedback_summary: str
    created_at: str


class StatsResponse(BaseModel):
    total_sessions: int
    total_reps: int
    total_hold_seconds: int
    average_form_score: int
    favorite_exercise: Optional[str]


def create_session(payload: SessionCreate) -> SessionResponse:
    """Persist a completed workout session and return the saved record."""
    created_at = datetime.now(timezone.utc).isoformat()
    feedback = generate_session_summary(
        exercise_name=payload.exercise_name,
        category=payload.category,
        reps=payload.reps,
        hold_seconds=payload.hold_seconds,
        avg_form_score=payload.avg_form_score,
        duration_seconds=payload.duration_seconds,
    )

    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO workout_sessions (
                category,
                exercise_name,
                reps,
                hold_seconds,
                avg_form_score,
                duration_seconds,
                feedback_summary,
                created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                payload.category,
                payload.exercise_name,
                payload.reps,
                payload.hold_seconds,
                payload.avg_form_score,
                payload.duration_seconds,
                feedback,
                created_at,
            ),
        )
        session_id = cursor.lastrowid
        row = conn.execute(
            "SELECT * FROM workout_sessions WHERE id = ?",
            (session_id,),
        ).fetchone()

    return SessionResponse(**dict(row))


def list_sessions(limit: int = 20) -> List[SessionResponse]:
    """Return the most recent workout sessions."""
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM workout_sessions ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [SessionResponse(**dict(row)) for row in rows]


def delete_session(session_id: int) -> bool:
    """Delete a workout session by ID. Returns True if a row was removed."""
    with get_connection() as conn:
        cursor = conn.execute(
            "DELETE FROM workout_sessions WHERE id = ?",
            (session_id,),
        )
        return cursor.rowcount > 0


def get_stats() -> StatsResponse:
    """Aggregate workout statistics across all saved sessions."""
    with get_connection() as conn:
        agg = conn.execute(
            """
            SELECT
                COUNT(*) AS total_sessions,
                COALESCE(SUM(reps), 0) AS total_reps,
                COALESCE(SUM(hold_seconds), 0) AS total_hold_seconds,
                COALESCE(ROUND(AVG(avg_form_score)), 0) AS average_form_score
            FROM workout_sessions
            """
        ).fetchone()

        top = conn.execute(
            """
            SELECT exercise_name, COUNT(*) AS cnt
            FROM workout_sessions
            GROUP BY exercise_name
            ORDER BY cnt DESC, MAX(id) DESC
            LIMIT 1
            """
        ).fetchone()

    return StatsResponse(
        total_sessions=int(agg["total_sessions"]),
        total_reps=int(agg["total_reps"]),
        total_hold_seconds=int(agg["total_hold_seconds"]),
        average_form_score=int(agg["average_form_score"]),
        favorite_exercise=top["exercise_name"] if top else None,
    )
