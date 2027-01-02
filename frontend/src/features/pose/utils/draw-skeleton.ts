import {
  POSE_CONNECTIONS,
} from '../constants/landmarks'

import {

  isValidPoseFrame,

  isLandmarkVisible,

} from './landmark-validation'

import type {
  PoseDetectionFrame,
} from '../types/pose'


export function drawSkeleton(

  canvas: HTMLCanvasElement,

  frame: PoseDetectionFrame | null,

): void {

  const context = canvas.getContext('2d')


  if (!context) {
    return
  }


  // Remove skeleton from previous frames.

  context.clearRect(

    0,

    0,

    canvas.width,

    canvas.height,

  )


  // Do not render incomplete or invalid poses.

  if (!frame || !isValidPoseFrame(frame)) {

    return

  }


  const {

    landmarks,

    imageWidth,

    imageHeight,

  } = frame


  // Match canvas resolution to video resolution.

  if (canvas.width !== imageWidth) {

    canvas.width = imageWidth

  }

  if (canvas.height !== imageHeight) {

    canvas.height = imageHeight

  }


  const width = canvas.width

  const height = canvas.height

  const size = Math.min(width, height)


  context.lineWidth = Math.max(
    2,
    size * 0.006,
  )

  context.strokeStyle = '#10b981'

  context.lineCap = 'round'

  context.lineJoin = 'round'


  // Draw skeletal connections.

  for (const [startIndex, endIndex] of POSE_CONNECTIONS) {

    const start = landmarks[startIndex]

    const end = landmarks[endIndex]


    if (

      !start ||

      !end ||

      !isLandmarkVisible(start) ||

      !isLandmarkVisible(end)

    ) {

      continue

    }


    context.beginPath()

    context.moveTo(

      start.x * width,

      start.y * height,

    )

    context.lineTo(

      end.x * width,

      end.y * height,

    )

    context.stroke()

  }


  // Draw the body joints used by the connections.

  const jointIndices = new Set<number>(
    POSE_CONNECTIONS.flat(),
  )


  const radius = Math.max(
    3,
    size * 0.007,
  )


  for (const index of jointIndices) {

    const landmark = landmarks[index]


    if (

      !landmark ||

      !isLandmarkVisible(landmark)

    ) {

      continue

    }


    context.beginPath()

    context.arc(

      landmark.x * width,

      landmark.y * height,

      radius,

      0,

      Math.PI * 2,

    )

    context.fillStyle = '#ffffff'

    context.fill()

  }

}