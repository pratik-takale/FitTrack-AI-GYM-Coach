import { z } from 'zod'

const envSchema = z.object({
  VITE_APP_NAME: z.string().min(1),

  VITE_API_BASE_URL: z
    .string()
    .url()
    .regex(/^https?:\/\//, {
      message: 'API URL must use HTTP or HTTPS',
    }),

  VITE_WS_URL: z
    .string()
    .url()
    .regex(/^wss?:\/\//, {
      message: 'WebSocket URL must use WS or WSS',
    }),

  VITE_API_TIMEOUT_MS: z.coerce
    .number()
    .int()
    .min(1000)
    .max(60000),
})

const result = envSchema.safeParse({
  VITE_APP_NAME: import.meta.env.VITE_APP_NAME,

  VITE_API_BASE_URL:
    import.meta.env.VITE_API_BASE_URL,

  VITE_WS_URL:
    import.meta.env.VITE_WS_URL,

  VITE_API_TIMEOUT_MS:
    import.meta.env.VITE_API_TIMEOUT_MS,
})

if (!result.success) {
  console.error(
    'Invalid frontend environment configuration:',
    result.error.issues,
  )

  throw new Error(
    'Invalid frontend environment configuration',
  )
}

export const env = Object.freeze({
  APP_NAME: result.data.VITE_APP_NAME,

  API_BASE_URL:
    result.data.VITE_API_BASE_URL.replace(/\/+$/, ''),

  WS_URL: result.data.VITE_WS_URL,

  API_TIMEOUT_MS:
    result.data.VITE_API_TIMEOUT_MS,

  IS_DEVELOPMENT: import.meta.env.DEV,

  IS_PRODUCTION: import.meta.env.PROD,
})