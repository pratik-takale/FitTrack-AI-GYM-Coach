
import {
  ArrowLeft,
  ShieldCheck,
  CircleAlert,
  Play,
  CircleCheck,
} from 'lucide-react'

import {
  Link,
  useParams,
} from 'react-router-dom'

import { ROUTES } from '../constants/routes'

import { Spinner } from '../components/ui'

import { CameraPreview } from '../features/pose/components/CameraPreview'

import { ConnectionStatus } from '../features/workout/components/ConnectionStatus'

import { FormFeedback } from '../features/workout/components/FormFeedback'

import { WorkoutMetrics } from '../features/workout/components/WorkoutMetrics'

import { CoachFeedbackPanel } from '../features/coach/components/CoachFeedbackPanel'

import {
  useWorkout,
} from '../features/workout/hooks/useWorkouts'

import {
  useLiveWorkout,
} from '../features/workout/hooks/useLiveWorkout'

import type {
  WorkoutSession,
} from '../features/workout/types/workout'
import {

  useRef,

  useState,

} from 'react'

import {
  useNavigate,
} from 'react-router-dom'

import {
  useCancelWorkout,
} from '../features/workout/hooks/useWorkouts'

import {
  WorkoutControls,
} from '../features/workout/components/WorkoutControls'

import {
  ApiError,
} from '../lib/api-error'

// --------------------------------------------------
// Active Workout View
// --------------------------------------------------

interface ActiveWorkoutViewProps {
  workout: WorkoutSession
}

function ActiveWorkoutView({

  workout,

}: ActiveWorkoutViewProps) {

  const navigate = useNavigate()


  const [isPaused, setIsPaused] =
    useState(false)


  const cancellationLock = useRef(false)


  const cancelWorkout = useCancelWorkout()


  const {

    connectionStatus,

    connectionError,

    isConnected,

    phase,

    progress,

    detection,

    streamError,

    coachFeedback,

    coachPollingError,

    connect,

    disconnect,

    startCurrentSet,

    sendPoseFrame,

  } = useLiveWorkout(workout)


  const isCancelling =
    cancelWorkout.isPending


  const isConnecting =

    connectionStatus === 'connecting' ||

    connectionStatus === 'authenticating' ||

    connectionStatus === 'reconnecting'


  const canStart =

    isConnected &&

    !isPaused &&

    !isCancelling &&

    (

      phase === 'idle' ||

      phase === 'set_complete'

    )


  const isStreaming =
    phase === 'streaming'


  const isCompleted =
    phase === 'workout_complete'


  function pauseWorkout() {

    disconnect()

    setIsPaused(true)

  }


  function resumeWorkout() {

    if (

      isCancelling ||

      isConnecting ||

      isConnected

    ) {

      return

    }


    setIsPaused(false)

    connect()

  }


  function handleCancelWorkout() {

    if (

      cancellationLock.current ||

      isCompleted

    ) {

      return

    }


    const confirmed = window.confirm(

      'Cancel this workout? Saved progress will remain, but this session cannot be resumed.',

    )


    if (!confirmed) {

      return

    }


    cancellationLock.current = true


    // Stop sending pose frames before
    // requesting persistent cancellation.

    disconnect()

    setIsPaused(true)


    cancelWorkout.mutate(

      workout.id,

      {

        onSuccess: () => {

          navigate(

            ROUTES.DASHBOARD,

            {
              replace: true,
            },

          )

        },


        onSettled: () => {

          cancellationLock.current = false

        },

      },

    )

  }


  return (

    <div className="space-y-6">


      {/* Workout heading */}

      <header>

        <h1 className="text-3xl font-bold">

          Live workout

        </h1>


        <p className="mt-2 text-sm text-muted">

          Session #{workout.id}

          {progress?.exercise_slug && (

            <>

              {' · '}

              <span className="capitalize">

                {progress.exercise_slug.replace(/_/g, ' ')}

              </span>

            </>

          )}

        </p>

      </header>


      {/* Server connection */}

      <ConnectionStatus

        status={connectionStatus}

        error={connectionError}

        onConnect={resumeWorkout}

        onDisconnect={pauseWorkout}

      />


      {/* Persistent workout progress */}

      <WorkoutMetrics

        progress={progress}

      />


      {/* Paused workout notification */}

      {isPaused && !isCompleted && (

        <section className="rounded-xl border border-warning/30 bg-warning/10 p-5">

          <h2 className="font-semibold text-warning">

            Workout paused

          </h2>


          <p className="mt-2 text-sm text-muted">

            Your saved repetitions are retained.
            Reconnect and start your current set
            when you are ready to continue.

          </p>

        </section>

      )}


      {/* Camera releases resources when paused */}

      {!isCompleted &&

        !isPaused &&

        connectionStatus !== 'error' && (

          <CameraPreview

            onFrame={sendPoseFrame}

          />

        )}


      {/* Form analysis */}

      {isStreaming && !isPaused && (

        <FormFeedback

          detection={detection}

        />

      )}


      {/* AI voice and text feedback */}

      <CoachFeedbackPanel

        feedback={coachFeedback}

        isStreaming={isStreaming && !isPaused}

        isConnected={isConnected}

        pollingError={coachPollingError}

      />


      {/* Stream errors */}

      {streamError && (

        <div

          role="alert"

          className="rounded-xl border border-danger/30 bg-danger/10 p-4 text-sm text-danger"

        >

          {streamError}

        </div>

      )}


      {/* Cancellation errors */}

      {cancelWorkout.isError && (

        <div

          role="alert"

          className="rounded-xl border border-danger/30 bg-danger/10 p-4 text-sm text-danger"

        >

          {cancelWorkout.error instanceof ApiError

            ? cancelWorkout.error.message

            : 'Unable to confirm workout cancellation.'}

        </div>

      )}


      {/* Set completed */}

      {phase === 'set_complete' && (

        <div className="rounded-xl border border-success/30 bg-success/10 p-4 text-success">

          Set completed successfully.
          Start the next set when ready.

        </div>

      )}


      {/* Live tracking indicator */}

      {isStreaming && (

        <div className="rounded-xl border border-primary/30 bg-primary/10 p-4 text-sm text-primary">

          Live repetition tracking is active.

        </div>

      )}


      {/* Completion or active controls */}

      {isCompleted ? (

        <section className="rounded-2xl border border-success/30 bg-success/10 p-8 text-center">

          <CircleCheck

            size={48}

            className="mx-auto mb-4 text-success"

          />


          <h2 className="text-2xl font-bold">

            Workout completed!

          </h2>


          <p className="mt-3 text-sm text-muted">

            Your workout has been recorded successfully.

          </p>


          <div className="mt-6 grid grid-cols-2 gap-4">


            <div className="rounded-xl bg-background p-4">

              <p className="text-sm text-muted">

                Total repetitions

              </p>


              <p className="mt-2 text-3xl font-bold text-primary">

                {progress?.total_reps ?? 0}

              </p>

            </div>


            <div className="rounded-xl bg-background p-4">

              <p className="text-sm text-muted">

                Completed sets

              </p>


              <p className="mt-2 text-3xl font-bold text-primary">

                {progress?.sets_completed ?? 0}

              </p>

            </div>

          </div>


          <Link

            to={ROUTES.DASHBOARD}

            className="mt-6 inline-block rounded-xl bg-primary px-5 py-3 font-semibold text-background"

          >

            Back to dashboard

          </Link>

        </section>

      ) : (

        <>


          <button

            type="button"

            disabled={!canStart}

            onClick={() => void startCurrentSet()}

            className="flex w-full items-center justify-center gap-2 rounded-xl bg-primary px-5 py-4 font-semibold text-background disabled:opacity-50"

          >

            <Play size={20} />


            {phase === 'starting'

              ? 'Starting workout set...'

              : phase === 'streaming'

                ? 'Workout set active'

                : phase === 'set_complete'

                  ? 'Start next set'

                  : 'Start or resume current set'}

          </button>


          <WorkoutControls

            isPaused={isPaused}

            isConnected={
              isConnected || isConnecting
            }

            isStreaming={isStreaming}

            isCancelling={isCancelling}

            onPause={pauseWorkout}

            onResume={resumeWorkout}

            onCancel={handleCancelWorkout}

          />

        </>

      )}


      {/* Privacy information */}

      <div className="flex items-start gap-3 rounded-xl border border-border bg-surface p-4">

        <ShieldCheck

          size={22}

          className="shrink-0 text-primary"

        />


        <p className="text-sm text-muted">

          Camera video is processed locally.
          Only pose landmarks are transmitted.

        </p>

      </div>

    </div>

  )
}


