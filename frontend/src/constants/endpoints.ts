export const API_ENDPOINTS = {
  AUTH: {
  REGISTER: '/auth/register',

  LOGIN: '/auth/login',

  REFRESH: '/auth/refresh',

  LOGOUT: '/auth/logout',

  ME: '/auth/me',

  BROWSER_LOGIN: '/auth/browser/login',

  BROWSER_REFRESH: '/auth/browser/refresh',

  BROWSER_LOGOUT: '/auth/browser/logout',
},
  EXERCISES: {

  LIST: '/exercises/',

  DETAILS: (slug: string) =>
    `/exercises/${encodeURIComponent(slug)}`,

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
    DASHBOARD: {
    SUMMARY: '/dashboard/summary',
},
} as const