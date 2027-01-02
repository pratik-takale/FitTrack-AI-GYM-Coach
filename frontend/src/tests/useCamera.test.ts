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

} from '@testing-library/react'

import {
  useCamera,
} from '../features/pose/hooks/useCamera'


const getUserMedia = vi.fn()


const track = Object.assign(

  new EventTarget(),

  {
    stop: vi.fn(),
  },

)


const mediaStream = {

  getTracks: () => [track],

  getVideoTracks: () => [track],

} as unknown as MediaStream


let originalMediaDevices:
  PropertyDescriptor | undefined

let originalSecureContext:
  PropertyDescriptor | undefined


describe('useCamera', () => {

  beforeEach(() => {

    vi.clearAllMocks()

    getUserMedia.mockReset()


    originalMediaDevices =
      Object.getOwnPropertyDescriptor(
        navigator,
        'mediaDevices',
      )

    originalSecureContext =
      Object.getOwnPropertyDescriptor(
        window,
        'isSecureContext',
      )


    Object.defineProperty(

      navigator,

      'mediaDevices',

      {

        configurable: true,

        value: {
          getUserMedia,
        },

      },

    )


    Object.defineProperty(

      window,

      'isSecureContext',

      {

        configurable: true,

        value: true,

      },

    )


    getUserMedia.mockResolvedValue(mediaStream)

  })


  afterEach(() => {

    if (originalMediaDevices) {

      Object.defineProperty(

        navigator,

        'mediaDevices',

        originalMediaDevices,

      )

    } else {

      Reflect.deleteProperty(
        navigator,
        'mediaDevices',
      )

    }


    if (originalSecureContext) {

      Object.defineProperty(

        window,

        'isSecureContext',

        originalSecureContext,

      )

    } else {

      Reflect.deleteProperty(
        window,
        'isSecureContext',
      )

    }

  })


  it('starts in idle state', () => {

    const { result } =
      renderHook(() => useCamera())


    expect(result.current.status).toBe('idle')

    expect(result.current.stream).toBeNull()

  })


  it('starts camera without microphone access', async () => {

    const { result } =
      renderHook(() => useCamera())


    await act(async () => {

      await result.current.startCamera()

    })


    expect(result.current.status).toBe('ready')

    expect(result.current.stream).toBe(mediaStream)


    expect(getUserMedia).toHaveBeenCalledWith(

      expect.objectContaining({

        audio: false,

        video: expect.any(Object),

      }),

    )

  })


  it('stops camera tracks', async () => {

    const { result } =
      renderHook(() => useCamera())


    await act(async () => {

      await result.current.startCamera()

    })


    act(() => {

      result.current.stopCamera()

    })


    expect(track.stop).toHaveBeenCalled()

    expect(result.current.status).toBe('idle')

    expect(result.current.stream).toBeNull()

  })


  it('handles permission denial', async () => {

    getUserMedia.mockRejectedValueOnce(

      new DOMException(

        'Permission denied',

        'NotAllowedError',

      ),

    )


    const { result } =
      renderHook(() => useCamera())


    await act(async () => {

      await result.current.startCamera()

    })


    expect(result.current.status).toBe('error')

    expect(result.current.error).toMatch(
      /permission denied/i,
    )

  })


  it('releases camera on component unmount', async () => {

    const { result, unmount } =
      renderHook(() => useCamera())


    await act(async () => {

      await result.current.startCamera()

    })


    unmount()


    expect(track.stop).toHaveBeenCalled()

  })


  it('releases stream after a pending request is cancelled', async () => {

    let resolveStream!: (
      stream: MediaStream,
    ) => void


    getUserMedia.mockReturnValueOnce(

      new Promise<MediaStream>((resolve) => {

        resolveStream = resolve

      }),

    )


    const { result } =
      renderHook(() => useCamera())


    let pendingRequest!: Promise<void>


    act(() => {

      pendingRequest =
        result.current.startCamera()

    })


    expect(result.current.status).toBe('requesting')


    act(() => {

      result.current.stopCamera()

    })


    await act(async () => {

      resolveStream(mediaStream)

      await pendingRequest

    })


    expect(track.stop).toHaveBeenCalled()

    expect(result.current.stream).toBeNull()

    expect(result.current.status).toBe('idle')

  })

})