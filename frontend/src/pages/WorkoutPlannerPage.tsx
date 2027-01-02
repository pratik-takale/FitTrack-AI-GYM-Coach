import {
  useRef,
} from 'react'

import {

  useNavigate,

  useSearchParams,

} from 'react-router-dom'

import {

  useForm,

  useWatch,

} from 'react-hook-form'

import {
  zodResolver,
} from '@hookform/resolvers/zod'

import {

  Dumbbell,

  Layers,

  Repeat,

  Play,

  CircleAlert,

} from 'lucide-react'

import {
  Spinner,
} from '../components/ui'

import {
  ROUTES,
} from '../constants/routes'

import {
  ApiError,
} from '../lib/api-error'

import {
  useExercises,
} from '../features/exercises/hooks/useExercises'

import {
  useCreateWorkout,
} from '../features/workout/hooks/useWorkouts'

import {

  workoutSchema,

  type WorkoutFormValues,

} from '../features/workout/schemas/workout.schema'


export default function WorkoutPlannerPage() {

  const navigate = useNavigate()

  const [searchParams] = useSearchParams()

  const submissionLock = useRef(false)


  const exerciseQuery = useExercises()

  const createWorkout = useCreateWorkout()


  const exercises = exerciseQuery.data ?? []


  const {

    register,

    handleSubmit,

    control,

    setError,

    formState: {

      errors,

    },

  } = useForm<WorkoutFormValues>({

    resolver: zodResolver(workoutSchema),

    defaultValues: {

      exercise_slug:

        searchParams.get('exercise') ?? '',

      target_sets: 3,

      reps_per_set: 10,

    },

  })


  const selectedSlug = useWatch({

    control,

    name: 'exercise_slug',

  })


  const targetSets = useWatch({

    control,

    name: 'target_sets',

  })


  const repsPerSet = useWatch({

    control,

    name: 'reps_per_set',

  })


  const selectedExercise = exercises.find(

    (exercise) =>

      exercise.slug === selectedSlug,

  )


  const totalReps =

    Number.isInteger(targetSets) &&

    Number.isInteger(repsPerSet) &&

    targetSets > 0 &&

    repsPerSet > 0

      ? targetSets * repsPerSet

      : 0


  function onSubmit(

    values: WorkoutFormValues,

  ) {

    if (submissionLock.current) {

      return

    }


    const validExercise = exercises.some(

      (exercise) =>

        exercise.slug === values.exercise_slug,

    )


    if (!validExercise) {

      setError('exercise_slug', {

        message: 'Please select an available exercise.',

      })

      return

    }


    submissionLock.current = true


    createWorkout.mutate(

      values,

      {

        onSuccess: (workout) => {

          navigate(

            ROUTES.LIVE_WORKOUT.replace(

              ':sessionId',

              String(workout.id),

            ),

            { replace: true },

          )

        },


        onSettled: () => {

          submissionLock.current = false

        },

      },

    )

  }


  if (exerciseQuery.isPending) {

    return (

      <div className="flex min-h-[60vh] items-center justify-center">

        <Spinner

          size={36}

          label="Loading workout planner"

        />

      </div>

    )

  }


  if (exerciseQuery.isError && !exerciseQuery.data) {

    return (

      <section className="rounded-2xl border border-border bg-surface p-10 text-center">

        <CircleAlert

          size={36}

          className="mx-auto mb-4 text-danger"

        />

        <h2 className="font-semibold">

          Unable to load exercises

        </h2>


        <button

          type="button"

          onClick={() => void exerciseQuery.refetch()}

          className="mt-4 text-primary"

        >

          Try again

        </button>

      </section>

    )

  }


  const isSubmitting =
    createWorkout.isPending


  return (

    <div className="mx-auto max-w-3xl space-y-6">


      {/* Page header */}

      <header>

        <h1 className="text-3xl font-bold">

          Plan your workout

        </h1>

        <p className="mt-2 text-sm text-muted">

          Select an exercise and configure your workout session.

        </p>

      </header>


      <form

        noValidate

        onSubmit={handleSubmit(onSubmit)}

        className="space-y-6 rounded-2xl border border-border bg-surface p-6"

      >


        {/* Exercise selection */}

        <div>

          <label

            htmlFor="exercise"

            className="mb-2 block text-sm font-medium"

          >

            Exercise

          </label>


          <select

            id="exercise"

            disabled={isSubmitting}

            {...register('exercise_slug')}

            className="w-full rounded-xl border border-border bg-background p-3 outline-none focus:border-primary"

          >

            <option value="">

              Select an exercise

            </option>


            {exercises.map((exercise) => (

              <option

                key={exercise.id}

                value={exercise.slug}

              >

                {exercise.name}

              </option>

            ))}

          </select>


          {errors.exercise_slug && (

            <p className="mt-2 text-sm text-danger">

              {errors.exercise_slug.message}

            </p>

          )}

        </div>


        {/* Sets and repetitions */}

        <div className="grid grid-cols-1 gap-5 sm:grid-cols-2">


          <div>

            <label

              htmlFor="target-sets"

              className="mb-2 block text-sm font-medium"

            >

              Number of sets

            </label>


            <input

              id="target-sets"

              type="number"

              min={1}

              max={20}

              disabled={isSubmitting}

              {...register('target_sets', {

                valueAsNumber: true,

              })}

              className="w-full rounded-xl border border-border bg-background p-3 outline-none focus:border-primary"

            />


            {errors.target_sets && (

              <p className="mt-2 text-sm text-danger">

                {errors.target_sets.message}

              </p>

            )}

          </div>


          <div>

            <label

              htmlFor="reps-per-set"

              className="mb-2 block text-sm font-medium"

            >

              Repetitions per set

            </label>


            <input

              id="reps-per-set"

              type="number"

              min={1}

              max={100}

              disabled={isSubmitting}

              {...register('reps_per_set', {

                valueAsNumber: true,

              })}

              className="w-full rounded-xl border border-border bg-background p-3 outline-none focus:border-primary"

            />


            {errors.reps_per_set && (

              <p className="mt-2 text-sm text-danger">

                {errors.reps_per_set.message}

              </p>

            )}

          </div>

        </div>


        {/* Workout summary */}

        <div className="rounded-xl border border-border bg-background p-5">

          <h2 className="mb-4 font-semibold">

            Workout summary

          </h2>


          <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">


            <div>

              <Dumbbell
                size={20}
                className="mb-2 text-primary"
              />

              <p className="text-xs text-muted">

                Exercise

              </p>

              <p className="mt-1 font-semibold">

                {selectedExercise?.name ?? 'Not selected'}

              </p>

            </div>


            <div>

              <Layers
                size={20}
                className="mb-2 text-primary"
              />

              <p className="text-xs text-muted">

                Target sets

              </p>

              <p className="mt-1 text-xl font-bold">

                {Number.isFinite(targetSets)

                  ? targetSets

                  : 0}

              </p>

            </div>


            <div>

              <Repeat
                size={20}
                className="mb-2 text-primary"
              />

              <p className="text-xs text-muted">

                Total repetitions

              </p>

              <p className="mt-1 text-xl font-bold text-primary">

                {totalReps}

              </p>

            </div>

          </div>

        </div>


        {/* Server error */}

        {createWorkout.isError && (

          <div

            role="alert"

            className="space-y-2 rounded-xl border border-danger/30 bg-danger/10 p-4 text-sm text-danger"

          >

            <p>

              {createWorkout.error instanceof ApiError

                ? createWorkout.error.message

                : 'Unable to create workout.'}

            </p>

            <p>

              If the connection was interrupted, check your dashboard for an active workout before retrying.

            </p>

          </div>

        )}


        {/* Start workout */}

        <button

          type="submit"

          disabled={

            isSubmitting ||

            exercises.length === 0

          }

          className="flex w-full items-center justify-center gap-2 rounded-xl bg-primary px-5 py-4 font-semibold text-background hover:bg-primary-hover disabled:opacity-50"

        >

          {isSubmitting ? (

            <Spinner

              size={20}

              label="Creating workout"

            />

          ) : (

            <Play size={20} />

          )}


          {isSubmitting

            ? 'Creating workout...'

            : 'Start workout'}

        </button>

      </form>

    </div>

  )
}