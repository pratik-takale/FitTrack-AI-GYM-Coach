import {
  describe,
  it,
  expect,
  vi,
  beforeEach,
  afterEach,
} from 'vitest'

import {
  AxiosError,
  type AxiosResponse,
  type InternalAxiosRequestConfig,
} from 'axios'

import {
  browserAuthApi,
} from '../features/auth/api/browser-auth.api'

import {
  authSession,
} from '../features/auth/services/auth-session'

import {
  useAuthStore,
} from '../stores/auth-store'

import {
  tokenManager,
} from '../lib/token-manager'

import {
  apiClient,
} from '../lib/api-client'

import {
  ApiError,
} from '../lib/api-error'

import type {
  User,
  BrowserTokenResponse,
} from '../features/auth/types/auth'


// --------------------------------------------------
// Mock Configuration
// --------------------------------------------------

vi.mock('../config/env', () => ({

  env: {
    API_BASE_URL:
      'http://localhost:8000/api/v1',

    API_TIMEOUT_MS: 10000,
  },

}))


vi.mock(
  '../features/auth/api/browser-auth.api',

  () => ({

    browserAuthApi: {

      login: vi.fn(),

      refresh: vi.fn(),

      getMe: vi.fn(),

      logout: vi.fn(),

    },

  }),
)


vi.mock('../lib/auth-lock', () => ({

  withAuthLock: async (
    operation: () => Promise<unknown>,
  ) => operation(),

}))


vi.mock('../lib/auth-channel', () => ({

  notifyAuthChange: vi.fn(),

  subscribeToAuthChanges: () => () => {},

}))


// --------------------------------------------------
// Test Data
// --------------------------------------------------

const mockUser: User = {

  id: 1,

  username: 'pratik',

  email: 'pratik@example.com',

  is_active: true,

  created_at: '2027-01-01T00:00:00Z',

}


