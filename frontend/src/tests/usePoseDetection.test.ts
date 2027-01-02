import {

  afterEach,

  beforeEach,

  describe,

  expect,

  it,

  vi,

} from 'vitest'

import {

  act,

  renderHook,

  waitFor,

} from '@testing-library/react'

import {

  usePoseDetection,

} from '../features/pose/hooks/usePoseDetection'


const mocks = vi.hoisted(() => ({

  createPoseLandmarker: vi.fn(),

  detectForVideo: vi.fn(),

  close: vi.fn(),

}))


vi.mock(

  '../features/pose/services/pose-landmarker',

  () => ({

    createPoseLandmarker:
      mocks.createPoseLandmarker,

  }),

)


const model = {

  detectForVideo: mocks.detectForVideo,

  close: mocks.close,

}


const validLandmarks = Array.from(

  { length: 33 },

  () => ({

    x: 0.5,

    y: 0.5,

    z: -0.1,

    visibility: 0.95,

  }),

)


let callbacks:
  Map<number, FrameRequestCallback>

let nextFrameId: number

let video: HTMLVideoElement

let stream: MediaStream


function runAnimationFrame(timestamp: number) {

  const pendingCallbacks = [
    ...callbacks.values(),
  ]

  callbacks.clear()


  act(() => {

    pendingCallbacks.forEach((callback) => {

      callback(timestamp)

    })

  })

}


describe('usePoseDetection', () => {

  beforeEach(() => {

    vi.resetAllMocks()

    callbacks = new Map()

    nextFrameId = 0


    vi.stubGlobal(

      'requestAnimationFrame',

      vi.fn((callback: FrameRequestCallback) => {

        const id = ++nextFrameId

        callbacks.set(id, callback)

        return id

      }),

    )


    vi.stubGlobal(

      'cancelAnimationFrame',

      vi.fn((id: number) => {

        callbacks.delete(id)

      }),

    )


    vi.spyOn(

      document,

      'hidden',

      'get',

    ).mockReturnValue(false)


    stream = {} as MediaStream


    video = document.createElement('video')


    Object.defineProperties(video, {

      srcObject: {

        configurable: true,

        value: stream,

      },

      readyState: {

        configurable: true,

        value: 4,

      },

      videoWidth: {

        configurable: true,

        value: 1280,

      },

      videoHeight: {

        configurable: true,

        value: 720,

      },

      currentTime: {

        configurable: true,

        writable: true,

        value: 1,

      },

    })


    mocks.createPoseLandmarker
      .mockResolvedValue(model)


    mocks.detectForVideo.mockReturnValue({

      landmarks: [validLandmarks],

    })

  })


  afterEach(() => {

    vi.restoreAllMocks()

    vi.unstubAllGlobals()

  })


  it('does not load model when camera is inactive', () => {

    const { result } = renderHook(() =>

      usePoseDetection(

        { current: video },

        null,

      ),

    )


    expect(result.current.modelStatus).toBe('idle')

    expect(
      mocks.createPoseLandmarker,
    ).not.toHaveBeenCalled()

  })


  it('loads model and detects landmarks', async () => {

    const videoRef = {
      current: video,
    }


    const { result } = renderHook(() =>

      usePoseDetection(videoRef, stream),

    )


    await waitFor(() => {

      expect(

        result.current.modelStatus,

      ).toBe('ready')

    })


    runAnimationFrame(100)


    expect(

      result.current.landmarks,

    ).toHaveLength(33)


    expect(

      result.current.isPoseDetected,

    ).toBe(true)


    expect(

      result.current.trackingStatus,

    ).toBe('detected')

  })


  it('skips duplicate video frames', async () => {

    const videoRef = {
      current: video,
    }


    const { result } = renderHook(() =>

      usePoseDetection(videoRef, stream),

    )


    await waitFor(() => {

      expect(

        result.current.modelStatus,

      ).toBe('ready')

    })


    runAnimationFrame(100)

    runAnimationFrame(200)


    expect(

      mocks.detectForVideo,

    ).toHaveBeenCalledTimes(1)


    video.currentTime = 2


    runAnimationFrame(300)


    expect(

      mocks.detectForVideo,

    ).toHaveBeenCalledTimes(2)

  })


  it('handles missing pose correctly', async () => {

    mocks.detectForVideo.mockReturnValue({

      landmarks: [],

    })


    const videoRef = {
      current: video,
    }


    const { result } = renderHook(() =>

      usePoseDetection(videoRef, stream),

    )


    await waitFor(() => {

      expect(

        result.current.modelStatus,

      ).toBe('ready')

    })


    runAnimationFrame(100)


    expect(

      result.current.landmarks,

    ).toHaveLength(0)


    expect(

      result.current.trackingStatus,

    ).toBe('searching')


    expect(

      result.current.isPoseDetected,

    ).toBe(false)

  })


  it('releases model and cancels animation on unmount', async () => {

    const videoRef = {
      current: video,
    }


    const { result, unmount } = renderHook(() =>

      usePoseDetection(videoRef, stream),

    )


    await waitFor(() => {

      expect(

        result.current.modelStatus,

      ).toBe('ready')

    })


    unmount()


    expect(mocks.close).toHaveBeenCalledTimes(1)

    expect(callbacks.size).toBe(0)

  })

})