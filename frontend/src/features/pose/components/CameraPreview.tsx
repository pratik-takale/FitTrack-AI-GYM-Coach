
import {
  useEffect,
  useRef,
} from 'react'

import {
  Camera,
  CameraOff,
  CircleAlert,
  Video,
  Scan,
  BrainCircuit,
} from 'lucide-react'

import {
  PoseOverlay,
} from './PoseOverlay'

import {
  useCamera,
} from '../hooks/useCamera'

import {
  usePoseDetection,
} from '../hooks/usePoseDetection'

import {
  Spinner,
} from '../../../components/ui'

import {
  PosePerformance,
} from './PosePerformance'


export function CameraPreview() {

  // --------------------------------------------------
  // Video Reference
  // --------------------------------------------------

  const videoRef =
    useRef<HTMLVideoElement>(null)


  // --------------------------------------------------
  // Camera Hook
  // --------------------------------------------------

  const {
    stream,
    error: cameraError,
    isReady,
    isRequesting,
    startCamera,
    stopCamera,
  } = useCamera()


  // --------------------------------------------------
  // Pose Detection Hook
  // --------------------------------------------------

  const {
    frame,
    landmarks,
    modelStatus,
    trackingStatus,
    metrics,
    error: poseError,
    isPoseDetected,
  } = usePoseDetection(
    videoRef,
    stream,
  )


  // --------------------------------------------------
  // Combined Errors
  // --------------------------------------------------

  const error =
    cameraError ?? poseError


  // --------------------------------------------------
  // Attach Camera Stream to Video
  // --------------------------------------------------

  useEffect(() => {

    const video = videoRef.current

    if (!video) {
      return
    }

    video.srcObject = stream

    return () => {

      if (video.srcObject === stream) {
        video.srcObject = null
      }

    }

  }, [stream])


  // --------------------------------------------------
  // Component UI
  // --------------------------------------------------

  return (

    <section className="space-y-4 rounded-2xl border border-border bg-surface p-4">


      {/* Camera Header */}

      <div className="flex items-center justify-between gap-3">

        <div className="flex items-center gap-2">

          <Video
            size={20}
            className="text-primary"
          />

          <h2 className="font-semibold">
            Live camera
          </h2>

        </div>


        <div className="flex items-center gap-2 text-sm text-muted">

          <span
            className={`h-2.5 w-2.5 rounded-full ${
              isReady
                ? 'bg-success'
                : 'bg-muted'
            }`}
          />

          {isReady
            ? 'Camera active'
            : 'Camera inactive'
          }

        </div>

      </div>


      {/* Video Preview */}

      <div className="relative aspect-video overflow-hidden rounded-xl bg-black">

        <video
          ref={videoRef}
          autoPlay
          muted
          playsInline
          aria-label="Live workout camera"
          className="h-full w-full scale-x-[-1] object-contain"
        />

        <PoseOverlay
          frame={frame}
        />


        {/* Camera Loading / Inactive State */}

        {!isReady && (

          <div className="absolute inset-0 flex flex-col items-center justify-center gap-4 p-5 text-center">

            {isRequesting ? (

              <>

                <Spinner
                  size={36}
                  label="Requesting camera permission"
                />

                <p className="text-sm text-muted">
                  Waiting for camera permission...
                </p>

              </>

            ) : (

              <>

                <CameraOff
                  size={48}
                  className="text-muted"
                />

                <h3 className="text-lg font-semibold">
                  Camera is off
                </h3>

                <p className="text-sm text-muted">
                  Enable your camera to begin.
                </p>

              </>

            )}

          </div>

        )}


        {/* AI Model Loading */}

        {isReady && modelStatus === 'loading' && (

          <div className="absolute inset-0 flex flex-col items-center justify-center gap-4 bg-black/60">

            <Spinner
              size={36}
              label="Loading pose detection model"
            />

            <p className="text-sm text-white">
              Initializing AI pose model...
            </p>

          </div>

        )}


        {/* Pose Detection Indicator */}

        {isReady && modelStatus === 'ready' && (

          <div
            className={`absolute left-4 top-4 rounded-lg px-3 py-2 text-xs font-medium ${
              isPoseDetected
                ? 'bg-success/90 text-black'
                : 'bg-warning/90 text-black'
            }`}
          >

            {isPoseDetected
              ? 'POSE DETECTED'
              : 'SEARCHING FOR POSE'
            }

          </div>

        )}

      </div>


      {/* AI Metrics */}

      <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">


        {/* AI Model Status */}

        <div className="rounded-xl border border-border bg-background p-4">

          <BrainCircuit
            size={20}
            className="mb-3 text-primary"
          />

          <p className="text-xs text-muted">
            AI model
          </p>

          <p className="mt-1 font-semibold capitalize">
            {modelStatus}
          </p>

        </div>


        {/* Pose Tracking Status */}

        <div className="rounded-xl border border-border bg-background p-4">

          <Scan
            size={20}
            className="mb-3 text-primary"
          />

          <p className="text-xs text-muted">
            Pose tracking
          </p>

          <p className="mt-1 font-semibold capitalize">
            {trackingStatus}
          </p>

        </div>


        {/* Detected Landmarks */}

        <div className="rounded-xl border border-border bg-background p-4">

          <p className="text-xs text-muted">
            Detected landmarks
          </p>

          <p className="mt-2 text-3xl font-bold text-primary">

            {landmarks.length}

            <span className="ml-1 text-sm text-muted">
              / 33
            </span>

          </p>

        </div>

      </div>


      {/* AI Performance Measurements */}

      {modelStatus === 'ready' && (

        <PosePerformance
          metrics={metrics}
        />

      )}


      {/* Error Messages */}

      {error && (

        <div
          role="alert"
          className="flex items-start gap-3 rounded-xl border border-danger/30 bg-danger/10 p-4 text-sm text-danger"
        >

          <CircleAlert
            size={20}
            className="shrink-0"
            aria-hidden="true"
          />

          <span>
            {error}
          </span>

        </div>

      )}


      {/* Camera Controls */}

      <div className="flex flex-wrap justify-center gap-3">

        {isReady || isRequesting ? (

          <button
            type="button"
            onClick={stopCamera}
            className="inline-flex items-center gap-2 rounded-xl bg-danger px-5 py-3 text-sm font-semibold text-white"
          >

            <CameraOff
              size={18}
            />

            {isRequesting
              ? 'Cancel request'
              : 'Stop camera'
            }

          </button>

        ) : (

          <button
            type="button"
            onClick={() => void startCamera()}
            className="inline-flex items-center gap-2 rounded-xl bg-primary px-5 py-3 text-sm font-semibold text-background hover:bg-primary-hover"
          >

            <Camera
              size={18}
            />

            Start camera

          </button>

        )}

      </div>

    </section>

  )
}
