const CHANNEL_NAME = 'fittrack-auth-events'

let channel: BroadcastChannel | null = null


function getChannel(): BroadcastChannel | null {

  if (
    typeof BroadcastChannel === 'undefined'
  ) {
    return null
  }

  if (!channel) {

    channel = new BroadcastChannel(
      CHANNEL_NAME,
    )
  }

  return channel
}


export function subscribeToAuthChanges(
  onSessionChanged: () => void,
): () => void {

  const authChannel = getChannel()

  if (!authChannel) {
    return () => {}
  }

  const listener = (
    event: MessageEvent,
  ) => {

    if (
      event.data === 'session_changed'
    ) {

      onSessionChanged()
    }
  }

  authChannel.addEventListener(
    'message',
    listener,
  )

  return () => {

    authChannel.removeEventListener(
      'message',
      listener,
    )
  }
}


export function notifyAuthChange(): void {

  getChannel()?.postMessage(
    'session_changed',
  )
}