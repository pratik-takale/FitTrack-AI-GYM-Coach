import {
  Link,
  Outlet,
} from 'react-router-dom'

import {
  Dumbbell,
  LayoutDashboard,
  LogOut,
} from 'lucide-react'

import {
  ROUTES,
} from '../../constants/routes'

import {
  useAuth,
} from '../../features/auth/hooks/useAuth'


export default function RootLayout() {

  const {

    isAuthenticated,

    isInitializing,

  } = useAuth()


  return (
    <div className="min-h-screen bg-background text-foreground">

      <header className="border-b border-border bg-surface">

        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4 px-6 py-4">


          {/* Logo */}

          <Link

            to={ROUTES.HOME}

            className="flex items-center gap-2"
          >

            <Dumbbell

              size={26}

              className="text-primary"
            />

            <span className="text-xl font-bold">

              FitTrack

              <span className="text-primary">

                {' '}AI

              </span>

            </span>

          </Link>


          {/* Authentication-Based Navigation */}

          {!isInitializing && (

            <nav

              aria-label="Public navigation"

              className="flex flex-wrap items-center gap-3"
            >

              {isAuthenticated ? (

                <>

                  <Link

                    to={ROUTES.DASHBOARD}

                    className="flex items-center gap-2 rounded-lg bg-primary px-4 py-2 text-sm font-semibold text-background hover:bg-primary-hover"
                  >

                    <LayoutDashboard size={17} />

                    Dashboard

                  </Link>


                  <Link

                    to={ROUTES.LOGOUT}

                    className="flex items-center gap-2 rounded-lg px-3 py-2 text-sm text-danger hover:bg-danger/10"
                  >

                    <LogOut size={17} />

                    Sign out

                  </Link>

                </>

              ) : (

                <>

                  <Link

                    to={ROUTES.LOGIN}

                    className="rounded-lg px-3 py-2 text-sm text-muted hover:text-foreground"
                  >

                    Login

                  </Link>


                  <Link

                    to={ROUTES.REGISTER}

                    className="rounded-lg bg-primary px-4 py-2 text-sm font-semibold text-background hover:bg-primary-hover"
                  >

                    Register

                  </Link>

                </>

              )}

            </nav>

          )}

        </div>

      </header>


      <Outlet />

    </div>
  )
}