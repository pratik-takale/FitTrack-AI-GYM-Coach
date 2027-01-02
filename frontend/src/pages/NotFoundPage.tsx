import { Link } from 'react-router-dom'
import { ArrowLeft } from 'lucide-react'

import { ROUTES } from '../constants/routes'

export default function NotFoundPage() {
  return (
    <main className="flex min-h-[70vh] items-center justify-center px-6">

      <div className="text-center">

        <h1 className="text-8xl font-bold text-primary">
          404
        </h1>

        <h2 className="mt-4 text-2xl font-semibold">
          Page not found
        </h2>

        <p className="mt-3 text-muted">
          The page you requested does not exist.
        </p>

        <Link
          to={ROUTES.HOME}
          className="mt-8 inline-flex items-center gap-2 rounded-xl bg-primary px-5 py-3 font-semibold text-background transition-colors hover:bg-primary-hover"
        >
          <ArrowLeft size={18} />

          Back to Home
        </Link>

      </div>

    </main>
  )
}