import {

  Dumbbell,

  ArrowRight,

} from 'lucide-react'

import {
  Link,
} from 'react-router-dom'

import {
  ROUTES,
} from '../../../constants/routes'

import type {
  Exercise,
} from '../types/exercise'


interface ExerciseCardProps {

  exercise: Exercise

}


export function ExerciseCard({

  exercise,

}: ExerciseCardProps) {

  const search = new URLSearchParams({

    exercise: exercise.slug,

  })


  return (

    <article className="flex h-full flex-col rounded-2xl border border-border bg-surface p-5 transition-colors hover:border-primary/40">


      {/* Exercise icon */}

      <div className="mb-5 flex h-12 w-12 items-center justify-center rounded-xl bg-primary/10 text-primary">

        <Dumbbell

          size={24}

          aria-hidden="true"

        />

      </div>


      {/* Exercise name */}

      <h2 className="text-lg font-semibold">

        {exercise.name}

      </h2>


      {/* Category and difficulty */}

      <div className="mt-3 flex flex-wrap gap-2">

        <span className="rounded-full bg-primary/10 px-3 py-1 text-xs font-medium capitalize text-primary">

          {exercise.category}

        </span>


        <span className="rounded-full bg-surface-hover px-3 py-1 text-xs font-medium capitalize text-muted">

          {exercise.difficulty}

        </span>

      </div>


      {/* Description */}

      {exercise.description && (

        <p className="mt-4 text-sm leading-relaxed text-muted">

          {exercise.description}

        </p>

      )}


      {/* Workout planner link */}

      <div className="mt-auto pt-5">

        <Link

          to={`${ROUTES.WORKOUTS}?${search.toString()}`}

          className="flex w-full items-center justify-center gap-2 rounded-xl bg-primary px-4 py-3 text-sm font-semibold text-background hover:bg-primary-hover"

        >

          Plan workout

          <ArrowRight size={16} />

        </Link>

      </div>

    </article>

  )
}