import {
  useQuery,
} from '@tanstack/react-query'

import {
  exercisesApi,
} from '../api/exercises.api'


export const exerciseKeys = {

  all: ['exercises'] as const,

  list: () =>
    ['exercises', 'list'] as const,

  detail: (slug: string) =>
    ['exercises', 'detail', slug] as const,

}


export function useExercises() {

  return useQuery({

    queryKey: exerciseKeys.list(),

    queryFn: ({ signal }) =>
      exercisesApi.getExercises(signal),

    staleTime: 5 * 60 * 1000,

  })
}


export function useExercise(
  slug: string,
) {

  return useQuery({

    queryKey: exerciseKeys.detail(slug),

    queryFn: ({ signal }) =>
      exercisesApi.getExercise(slug, signal),

    enabled: slug.length > 0,

    staleTime: 5 * 60 * 1000,

  })
}