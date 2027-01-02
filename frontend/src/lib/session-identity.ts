export function getSessionId(
  accessToken: string,
): string | null {

  try {

    const parts = accessToken.split('.')

    if (parts.length !== 3) {
      return null
    }

    const base64 = parts[1]
      .replace(/-/g, '+')
      .replace(/_/g, '/')

    const padded = base64.padEnd(
      Math.ceil(base64.length / 4) * 4,
      '=',
    )

    const payload = JSON.parse(
      atob(padded),
    ) as {
      sid?: unknown
    }

    return typeof payload?.sid === 'string'
      ? payload.sid
      : null

  } catch {

    return null
  }
}