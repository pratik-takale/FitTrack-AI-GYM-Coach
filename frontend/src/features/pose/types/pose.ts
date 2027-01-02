export interface PoseLandmark {

  x: number

  y: number

  z: number

  visibility: number

}


export interface PoseDetectionFrame {

  timestampMs: number

  landmarks: PoseLandmark[]

  imageWidth: number

  imageHeight: number

}


export type PoseModelStatus =

  | 'idle'

  | 'loading'

  | 'ready'

  | 'error'


export type PoseTrackingStatus =

  | 'inactive'

  | 'searching'

  | 'detected'
export interface PosePerformanceMetrics {

  fps: number

  averageInferenceMs: number

  processedFrames: number

}