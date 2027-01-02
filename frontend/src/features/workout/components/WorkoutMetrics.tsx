import {

  Dumbbell,

  Layers,

  Target,

} from 'lucide-react'

import type {

  WorkoutProgress,

} from '../types/workout'


interface WorkoutMetricsProps {

  progress: WorkoutProgress | null

}


export function WorkoutMetrics({

  progress,

}: WorkoutMetricsProps) {

  if (!progress) {

    return (

      <div className="rounded-xl border border-border bg-surface p-5 text-sm text-muted">

        Loading workout progress...

      </div>

    )

  }


  return (

    <section className="space-y-4">


      <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">


        <div className="rounded-2xl border border-border bg-surface p-5">

          <Dumbbell

            size={22}

            className="mb-4 text-primary"

          />

          <p className="text-sm text-muted">

            Current set reps

          </p>


          <p className="mt-2 text-4xl font-bold">

            {progress.current_set_reps}

            <span className="text-xl text-muted">

              /{progress.reps_per_set}

            </span>

          </p>


          <p className="mt-2 text-xs text-muted">

            {progress.current_set_number === null

              ? 'No remaining sets'

              : `Set ${progress.current_set_number} of ${progress.target_sets}`}

          </p>

        </div>


        <div className="rounded-2xl border border-border bg-surface p-5">

          <Layers

            size={22}

            className="mb-4 text-primary"

          />

          <p className="text-sm text-muted">

            Sets completed

          </p>


          <p className="mt-2 text-4xl font-bold">

            {progress.sets_completed}

            <span className="text-xl text-muted">

              /{progress.target_sets}

            </span>

          </p>

        </div>


        <div className="rounded-2xl border border-border bg-surface p-5">

          <Target

            size={22}

            className="mb-4 text-primary"

          />

          <p className="text-sm text-muted">

            Total repetitions

          </p>


          <p className="mt-2 text-4xl font-bold text-primary">

            {progress.total_reps}

          </p>

        </div>

      </div>


      <div className="rounded-2xl border border-border bg-surface p-5">


        <div className="mb-3 flex items-center justify-between">

          <p className="text-sm font-medium">

            Workout progress

          </p>


          <p className="text-sm font-semibold text-primary">

            {progress.progress_percent.toFixed(0)}%

          </p>

        </div>


        <div

          role="progressbar"

          aria-label="Workout progress"

          aria-valuemin={0}

          aria-valuemax={100}

          aria-valuenow={progress.progress_percent}

          className="h-3 overflow-hidden rounded-full bg-surface-hover"

        >

          <div

            className="h-full rounded-full bg-primary transition-all"

            style={{

              width:
                `${progress.progress_percent}%`,

            }}

          />

        </div>

      </div>

    </section>

  )
}