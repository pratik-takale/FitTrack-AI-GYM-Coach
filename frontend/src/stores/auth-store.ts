import { create } from 'zustand'

import {
  tokenManager,
} from '../lib/token-manager'

import {
  queryClient,
} from '../lib/query-client'

import type {
  User,
  AuthStatus,
} from '../features/auth/types/auth'


interface AuthState {

  user: User | null

  status: AuthStatus

  setAuthenticated: (
    user: User,
    accessToken: string,
  ) => void

  setUnauthenticated: () => void

  setInitializing: () => void
}


export const useAuthStore = create<AuthState>()(
  (set, get) => ({

    user: null,

    status: 'initializing',


    // Establish authenticated state.

    setAuthenticated: (
      user,
      accessToken,
    ) => {

      const previousUser = get().user

      if (previousUser?.id !== user.id) {

        queryClient.clear()
      }

      tokenManager.setAccessToken(
        accessToken,
      )

      set({
        user,

        status: 'authenticated',
      })
    },


    // Clear authentication and private cached data.

    setUnauthenticated: () => {

      tokenManager.clearAccessToken()

      queryClient.clear()

      set({
        user: null,

        status: 'unauthenticated',
      })
    },


    // Reset state before session initialization.

    setInitializing: () => {

      tokenManager.clearAccessToken()

      queryClient.clear()

      set({
        user: null,

        status: 'initializing',
      })
    },

  }),
)