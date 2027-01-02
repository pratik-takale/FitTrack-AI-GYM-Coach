import {
  Navigate,
  Outlet,
  useLocation,
} from 'react-router-dom'

import {
  useAuth,
} from '../../features/auth/hooks/useAuth'

import {
  getPostLoginPath,
} from '../../lib/auth-redirect'


export default function GuestRoute() {

  const location = useLocation()

  const {
    isAuthenticated,
  } = useAuth()

  if (isAuthenticated) {

    return (
      <Navigate

        to={getPostLoginPath(
          location.state,
        )}

        replace

      />
    )
  }

  return <Outlet />
}