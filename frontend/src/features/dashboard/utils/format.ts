export function formatNumber(
  value: number,
): string {

  return new Intl.NumberFormat().format(value)
}


export function formatDuration(
  seconds: number,
): string {

  const totalSeconds = Math.max(
    0,
    Math.floor(seconds),
  )

  const hours = Math.floor(
    totalSeconds / 3600,
  )

  const minutes = Math.floor(
    (totalSeconds % 3600) / 60,
  )

  if (hours > 0) {
    return `${hours}h ${minutes}m`
  }

  if (minutes > 0) {
    return `${minutes}m`
  }

  return `${totalSeconds}s`
}


export function formatWorkoutDate(
  value: string,
): string {

  return new Intl.DateTimeFormat(
    undefined,
    {
      day: 'numeric',
      month: 'short',
      year: 'numeric',
    },
  ).format(new Date(value))
}


export function formatActivityDate(
  value: string,
): string {

  return new Intl.DateTimeFormat(
    undefined,
    {
      weekday: 'short',
      timeZone: 'UTC',
    },
  ).format(
    new Date(`${value}T00:00:00Z`),
  )
}