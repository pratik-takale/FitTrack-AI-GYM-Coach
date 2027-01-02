import { z } from 'zod'


export const registerSchema = z.object({

  username: z
    .string()
    .trim()
    .min(3, 'Username must contain at least 3 characters')
    .max(50, 'Username cannot exceed 50 characters')
    .regex(
      /^[a-zA-Z0-9_]+$/,
      'Only letters, numbers and underscores are allowed',
    )
    .toLowerCase(),

  email: z
    .string()
    .trim()
    .email('Please enter a valid email address')
    .toLowerCase(),

  password: z
    .string()
    .min(12, 'Password must contain at least 12 characters')
    .max(128, 'Password cannot exceed 128 characters'),

  confirmPassword: z
    .string()
    .min(1, 'Please confirm your password'),

}).refine(
  (data) => data.password === data.confirmPassword,
  {
    message: 'Passwords do not match',

    path: ['confirmPassword'],
  },
)


export type RegisterFormValues = z.infer<
  typeof registerSchema
>