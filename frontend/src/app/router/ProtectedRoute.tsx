import {
  Navigate,
  Outlet,
  useLocation,
} from 'react-router-dom'

import {
  useAuth,
} from '../../features/auth/hooks/useAuth'

import {
  Spinner,
} from '../../components/ui'

import {
  ROUTES,
} from '../../constants/routes'


export default function ProtectedRoute() {

  const location = useLocation()

  const {
    isAuthenticated,
    isInitializing,
  } = useAuth()


  // Wait for session restoration.

  if (isInitializing) {

    return (
      <main className="flex min-h-screen flex-col items-center justify-center gap-4">

        <Spinner
          size={40}
          label="Restoring your session"
        />

        <p className="text-sm text-muted">

          Checking your session...

        </p>

      </main>
    )
  }


  // Redirect unauthenticated users.

  if (!isAuthenticated) {

    return (
      <Navigate

        to={ROUTES.LOGIN}

        replace

        state={{
          from:
            location.pathname +
            location.search +
            location.hash,
        }}

      />
    )
  }


  // Allow access to protected pages.

  return <Outlet />
}