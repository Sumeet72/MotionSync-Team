# MotionSyncAI

An AI-assisted yoga and exercise posture coach built with React, Vite, MediaPipe Pose Landmarker, and FastAPI + SQLite.

## Features
- **Live 33-Landmark Pose Tracking (`@mediapipe/tasks-vision`):** Real-time browser-based webcam pose estimation (`pose_landmarker_lite`) with EMA landmark smoothing and 3D `worldLandmarks` support. See [MODELS.md](MODELS.md) for pre-trained model URLs and I/O specifications.
- **Posture & Form Analysis:** Live form scoring (0–100%), color-coded skeleton rendering, and actionable alignment cues across all 12 Yoga & Fitness exercises (`Mountain Pose`, `Tree Pose`, `Warrior II`, `Chair Pose`, `Downward Dog`, `Cobra Pose`, `Squats`, `Lunges`, `Bicep Curls`, `Push-ups`, `Shoulder Press`, `Side Stretch`).
- **Repetition Counter & Yoga Hold Timer:** Hysteresis + debounce rep counting for Fitness exercises and good-form hold timing for Yoga poses and Side Stretch.
- **Voice Coach:** Optional Web Speech API spoken posture cues with cooldown and mute toggle.
- **Workout Persistence & Analytics (FastAPI + SQLite):** Save sessions, review coaching summaries, view aggregate workout stats, and manage recent session history.

## Prerequisites
- Python 3.10+
- Node.js 18+
- npm

## Run the backend
```bash
cd backend
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
- Backend: `http://127.0.0.1:8000`
- API docs: `http://127.0.0.1:8000/docs`

### Backend API Endpoints
- `GET /api/health` — API health check
- `GET /api/exercises` — Supported Yoga & Fitness exercises with target form criteria
- `POST /api/analyze-pose` — Server-side posture analysis from pose landmarks
- `GET /api/sessions` — List recent saved workout sessions
- `POST /api/sessions` — Save a completed workout session with generated summary feedback
- `DELETE /api/sessions/{session_id}` — Delete a saved workout session
- `GET /api/stats` — Aggregate workout statistics

### Run backend tests
```bash
cd backend
.venv\Scripts\pytest.exe -v
```

## Run the frontend
Open a second terminal:
```bash
cd frontend
npm install
npm run dev
```
- Frontend: `http://localhost:5173`

## Safety note
MotionSyncAI is an educational fitness aid, not a medical device. Feedback must not be presented as a diagnosis or guarantee against injury.
