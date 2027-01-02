import {

  Gauge,

  Timer,

  Layers,

} from 'lucide-react'

import type {

  PosePerformanceMetrics,

} from '../types/pose'


interface PosePerformanceProps {

  metrics: PosePerformanceMetrics

}


export function PosePerformance({

  metrics,

}: PosePerformanceProps) {

  return (

    <section className="grid grid-cols-1 gap-3 sm:grid-cols-3">


      <div className="rounded-xl border border-border bg-background p-4">

        <Gauge

          size={20}

          className="mb-3 text-primary"

        />

        <p className="text-xs text-muted">
          Inference FPS
        </p>

        <p className="mt-2 text-2xl font-bold text-foreground">

          {metrics.fps.toFixed(1)}

        </p>

      </div>


      <div className="rounded-xl border border-border bg-background p-4">

        <Timer

          size={20}

          className="mb-3 text-primary"

        />

        <p className="text-xs text-muted">
          Average inference time
        </p>

        <p className="mt-2 text-2xl font-bold text-foreground">

          {metrics.averageInferenceMs.toFixed(1)}

          <span className="ml-1 text-sm text-muted">
            ms
          </span>

        </p>

      </div>


      <div className="rounded-xl border border-border bg-background p-4">

        <Layers

          size={20}

          className="mb-3 text-primary"

        />

        <p className="text-xs text-muted">
          Processed frames
        </p>

        <p className="mt-2 text-2xl font-bold text-foreground">

          {metrics.processedFrames}

        </p>

      </div>


    </section>

  )
}