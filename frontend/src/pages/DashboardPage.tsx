import {

  Dumbbell,
  Repeat,
  Layers,
  Timer,
  Plus,
  RefreshCw,
  Play,
  CircleAlert,

} from 'lucide-react'

import { Link } from 'react-router-dom'

import { ROUTES } from '../constants/routes'

import { Spinner } from '../components/ui'

import {
  useAuth,
} from '../features/auth/hooks/useAuth'

import {
  useDashboard,
} from '../features/dashboard/hooks/useDashboard'

import {
  StatsCard,
} from '../features/dashboard/components/StatsCard'

import {
  WeeklyActivityChart,
} from '../features/dashboard/components/WeeklyActivityChart'

import {
  RecentWorkouts,
} from '../features/dashboard/components/RecentWorkouts'

import {
  formatNumber,
  formatDuration,
} from '../features/dashboard/utils/format'


export default function DashboardPage() {

  const { user } = useAuth()

  const {

    data,
    isPending,
    isError,
    isFetching,
    refetch,

  } = useDashboard()


  if (isPending) {

    return (

      <div className="flex min-h-[60vh] items-center justify-center">

        <Spinner
          size={36}
          label="Loading dashboard"
        />

      </div>

    )
  }


  if (!data) {

    return (

      <section className="rounded-2xl border border-border bg-surface p-10 text-center">

        <CircleAlert
          size={40}
          className="mx-auto mb-4 text-danger"
        />

        <h2 className="text-xl font-semibold">
          Unable to load dashboard
        </h2>

        <p className="mt-2 text-sm text-muted">
          Please check your connection and try again.
        </p>

        <button
          type="button"
          disabled={isFetching}
          onClick={() => void refetch()}
          className="mt-5 rounded-xl bg-primary px-5 py-3 font-semibold text-background disabled:opacity-50"
        >
          Try again
        </button>

      </section>

    )
  }


  const {

    stats,
    weekly_activity,
    recent_workouts,
    active_workout_id,

  } = data


  return (

    <div className="space-y-6">

      {/* Dashboard header */}

      <header className="flex flex-wrap items-center justify-between gap-4">

        <div>

          <h1 className="text-2xl font-bold tracking-tight sm:text-3xl">

            Welcome back, {user?.username ?? 'Athlete'}

          </h1>

          <p className="mt-2 text-sm text-muted">
            Track your fitness progress and workout performance.
          </p>

        </div>


        <div className="flex items-center gap-3">

          <button
            type="button"
            aria-label="Refresh dashboard"
            disabled={isFetching}
            onClick={() => void refetch()}
            className="rounded-xl border border-border bg-surface p-3 text-muted hover:text-foreground disabled:opacity-50"
          >

            <RefreshCw
              size={18}
              className={isFetching ? 'animate-spin' : ''}
            />

          </button>


          <Link
            to={ROUTES.WORKOUTS}
            className="inline-flex items-center gap-2 rounded-xl bg-primary px-4 py-3 text-sm font-semibold text-background hover:bg-primary-hover"
          >

            <Plus size={18} />

            New workout

          </Link>

        </div>

      </header>


      {/* Background refresh error */}

      {isError && (

        <div
          role="alert"
          className="rounded-xl border border-warning/30 bg-warning/10 p-4 text-sm text-warning"
        >

          Unable to refresh. Showing your last available statistics.

        </div>

      )}


      {/* Active workout */}

      {active_workout_id !== null && (

        <section className="flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-primary/30 bg-primary/5 p-5">

          <div>

            <h2 className="font-semibold">
              Workout in progress
            </h2>

            <p className="mt-1 text-sm text-muted">

              You have {stats.active_workouts} active workout(s).

            </p>

          </div>


          <Link
            to={ROUTES.LIVE_WORKOUT.replace(
              ':sessionId',
              String(active_workout_id),
            )}
            className="inline-flex items-center gap-2 rounded-xl bg-primary px-4 py-3 text-sm font-semibold text-background"
          >

            <Play size={16} />

            Resume workout

          </Link>

        </section>

      )}


      {/* Statistics */}

      <section
        aria-label="Workout statistics"
        className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4"
      >

        <StatsCard
          title="Completed workouts"
          value={formatNumber(stats.total_workouts)}
          icon={Dumbbell}
          description="Lifetime completed sessions"
        />

        <StatsCard
          title="Total repetitions"
          value={formatNumber(stats.total_reps)}
          icon={Repeat}
          description="All recorded repetitions"
        />

        <StatsCard
          title="Completed sets"
          value={formatNumber(stats.total_sets)}
          icon={Layers}
          description="Lifetime completed sets"
        />

        <StatsCard
          title="Training duration"
          value={formatDuration(
            stats.total_duration_seconds,
          )}
          icon={Timer}
          description="Recorded exercise time"
        />

      </section>


      {/* Activity chart */}

      <WeeklyActivityChart
        activity={weekly_activity}
      />


      {/* Workout history */}

      <RecentWorkouts
        workouts={recent_workouts}
      />

    </div>

  )
}