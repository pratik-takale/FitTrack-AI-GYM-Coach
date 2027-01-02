import { Link } from 'react-router-dom'

import {
  UserRound,
  Mail,
  CalendarDays,
  LogOut,
} from 'lucide-react'

import {
  Card,
  Badge,
} from '../components/ui'

import {
  useAuth,
} from '../features/auth/hooks/useAuth'

import {
  ROUTES,
} from '../constants/routes'


export default function ProfilePage() {

  const {
    user,
  } = useAuth()

  if (!user) {

    return null
  }


  const createdDate = new Date(
    user.created_at,
  )

  const joinedAt = Number.isNaN(
    createdDate.getTime(),
  )

    ? 'Unavailable'

    : createdDate.toLocaleDateString(
        'en-IN',

        {
          day: 'numeric',

          month: 'long',

          year: 'numeric',
        },
      )


  const initials = user.username
    .slice(0, 2)
    .toUpperCase()


  return (
    <main className="mx-auto max-w-4xl px-6 py-10">

      <header className="mb-8">

        <h1 className="text-3xl font-bold">

          Account Settings

        </h1>

        <p className="mt-2 text-sm text-muted">

          View your FitTrack account information.

        </p>

      </header>


      {/* Profile Summary */}

      <Card>

        <div className="flex flex-wrap items-center gap-5">

          <div className="flex h-20 w-20 items-center justify-center rounded-2xl bg-primary/10 text-3xl font-bold text-primary">

            {initials}

          </div>

          <div className="min-w-0">

            <h2 className="break-all text-xl font-semibold">

              {user.username}

            </h2>

            <p className="mt-1 break-all text-sm text-muted">

              {user.email}

            </p>

            <Badge
              variant={
                user.is_active
                  ? 'success'
                  : 'neutral'
              }
              className="mt-3"
            >

              {
                user.is_active
                  ? 'Active account'
                  : 'Inactive account'
              }

            </Badge>

          </div>

        </div>

      </Card>


      {/* Account Information */}

      <Card className="mt-6">

        <h2 className="mb-6 text-lg font-semibold">

          Personal Information

        </h2>


        <dl className="divide-y divide-border">

          <div className="flex items-center gap-4 py-4">

            <UserRound
              size={20}
              className="shrink-0 text-primary"
            />

            <div className="min-w-0">

              <dt className="text-sm text-muted">

                Username

              </dt>

              <dd className="mt-1 break-all font-medium">

                {user.username}

              </dd>

            </div>

          </div>


          <div className="flex items-center gap-4 py-4">

            <Mail
              size={20}
              className="shrink-0 text-primary"
            />

            <div className="min-w-0">

              <dt className="text-sm text-muted">

                Email address

              </dt>

              <dd className="mt-1 break-all font-medium">

                {user.email}

              </dd>

            </div>

          </div>


          <div className="flex items-center gap-4 py-4">

            <CalendarDays
              size={20}
              className="shrink-0 text-primary"
            />

            <div>

              <dt className="text-sm text-muted">

                Member since

              </dt>

              <dd className="mt-1 font-medium">

                {joinedAt}

              </dd>

            </div>

          </div>

        </dl>

      </Card>


      {/* Account Actions */}

      <Card className="mt-6">

        <h2 className="text-lg font-semibold">

          Session

        </h2>

        <p className="mt-2 text-sm text-muted">

          Sign out of your current browser session.

        </p>

        <Link

          to={ROUTES.LOGOUT}

          className="mt-5 inline-flex items-center gap-2 rounded-xl border border-danger/30 px-4 py-3 text-sm font-semibold text-danger hover:bg-danger/10"
        >

          <LogOut size={18} />

          Sign out

        </Link>

      </Card>

    </main>
  )
}