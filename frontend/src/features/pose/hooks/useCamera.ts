import {
  useCallback,
  useEffect,
  useRef,
  useState,
} from 'react'

export type CameraStatus =
  | 'idle'
  | 'requesting'
  | 'ready'
  | 'error'

function getCameraError(
  error: unknown,
): string {

  if (error instanceof DOMException) {

    switch (error.name) {

      case 'NotAllowedError':
        return 'Camera permission denied. Allow camera access and try again.'

      case 'NotFoundError':
        return 'No camera was found on this device.'

      case 'NotReadableError':
        return 'Camera is unavailable or being used by another application.'

      case 'OverconstrainedError':
        return 'Your camera does not support the requested settings.'

      case 'SecurityError':
        return 'Camera access is blocked by browser security settings.'

    }
  }

  return 'Unable to access the camera. Please try again.'
}

export function useCamera() {

  const [stream, setStream] =
    useState<MediaStream | null>(null)

  const [status, setStatus] =
    useState<CameraStatus>('idle')

  const [error, setError] =
    useState<string | null>(null)

  const streamRef =
    useRef<MediaStream | null>(null)

  const requestIdRef = useRef(0)

  const stopCamera = useCallback(() => {

    // Invalidate any pending camera request.

    requestIdRef.current += 1

    streamRef.current
      ?.getTracks()
      .forEach((track) => track.stop())

    streamRef.current = null

    setStream(null)

    setStatus('idle')

    setError(null)

  }, [])

  const startCamera = useCallback(async () => {

    if (streamRef.current) {
      return
    }

    const requestId = ++requestIdRef.current

    setError(null)

    setStatus('requesting')

    if (
      !window.isSecureContext ||
      !navigator.mediaDevices?.getUserMedia
    ) {

      setStatus('error')

      setError(
        'Camera access requires a supported browser on HTTPS or localhost.',
      )

      return

    }

    try {

      const mediaStream =
        await navigator.mediaDevices.getUserMedia({

          video: {

            width: {
              ideal: 1280,
            },

            height: {
              ideal: 720,
            },

            facingMode: {
              ideal: 'user',
            },

            frameRate: {
              ideal: 30,
            },

          },

          audio: false,

        })

      // Release the camera if the request was
      // cancelled or the component was unmounted.

      if (requestId !== requestIdRef.current) {

        mediaStream
          .getTracks()
          .forEach((track) => track.stop())

        return

      }

      streamRef.current = mediaStream

      setStream(mediaStream)

      setStatus('ready')

      mediaStream.getVideoTracks().forEach((track) => {

        track.addEventListener(

          'ended',

          () => {

            if (streamRef.current !== mediaStream) {
              return
            }

            mediaStream
              .getTracks()
              .forEach((item) => item.stop())

            streamRef.current = null

            setStream(null)

            setStatus('error')

            setError(
              'Camera disconnected. Please restart the camera.',
            )

          },

          { once: true },

        )

      })

    } catch (cameraError) {

      if (requestId !== requestIdRef.current) {
        return
      }

      setError(
        getCameraError(cameraError),
      )

      setStatus('error')

    }

  }, [])

  // Release camera resources when leaving the page.

  useEffect(() => {

    return () => {

      requestIdRef.current += 1

      streamRef.current
        ?.getTracks()
        .forEach((track) => track.stop())

      streamRef.current = null

    }

  }, [])

  return {

    stream,

    status,

    error,

    startCamera,

    stopCamera,

    isReady: status === 'ready',

    isRequesting: status === 'requesting',

  }
}