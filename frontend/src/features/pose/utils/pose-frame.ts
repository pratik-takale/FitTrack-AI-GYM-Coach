import type {

  PoseDetectionFrame,

} from '../types/pose'

import type {

  BackendPoseFrame,

  PoseClientMessage,

} from '../types/backend-pose'

import {

  isValidPoseFrame,

} from './landmark-validation'


export function toBackendPoseFrame(

  frame: PoseDetectionFrame,

): BackendPoseFrame | null {

  if (!isValidPoseFrame(frame)) {

    return null

  }


  return {

    timestamp_ms: frame.timestampMs,

    frame_width: frame.imageWidth,

    frame_height: frame.imageHeight,

    landmarks: frame.landmarks.map(
      (landmark) => ({

        x: landmark.x,

        y: landmark.y,

        z: landmark.z,

        visibility: landmark.visibility,

      }),
    ),

  }
}


export function createPoseMessage(

  frame: PoseDetectionFrame | null,

): PoseClientMessage | null {

  // No inference result is available yet.

  if (!frame) {

    return null

  }


  // Reject invalid timestamps.

  if (

    !Number.isSafeInteger(frame.timestampMs) ||

    frame.timestampMs < 0

  ) {

    return null

  }


  // The AI model ran successfully but
  // did not detect a person.

  if (frame.landmarks.length === 0) {

    return {

      type: 'no_pose',

      timestamp_ms: frame.timestampMs,

    }

  }


  const backendFrame =
    toBackendPoseFrame(frame)


  // Never send malformed landmark data.

  if (!backendFrame) {

    return null

  }


  return {

    type: 'pose',

    frame: backendFrame,

  }
}