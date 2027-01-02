import {
  POSE_CONFIG,
} from '../config/pose-config'

import type {

  PoseLandmark,

  PoseDetectionFrame,

} from '../types/pose'


export function isValidLandmark(
  landmark: PoseLandmark,
): boolean {

  return (

    Number.isFinite(landmark.x) &&

    Number.isFinite(landmark.y) &&

    Number.isFinite(landmark.z) &&

    Number.isFinite(landmark.visibility) &&

    landmark.visibility >= 0 &&

    landmark.visibility <= 1

  )
}


export function isLandmarkVisible(
  landmark: PoseLandmark,
): boolean {

  return (

    isValidLandmark(landmark) &&

    landmark.visibility >=
      POSE_CONFIG.MIN_LANDMARK_VISIBILITY &&

    landmark.x >= 0 &&

    landmark.x <= 1 &&

    landmark.y >= 0 &&

    landmark.y <= 1

  )
}


export function isValidPoseFrame(

  frame: PoseDetectionFrame,

): boolean {

  if (

    !Number.isSafeInteger(frame.timestampMs) ||

    frame.timestampMs < 0 ||

    !Number.isSafeInteger(frame.imageWidth) ||

    !Number.isSafeInteger(frame.imageHeight) ||

    frame.imageWidth <= 0 ||

    frame.imageHeight <= 0 ||

    frame.imageWidth > 8192 ||

    frame.imageHeight > 8192

  ) {

    return false

  }


  if (

    frame.landmarks.length !==
      POSE_CONFIG.LANDMARK_COUNT

  ) {

    return false

  }


  return frame.landmarks.every(
    isValidLandmark,
  )
}


export function countVisibleLandmarks(

  landmarks: PoseLandmark[],

): number {

  return landmarks.filter(
    isLandmarkVisible,
  ).length
}