import { Construction } from 'lucide-react'

import { Card } from '../components/ui'
import { EmptyState } from '../components/common'


interface PlaceholderPageProps {
  title: string
  description: string
}


export default function PlaceholderPage({
  title,
  description,
}: PlaceholderPageProps) {

  return (
    <main className="mx-auto max-w-6xl px-6 py-12">

      <h1 className="text-3xl font-bold">
        {title}
      </h1>

      <p className="mt-2 text-muted">
        {description}
      </p>

      <Card className="mt-8">

        <EmptyState
          title="Coming Soon"
          description="This feature is currently under development."
          icon={Construction}
        />

      </Card>

    </main>
  )
}