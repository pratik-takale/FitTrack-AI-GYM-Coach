import {
  BarChart,
  Bar,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'

import type {
  DailyActivity,
} from '../types/dashboard'

import {
  formatActivityDate,
  formatNumber,
} from '../utils/format'


interface WeeklyActivityChartProps {

  activity: DailyActivity[]
}


export function WeeklyActivityChart({

  activity,

}: WeeklyActivityChartProps) {

  const chartData = activity.map((item) => ({

    date: item.date,

    day: formatActivityDate(
      item.date,
    ),

    reps: item.reps,

    sets: item.sets,

  }))

  const totalReps = activity.reduce(
    (total, item) => total + item.reps,
    0,
  )


  return (

    <section className="rounded-2xl border border-border bg-surface p-5">

      <div className="mb-6">

        <h2 className="text-lg font-semibold">
          Weekly activity
        </h2>

        <p className="mt-1 text-sm text-muted">
          Repetitions from completed sets over the last 7 days (UTC)
        </p>

        <p className="mt-4 text-3xl font-bold">
          {formatNumber(totalReps)}

          <span className="ml-2 text-sm font-normal text-muted">
            reps
          </span>
        </p>

      </div>


      <div
        className="h-72 w-full min-w-0"
        role="img"
        aria-label={`Weekly workout activity: ${totalReps} repetitions`}
      >

        <ResponsiveContainer
          width="100%"
          height="100%"
        >

          <BarChart data={chartData}>

            <CartesianGrid
              stroke="#263832"
              strokeDasharray="3 3"
              vertical={false}
            />

            <XAxis
              dataKey="day"
              tick={{
                fill: '#9cafa6',
                fontSize: 12,
              }}
              axisLine={false}
              tickLine={false}
            />

            <YAxis
              allowDecimals={false}
              tick={{
                fill: '#9cafa6',
                fontSize: 12,
              }}
              axisLine={false}
              tickLine={false}
              width={40}
            />

            <Tooltip
              cursor={{
                fill: '#192923',
              }}
              contentStyle={{
                backgroundColor: '#111c18',
                border: '1px solid #263832',
                borderRadius: '12px',
                color: '#f4f7f5',
              }}
              labelStyle={{
                color: '#f4f7f5',
              }}
            />

            <Bar
              dataKey="reps"
              name="Repetitions"
              fill="#10b981"
              radius={[6, 6, 0, 0]}
              maxBarSize={48}
            />

          </BarChart>

        </ResponsiveContainer>

      </div>


      {totalReps === 0 && (

        <p className="mt-4 text-center text-sm text-muted">
          Complete a workout set to start tracking your activity.
        </p>

      )}

    </section>

  )
}