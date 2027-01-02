import { apiClient } from '../../../lib/api-client'

import {
  API_ENDPOINTS,
} from '../../../constants/endpoints'

import type {
  User,
  LoginRequest,
  RegisterRequest,
  TokenResponse,
  RefreshTokenRequest,
} from '../types/auth'


export const authApi = {

  // Register new user

  async register(
    payload: RegisterRequest,
  ): Promise<User> {

    const response = await apiClient.post<User>(
      API_ENDPOINTS.AUTH.REGISTER,

      payload,
    )

    return response.data
  },


  // Login user

  async login(
    payload: LoginRequest,
  ): Promise<TokenResponse> {

    const response = await apiClient.post<TokenResponse>(
      API_ENDPOINTS.AUTH.LOGIN,

      payload,
    )

    return response.data
  },


  // Refresh access token

  async refresh(
    refreshToken: string,
  ): Promise<TokenResponse> {

    const payload: RefreshTokenRequest = {
      refresh_token: refreshToken,
    }

    const response = await apiClient.post<TokenResponse>(
      API_ENDPOINTS.AUTH.REFRESH,

      payload,
    )

    return response.data
  },


  // Get authenticated user

  async getMe(): Promise<User> {

    const response = await apiClient.get<User>(
      API_ENDPOINTS.AUTH.ME,
    )

    return response.data
  },


  // Logout authenticated session

  async logout(): Promise<void> {

    await apiClient.post(
      API_ENDPOINTS.AUTH.LOGOUT,
    )
  },

}