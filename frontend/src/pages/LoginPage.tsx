
import { useState } from 'react'

import {
  Link,
  Navigate,
  useNavigate,
  useLocation,
} from 'react-router-dom'

import { getPostLoginPath } from '../lib/auth-redirect'

import { useForm } from 'react-hook-form'

import { zodResolver } from '@hookform/resolvers/zod'

import {
  CircleAlert,
  CircleCheck,
  LogIn,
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
  loginSchema,
  type LoginFormValues,
} from '../features/auth/schemas/login.schema'

import {
  authSession,
} from '../features/auth/services/auth-session'

import {
  useAuth,
} from '../features/auth/hooks/useAuth'

import { ApiError } from '../lib/api-error'

import { ROUTES } from '../constants/routes'


export default function LoginPage() {

  const navigate = useNavigate()

  const location = useLocation()

  const destination =
    getPostLoginPath(location.state)

  const registered =
    location.state?.registered === true

  const signedOut =
    location.state?.signedOut === true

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

  } = useForm<LoginFormValues>({

    resolver: zodResolver(loginSchema),

    defaultValues: {
      email: '',
      password: '',
    },

    mode: 'onSubmit',

  })


  // --------------------------------------------------
  // Login Submission
  // --------------------------------------------------

  async function onSubmit(
    values: LoginFormValues,
  ): Promise<void> {

    setServerError(null)

    try {

      await authSession.login(values)

      navigate(
        destination,
        {
          replace: true,
        },
      )

    } catch (error) {

      if (error instanceof ApiError) {

        setServerError(error.message)

      } else {

        setServerError(
          'Unable to sign in. Please try again.',
        )
      }
    }
  }


  // --------------------------------------------------
  // Redirect Authenticated Users
  // --------------------------------------------------

  if (isAuthenticated) {

    return (
      <Navigate
        to={destination}
        replace
      />
    )
  }


  // --------------------------------------------------
  // Initial Session Loading
  // --------------------------------------------------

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


  // --------------------------------------------------
  // Login Form
  // --------------------------------------------------

  return (
    <AuthFormLayout

      title="Welcome back"

      description="Sign in to continue your fitness journey."

      footer={

        <p>

          Don't have an account?{' '}

          <Link
            to={ROUTES.REGISTER}
            className="font-semibold text-primary hover:underline"
          >

            Create account

          </Link>

        </p>
      }
    >

      <form
        onSubmit={handleSubmit(onSubmit)}
        className="space-y-5"
        noValidate
      >

        {/* Registration Success Message */}

        {registered && !serverError && (

          <div
            role="status"
            className="flex items-start gap-3 rounded-xl border border-success/30 bg-success/10 p-3 text-sm text-success"
          >

            <CircleCheck
              size={18}
              className="shrink-0"
              aria-hidden="true"
            />

            <span>

              Account created successfully.
              You can now sign in.

            </span>

          </div>
        )}


        {/* Signed Out Success Message */}

        {signedOut && !serverError && (

          <div
            role="status"
            className="flex items-start gap-3 rounded-xl border border-success/30 bg-success/10 p-3 text-sm text-success"
          >

            <CircleCheck
              size={18}
              className="shrink-0"
              aria-hidden="true"
            />

            <span>

              You have been signed out successfully.

            </span>

          </div>
        )}


        {/* Server Error Message */}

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


        {/* Email Input */}

        <Input

          label="Email address"

          type="email"

          autoComplete="email"

          placeholder="you@example.com"

          disabled={isSubmitting}

          error={errors.email?.message}

          {...register('email')}
        />


        {/* Password Input */}

        <PasswordInput

          label="Password"

          autoComplete="current-password"

          placeholder="Enter your password"

          disabled={isSubmitting}

          error={errors.password?.message}

          {...register('password')}
        />


        {/* Submit Button */}

        <Button

          type="submit"

          size="lg"

          loading={isSubmitting}

          className="w-full"
        >

          {!isSubmitting && (
            <LogIn size={18} />
          )}

          {isSubmitting
            ? 'Signing in...'
            : 'Sign in'
          }

        </Button>

      </form>

    </AuthFormLayout>
  )
}
