export function isTokenExpiringSoon(

  token: string,

  thresholdSeconds = 30,

): boolean {

  try {

    const encodedPayload = token.split('.')[1]


    if (!encodedPayload) {

      return true

    }


    const base64 = encodedPayload

      .replace(/-/g, '+')

      .replace(/_/g, '/')


    const padded = base64.padEnd(

      Math.ceil(base64.length / 4) * 4,

      '=',

    )


    const payload = JSON.parse(

      atob(padded),

    )


    if (

      typeof payload.exp !== 'number' ||

      !Number.isFinite(payload.exp)

    ) {

      return true

    }


    const expiresAt = payload.exp * 1000

    return (

      expiresAt - Date.now() <=

      thresholdSeconds * 1000

    )

  } catch {

    return true

  }
}