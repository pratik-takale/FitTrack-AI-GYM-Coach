import {
  env,
} from '../../../config/env'

import {

  createAuthMessage,

} from './workout-messages'

import {

  parseServerMessage,

  type WorkoutServerMessage,

} from './server-message.schema'

import type {

  WorkoutClientMessage,

  AuthMessage,

  SocketConnectionStatus,

} from '../types/websocket'


interface WorkoutSocketCallbacks {

  onStatusChange: (
    status: SocketConnectionStatus,
  ) => void

  onMessage: (
    message: WorkoutServerMessage,
  ) => void

  onError: (
    message: string,
  ) => void

  onClose?: (
    code: number,
  ) => void

}


const CONNECTION_TIMEOUT_MS = 10_000

const MAX_BUFFERED_BYTES = 64 * 1024


export class WorkoutSocket {

  private socket: WebSocket | null = null

  private authenticated = false

  private connectionTimeout:
    ReturnType<typeof setTimeout> | null = null


  private callbacks: WorkoutSocketCallbacks


constructor(

  callbacks: WorkoutSocketCallbacks,

) {

  this.callbacks = callbacks

}


  connect(

    accessToken: string,

    expectedUserId: number,

  ): void {

    this.disconnect()


    if (

      !accessToken ||

      accessToken.length > 4096 ||

      !Number.isSafeInteger(expectedUserId) ||

      expectedUserId <= 0

    ) {

      this.fail(
        'Valid authentication is required.',
      )

      return

    }


    this.callbacks.onStatusChange(
      'connecting',
    )


    let socket: WebSocket


    try {

      socket = new WebSocket(env.WS_URL)

    } catch {

      this.fail(
        'Unable to create WebSocket connection.',
      )

      return

    }


    this.socket = socket


    this.connectionTimeout = setTimeout(() => {

      if (this.socket === socket) {

        this.fail(

          'WebSocket authentication timed out.',

        )

      }

    }, CONNECTION_TIMEOUT_MS)


    // Browser WebSocket connection opened.

    socket.onopen = () => {

      if (this.socket !== socket) {

        return

      }


      this.callbacks.onStatusChange(
        'authenticating',
      )


      try {

        socket.send(

          JSON.stringify(

            createAuthMessage(accessToken),

          ),

        )

      } catch {

        this.fail(
          'Unable to send authentication message.',
        )

      }

    }


    // Process incoming server messages.

    socket.onmessage = (event) => {

      if (this.socket !== socket) {

        return

      }


      const message =
        parseServerMessage(event.data)


      if (!message) {

        this.fail(
          'Received an invalid server message.',
        )

        return

      }


      if (!this.authenticated) {

        if (

          message.type !== 'authenticated' ||

          message.user_id !== expectedUserId

        ) {

          this.fail(
            'WebSocket authentication failed.',
          )

          return

        }


        this.authenticated = true

        this.clearConnectionTimeout()


        this.callbacks.onStatusChange(
          'connected',
        )

      } else if (

        message.type === 'authenticated'

      ) {

        this.fail(
          'Unexpected authentication response.',
        )

        return

      }


      this.callbacks.onMessage(message)

    }


    // Network or transport failure.

    socket.onerror = () => {

      if (this.socket !== socket) {

        return

      }


      this.fail(
        'WebSocket connection failed.',
      )

    }


    // Server closed the socket.

    socket.onclose = (event) => {

      if (this.socket !== socket) {

        return

      }


      this.socket = null

      this.authenticated = false

      this.clearConnectionTimeout()


      if (event.code === 1000) {

        this.callbacks.onStatusChange(
          'disconnected',
        )

      } else {

        this.callbacks.onStatusChange(
          'error',
        )

        this.callbacks.onError(

          event.code === 1008

            ? 'WebSocket session was rejected or expired.'

            : 'WebSocket connection was interrupted.',

        )

      }


      this.callbacks.onClose?.(event.code)

    }

  }


  send(

    message: Exclude<
      WorkoutClientMessage,
      AuthMessage
    >,

  ): boolean {

    const socket = this.socket


    if (

      !socket ||

      !this.authenticated ||

      socket.readyState !== WebSocket.OPEN

    ) {

      return false

    }


    // Drop messages rather than creating
    // an unbounded network backlog.

    if (

      socket.bufferedAmount >

      MAX_BUFFERED_BYTES

    ) {

      return false

    }


    try {

      socket.send(

        JSON.stringify(message),

      )

      return true

    } catch {

      this.fail(
        'Unable to send workout message.',
      )

      return false

    }

  }


  isConnected(): boolean {

    return (

      this.authenticated &&

      this.socket?.readyState === WebSocket.OPEN

    )

  }


  disconnect(): void {

    this.closeTransport()


    this.callbacks.onStatusChange(
      'disconnected',
    )

  }


  private clearConnectionTimeout(): void {

    if (this.connectionTimeout !== null) {

      clearTimeout(this.connectionTimeout)

      this.connectionTimeout = null

    }

  }


  private closeTransport(): void {

    this.clearConnectionTimeout()

    this.authenticated = false


    const socket = this.socket

    this.socket = null


    if (!socket) {

      return

    }


    socket.onopen = null

    socket.onmessage = null

    socket.onerror = null

    socket.onclose = null


    if (

      socket.readyState === WebSocket.OPEN ||

      socket.readyState === WebSocket.CONNECTING

    ) {

      socket.close(1000)

    }

  }


  private fail(message: string): void {

    this.closeTransport()


    this.callbacks.onStatusChange(
      'error',
    )


    this.callbacks.onError(message)

  }

}