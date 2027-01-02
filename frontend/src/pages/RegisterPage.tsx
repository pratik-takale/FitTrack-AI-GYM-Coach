import { useState } from 'react'

import {
  Link,
  Navigate,
  useNavigate,
} from 'react-router-dom'

import {
  useForm,
} from 'react-hook-form'

import {
  zodResolver,
} from '@hookform/resolvers/zod'

import {
  CircleAlert,
  UserPlus,
} from 'lucide-react'

import {
  Button,
  Input,
  PasswordInput,
  Spinner,
} from '../components/ui'

import {
  AuthFormLayout,
} from '../features/auth/components/AuthFormLayout'

import {
  registerSchema,
  type RegisterFormValues,
} from '../features/auth/schemas/register.schema'

import {
  authApi,
} from '../features/auth/api/auth.api'

import {
  useAuth,
} from '../features/auth/hooks/useAuth'

import { ApiError } from '../lib/api-error'

import { ROUTES } from '../constants/routes'


export default function RegisterPage() {

  const navigate = useNavigate()

  const {
    isAuthenticated,
    isInitializing,
  } = useAuth()

  const [serverError, setServerError] =
    useState<string | null>(null)


  const {
    register,

    handleSubmit,

    formState: {
      errors,
      isSubmitting,
    },

  } = useForm<RegisterFormValues>({

    resolver: zodResolver(
      registerSchema,
    ),

    defaultValues: {
      username: '',
      email: '',
      password: '',
      confirmPassword: '',
    },

    mode: 'onSubmit',

  })


  async function onSubmit(
    values: RegisterFormValues,
  ): Promise<void> {

    setServerError(null)

    try {

      // Send only fields accepted by FastAPI.
      // confirmPassword is frontend-only.

      await authApi.register({

        username: values.username,

        email: values.email,

        password: values.password,

      })


      navigate(
        ROUTES.LOGIN,

        {
          replace: true,

          state: {
            registered: true,
          },
        },
      )

    } catch (error) {

      if (error instanceof ApiError) {

        if (error.status === 409) {

          setServerError(
            'An account with this email or username already exists.',
          )

        } else {

          setServerError(
            error.message,
          )
        }

      } else {

        setServerError(
          'Unable to create your account. Please try again.',
        )
      }
    }
  }


  if (isAuthenticated) {

    return (
      <Navigate
        to={ROUTES.DASHBOARD}
        replace
      />
    )
  }


  if (isInitializing) {

    return (
      <main className="flex min-h-[60vh] items-center justify-center">

        <Spinner
          size={36}
          label="Checking authentication session"
        />

      </main>
    )
  }


  return (
    <AuthFormLayout
      title="Create account"

      description="Start your fitness journey with FitTrack AI."

      footer={
        <p>
          Already have an account?{' '}

          <Link
            to={ROUTES.LOGIN}
            className="font-semibold text-primary hover:underline"
          >
            Sign in
          </Link>
        </p>
      }
    >

      <form
        onSubmit={handleSubmit(onSubmit)}
        className="space-y-5"
        noValidate
      >

        {serverError && (

          <div
            role="alert"
            className="flex items-start gap-3 rounded-xl border border-danger/30 bg-danger/10 p-3 text-sm text-danger"
          >

            <CircleAlert
              size={18}
              className="shrink-0"
              aria-hidden="true"
            />

            <span>
              {serverError}
            </span>

          </div>
        )}


        <Input
          label="Username"

          type="text"

          autoComplete="username"

          placeholder="Choose a username"

          disabled={isSubmitting}

          error={errors.username?.message}

          {...register('username')}
        />


        <Input
          label="Email address"

          type="email"

          autoComplete="email"

          placeholder="you@example.com"

          disabled={isSubmitting}

          error={errors.email?.message}

          {...register('email')}
        />


        <div className="space-y-2">

          <PasswordInput
            label="Password"

            autoComplete="new-password"

            placeholder="Create a password"

            disabled={isSubmitting}

            error={errors.password?.message}

            aria-describedby="password-requirements"

            {...register('password')}
          />

          <p
            id="password-requirements"
            className="text-xs text-muted"
          >

            Use at least 12 characters.

          </p>

        </div>


        <PasswordInput
          label="Confirm password"

          autoComplete="new-password"

          placeholder="Confirm your password"

          disabled={isSubmitting}

          error={
            errors.confirmPassword?.message
          }

          {...register('confirmPassword')}
        />


        <Button
          type="submit"

          size="lg"

          loading={isSubmitting}

          className="w-full"
        >

          {!isSubmitting && (
            <UserPlus size={18} />
          )}

          {
            isSubmitting
              ? 'Creating account...'
              : 'Create account'
          }

        </Button>

      </form>

    </AuthFormLayout>
  )
}