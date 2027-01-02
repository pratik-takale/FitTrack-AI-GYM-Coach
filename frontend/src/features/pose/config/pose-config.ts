const BASE_URL = import.meta.env.BASE_URL


export const POSE_CONFIG = {

  MODEL_PATH:
    `${BASE_URL}models/pose_landmarker_lite.task`,

  WASM_PATH:
    `${BASE_URL}mediapipe/wasm`,

  NUM_POSES: 1,

  LANDMARK_COUNT: 33,

  MIN_POSE_DETECTION_CONFIDENCE: 0.7,

  MIN_POSE_PRESENCE_CONFIDENCE: 0.7,

  MIN_TRACKING_CONFIDENCE: 0.7,

  MIN_LANDMARK_VISIBILITY: 0.7,

  TARGET_FPS: 15,

} as const