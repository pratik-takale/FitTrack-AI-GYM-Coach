import type { ReactNode } from 'react'

import {
  Inbox,
  type LucideIcon,
} from 'lucide-react'


interface EmptyStateProps {

  title: string

  description: string

  icon?: LucideIcon

  action?: ReactNode
}


export function EmptyState({
  title,
  description,
  icon: Icon = Inbox,
  action,
}: EmptyStateProps) {

  return (
    <div className="flex flex-col items-center justify-center px-6 py-12 text-center">

      <div className="rounded-2xl bg-primary/10 p-4 text-primary">
        <Icon size={32} aria-hidden="true" />
      </div>

      <h3 className="mt-5 text-lg font-semibold">
        {title}
      </h3>

      <p className="mt-2 max-w-sm text-sm text-muted">
        {description}
      </p>

      {action && (
        <div className="mt-6">
          {action}
        </div>
      )}

    </div>
  )
}