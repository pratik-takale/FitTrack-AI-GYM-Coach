import {
  apiClient,
} from '../../../lib/api-client'

import {
  API_ENDPOINTS,
} from '../../../constants/endpoints'

import type {

  WorkoutCreate,

  WorkoutSession,

  WorkoutProgress,

} from '../types/workout'


export const workoutApi = {

  async createWorkout(

    payload: WorkoutCreate,

  ): Promise<WorkoutSession> {

    const response =
      await apiClient.post<WorkoutSession>(

        API_ENDPOINTS.WORKOUTS.CREATE,

        payload,

      )


    return response.data

  },


  async getWorkout(

    sessionId: number,

    signal?: AbortSignal,

  ): Promise<WorkoutSession> {

    const response =
      await apiClient.get<WorkoutSession>(

        API_ENDPOINTS.WORKOUTS.DETAILS(sessionId),

        { signal },

      )


    return response.data

  },


  async getProgress(

    sessionId: number,

    signal?: AbortSignal,

  ): Promise<WorkoutProgress> {

    const response =
      await apiClient.get<WorkoutProgress>(

        API_ENDPOINTS.WORKOUTS.PROGRESS(sessionId),

        { signal },

      )


    return response.data

  },


  async getActiveWorkouts(

    signal?: AbortSignal,

  ): Promise<WorkoutSession[]> {

    const response =
      await apiClient.get<WorkoutSession[]>(

        API_ENDPOINTS.WORKOUTS.ACTIVE,

        { signal },

      )


    return response.data

  },


  async cancelWorkout(

    sessionId: number,

  ): Promise<WorkoutSession> {

    const response =
      await apiClient.post<WorkoutSession>(

        API_ENDPOINTS.WORKOUTS.CANCEL(sessionId),

      )


    return response.data

  },

}