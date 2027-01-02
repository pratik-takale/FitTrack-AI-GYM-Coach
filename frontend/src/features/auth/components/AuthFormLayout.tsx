import type { ReactNode } from 'react'

import { Dumbbell } from 'lucide-react'

import { Card } from '../../../components/ui'


interface AuthFormLayoutProps {

  title: string

  description: string

  children: ReactNode

  footer?: ReactNode
}


export function AuthFormLayout({
  title,
  description,
  children,
  footer,
}: AuthFormLayoutProps) {

  return (
    <main className="flex min-h-[calc(100vh-80px)] items-center justify-center px-4 py-12">

      <div className="w-full max-w-md">

        <Card className="p-6 sm:p-8">

          <div className="mb-7">

            <div className="mb-5 inline-flex rounded-xl bg-primary/10 p-3 text-primary">

              <Dumbbell
                size={28}
                aria-hidden="true"
              />

            </div>

            <h1 className="text-3xl font-bold tracking-tight">
              {title}
            </h1>

            <p className="mt-2 text-sm leading-relaxed text-muted">
              {description}
            </p>

          </div>

          {children}

          {footer && (
            <div className="mt-6 border-t border-border pt-6 text-center text-sm text-muted">

              {footer}

            </div>
          )}

        </Card>

      </div>

    </main>
  )
}