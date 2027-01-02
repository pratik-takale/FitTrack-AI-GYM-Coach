import type {
  HTMLAttributes,
} from 'react'

import { cn } from '../../utils/cn'


export function Card({
  className,
  children,
  ...props
}: HTMLAttributes<HTMLDivElement>) {

  return (
    <div
      {...props}
      className={cn(
        'rounded-2xl border border-border bg-surface p-6',

        className,
      )}
    >
      {children}
    </div>
  )
}