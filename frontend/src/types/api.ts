export interface ApiValidationError {
  loc: Array<string | number>
  msg: string
  type: string
}

export interface ApiErrorResponse {
  detail?: string | ApiValidationError[]

  message?: string

  code?: string

  error?: {
    code?: string
    message?: string
  }
}

export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  page_size: number
}