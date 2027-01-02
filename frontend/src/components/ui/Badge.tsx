import type {
  HTMLAttributes,
} from 'react'

import { cn } from '../../utils/cn'


type BadgeVariant =
  | 'primary'
  | 'success'
  | 'warning'
  | 'danger'
  | 'neutral'


interface BadgeProps
  extends HTMLAttributes<HTMLSpanElement> {

  variant?: BadgeVariant
}


const variants: Record<BadgeVariant, string> = {

  primary:
    'bg-primary/10 text-primary',

  success:
    'bg-success/10 text-success',

  warning:
    'bg-warning/10 text-warning',

  danger:
    'bg-danger/10 text-danger',

  neutral:
    'bg-surface-hover text-muted',
}


export function Badge({
  variant = 'neutral',
  className,
  children,
  ...props
}: BadgeProps) {

  return (
    <span
      {...props}
      className={cn(
        'inline-flex items-center rounded-full px-3 py-1 text-xs font-medium',

        variants[variant],

        className,
      )}
    >
      {children}
    </span>
  )
}