import type {
  ButtonHTMLAttributes,
} from 'react'

import { LoaderCircle } from 'lucide-react'

import { cn } from '../../utils/cn'


type ButtonVariant =
  | 'primary'
  | 'secondary'
  | 'outline'
  | 'ghost'
  | 'danger'

type ButtonSize =
  | 'sm'
  | 'md'
  | 'lg'


interface ButtonProps
  extends ButtonHTMLAttributes<HTMLButtonElement> {

  variant?: ButtonVariant

  size?: ButtonSize

  loading?: boolean
}


const variants: Record<ButtonVariant, string> = {
  primary:
    'bg-primary text-background hover:bg-primary-hover',

  secondary:
    'bg-surface-hover text-foreground hover:bg-border',

  outline:
    'border border-border text-foreground hover:bg-surface-hover',

  ghost:
    'text-muted hover:bg-surface-hover hover:text-foreground',

  danger:
    'bg-danger text-background hover:bg-red-600',
}


const sizes: Record<ButtonSize, string> = {
  sm: 'px-3 py-2 text-xs',

  md: 'px-4 py-2.5 text-sm',

  lg: 'px-6 py-3 text-base',
}


export function Button({
  variant = 'primary',
  size = 'md',
  loading = false,
  disabled,
  className,
  children,
  type = 'button',
  ...props
}: ButtonProps) {

  return (
    <button
      {...props}
      type={type}
      disabled={disabled || loading}
      aria-busy={loading || undefined}
      className={cn(
        'inline-flex items-center justify-center gap-2 rounded-xl font-semibold transition-colors disabled:pointer-events-none disabled:opacity-50',

        variants[variant],

        sizes[size],

        className,
      )}
    >

      {loading && (
        <LoaderCircle
          size={18}
          className="animate-spin"
          aria-hidden="true"
        />
      )}

      {children}

    </button>
  )
}