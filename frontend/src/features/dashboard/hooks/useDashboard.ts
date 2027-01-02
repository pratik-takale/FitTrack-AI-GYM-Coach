import { useQuery } from '@tanstack/react-query'

import { dashboardApi } from '../api/dashboard.api'

import {
  useAuth,
} from '../../auth/hooks/useAuth'


export const dashboardKeys = {

  all: ['dashboard'] as const,

  summary: (userId: number | undefined) =>
    ['dashboard', 'summary', userId] as const,
}


export function useDashboard() {

  const {
    user,
    isAuthenticated,
  } = useAuth()

  return useQuery({

    queryKey: dashboardKeys.summary(user?.id),

    queryFn: ({ signal }) =>
      dashboardApi.getSummary(signal),

    enabled:
      isAuthenticated &&
      user?.id !== undefined,

    staleTime: 30_000,

  })
}