export const ROUTES = {
  HOME: '/',

  LOGIN: '/login',

  REGISTER: '/register',

  DASHBOARD: '/dashboard',

  EXERCISES: '/exercises',

  WORKOUTS: '/workouts',

  LIVE_WORKOUT: '/workouts/live/:sessionId',

  liveWorkout: (sessionId: number) =>
    `/workouts/live/${sessionId}`,

  HISTORY: '/history',

  ANALYTICS: '/analytics',

  SETTINGS: '/settings',
  LOGOUT: '/logout',
} as const