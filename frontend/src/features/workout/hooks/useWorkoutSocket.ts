import {

  useCallback,

  useEffect,

  useRef,

  useState,

} from 'react'

import {
  useAuth,
} from '../../auth/hooks/useAuth'

import {
  authSession,
} from '../../auth/services/auth-session'

import {
  tokenManager,
} from '../../../lib/token-manager'

import {
  WorkoutSocket,
} from '../websocket/workout-socket'

import {
  createPingMessage,
} from '../websocket/workout-messages'

import {
  isTokenExpiringSoon,
} from '../websocket/token-expiry'

import type {

  WorkoutClientMessage,

  AuthMessage,

  SocketConnectionStatus,

} from '../types/websocket'

import type {

  WorkoutServerMessage,

} from '../websocket/server-message.schema'


const HEARTBEAT_INTERVAL_MS = 5000

const HEARTBEAT_TIMEOUT_MS = 15000


export function useWorkoutSocket(

  onServerMessage?: (
    message: WorkoutServerMessage,
  ) => void,

) {
  const messageHandlerRef =
  useRef(onServerMessage)


useEffect(() => {

  messageHandlerRef.current =
    onServerMessage

}, [onServerMessage])

  const {

    user,

    isAuthenticated,

  } = useAuth()


  const userId = user?.id


  const [status, setStatus] =

    useState<SocketConnectionStatus>(

      'disconnected',

    )


  const [error, setError] =

    useState<string | null>(null)


  const [lastMessage, setLastMessage] =

    useState<WorkoutServerMessage | null>(null)


  const clientRef =

    useRef<WorkoutSocket | null>(null)


  const attemptRef = useRef(0)


  const generationRef =

    useRef<number | null>(null)


  const heartbeatRef =

    useRef<ReturnType<typeof setInterval> | null>(null)


  const pingSentAtRef =

    useRef<number | null>(null)


  const clearHeartbeat = useCallback(() => {

    if (heartbeatRef.current !== null) {

      clearInterval(heartbeatRef.current)

      heartbeatRef.current = null

    }


    pingSentAtRef.current = null

  }, [])


  const releaseConnection = useCallback(() => {

    attemptRef.current += 1

    generationRef.current = null


    clearHeartbeat()


    const client = clientRef.current

    clientRef.current = null


    client?.disconnect()

  }, [clearHeartbeat])


  const disconnect = useCallback(() => {

    releaseConnection()

    setStatus('disconnected')

    setError(null)

    setLastMessage(null)

  }, [releaseConnection])


  const connect = useCallback(async () => {

    releaseConnection()

    setError(null)

    setLastMessage(null)


    if (

      !isAuthenticated ||

      userId === undefined

    ) {

      setStatus('error')

      setError('Authentication required.')

      return

    }


    setStatus('connecting')


    const attempt = attemptRef.current

    const generation = authSession.getGeneration()


    function isCurrentAttempt(): boolean {

      return (

        attemptRef.current === attempt &&

        authSession.getGeneration() === generation

      )

    }


    try {

      let token = tokenManager.getAccessToken()


      // Reuse our existing secure refresh mechanism.

      if (

        !token ||

        isTokenExpiringSoon(token)

      ) {

        token =
          await authSession.refreshAccessToken()

      }


      if (!isCurrentAttempt()) {

        return

      }


      if (!token) {

        throw new Error(
          'Access token unavailable.',
        )

      }


      generationRef.current = generation


      const client = new WorkoutSocket({


        onStatusChange: (nextStatus) => {

          if (!isCurrentAttempt()) {

            return

          }


          setStatus(nextStatus)


          if (nextStatus !== 'connected') {

            clearHeartbeat()

            return

          }


          clearHeartbeat()


          heartbeatRef.current = setInterval(() => {

            if (!isCurrentAttempt()) {

              return

            }


            const pendingPing =
              pingSentAtRef.current


            if (pendingPing !== null) {

              const elapsed =
                performance.now() - pendingPing


              if (elapsed >= HEARTBEAT_TIMEOUT_MS) {

                releaseConnection()

                setStatus('error')

                setError(
                  'Connection timed out. Please reconnect.',
                )

              }


              return

            }


            if (

              client.send(
                createPingMessage(),
              )

            ) {

              pingSentAtRef.current =
                performance.now()

            }

          }, HEARTBEAT_INTERVAL_MS)

        },


        onMessage: (message) => {

          if (!isCurrentAttempt()) {

            return

          }


          if (message.type === 'pong') {

            pingSentAtRef.current = null

            return

          }


          if (message.type === 'error') {

            setError(message.message)

          }


          setLastMessage(message)
          messageHandlerRef.current?.(message)

        },


        onError: (message) => {

          if (!isCurrentAttempt()) {

            return

          }


          clearHeartbeat()

          setStatus('error')

          setError(message)

        },


        onClose: () => {

          clearHeartbeat()

        },

      })


      clientRef.current = client


      client.connect(

        token,

        userId,

      )

    } catch (connectionError) {

      if (!isCurrentAttempt()) {

        return

      }


      releaseConnection()

      setStatus('error')


      setError(

        connectionError instanceof Error

          ? connectionError.message

          : 'Unable to connect to workout server.',

      )

    }

  }, [

    isAuthenticated,

    userId,

    releaseConnection,

    clearHeartbeat,

  ])


  const send = useCallback((

    message: Exclude<

      WorkoutClientMessage,

      AuthMessage

    >,

  ): boolean => {

    if (

      generationRef.current !==

      authSession.getGeneration()

    ) {

      return false

    }


    return (

      clientRef.current?.send(message) ??

      false

    )

  }, [])


  // Disconnect on unmount or authentication change.

  useEffect(() => {

    return () => {

      releaseConnection()

    }

  }, [

    userId,

    isAuthenticated,

    releaseConnection,

  ])


  return {

    status,

    error,

    lastMessage,

    connect,

    disconnect,

    send,

    isConnected: status === 'connected',

    isConnecting:

      status === 'connecting' ||

      status === 'authenticating' ||

      status === 'reconnecting',

  }
}