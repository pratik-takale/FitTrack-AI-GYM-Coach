import {

  ArrowLeft,
  ShieldCheck,

} from 'lucide-react'

import {

  Link,
  useParams,

} from 'react-router-dom'

import {
  ROUTES,
} from '../constants/routes'

import {
  CameraPreview,
} from '../features/pose/components/CameraPreview'

export default function LiveWorkoutPage() {

  const { sessionId } = useParams()

  return (

    <div className="space-y-6">

      <Link

        to={ROUTES.DASHBOARD}

        className="inline-flex items-center gap-2 text-sm text-muted hover:text-primary"

      >

        <ArrowLeft size={16} />

        Back to dashboard

      </Link>

      <header>

        <h1 className="text-2xl font-bold sm:text-3xl">
          Live workout
        </h1>

        <p className="mt-2 text-sm text-muted">
          Position your body within the camera frame.
        </p>

        {sessionId && (

          <p className="mt-1 text-xs text-muted">

            Session #{sessionId}

          </p>

        )}

      </header>

      <CameraPreview />

      <div className="flex items-start gap-3 rounded-xl border border-border bg-surface p-4">

        <ShieldCheck
          size={22}
          className="shrink-0 text-primary"
        />

        <div>

          <h3 className="text-sm font-semibold">
            Camera privacy
          </h3>

          <p className="mt-1 text-sm text-muted">

            Camera video stays on your device.

          </p>

        </div>

      </div>

    </div>

  )
}