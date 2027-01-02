import { LoaderCircle } from 'lucide-react'

import { cn } from '../../utils/cn'


interface SpinnerProps {

  size?: number

  label?: string

  className?: string
}


export function Spinner({
  size = 24,
  label = 'Loading...',
  className,
}: SpinnerProps) {

  return (
    <div
      role="status"
      className={cn(
        'inline-flex items-center justify-center text-primary',

        className,
      )}
    >
      <LoaderCircle
        size={size}
        className="animate-spin"
        aria-hidden="true"
      />

      <span className="sr-only">
        {label}
      </span>

    </div>
  )
}