import {

  Pause,

  Play,

  CircleX,

} from 'lucide-react'


interface WorkoutControlsProps {

  isPaused: boolean

  isConnected: boolean

  isStreaming: boolean

  isCancelling: boolean

  onPause: () => void

  onResume: () => void

  onCancel: () => void

}


export function WorkoutControls({

  isPaused,

  isConnected,

  isStreaming,

  isCancelling,

  onPause,

  onResume,

  onCancel,

}: WorkoutControlsProps) {

  return (

    <section className="space-y-3 rounded-2xl border border-border bg-surface p-4">

      <h2 className="font-semibold">

        Workout controls

      </h2>


      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">


        {isPaused || !isConnected ? (

          <button

            type="button"

            disabled={isCancelling}

            onClick={onResume}

            className="inline-flex items-center justify-center gap-2 rounded-xl bg-primary px-4 py-3 text-sm font-semibold text-background disabled:opacity-50"

          >

            <Play size={18} />

            Connect to resume

          </button>

        ) : (

          <button

            type="button"

            disabled={isCancelling}

            onClick={onPause}

            className="inline-flex items-center justify-center gap-2 rounded-xl border border-border bg-surface-hover px-4 py-3 text-sm font-semibold disabled:opacity-50"

          >

            <Pause size={18} />

            {isStreaming

              ? 'Pause workout'

              : 'Pause connection'}

          </button>

        )}


        <button

          type="button"

          disabled={isCancelling}

          onClick={onCancel}

          className="inline-flex items-center justify-center gap-2 rounded-xl border border-danger/30 bg-danger/10 px-4 py-3 text-sm font-semibold text-danger hover:bg-danger/20 disabled:opacity-50"

        >

          <CircleX size={18} />


          {isCancelling

            ? 'Cancelling workout...'

            : 'Cancel workout'}

        </button>

      </div>


      <p className="text-xs text-muted">

        Pausing preserves saved repetitions.
        Cancelling ends the workout permanently.

      </p>

    </section>

  )
}