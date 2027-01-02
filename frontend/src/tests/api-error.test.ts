import {
  describe,
  it,
  expect,
} from 'vitest'

import {
  AxiosError,
  AxiosHeaders,
} from 'axios'

import {
  normalizeApiError,
} from '../lib/api-error'


describe('API Error Handling', () => {

  it('handles network errors', () => {

    const error = new AxiosError(
      'Network Error',
      'ERR_NETWORK',
    )

    const result = normalizeApiError(error)

    expect(result.code).toBe(
      'NETWORK_ERROR',
    )

    expect(result.message).toBe(
      'Unable to connect to the server.',
    )

  })


  it('handles request timeouts', () => {

    const error = new AxiosError(
      'Request timeout',
      'ECONNABORTED',
    )

    const result = normalizeApiError(error)

    expect(result.code).toBe(
      'REQUEST_TIMEOUT',
    )

  })


  it('handles HTTP validation errors', () => {

    const error = new AxiosError(
      'Validation failed',
      'ERR_BAD_REQUEST',
      undefined,
      undefined,
      {
        status: 422,

        statusText: 'Unprocessable Entity',

        headers: {},

        config: {
          headers: new AxiosHeaders(),
        },

        data: {
          detail: [
            {
              loc: ['body', 'email'],

              msg: 'Invalid email',

              type: 'value_error',
            },
          ],
        },
      },
    )

    const result = normalizeApiError(error)

    expect(result.status).toBe(422)

    expect(result.message).toBe(
      'Invalid email',
    )

  })

})