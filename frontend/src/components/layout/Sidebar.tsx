import { Link, NavLink } from 'react-router-dom'

import { Dumbbell } from 'lucide-react'

import {
  DASHBOARD_NAVIGATION,
} from '../../constants/navigation'

import { ROUTES } from '../../constants/routes'
import { cn } from '../../utils/cn'


export default function Sidebar() {
  return (
    <aside className="fixed inset-y-0 left-0 z-40 hidden w-64 flex-col border-r border-border bg-surface lg:flex">

      {/* Application logo */}

      <Link
        to={ROUTES.HOME}
        className="flex items-center gap-3 px-6 py-6"
      >
        <div className="rounded-xl bg-primary p-2.5 text-background">
          <Dumbbell size={24} />
        </div>

        <div>
          <h1 className="text-xl font-bold">
            FitTrack
            <span className="text-primary"> AI</span>
          </h1>

          <p className="text-xs text-muted">
            Intelligent Fitness Coach
          </p>
        </div>
      </Link>

      <div className="mx-5 border-t border-border" />

      {/* Navigation */}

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
              <Icon size={20} />

              <span>{item.label}</span>
            </NavLink>
          )
        })}
      </nav>

      {/* Footer */}

      <div className="border-t border-border p-5">
        <Link
          to={ROUTES.LOGIN}
          className="block rounded-xl border border-border px-4 py-3 text-center text-sm text-muted transition-colors hover:border-primary hover:text-primary"
        >
          Sign in
        </Link>
      </div>

    </aside>
  )
}