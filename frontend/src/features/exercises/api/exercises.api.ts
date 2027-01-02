import {
  apiClient,
} from '../../../lib/api-client'

import {
  API_ENDPOINTS,
} from '../../../constants/endpoints'

import type {
  Exercise,
} from '../types/exercise'


export const exercisesApi = {

  async getExercises(

    signal?: AbortSignal,

  ): Promise<Exercise[]> {

    const response =
      await apiClient.get<Exercise[]>(

        API_ENDPOINTS.EXERCISES.LIST,

        { signal },

      )

    return response.data

  },


  async getExercise(

    slug: string,

    signal?: AbortSignal,

  ): Promise<Exercise> {

    const response =
      await apiClient.get<Exercise>(

        API_ENDPOINTS.EXERCISES.DETAILS(slug),

        { signal },

      )

    return response.data

  },

}