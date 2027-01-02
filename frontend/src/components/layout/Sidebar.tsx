import {
  Link,
  NavLink,
} from 'react-router-dom'

import {
  Dumbbell,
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


export default function Sidebar() {

  const { user } = useAuth()

  const initials =
    user?.username.slice(0, 2).toUpperCase()
    ?? 'FT'


  return (
    <aside className="fixed inset-y-0 left-0 z-40 hidden w-64 flex-col border-r border-border bg-surface lg:flex">

      {/* Application Logo */}

      <Link
        to={ROUTES.HOME}
        className="flex items-center gap-3 px-6 py-6"
      >

        <div className="rounded-xl bg-primary p-2.5 text-background">

          <Dumbbell size={24} />

        </div>

        <div>

          <span className="text-xl font-bold">

            FitTrack

            <span className="text-primary">
              {' '}AI
            </span>

          </span>

          <p className="text-xs text-muted">

            Intelligent Fitness Coach

          </p>

        </div>

      </Link>


      <div className="mx-5 border-t border-border" />


      {/* Dashboard Navigation */}

      <nav

        aria-label="Dashboard navigation"

        className="flex-1 space-y-1 overflow-y-auto px-4 py-6"
      >

        {DASHBOARD_NAVIGATION.map((item) => {

          const Icon = item.icon

          return (

            <NavLink

              key={item.path}

              to={item.path}

              className={({ isActive }) =>
                cn(

                  'flex items-center gap-3 rounded-xl px-4 py-3 text-sm font-medium transition-colors',

                  isActive
                    ? 'bg-primary/10 text-primary'
                    : 'text-muted hover:bg-surface-hover hover:text-foreground',

                )
              }
            >

              <Icon
                size={20}
                aria-hidden="true"
              />

              <span>
                {item.label}
              </span>

            </NavLink>
          )
        })}

      </nav>


      {/* Authenticated User */}

      <div className="border-t border-border p-4">

        {user && (

          <Link

            to={ROUTES.SETTINGS}

            className="mb-3 flex items-center gap-3 rounded-xl p-3 transition-colors hover:bg-surface-hover"
          >

            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-primary/10 font-bold text-primary">

              {initials}

            </div>

            <div className="min-w-0 flex-1">

              <p className="truncate text-sm font-semibold">

                {user.username}

              </p>

              <p className="truncate text-xs text-muted">

                {user.email}

              </p>

            </div>

          </Link>
        )}


        <Link

          to={ROUTES.LOGOUT}

          className="flex items-center gap-3 rounded-xl px-4 py-3 text-sm font-medium text-danger transition-colors hover:bg-danger/10"
        >

          <LogOut size={20} />

          <span>
            Sign out
          </span>

        </Link>

      </div>

    </aside>
  )
}