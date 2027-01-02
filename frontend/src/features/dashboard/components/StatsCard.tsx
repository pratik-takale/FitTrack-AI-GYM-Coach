import type { LucideIcon } from 'lucide-react'


interface StatsCardProps {
  title: string
  value: string
  icon: LucideIcon
  description?: string
}


export function StatsCard({

  title,
  value,
  icon: Icon,
  description,

}: StatsCardProps) {

  return (

    <article
      className="rounded-2xl border border-border bg-surface p-5"
    >

      <div
        className="mb-5 flex h-11 w-11 items-center justify-center rounded-xl bg-primary/10 text-primary"
      >

        <Icon
          size={22}
          aria-hidden="true"
        />

      </div>

      <p className="text-sm font-medium text-muted">
        {title}
      </p>

      <p className="mt-2 text-3xl font-bold tracking-tight text-foreground">
        {value}
      </p>

      {description && (

        <p className="mt-2 text-xs text-muted">
          {description}
        </p>

      )}

    </article>

  )
}