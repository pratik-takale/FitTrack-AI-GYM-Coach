export interface User {
  id: number
  username: string
  email: string
  is_active: boolean
  created_at: string
}


export interface LoginRequest {
  email: string
  password: string
}


export interface RegisterRequest {
  username: string
  email: string
  password: string
}


export interface TokenResponse {
  access_token: string
  refresh_token: string
  token_type: string
  expires_in: number
}


export interface RefreshTokenRequest {
  refresh_token: string
}


export type AuthStatus =
  | 'initializing'
  | 'authenticated'
  | 'unauthenticated'
export interface BrowserTokenResponse {
  access_token: string
  token_type: string
  expires_in: number
}