import { ApiError } from './api-error'


const AUTH_LOCK_NAME = 'fittrack-browser-auth'


export function withAuthLock<T>(
  operation: () => Promise<T>,
): Promise<T> {

  if (
    typeof navigator === 'undefined' ||
    !navigator.locks
  ) {

    return Promise.reject(
      new ApiError(
        'Secure browser session coordination is unavailable. Please use a supported browser.',
        undefined,
        'AUTH_LOCK_UNAVAILABLE',
      ),
    )
  }

  return navigator.locks.request(
    AUTH_LOCK_NAME,

    {
      mode: 'exclusive',
    },

    () => operation(),
  )
}