// --------------------------------------------------
// Live Workout Page
// --------------------------------------------------

export default function LiveWorkoutPage() {

  const {
    sessionId: rawSessionId,
  } = useParams()


  // --------------------------------------------------
  // Validate Session ID
  // --------------------------------------------------

  const sessionId =

    rawSessionId &&
    /^[1-9][0-9]*$/.test(rawSessionId)

      ? Number(rawSessionId)

      : Number.NaN


  const validSessionId =

    Number.isSafeInteger(sessionId) &&
    sessionId > 0


  // --------------------------------------------------
  // Fetch Workout
  // --------------------------------------------------

  const workoutQuery =
    useWorkout(sessionId)


  // --------------------------------------------------
  // Page UI
  // --------------------------------------------------

  return (

    <div className="space-y-6">

      {/* Back Navigation */}

      <Link
        to={ROUTES.DASHBOARD}
        className="
          inline-flex items-center gap-2
          text-sm text-muted
          hover:text-primary
        "
      >

        <ArrowLeft size={16} />

        Back to dashboard

      </Link>


      {/* Invalid Session */}

      {!validSessionId ? (

        <div
          className="
            rounded-2xl
            border border-danger/30
            bg-danger/10
            p-5 text-danger
          "
          role="alert"
        >

          Invalid workout session ID.

        </div>

      ) : workoutQuery.isPending ? (

        /* Loading State */

        <div
          className="
            flex min-h-[50vh]
            items-center justify-center
          "
        >

          <Spinner
            size={36}
            label="Loading workout session"
          />

        </div>

      ) : workoutQuery.isError || !workoutQuery.data ? (

        /* Error State */

        <div
          className="
            rounded-2xl
            border border-border
            bg-surface
            p-6 text-center
          "
        >

          <CircleAlert
            size={36}
            className="mx-auto mb-4 text-danger"
            aria-hidden="true"
          />

          <h2 className="font-semibold">
            Unable to load workout session
          </h2>

          <button
            type="button"
            onClick={() => void workoutQuery.refetch()}
            className="mt-4 text-primary"
          >

            Try again

          </button>

        </div>

      ) : workoutQuery.data.status !== 'active' ? (

        /* Inactive Workout */

        <div
          className="
            rounded-2xl
            border border-border
            bg-surface
            p-6
          "
        >

          <h2 className="font-semibold">

            This workout is {workoutQuery.data.status}.

          </h2>

          <Link
            to={ROUTES.WORKOUTS}
            className="mt-4 inline-block text-primary"
          >

            Plan another workout

          </Link>

        </div>

      ) : (

        /* Active Workout */

        <ActiveWorkoutView
          key={workoutQuery.data.id}
          workout={workoutQuery.data}
        />

      )}

    </div>

  )

}
