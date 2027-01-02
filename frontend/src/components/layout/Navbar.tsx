import {
  Link,
  NavLink,
  useLocation,
} from 'react-router-dom'

import {
  Dumbbell,
  UserCircle,
  LogOut,
} from 'lucide-react'

import {
  DASHBOARD_NAVIGATION,
} from '../../constants/navigation'

import {
  ROUTES,
} from '../../constants/routes'

import {
  useAuth,
} from '../../features/auth/hooks/useAuth'

import { cn } from '../../utils/cn'


export default function Navbar() {

  const location = useLocation()

  const {
    user,
  } = useAuth()


  const activePage =
    location.pathname.startsWith(
      '/workouts/live/',
    )

      ? 'Live Workout'

      : DASHBOARD_NAVIGATION.find(
          (item) =>
            item.path === location.pathname,
        )?.label ?? 'Dashboard'


  return (
    <header className="sticky top-0 z-30 border-b border-border bg-background/95 backdrop-blur">


      <div className="flex h-16 items-center justify-between gap-4 px-4 md:px-8">

        {/* Mobile Logo */}

        <Link

          to={ROUTES.HOME}

          className="flex shrink-0 items-center gap-2 lg:hidden"
        >

          <Dumbbell
            size={24}
            className="text-primary"
          />

          <span className="font-bold">

            FitTrack AI

          </span>

        </Link>


        {/* Current Desktop Page */}

        <p className="hidden text-sm font-medium text-muted lg:block">

          {activePage}

        </p>


        {/* User Navigation */}

        <div className="ml-auto flex min-w-0 items-center gap-2">

          <Link

            to={ROUTES.SETTINGS}

            aria-label="Account settings"

            className="flex min-w-0 items-center gap-2 rounded-xl px-2 py-2 text-sm text-muted transition-colors hover:bg-surface hover:text-foreground"
          >

            <UserCircle
              size={26}
              className="shrink-0 text-primary"
            />

            <span className="hidden max-w-36 truncate sm:block">

              {user?.username ?? 'Account'}

            </span>

          </Link>


          <Link

            to={ROUTES.LOGOUT}

            aria-label="Sign out"

            className="flex shrink-0 items-center gap-2 rounded-xl p-2 text-danger transition-colors hover:bg-danger/10 lg:hidden"
          >

            <LogOut size={20} />

          </Link>

        </div>

      </div>


      {/* Mobile Navigation */}

      <nav

        aria-label="Mobile dashboard navigation"

        className="flex gap-2 overflow-x-auto px-4 pb-3 lg:hidden"
      >

        {DASHBOARD_NAVIGATION.map((item) => {

          const Icon = item.icon

          return (

            <NavLink

              key={item.path}

              to={item.path}

              className={({ isActive }) =>
                cn(

                  'flex shrink-0 items-center gap-2 rounded-lg px-3 py-2 text-xs font-medium',

                  isActive

                    ? 'bg-primary/10 text-primary'

                    : 'text-muted hover:bg-surface',

                )
              }
            >

              <Icon size={16} />

              {item.label}

            </NavLink>
          )
        })}

      </nav>

    </header>
  )
}