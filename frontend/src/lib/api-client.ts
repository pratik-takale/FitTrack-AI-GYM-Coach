import axios from 'axios'

import type {
  InternalAxiosRequestConfig,
} from 'axios'

import { env } from '../config/env'

import {
  API_ENDPOINTS,
} from '../constants/endpoints'

import {
  tokenManager,
} from './token-manager'

import {
  ApiError,
  normalizeApiError,
} from './api-error'

import {
  authSession,
} from '../features/auth/services/auth-session'

import {
  useAuthStore,
} from '../stores/auth-store'


// --------------------------------------------------
// Internal Request Metadata
// --------------------------------------------------

interface SessionRequestConfig
  extends InternalAxiosRequestConfig {

  fittrackRetried?: boolean

  fittrackGeneration?: number

  fittrackAccessToken?: string | null
}


// --------------------------------------------------
// Axios Instance
// --------------------------------------------------

export const apiClient = axios.create({

  baseURL: env.API_BASE_URL,

  timeout: env.API_TIMEOUT_MS,

  headers: {
    Accept: 'application/json',
  },

})


// --------------------------------------------------
// Authentication Endpoint Utilities
// --------------------------------------------------

const publicEndpoints = new Set<string>([

  API_ENDPOINTS.AUTH.REGISTER,

  API_ENDPOINTS.AUTH.LOGIN,

  API_ENDPOINTS.AUTH.REFRESH,

  API_ENDPOINTS.AUTH.BROWSER_LOGIN,

  API_ENDPOINTS.AUTH.BROWSER_REFRESH,

  API_ENDPOINTS.AUTH.BROWSER_LOGOUT,

])


function getRequestPath(
  config: SessionRequestConfig,
): string {

  return (config.url ?? '').split('?')[0]
}


function isPublicRequest(
  config: SessionRequestConfig,
): boolean {

  return publicEndpoints.has(
    getRequestPath(config),
  )
}


function sessionChangedError(): ApiError {

  return new ApiError(
    'Authentication session changed.',
    401,
    'SESSION_CHANGED',
  )
}


function ensureRequestSession(
  config: SessionRequestConfig,
): void {

  if (
    !isPublicRequest(config) &&

    config.fittrackGeneration !== undefined &&

    config.fittrackGeneration !==
      authSession.getGeneration()
  ) {

    throw sessionChangedError()
  }
}


// --------------------------------------------------
// Request Interceptor
// --------------------------------------------------

apiClient.interceptors.request.use(

  (request) => {

    const config =
      request as SessionRequestConfig

    const requestUrl = config.url ?? ''


    // Restrict requests to the configured backend.

    if (
      config.baseURL !== env.API_BASE_URL ||

      !requestUrl.startsWith('/') ||

      requestUrl.startsWith('//') ||

      requestUrl.includes('\\')
    ) {

      throw new ApiError(
        'Invalid API endpoint configuration.',
        undefined,
        'INVALID_API_ENDPOINT',
      )
    }


    // Do not send a retry under a changed session.

    if (config.fittrackRetried) {

      ensureRequestSession(config)
    }


    // Record the session associated with this request.

    config.fittrackGeneration =
      authSession.getGeneration()


    // Public endpoints do not need a Bearer token.

    if (
      isPublicRequest(config)
    ) {

      config.headers.delete(
        'Authorization',
      )

      config.fittrackAccessToken = null

      return config
    }


    const accessToken =
      tokenManager.getAccessToken()

    config.fittrackAccessToken =
      accessToken


    if (accessToken) {

      config.headers.set(
        'Authorization',

        `Bearer ${accessToken}`,
      )

    } else {

      config.headers.delete(
        'Authorization',
      )
    }

    return config
  },

  (error: unknown) => {

    return Promise.reject(error)
  },
)


// --------------------------------------------------
// Response Interceptor
// --------------------------------------------------

apiClient.interceptors.response.use(

  (response) => {

    const config =
      response.config as SessionRequestConfig

    // Prevent stale responses from a previous session
    // from updating the current user's state.

    ensureRequestSession(config)

    return response
  },


  async (error: unknown) => {

    // Preserve cancelled requests.

    if (axios.isCancel(error)) {

      throw error
    }

    if (!axios.isAxiosError(error)) {

      throw normalizeApiError(error)
    }

    const config =
      error.config as
        SessionRequestConfig | undefined

    const status = error.response?.status

    if (!config) {

      throw normalizeApiError(error)
    }

    ensureRequestSession(config)


    // Refresh only for authentication failures.

    if (
      status !== 401 ||

      isPublicRequest(config) ||

      getRequestPath(config) ===
        API_ENDPOINTS.AUTH.LOGOUT ||

      !config.fittrackAccessToken ||

      useAuthStore.getState().status !==
        'authenticated'
    ) {

      throw normalizeApiError(error)
    }


    // Never retry the same request more than once.

    if (
      config.fittrackRetried
    ) {

      if (
        config.fittrackAccessToken ===
          tokenManager.getAccessToken()
      ) {

        authSession.invalidate()
      }

      throw normalizeApiError(error)
    }


    if (config.signal?.aborted) {

      throw new axios.CanceledError(
        'Request cancelled',
      )
    }


    config.fittrackRetried = true

    const expectedGeneration =
      config.fittrackGeneration


    // Reuse an access token if another request
    // has already refreshed it.

    let accessToken =
      tokenManager.getAccessToken()

    if (
      !accessToken ||

      accessToken ===
        config.fittrackAccessToken
    ) {

      try {

        accessToken =
          await authSession.refreshAccessToken()

      } catch {

        throw new ApiError(
          'Your session could not be refreshed. Please sign in again.',
          401,
          'SESSION_REFRESH_FAILED',
        )
      }
    }


    // Reject old requests after logout or account changes.

    if (
      expectedGeneration !==
        authSession.getGeneration()
    ) {

      throw sessionChangedError()
    }


    if (config.signal?.aborted) {

      throw new axios.CanceledError(
        'Request cancelled',
      )
    }


    // Automatically replay only safe read requests.

    const method = (
      config.method ?? 'get'
    ).toLowerCase()

    if (
      method !== 'get' &&
      method !== 'head'
    ) {

      throw new ApiError(
        'Your session was refreshed. Please submit your action again.',
        401,
        'AUTH_RETRY_REQUIRED',
      )
    }


    config.headers.set(
      'Authorization',
      `Bearer ${accessToken}`,
    )

    return apiClient.request(config)
  },

)