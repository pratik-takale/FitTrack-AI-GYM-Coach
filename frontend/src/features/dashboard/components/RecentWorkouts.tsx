import {
  ArrowRight,
  Dumbbell,
} from 'lucide-react'

import { Link } from 'react-router-dom'

import { ROUTES } from '../../../constants/routes'

import type {
  RecentWorkout,
  WorkoutStatus,
} from '../types/dashboard'

import {
  formatWorkoutDate,
  formatNumber,
  formatDuration,
} from '../utils/format'


interface RecentWorkoutsProps {

  workouts: RecentWorkout[]
}


const statusStyles: Record<WorkoutStatus, string> = {

  completed:
    'bg-success/10 text-success',

  active:
    'bg-primary/10 text-primary',

  cancelled:
    'bg-danger/10 text-danger',

}


export function RecentWorkouts({

  workouts,

}: RecentWorkoutsProps) {

  return (

    <section className="rounded-2xl border border-border bg-surface p-5">

      <div className="mb-5 flex flex-wrap items-center justify-between gap-3">

        <h2 className="text-lg font-semibold">
          Recent workouts
        </h2>

        <Link
          to={ROUTES.HISTORY}
          className="flex items-center gap-2 text-sm font-medium text-primary hover:underline"
        >
          View history
          <ArrowRight size={16} />
        </Link>

      </div>


      {workouts.length === 0 ? (

        <div className="flex flex-col items-center py-12 text-center">

          <Dumbbell
            size={40}
            className="mb-4 text-muted"
          />

          <h3 className="font-semibold">
            No workouts yet
          </h3>

          <p className="mt-2 text-sm text-muted">
            Start your first workout to build your history.
          </p>

          <Link
            to={ROUTES.WORKOUTS}
            className="mt-5 font-medium text-primary hover:underline"
          >
            Plan a workout
          </Link>

        </div>

      ) : (

        <ul className="divide-y divide-border">

          {workouts.map((workout) => (

            <li
              key={workout.id}
              className="flex flex-wrap items-center gap-4 py-4"
            >

              <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-primary/10 text-primary">

                <Dumbbell
                  size={20}
                  aria-hidden="true"
                />

              </div>


              <div className="min-w-0 flex-1">

                <h3 className="font-medium">
                  {workout.exercise_name}
                </h3>

                <p className="mt-1 text-sm text-muted">

                  {workout.completed_sets}/
                  {workout.target_sets} sets

                  {' · '}

                  {formatNumber(workout.total_reps)} reps

                  {' · '}

                  {formatDuration(workout.duration_seconds)}

                </p>

                <p className="mt-1 text-xs text-muted">
                  {formatWorkoutDate(workout.started_at)}
                </p>

              </div>


              <span
                className={`rounded-full px-3 py-1 text-xs font-medium capitalize ${statusStyles[workout.status]}`}
              >

                {workout.status}

              </span>

            </li>

          ))}

        </ul>

      )}

    </section>

  )
}