export const API_ENDPOINTS = {
  AUTH: {
    REGISTER: '/auth/register',
    LOGIN: '/auth/login',
    REFRESH: '/auth/refresh',
    LOGOUT: '/auth/logout',
    ME: '/auth/me',
  },

  EXERCISES: {
    LIST: '/exercises',
  },

  WORKOUTS: {
    CREATE: '/workouts',
    HISTORY: '/workouts',
    ACTIVE: '/workouts/active',

    DETAILS: (sessionId: number) =>
      `/workouts/${sessionId}`,

    PROGRESS: (sessionId: number) =>
      `/workouts/${sessionId}/progress`,

    CANCEL: (sessionId: number) =>
      `/workouts/${sessionId}/cancel`,

    COACH_FEEDBACK: (sessionId: number) =>
      `/workouts/${sessionId}/coach-feedback`,
  },
} as const