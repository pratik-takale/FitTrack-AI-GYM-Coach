import { apiClient } from '../../../lib/api-client'

import {
  API_ENDPOINTS,
} from '../../../constants/endpoints'

import type {
  DashboardResponse,
} from '../types/dashboard'


export const dashboardApi = {

  async getSummary(
    signal?: AbortSignal,
  ): Promise<DashboardResponse> {

    const response =
      await apiClient.get<DashboardResponse>(
        API_ENDPOINTS.DASHBOARD.SUMMARY,
        { signal },
      )

    return response.data
  },
}