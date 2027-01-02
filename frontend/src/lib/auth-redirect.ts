import { ROUTES } from '../constants/routes'


const protectedPaths = new Set<string>([

  ROUTES.DASHBOARD,

  ROUTES.EXERCISES,

  ROUTES.WORKOUTS,

  ROUTES.HISTORY,

  ROUTES.ANALYTICS,

  ROUTES.SETTINGS,

])


export function getPostLoginPath(
  state: unknown,
): string {

  if (
    typeof state !== 'object' ||
    state === null ||
    !('from' in state)
  ) {

    return ROUTES.DASHBOARD
  }

  const from = state.from

  if (
    typeof from !== 'string' ||

    !from.startsWith('/') ||

    from.startsWith('//') ||

    from.includes('\\')
  ) {

    return ROUTES.DASHBOARD
  }

  try {

    const base = 'https://fittrack.invalid'

    const url = new URL(
      from,
      base,
    )

    if (url.origin !== base) {

      return ROUTES.DASHBOARD
    }

    const isLiveWorkout =
      /^\/workouts\/live\/[1-9]\d*$/.test(
        url.pathname,
      )

    if (
      protectedPaths.has(url.pathname) ||
      isLiveWorkout
    ) {

      return (
        url.pathname +
        url.search +
        url.hash
      )
    }

  } catch {

    return ROUTES.DASHBOARD
  }

  return ROUTES.DASHBOARD
}