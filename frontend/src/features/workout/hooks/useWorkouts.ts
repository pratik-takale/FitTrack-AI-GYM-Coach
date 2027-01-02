import {

  useMutation,

  useQuery,

  useQueryClient,

} from '@tanstack/react-query'

import {
  workoutApi,
} from '../api/workout.api'

import {
  dashboardKeys,
} from '../../dashboard/hooks/useDashboard'

import {
  useAuth,
} from '../../auth/hooks/useAuth'


export const workoutKeys = {

  all: ['workouts'] as const,


  detail: (

    userId: number | undefined,

    sessionId: number,

  ) => [

    'workouts',

    userId,

    'detail',

    sessionId,

  ] as const,


  progress: (

    userId: number | undefined,

    sessionId: number,

  ) => [

    'workouts',

    userId,

    'progress',

    sessionId,

  ] as const,

}


export function useCreateWorkout() {

  const queryClient = useQueryClient()


  return useMutation({

    mutationFn: workoutApi.createWorkout,

    retry: false,


    onSettled: () => {

      void queryClient.invalidateQueries({

        queryKey: workoutKeys.all,

      })


      void queryClient.invalidateQueries({

        queryKey: dashboardKeys.all,

      })

    },

  })
}


export function useWorkout(

  sessionId: number,

) {

  const {

    user,

    isAuthenticated,

  } = useAuth()


  return useQuery({

    queryKey: workoutKeys.detail(

      user?.id,

      sessionId,

    ),

    queryFn: ({ signal }) =>

      workoutApi.getWorkout(

        sessionId,

        signal,

      ),

    enabled:

      isAuthenticated &&

      user?.id !== undefined &&

      Number.isSafeInteger(sessionId) &&

      sessionId > 0,

  })
}


export function useWorkoutProgress(

  sessionId: number,

) {

  const {

    user,

    isAuthenticated,

  } = useAuth()


  return useQuery({

    queryKey: workoutKeys.progress(

      user?.id,

      sessionId,

    ),

    queryFn: ({ signal }) =>

      workoutApi.getProgress(

        sessionId,

        signal,

      ),

    enabled:

      isAuthenticated &&

      user?.id !== undefined &&

      Number.isSafeInteger(sessionId) &&

      sessionId > 0,

  })
}
export function useCancelWorkout() {

  const queryClient = useQueryClient()


  return useMutation({

    mutationFn: (sessionId: number) =>

      workoutApi.cancelWorkout(sessionId),


    retry: false,


    onSettled: () => {

      void queryClient.invalidateQueries({

        queryKey: workoutKeys.all,

      })


      void queryClient.invalidateQueries({

        queryKey: dashboardKeys.all,

      })

    },

  })
}