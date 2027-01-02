import {
  forwardRef,
  useId,
} from 'react'

import type {
  InputHTMLAttributes,
} from 'react'

import { cn } from '../../utils/cn'


interface InputProps
  extends InputHTMLAttributes<HTMLInputElement> {

  label?: string

  error?: string
}


export const Input = forwardRef<
  HTMLInputElement,
  InputProps
>(function Input(
  {
    label,
    error,
    className,
    id,
    'aria-describedby': describedBy,
    ...props
  },
  ref,
) {

  const generatedId = useId()

  const inputId = id ?? generatedId

  const errorId = `${inputId}-error`

  const description = [
    describedBy,
    error ? errorId : undefined,
  ].filter(Boolean).join(' ')

  return (
    <div className="w-full space-y-2">

      {label && (
        <label
          htmlFor={inputId}
          className="block text-sm font-medium text-foreground"
        >
          {label}
        </label>
      )}

      <input
        {...props}
        ref={ref}
        id={inputId}
        aria-invalid={error ? true : undefined}
        aria-describedby={description || undefined}
        className={cn(
          'w-full rounded-xl border bg-surface px-4 py-3 text-sm text-foreground outline-none transition-colors placeholder:text-muted disabled:opacity-50',

          error
            ? 'border-danger focus:border-danger'
            : 'border-border focus:border-primary',

          className,
        )}
      />

      {error && (
        <p
          id={errorId}
          role="alert"
          className="text-xs text-danger"
        >
          {error}
        </p>
      )}

    </div>
  )
})