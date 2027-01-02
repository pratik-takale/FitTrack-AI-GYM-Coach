import type {
  PoseLandmark,
} from './pose'


export interface BackendPoseLandmark
  extends PoseLandmark {

  presence?: number | null

}


export interface BackendPoseFrame {

  landmarks: BackendPoseLandmark[]

  frame_width: number

  frame_height: number

  timestamp_ms: number

}


export interface PoseFrameMessage {

  type: 'pose'

  frame: BackendPoseFrame

}


export interface MissingPoseMessage {

  type: 'no_pose'

  timestamp_ms: number

}


export type PoseClientMessage =

  | PoseFrameMessage

  | MissingPoseMessage