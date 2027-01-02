import {
  CircleAlert,
  RefreshCw,
} from 'lucide-react'

import { Button } from '../ui/Button'


interface ErrorStateProps {

  title?: string

  message?: string

  onRetry?: () => void
}


export function ErrorState({
  title = 'Something went wrong',
  message = 'Please try again later.',
  onRetry,
}: ErrorStateProps) {

  return (
    <div
      role="alert"
      className="flex flex-col items-center justify-center px-6 py-12 text-center"
    >

      <div className="rounded-2xl bg-danger/10 p-4 text-danger">

        <CircleAlert
          size={32}
          aria-hidden="true"
        />

      </div>

      <h3 className="mt-5 text-lg font-semibold">
        {title}
      </h3>

      <p className="mt-2 max-w-sm text-sm text-muted">
        {message}
      </p>

      {onRetry && (
        <Button
          variant="outline"
          className="mt-6"
          onClick={onRetry}
        >
          <RefreshCw size={16} />

          Try Again

        </Button>
      )}

    </div>
  )
}