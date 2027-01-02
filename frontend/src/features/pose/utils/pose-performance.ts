import type {

  PosePerformanceMetrics,

} from '../types/pose'


export function createPosePerformanceMonitor(

  startedAt: number,

) {

  let windowStartedAt = startedAt

  let windowFrames = 0

  let windowInferenceTime = 0

  let totalFrames = 0


  let metrics: PosePerformanceMetrics = {

    fps: 0,

    averageInferenceMs: 0,

    processedFrames: 0,

  }


  function record(

    timestampMs: number,

    inferenceMs: number,

  ): PosePerformanceMetrics {

    if (

      !Number.isFinite(timestampMs) ||

      !Number.isFinite(inferenceMs) ||

      timestampMs < windowStartedAt ||

      inferenceMs < 0

    ) {

      return metrics

    }


    windowFrames += 1

    totalFrames += 1

    windowInferenceTime += inferenceMs


    const elapsed =
      timestampMs - windowStartedAt


    // Refresh displayed performance measurements
    // approximately once per second.

    if (elapsed >= 1000) {

      metrics = {

        fps: Number(

          (
            (windowFrames * 1000) / elapsed
          ).toFixed(1),

        ),

        averageInferenceMs: Number(

          (
            windowInferenceTime / windowFrames
          ).toFixed(1),

        ),

        processedFrames: totalFrames,

      }


      windowStartedAt = timestampMs

      windowFrames = 0

      windowInferenceTime = 0

    }


    return metrics

  }


  function resetWindow(timestampMs: number) {

    windowStartedAt = timestampMs

    windowFrames = 0

    windowInferenceTime = 0


    metrics = {

      fps: 0,

      averageInferenceMs: 0,

      processedFrames: totalFrames,

    }

  }


  return {

    record,

    resetWindow,

    getMetrics: () => metrics,

  }
}