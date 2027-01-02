import {

  useEffect,

  useState,

  type RefObject,

} from 'react'

import type {
  PoseLandmarker,
} from '@mediapipe/tasks-vision'

import {
  createPoseLandmarker,
} from '../services/pose-landmarker'

import {
  POSE_CONFIG,
} from '../config/pose-config'

import {
  isValidPoseFrame,
} from '../utils/landmark-validation'

import {
  createPosePerformanceMonitor,
} from '../utils/pose-performance'

import type {

  PoseDetectionFrame,

  PoseModelStatus,

  PoseTrackingStatus,

  PosePerformanceMetrics,

} from '../types/pose'


interface PoseSnapshot {

  stream: MediaStream

  status: PoseModelStatus

  frame: PoseDetectionFrame | null

  error: string | null

  metrics: PosePerformanceMetrics

}


const EMPTY_METRICS: PosePerformanceMetrics = {

  fps: 0,

  averageInferenceMs: 0,

  processedFrames: 0,

}


export function usePoseDetection(

  videoRef: RefObject<HTMLVideoElement | null>,

  stream: MediaStream | null,

) {

  const [snapshot, setSnapshot] =
    useState<PoseSnapshot | null>(null)


  useEffect(() => {

    if (!stream) {
      return
    }


    let cancelled = false

    let animationFrameId = 0

    let landmarker: PoseLandmarker | null = null

    let lastVideoTime = -1

    let lastInferenceTime = -Infinity


    const monitor =
      createPosePerformanceMonitor(
        performance.now(),
      )


    const frameInterval =
      1000 / POSE_CONFIG.TARGET_FPS


    function releaseModel() {

      if (landmarker) {

        const model = landmarker

        landmarker = null

        model.close()

      }
    }


    function fail(message: string) {

      if (cancelled) {
        return
      }

      cancelAnimationFrame(animationFrameId)

      releaseModel()

      if (!stream) {
        return
      }


      setSnapshot({

        stream,

        status: 'error',

        frame: null,

        error: message,

        metrics: EMPTY_METRICS,

      })

    }


    // Reset measurements after restoring
    // a background browser tab.

    function handleVisibilityChange() {

      if (!document.hidden) {

        monitor.resetWindow(
          performance.now(),
        )

        lastInferenceTime = -Infinity

        lastVideoTime = -1

      }

    }


    document.addEventListener(

      'visibilitychange',

      handleVisibilityChange,

    )


    function detectPose(now: number) {

      if (

        cancelled ||

        !landmarker ||

        !stream

      ) {
        return
      }


      // Avoid performing inference in hidden tabs.

      if (document.hidden) {

        animationFrameId =
          requestAnimationFrame(detectPose)

        return

      }


      const video = videoRef.current


      const videoReady =

        video !== null &&

        video.srcObject === stream &&

        video.readyState >= 2 &&

        video.videoWidth > 0 &&

        video.videoHeight > 0


      if (

        video &&

        videoReady &&

        video.currentTime !== lastVideoTime &&

        now - lastInferenceTime >= frameInterval

      ) {

        lastVideoTime = video.currentTime

        lastInferenceTime = now


        try {

          const timestampMs = Math.floor(now)


          const inferenceStartedAt =
            performance.now()


          const result =
            landmarker.detectForVideo(

              video,

              timestampMs,

            )


          const inferenceFinishedAt =
            performance.now()


          const inferenceDuration =

            inferenceFinishedAt -

            inferenceStartedAt


          const metrics = monitor.record(

            inferenceFinishedAt,

            inferenceDuration,

          )


          const detectedLandmarks =
            result.landmarks[0] ?? []


          const landmarks =
            detectedLandmarks.map((landmark) => ({

              x: landmark.x,

              y: landmark.y,

              z: landmark.z,

              visibility: landmark.visibility,

            }))


          const frame: PoseDetectionFrame = {

            timestampMs,

            landmarks,

            imageWidth: video.videoWidth,

            imageHeight: video.videoHeight,

          }


          setSnapshot({

            stream,

            status: 'ready',

            frame,

            error: null,

            metrics,

          })

        } catch {

          fail(

            'Pose detection failed. Restart the camera to try again.',

          )

          return

        }

      }


      animationFrameId =
        requestAnimationFrame(detectPose)

    }


    async function initialize() {

      try {

        const model =
          await createPoseLandmarker()


        if (cancelled) {

          model.close()

          return

        }


        landmarker = model


        if (!stream) {

          releaseModel()

          return

        }


        // Exclude model loading time from FPS.

        monitor.resetWindow(
          performance.now(),
        )


        setSnapshot({

          stream,

          status: 'ready',

          frame: null,

          error: null,

          metrics: EMPTY_METRICS,

        })


        animationFrameId =
          requestAnimationFrame(detectPose)

      } catch {

        fail(

          'Unable to initialize the AI pose model.',

        )

      }

    }


    void initialize()


    return () => {

      cancelled = true

      cancelAnimationFrame(animationFrameId)

      document.removeEventListener(

        'visibilitychange',

        handleVisibilityChange,

      )

      releaseModel()

    }

  }, [stream, videoRef])


  const current =
    snapshot?.stream === stream
      ? snapshot
      : null


  const modelStatus: PoseModelStatus =

    !stream

      ? 'idle'

      : current?.status ?? 'loading'


  const frame =
    current?.frame ?? null


  const trackingStatus: PoseTrackingStatus =

    modelStatus !== 'ready'

      ? 'inactive'

      : frame && isValidPoseFrame(frame)

        ? 'detected'

        : 'searching'


  return {

    frame,

    landmarks: frame?.landmarks ?? [],

    modelStatus,

    trackingStatus,

    error: current?.error ?? null,

    metrics:
      current?.metrics ?? EMPTY_METRICS,

    isPoseDetected:
      trackingStatus === 'detected',

  }
}