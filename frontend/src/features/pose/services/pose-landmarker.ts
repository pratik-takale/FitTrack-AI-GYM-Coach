import {

  FilesetResolver,

  PoseLandmarker,

} from '@mediapipe/tasks-vision'

import {
  POSE_CONFIG,
} from '../config/pose-config'


export async function createPoseLandmarker():

  Promise<PoseLandmarker> {

  const vision =
    await FilesetResolver.forVisionTasks(
      POSE_CONFIG.WASM_PATH,
    )


  const landmarker =
    await PoseLandmarker.createFromOptions(

      vision,

      {

        baseOptions: {

          modelAssetPath:
            POSE_CONFIG.MODEL_PATH,

          delegate: 'CPU',

        },

        runningMode: 'VIDEO',

        numPoses:
          POSE_CONFIG.NUM_POSES,

        minPoseDetectionConfidence:
          POSE_CONFIG.MIN_POSE_DETECTION_CONFIDENCE,

        minPosePresenceConfidence:
          POSE_CONFIG.MIN_POSE_PRESENCE_CONFIDENCE,

        minTrackingConfidence:
          POSE_CONFIG.MIN_TRACKING_CONFIDENCE,

        outputSegmentationMasks: false,

      },

    )


  return landmarker
}