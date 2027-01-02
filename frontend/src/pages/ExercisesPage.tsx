import {
  useState,
} from 'react'

import {

  Search,

  Dumbbell,

  CircleAlert,

  RefreshCw,

} from 'lucide-react'

import {
  Spinner,
} from '../components/ui'

import {
  useExercises,
} from '../features/exercises/hooks/useExercises'

import {
  ExerciseCard,
} from '../features/exercises/components/ExerciseCard'


export default function ExercisesPage() {

  const [search, setSearch] =
    useState('')


  const {

    data,

    isPending,

    isError,

    isFetching,

    refetch,

  } = useExercises()


  const exercises = data ?? []


  const normalizedSearch =
    search.trim().toLowerCase()


  const filteredExercises =
    exercises.filter((exercise) =>

      [

        exercise.name,

        exercise.slug,

        exercise.category,

        exercise.difficulty,

      ].some((value) =>

        value
          .toLowerCase()
          .includes(normalizedSearch),

      ),

    )


  return (

    <div className="space-y-6">


      {/* Page heading */}

      <header>

        <h1 className="text-2xl font-bold tracking-tight sm:text-3xl">

          Exercise Library

        </h1>

        <p className="mt-2 text-sm text-muted">

          Choose an exercise to plan your workout.

        </p>

      </header>


      {/* Loading state */}

      {isPending && (

        <div className="flex min-h-[45vh] items-center justify-center">

          <Spinner

            size={36}

            label="Loading exercises"

          />

        </div>

      )}


      {/* Error state */}

      {isError && !data && (

        <section className="rounded-2xl border border-border bg-surface p-10 text-center">

          <CircleAlert

            size={40}

            className="mx-auto mb-4 text-danger"

          />

          <h2 className="text-lg font-semibold">

            Unable to load exercises

          </h2>

          <p className="mt-2 text-sm text-muted">

            Check your connection and try again.

          </p>


          <button

            type="button"

            disabled={isFetching}

            onClick={() => void refetch()}

            className="mt-5 inline-flex items-center gap-2 rounded-xl bg-primary px-5 py-3 text-sm font-semibold text-background disabled:opacity-50"

          >

            <RefreshCw size={16} />

            Try again

          </button>

        </section>

      )}


      {data && (

        <>


          {/* Background refresh error */}

          {isError && (

            <div

              role="alert"

              className="rounded-xl border border-warning/30 bg-warning/10 p-4 text-sm text-warning"

            >

              Unable to refresh exercises. Showing the last available catalogue.

            </div>

          )}


          {/* Search */}

          <div className="flex flex-wrap items-center justify-between gap-4">


            <div className="relative w-full max-w-md">

              <Search

                size={18}

                className="absolute left-4 top-1/2 -translate-y-1/2 text-muted"

              />


              <input

                type="search"

                aria-label="Search exercises"

                placeholder="Search exercises..."

                value={search}

                onChange={(event) =>

                  setSearch(event.target.value)

                }

                className="w-full rounded-xl border border-border bg-surface py-3 pl-11 pr-4 text-sm outline-none focus:border-primary"

              />

            </div>


            <p className="text-sm text-muted">

              {filteredExercises.length}

              {' '}

              {filteredExercises.length === 1

                ? 'exercise'

                : 'exercises'}

            </p>

          </div>


          {/* Empty state */}

          {filteredExercises.length === 0 ? (

            <section className="rounded-2xl border border-border bg-surface p-12 text-center">

              <Dumbbell

                size={40}

                className="mx-auto mb-4 text-muted"

              />

              <h2 className="font-semibold">

                No exercises found

              </h2>

              <p className="mt-2 text-sm text-muted">

                {search

                  ? 'Try searching for another exercise.'

                  : 'The exercise catalogue is currently empty.'}

              </p>


              {search && (

                <button

                  type="button"

                  onClick={() => setSearch('')}

                  className="mt-4 text-sm font-medium text-primary hover:underline"

                >

                  Clear search

                </button>

              )}

            </section>

          ) : (

            <section

              aria-label="Available exercises"

              className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-3"

            >

              {filteredExercises.map((exercise) => (

                <ExerciseCard

                  key={exercise.id}

                  exercise={exercise}

                />

              ))}

            </section>

          )}

        </>

      )}

    </div>

  )
}