function createTestToken(
  sessionId: string,
  tokenId: string,
): string {

  const payload = btoa(
    JSON.stringify({

      sid: sessionId,

      sub: '1',

      jti: tokenId,

    }),
  )

    .replace(/\+/g, '-')

    .replace(/\//g, '_')

    .replace(/=+$/, '')

  return `e30.${payload}.test-signature`
}


const oldToken = createTestToken(
  'session-1',
  'old-token',
)

const newToken = createTestToken(
  'session-1',
  'new-token',
)


const tokenResponse: BrowserTokenResponse = {

  access_token: newToken,

  token_type: 'bearer',

  expires_in: 900,

}


const credentials = {

  email: mockUser.email,

  password: 'TestPassword123!',

}


const originalAdapter =
  apiClient.defaults.adapter


// --------------------------------------------------
// HTTP Response Helpers
// --------------------------------------------------

function successResponse(
  config: InternalAxiosRequestConfig,
): AxiosResponse {

  return {

    data: {
      success: true,
    },

    status: 200,

    statusText: 'OK',

    headers: {},

    config,
  }
}


function unauthorizedError(
  config: InternalAxiosRequestConfig,
): AxiosError {

  return new AxiosError(

    'Unauthorized',

    'ERR_BAD_REQUEST',

    config,

    undefined,

    {

      data: {
        detail: 'Invalid or expired access token',
      },

      status: 401,

      statusText: 'Unauthorized',

      headers: {},

      config,

    },
  )
}


// --------------------------------------------------
// Setup and Cleanup
// --------------------------------------------------

beforeEach(() => {

  vi.clearAllMocks()

  authSession.invalidate()

  useAuthStore
    .getState()
    .setInitializing()

  vi.mocked(
    browserAuthApi.login,
  ).mockResolvedValue(
    tokenResponse,
  )

  vi.mocked(
    browserAuthApi.refresh,
  ).mockResolvedValue(
    tokenResponse,
  )

  vi.mocked(
    browserAuthApi.getMe,
  ).mockResolvedValue(
    mockUser,
  )

  vi.mocked(
    browserAuthApi.logout,
  ).mockResolvedValue(
    undefined,
  )
})


afterEach(() => {

  authSession.invalidate()

  apiClient.defaults.adapter =
    originalAdapter
})


// --------------------------------------------------
// Authentication Session Tests
// --------------------------------------------------

describe('Authentication Session', () => {

  it('logs in and loads the user profile', async () => {

    const user = await authSession.login(
      credentials,
    )

    expect(user).toEqual(
      mockUser,
    )

    expect(
      useAuthStore.getState().status,
    ).toBe('authenticated')

    expect(
      tokenManager.getAccessToken(),
    ).toBe(newToken)

    expect(
      browserAuthApi.login,
    ).toHaveBeenCalledWith(
      credentials,
    )

  })


  it('restores an existing browser session', async () => {

    await authSession.initialize()

    expect(
      browserAuthApi.refresh,
    ).toHaveBeenCalledTimes(1)

    expect(
      useAuthStore.getState().status,
    ).toBe('authenticated')

    expect(
      useAuthStore.getState().user,
    ).toEqual(mockUser)

  })


  it('shares concurrent refresh requests', async () => {

    useAuthStore
      .getState()
      .setAuthenticated(
        mockUser,
        oldToken,
      )

    const first =
      authSession.refreshAccessToken()

    const second =
      authSession.refreshAccessToken()

    const third =
      authSession.refreshAccessToken()

    expect(first).toBe(second)

    expect(second).toBe(third)

    const results = await Promise.all([
      first,
      second,
      third,
    ])

    expect(results).toEqual([
      newToken,
      newToken,
      newToken,
    ])

    expect(
      browserAuthApi.refresh,
    ).toHaveBeenCalledTimes(1)

  })


  it('clears authentication when refresh fails', async () => {

    useAuthStore
      .getState()
      .setAuthenticated(
        mockUser,
        oldToken,
      )

    vi.mocked(
      browserAuthApi.refresh,
    ).mockRejectedValueOnce(

      new ApiError(
        'Refresh token expired',
        401,
      ),

    )

    await expect(
      authSession.refreshAccessToken(),
    ).rejects.toThrow(
      'Refresh token expired',
    )

    expect(
      useAuthStore.getState().status,
    ).toBe(
      'unauthenticated',
    )

    expect(
      tokenManager.getAccessToken(),
    ).toBeNull()

  })


  it('rejects a refresh from a different session', async () => {

    useAuthStore
      .getState()
      .setAuthenticated(
        mockUser,
        oldToken,
      )

    vi.mocked(
      browserAuthApi.refresh,
    ).mockResolvedValueOnce({

      ...tokenResponse,

      access_token: createTestToken(
        'different-session',
        'new-token',
      ),

    })

    await expect(
      authSession.refreshAccessToken(),
    ).rejects.toMatchObject({

      code: 'SESSION_CHANGED',

    })

    expect(
      useAuthStore.getState().status,
    ).toBe(
      'unauthenticated',
    )

  })


  it('clears local state and logs out on the server', async () => {

    useAuthStore
      .getState()
      .setAuthenticated(
        mockUser,
        oldToken,
      )

    await authSession.logout()

    expect(
      browserAuthApi.logout,
    ).toHaveBeenCalledTimes(1)

    expect(
      tokenManager.getAccessToken(),
    ).toBeNull()

    expect(
      useAuthStore.getState().status,
    ).toBe(
      'unauthenticated',
    )

  })

})


// --------------------------------------------------
// Axios Interceptor Tests
// --------------------------------------------------

describe('Axios Authentication Interceptor', () => {

  beforeEach(() => {

    useAuthStore
      .getState()
      .setAuthenticated(
        mockUser,
        oldToken,
      )
  })


  it('refreshes and retries a failed GET request', async () => {

    const adapter = vi.fn(
      async (
        config: InternalAxiosRequestConfig,
      ) => {

        const authorization =
          config.headers.get(
            'Authorization',
          )

        if (
          authorization ===
            `Bearer ${newToken}`
        ) {

          return successResponse(
            config,
          )
        }

        throw unauthorizedError(
          config,
        )
      },
    )

    apiClient.defaults.adapter = adapter

    const response = await apiClient.get(
      '/workouts',
    )

    expect(response.status).toBe(200)

    expect(adapter).toHaveBeenCalledTimes(2)

    expect(
      browserAuthApi.refresh,
    ).toHaveBeenCalledTimes(1)

  })


  it('does not automatically replay POST requests', async () => {

    const adapter = vi.fn(
      async (
        config: InternalAxiosRequestConfig,
      ) => {

        throw unauthorizedError(config)
      },
    )

    apiClient.defaults.adapter = adapter

    await expect(
      apiClient.post(
        '/workouts',

        {
          exercise_slug: 'squat',

          target_sets: 3,

          reps_per_set: 10,
        },
      ),
    ).rejects.toMatchObject({

      code: 'AUTH_RETRY_REQUIRED',

    })

    expect(adapter).toHaveBeenCalledTimes(1)

    expect(
      browserAuthApi.refresh,
    ).toHaveBeenCalledTimes(1)

  })


  it('prevents infinite refresh loops', async () => {

    const adapter = vi.fn(
      async (
        config: InternalAxiosRequestConfig,
      ) => {

        throw unauthorizedError(config)
      },
    )

    apiClient.defaults.adapter = adapter

    await expect(
      apiClient.get('/workouts'),
    ).rejects.toMatchObject({

      status: 401,

    })

    expect(adapter).toHaveBeenCalledTimes(2)

    expect(
      browserAuthApi.refresh,
    ).toHaveBeenCalledTimes(1)

    expect(
      useAuthStore.getState().status,
    ).toBe(
      'unauthenticated',
    )

  })


  it('does not refresh invalid login requests', async () => {

    apiClient.defaults.adapter = async (
      config,
    ) => {

      throw unauthorizedError(config)
    }

    await expect(
      apiClient.post(
        '/auth/login',
        credentials,
      ),
    ).rejects.toMatchObject({

      status: 401,

    })

    expect(
      browserAuthApi.refresh,
    ).not.toHaveBeenCalled()

  })


  it('rejects responses from an old session', async () => {

    let markStarted!: () => void

    let releaseResponse!: () => void

    const started = new Promise<void>(
      (resolve) => {

        markStarted = resolve
      },
    )

    const pending = new Promise<void>(
      (resolve) => {

        releaseResponse = resolve
      },
    )

    apiClient.defaults.adapter = async (
      config,
    ) => {

      markStarted()

      await pending

      return successResponse(config)
    }

    const request = apiClient.get(
      '/workouts',
    )

    const assertion = expect(
      request,
    ).rejects.toMatchObject({

      code: 'SESSION_CHANGED',

    })

    await started

    authSession.invalidate()

    releaseResponse()

    await assertion

  })

})