import axios from 'axios'

import type {
  ApiErrorResponse,
} from '../types/api'

export class ApiError extends Error {
  readonly status?: number
  readonly code?: string

  constructor(
    message: string,
    status?: number,
    code?: string,
  ) {
    super(message)

    this.name = 'ApiError'
    this.status = status
    this.code = code
  }
}

export function normalizeApiError(
  error: unknown,
): ApiError {

  if (error instanceof ApiError) {
    return error
  }

  if (axios.isAxiosError<ApiErrorResponse>(error)) {

    if (
      error.code === 'ECONNABORTED' ||
      error.code === 'ETIMEDOUT'
    ) {
      return new ApiError(
        'Request timed out. Please try again.',
        undefined,
        'REQUEST_TIMEOUT',
      )
    }

    if (!error.response) {
      return new ApiError(
        'Unable to connect to the server.',
        undefined,
        'NETWORK_ERROR',
      )
    }

    const status = error.response.status
    const data = error.response.data

    if (status >= 500) {
      return new ApiError(
        'Server error. Please try again later.',
        status,
        'SERVER_ERROR',
      )
    }

    let message = 'Something went wrong.'

    if (typeof data?.detail === 'string') {
      message = data.detail

    } else if (Array.isArray(data?.detail)) {
      message = data.detail
        .map((item) => item.msg)
        .join(', ')

    } else if (typeof data?.error?.message === 'string') {
      message = data.error.message

    } else if (typeof data?.message === 'string') {
      message = data.message

    } else if (status === 401) {
      message = 'Authentication required.'

    } else if (status === 403) {
      message = 'You do not have permission.'

    } else if (status === 404) {
      message = 'Requested resource was not found.'

    } else if (status === 429) {
      message = 'Too many requests. Please try again later.'
    }

    return new ApiError(
      message,
      status,
      data?.error?.code ?? data?.code,
    )
  }

  return new ApiError(
    'An unexpected error occurred.',
    undefined,
    'UNKNOWN_ERROR',
  )
}