import { Link, NavLink } from 'react-router-dom'

import {
  Dumbbell,
  UserCircle,
} from 'lucide-react'

import {
  DASHBOARD_NAVIGATION,
} from '../../constants/navigation'

import { ROUTES } from '../../constants/routes'
import { cn } from '../../utils/cn'


export default function Navbar() {
  return (
    <header className="sticky top-0 z-30 border-b border-border bg-background/95 backdrop-blur">

      <div className="flex h-16 items-center justify-between px-4 md:px-8">

        {/* Mobile logo */}

        <Link
          to={ROUTES.HOME}
          className="flex items-center gap-2 lg:hidden"
        >
          <Dumbbell
            size={24}
            className="text-primary"
          />

          <span className="font-bold">
            FitTrack AI
          </span>
        </Link>

        {/* Desktop header */}

        <p className="hidden text-sm text-muted lg:block">
          Your fitness workspace
        </p>

        <Link
          to={ROUTES.LOGIN}
          className="flex items-center gap-2 rounded-xl px-3 py-2 text-sm text-muted transition-colors hover:bg-surface hover:text-foreground"
        >
          <UserCircle size={24} />

          <span>Sign in</span>
        </Link>

      </div>

      {/* Mobile navigation */}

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