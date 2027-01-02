import {
  Dumbbell,
  Activity,
  BrainCircuit,
  ChartNoAxesCombined,
} from 'lucide-react'

const features = [
  {
    title: 'Exercise Tracking',
    description: 'Real-time repetition and set monitoring.',
    icon: Activity,
  },
  {
    title: 'AI Coaching',
    description: 'Intelligent exercise form feedback.',
    icon: BrainCircuit,
  },
  {
    title: 'Workout Analytics',
    description: 'Track your fitness progress over time.',
    icon: ChartNoAxesCombined,
  },
]

function HomePage()  {
  return (
    <main className="min-h-screen bg-background text-foreground px-6 py-12">
      <div className="mx-auto max-w-5xl">

        <header className="flex items-center gap-3">
          <div className="rounded-xl bg-primary p-3 text-background">
            <Dumbbell size={28} />
          </div>

          <div>
            <h1 className="text-2xl font-bold">
              FitTrack<span className="text-primary"> AI</span>
            </h1>

            <p className="text-sm text-muted">
              Intelligent Fitness Coach
            </p>
          </div>
        </header>

        <section className="mt-24 text-center">
          <h2 className="text-4xl font-bold leading-tight md:text-6xl">
            Train smarter.
            <span className="block text-primary">
              Progress stronger.
            </span>
          </h2>

          <p className="mx-auto mt-5 max-w-xl text-lg text-muted">
            AI-powered exercise tracking, real-time form
            feedback and workout performance analytics.
          </p>

          <div className="mt-8 inline-flex items-center gap-2 rounded-lg border border-primary/30 bg-primary/10 px-5 py-3 font-medium text-primary">
            <span className="h-2 w-2 rounded-full bg-primary" />
            Frontend setup successful
          </div>
        </section>

        <section className="mt-16 grid grid-cols-1 gap-5 md:grid-cols-3">
          {features.map((feature) => {
            const Icon = feature.icon

            return (
              <article
                key={feature.title}
                className="rounded-2xl border border-border bg-surface p-6 transition-colors hover:border-primary/50"
              >
                <div className="mb-5 inline-flex rounded-xl bg-primary/10 p-3 text-primary">
                  <Icon size={26} />
                </div>

                <h3 className="text-lg font-semibold">
                  {feature.title}
                </h3>

                <p className="mt-2 text-sm leading-relaxed text-muted">
                  {feature.description}
                </p>
              </article>
            )
          })}
        </section>

      </div>
    </main>
  )
}

export default HomePage