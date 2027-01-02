export const APP_NAME = 'FitTrack AI'

export const APP_DESCRIPTION =
  'Intelligent Real-Time Fitness Coach'

export const APP_VERSION = '0.1.0'

export const DEFAULT_PAGE_SIZE = 20

export const SUPPORTED_EXERCISES = [
  {
    slug: 'squat',
    name: 'Squats',
  },
  {
    slug: 'pushup',
    name: 'Push-ups',
  },
  {
    slug: 'biceps_curl',
    name: 'Biceps Curls',
  },
  {
    slug: 'shoulder_press',
    name: 'Shoulder Press',
  },
  {
    slug: 'lunges',
    name: 'Lunges',
  },
] as const