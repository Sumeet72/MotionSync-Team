# Pre-Trained Model & Vision Runtime Documentation

MotionSync uses Google MediaPipe's **Pose Landmarker (Lite, float16)** pre-trained model for real-time 33-point human body pose estimation directly in the browser via WebAssembly (WASM).

## 1. Pre-Trained Model & Runtime Links
- **Model Asset (`pose_landmarker_lite.task`, float16):**  
  `https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/1/pose_landmarker_lite.task`
- **MediaPipe Tasks Vision WASM Runtime (`@mediapipe/tasks-vision@0.10.14`):**  
  `https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.14/wasm`

## 2. Model Architecture (Two-Stage BlazePose Pipeline)
1. **Stage 1 — Person / Pose Detector:** Locates the person region-of-interest (ROI) in the incoming RGB video frame.
2. **Stage 2 — Pose Landmark Tracker:** Predicts **33 anatomical keypoints** inside the ROI and tracks them across consecutive frames in `VIDEO` mode (`runningMode: "VIDEO"`), avoiding full re-detection on every frame.

## 3. Model Inputs & Outputs
- **Input:** HTML5 `<video>` frame from `navigator.mediaDevices.getUserMedia` (ideal `1280x720`, monotonic `performance.now()` timestamp).
- **Configuration (`PoseStudio.jsx`):**
  - `delegate: "CPU"`, `numPoses: 1`
  - `minPoseDetectionConfidence: 0.3`
  - `minPosePresenceConfidence: 0.3`
  - `minTrackingConfidence: 0.3`
- **Output:**
  - `landmarks`: Array of 33 normalized 2D/3D points `{ x, y, z, visibility }` (`x, y` in `[0.0, 1.0]` relative to frame dimensions; `visibility` in `[0.0, 1.0]`).
  - `worldLandmarks`: Array of 33 metric 3D coordinates centered at the hip midpoint (in meters), used for camera-angle-resilient joint angle calculation.
