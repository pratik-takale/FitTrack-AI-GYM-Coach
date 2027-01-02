import {
  describe,
  expect,
  it,
} from 'vitest'

import {

  createPoseMessage,

  toBackendPoseFrame,

} from '../features/pose/utils/pose-frame'

import {

  countVisibleLandmarks,

} from '../features/pose/utils/landmark-validation'

import type {

  PoseDetectionFrame,

} from '../features/pose/types/pose'


function createFrame(): PoseDetectionFrame {

  return {

    timestampMs: 1500,

    imageWidth: 1280,

    imageHeight: 720,

    landmarks: Array.from(

      { length: 33 },

      () => ({

        x: 0.5,

        y: 0.5,

        z: -0.1,

        visibility: 0.9,

      }),

    ),

  }
}


describe('Pose frame conversion', () => {

  it('converts frontend fields to backend fields', () => {

    const result =
      toBackendPoseFrame(createFrame())


    expect(result).not.toBeNull()

    expect(result?.timestamp_ms).toBe(1500)

    expect(result?.frame_width).toBe(1280)

    expect(result?.frame_height).toBe(720)

    expect(result?.landmarks).toHaveLength(33)

  })


  it('creates a valid pose message', () => {

    const result =
      createPoseMessage(createFrame())


    expect(result?.type).toBe('pose')

  })


  it('creates no_pose message for empty landmarks', () => {

    const frame = createFrame()

    frame.landmarks = []


    expect(

      createPoseMessage(frame),

    ).toEqual({

      type: 'no_pose',

      timestamp_ms: 1500,

    })

  })


  it('returns null when inference has not started', () => {

    expect(

      createPoseMessage(null),

    ).toBeNull()

  })


  it('rejects an invalid landmark count', () => {

    const frame = createFrame()

    frame.landmarks.pop()


    expect(

      createPoseMessage(frame),

    ).toBeNull()

  })


  it('rejects non-finite coordinates', () => {

    const frame = createFrame()

    frame.landmarks[0].x = Number.NaN


    expect(

      createPoseMessage(frame),

    ).toBeNull()

  })


  it('rejects invalid visibility', () => {

    const frame = createFrame()

    frame.landmarks[0].visibility = 1.5


    expect(

      createPoseMessage(frame),

    ).toBeNull()

  })


  it('rejects frame dimensions above backend limit', () => {

    const frame = createFrame()

    frame.imageWidth = 9000


    expect(

      toBackendPoseFrame(frame),

    ).toBeNull()

  })


  it('rejects negative timestamps', () => {

    const frame = createFrame()

    frame.timestampMs = -1


    expect(

      createPoseMessage(frame),

    ).toBeNull()

  })


  it('preserves coordinates outside the image boundary', () => {

    const frame = createFrame()

    frame.landmarks[0].x = -0.1


    const result =
      toBackendPoseFrame(frame)


    expect(
      result?.landmarks[0].x,
    ).toBe(-0.1)

  })


  it('preserves low-visibility landmarks', () => {

    const frame = createFrame()

    frame.landmarks[0].visibility = 0.2


    const result =
      toBackendPoseFrame(frame)


    expect(

      result?.landmarks[0].visibility,

    ).toBe(0.2)

  })


  it('counts reliable visible landmarks', () => {

    const frame = createFrame()

    frame.landmarks[0].visibility = 0.2


    expect(

      countVisibleLandmarks(frame.landmarks),

    ).toBe(32)

  })

})