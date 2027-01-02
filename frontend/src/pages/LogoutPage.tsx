import { useState } from 'react'

import {
  Link,
  useNavigate,
} from 'react-router-dom'

import {
  LogOut,
  CircleAlert,
} from 'lucide-react'

import {
  Button,
  Card,
} from '../components/ui'

import {
  authSession,
} from '../features/auth/services/auth-session'

import {
  useAuth,
} from '../features/auth/hooks/useAuth'

import { ROUTES } from '../constants/routes'


export default function LogoutPage() {

  const navigate = useNavigate()

  const {
    isAuthenticated,
  } = useAuth()

  const [isSubmitting, setIsSubmitting] =
    useState(false)

  const [error, setError] =
    useState<string | null>(null)


  async function handleLogout() {

    setError(null)

    setIsSubmitting(true)

    try {

      await authSession.logout()

      navigate(
        ROUTES.LOGIN,

        {
          replace: true,

          state: {
            signedOut: true,
          },
        },
      )

    } catch {

      setError(
        'Your local session was cleared, but server sign-out could not be confirmed. Please try again.',
      )

    } finally {

      setIsSubmitting(false)
    }
  }


  return (
    <main className="flex min-h-[70vh] items-center justify-center px-4 py-12">

      <Card className="w-full max-w-md text-center">

        <div className="mx-auto mb-5 inline-flex rounded-2xl bg-danger/10 p-4 text-danger">

          <LogOut
            size={32}
            aria-hidden="true"
          />

        </div>

        <h1 className="text-2xl font-bold">

          Sign out?

        </h1>

        <p className="mt-3 text-sm text-muted">

          You will need to sign in again to
          access your workouts and fitness dashboard.

        </p>


        {error && (

          <div
            role="alert"
            className="mt-5 flex items-start gap-3 rounded-xl border border-danger/30 bg-danger/10 p-3 text-left text-sm text-danger"
          >

            <CircleAlert
              size={18}
              className="shrink-0"
            />

            <span>{error}</span>

          </div>

        )}


        <div className="mt-8 flex flex-col gap-3">

          <Button

            variant="danger"

            loading={isSubmitting}

            className="w-full"

            onClick={handleLogout}
          >

            {
              isSubmitting
                ? 'Signing out...'
                : 'Sign out'
            }

          </Button>


          {!isSubmitting && !error && (

            <Link

              to={
                isAuthenticated
                  ? ROUTES.DASHBOARD
                  : ROUTES.LOGIN
              }

              className="rounded-xl border border-border px-4 py-3 text-sm font-medium text-muted hover:bg-surface-hover"
            >

              Cancel

            </Link>

          )}

        </div>

      </Card>

    </main>
  )
}