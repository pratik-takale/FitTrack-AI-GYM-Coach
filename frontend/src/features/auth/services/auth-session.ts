import { browserAuthApi } from '../api/browser-auth.api'

import type {
  LoginRequest,
  User,
} from '../types/auth'

import {
  useAuthStore,
} from '../../../stores/auth-store'

import {
  tokenManager,
} from '../../../lib/token-manager'

import { ApiError } from '../../../lib/api-error'

import {
  withAuthLock,
} from '../../../lib/auth-lock'

import {
  getSessionId,
} from '../../../lib/session-identity'

import {
  notifyAuthChange,
  subscribeToAuthChanges,
} from '../../../lib/auth-channel'


let generation = 0

let refreshInFlight: {
  generation: number
  promise: Promise<string>
} | null = null


// --------------------------------------------------
// Session Utilities
// --------------------------------------------------

function invalidateSession(): void {

  generation += 1

  useAuthStore
    .getState()
    .setUnauthenticated()
}


function ensureCurrentGeneration(
  expected: number,
): void {

  if (expected !== generation) {

    throw new ApiError(
      'Authentication session changed.',
      401,
      'SESSION_CHANGED',
    )
  }
}


// --------------------------------------------------
// Login
// --------------------------------------------------

async function login(
  payload: LoginRequest,
): Promise<User> {

  generation += 1

  const expected = generation

  useAuthStore
    .getState()
    .setInitializing()

  try {

    return await withAuthLock(async () => {

      ensureCurrentGeneration(expected)

      const tokens =
        await browserAuthApi.login(
          payload,
        )

      notifyAuthChange()

      ensureCurrentGeneration(expected)

      const user = await browserAuthApi.getMe(
        tokens.access_token,
      )

      ensureCurrentGeneration(expected)

      useAuthStore
        .getState()
        .setAuthenticated(
          user,
          tokens.access_token,
        )

      return user

    })

  } catch (error) {

    if (expected === generation) {

      invalidateSession()
    }

    throw error
  }
}


// --------------------------------------------------
// Refresh Access Token
// --------------------------------------------------

function refreshAccessToken(): Promise<string> {

  const state = useAuthStore.getState()

  if (state.status === 'unauthenticated') {

    return Promise.reject(
      new ApiError(
        'Authentication required.',
        401,
        'AUTH_REQUIRED',
      ),
    )
  }

  if (
    refreshInFlight &&
    refreshInFlight.generation === generation
  ) {

    return refreshInFlight.promise
  }

  const expected = generation

  const previousToken =
    tokenManager.getAccessToken()

  const previousUser = state.user

  const previousSessionId = previousToken
    ? getSessionId(previousToken)
    : null


  const promise: Promise<string> =
    withAuthLock(async () => {

      ensureCurrentGeneration(expected)

      const tokens =
        await browserAuthApi.refresh()

      ensureCurrentGeneration(expected)

      const newSessionId = getSessionId(
        tokens.access_token,
      )

      if (
        previousToken &&
        (
          !previousSessionId ||
          previousSessionId !== newSessionId
        )
      ) {

        throw new ApiError(
          'Your browser session has changed. Please sign in again.',
          401,
          'SESSION_CHANGED',
        )
      }

      const user =
        await browserAuthApi.getMe(
          tokens.access_token,
        )

      ensureCurrentGeneration(expected)

      if (
        previousUser &&
        previousUser.id !== user.id
      ) {

        throw new ApiError(
          'Your account has changed.',
          401,
          'ACCOUNT_CHANGED',
        )
      }

      useAuthStore
        .getState()
        .setAuthenticated(
          user,
          tokens.access_token,
        )

      return tokens.access_token

    })

    .catch((error: unknown) => {

      if (expected === generation) {

        invalidateSession()
      }

      throw error

    })

    .finally(() => {

      if (
        refreshInFlight?.promise === promise
      ) {

        refreshInFlight = null
      }

    })


  refreshInFlight = {

    generation: expected,

    promise,
  }

  return promise
}


// --------------------------------------------------
// Initialize Session
// --------------------------------------------------

async function initialize(): Promise<void> {

  if (
    useAuthStore.getState().status
    !== 'initializing'
  ) {

    return
  }

  try {

    await refreshAccessToken()

  } catch {

    // Refresh handling already clears invalid state.
    // The route guard will redirect to login.
  }
}


// --------------------------------------------------
// Logout
// --------------------------------------------------

async function logout(): Promise<void> {

  invalidateSession()

  const expected = generation

  await withAuthLock(async () => {

    ensureCurrentGeneration(expected)

    await browserAuthApi.logout()

    notifyAuthChange()
  })
}


// --------------------------------------------------
// Cross-tab Notifications
// --------------------------------------------------

function subscribe(): () => void {

  return subscribeToAuthChanges(
    () => {

      invalidateSession()
    },
  )
}


// --------------------------------------------------
// Public Session API
// --------------------------------------------------

export const authSession = {

  login,

  logout,

  initialize,

  refreshAccessToken,

  subscribe,

  invalidate: invalidateSession,

  getGeneration: () => generation,

}