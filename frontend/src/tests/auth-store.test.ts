import {
  describe,
  it,
  expect,
  beforeEach,
  afterEach,
} from 'vitest'

import {
  useAuthStore,
} from '../stores/auth-store'

import {
  tokenManager,
} from '../lib/token-manager'

import {
  queryClient,
} from '../lib/query-client'

import type {
  User,
} from '../features/auth/types/auth'


const mockUser: User = {

  id: 1,

  username: 'pratik',

  email: 'pratik@example.com',

  is_active: true,

  created_at: '2027-01-01T00:00:00Z',
}


describe('Authentication Store', () => {

  beforeEach(() => {

    useAuthStore
      .getState()
      .setInitializing()
  })


  afterEach(() => {

    useAuthStore
      .getState()
      .setUnauthenticated()
  })


  it('starts in initializing state', () => {

    const state = useAuthStore.getState()

    expect(state.status).toBe(
      'initializing',
    )

    expect(state.user).toBeNull()

  })


  it('establishes an authenticated session', () => {

    useAuthStore
      .getState()
      .setAuthenticated(
        mockUser,
        'test-access-token',
      )

    const state = useAuthStore.getState()

    expect(state.status).toBe(
      'authenticated',
    )

    expect(state.user).toEqual(
      mockUser,
    )

    expect(
      tokenManager.getAccessToken(),
    ).toBe('test-access-token')

  })


  it('clears authentication on logout', () => {

    useAuthStore
      .getState()
      .setAuthenticated(
        mockUser,
        'test-access-token',
      )

    useAuthStore
      .getState()
      .setUnauthenticated()

    const state = useAuthStore.getState()

    expect(state.status).toBe(
      'unauthenticated',
    )

    expect(state.user).toBeNull()

    expect(
      tokenManager.getAccessToken(),
    ).toBeNull()

  })


  it('clears private cached data on logout', () => {

    useAuthStore
      .getState()
      .setAuthenticated(
        mockUser,
        'test-access-token',
      )

    queryClient.setQueryData(
      ['workouts'],
      [{ id: 100 }],
    )

    useAuthStore
      .getState()
      .setUnauthenticated()

    expect(
      queryClient.getQueryData(
        ['workouts'],
      ),
    ).toBeUndefined()

  })

})