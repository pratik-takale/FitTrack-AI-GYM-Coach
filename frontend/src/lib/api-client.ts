import axios from 'axios'

import { env } from '../config/env'
import { tokenManager } from './token-manager'
import {
  ApiError,
  normalizeApiError,
} from './api-error'

export const apiClient = axios.create({
  baseURL: env.API_BASE_URL,

  timeout: env.API_TIMEOUT_MS,

  headers: {
    Accept: 'application/json',
  },
})


// -------------------------------------------
// Request interceptor
// -------------------------------------------

apiClient.interceptors.request.use(
  (config) => {

    // Keep this client restricted to our backend.
    const requestUrl = config.url ?? ''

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

    const accessToken =
      tokenManager.getAccessToken()

    if (accessToken) {
      config.headers.set(
        'Authorization',
        `Bearer ${accessToken}`,
      )
    }

    return config
  },

  (error: unknown) => {
    return Promise.reject(error)
  },
)


// -------------------------------------------
// Response interceptor
// -------------------------------------------

apiClient.interceptors.response.use(
  (response) => {
    return response
  },

  (error: unknown) => {

    // Preserve cancelled requests.
    if (axios.isCancel(error)) {
      return Promise.reject(error)
    }

    return Promise.reject(
      normalizeApiError(error),
    )
  },
)