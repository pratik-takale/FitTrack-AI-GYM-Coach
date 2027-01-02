import axios from 'axios'

import { env } from '../../../config/env'

import {
  normalizeApiError,
} from '../../../lib/api-error'

import {
  API_ENDPOINTS,
} from '../../../constants/endpoints'

import type {
  User,
  LoginRequest,
  BrowserTokenResponse,
} from '../types/auth'


const browserAuthClient = axios.create({

  baseURL: env.API_BASE_URL,

  timeout: env.API_TIMEOUT_MS,

  withCredentials: true,

  headers: {
    Accept: 'application/json',

    'X-FitTrack-Request': '1',
  },
})


browserAuthClient.interceptors.response.use(

  (response) => response,

  (error: unknown) => {

    if (axios.isCancel(error)) {
      return Promise.reject(error)
    }

    return Promise.reject(
      normalizeApiError(error),
    )
  },
)


export const browserAuthApi = {

  async login(
    payload: LoginRequest,
  ): Promise<BrowserTokenResponse> {

    const response =
      await browserAuthClient.post<BrowserTokenResponse>(
        API_ENDPOINTS.AUTH.BROWSER_LOGIN,

        payload,
      )

    return response.data
  },


  async refresh(): Promise<BrowserTokenResponse> {

    const response =
      await browserAuthClient.post<BrowserTokenResponse>(
        API_ENDPOINTS.AUTH.BROWSER_REFRESH,
      )

    return response.data
  },


  async logout(): Promise<void> {

    await browserAuthClient.post(
      API_ENDPOINTS.AUTH.BROWSER_LOGOUT,
    )
  },
async getMe(
  accessToken: string,
): Promise<User> {

  const response =
    await browserAuthClient.get<User>(
      API_ENDPOINTS.AUTH.ME,

      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
        },
      },
    )

  return response.data
},
}
