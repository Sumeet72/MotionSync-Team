from typing import List

from fastapi import APIRouter, HTTPException, Query

from app.ai_engine import EXERCISES_CATALOG, analyze_pose
from app.services.session_service import (
    ExerciseInfo,
    PoseAnalyzeRequest,
    PoseAnalyzeResponse,
    SessionCreate,
    SessionResponse,
    StatsResponse,
    create_session,
    delete_session,
    get_stats,
    list_sessions,
)

router = APIRouter(prefix="/api", tags=["MotionSyncAI"])


@router.get("/health")
def health():
    return {"status": "ok", "service": "MotionSyncAI"}


@router.get("/exercises", response_model=List[ExerciseInfo])
def get_exercises():
    return EXERCISES_CATALOG


@router.post("/analyze-pose", response_model=PoseAnalyzeResponse)
def analyze_pose_endpoint(payload: PoseAnalyzeRequest):
    landmarks = [point.model_dump() for point in payload.landmarks]
    result = analyze_pose(
        exercise_name=payload.exercise_name,
        landmarks=landmarks,
        use_3d=payload.use_3d,
    )
    return PoseAnalyzeResponse(**result)


@router.get("/sessions", response_model=List[SessionResponse])
def get_sessions(limit: int = Query(20, ge=1, le=100)):
    return list_sessions(limit=limit)


@router.post("/sessions", response_model=SessionResponse, status_code=201)
def save_session(payload: SessionCreate):
    return create_session(payload)


@router.delete("/sessions/{session_id}")
def remove_session(session_id: int):
    deleted = delete_session(session_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Workout session not found")
    return {"deleted": True, "id": session_id}


@router.get("/stats", response_model=StatsResponse)
def workout_stats():
    return get_stats()
