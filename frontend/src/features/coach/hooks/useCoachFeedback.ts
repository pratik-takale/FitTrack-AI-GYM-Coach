import {

  useCallback,

  useEffect,

  useRef,

  useState,

} from 'react'

import {

  createCoachPollMessage,

} from '../../workout/websocket/workout-messages'

import type {

  CoachFeedback,

} from '../../workout/websocket/server-message.schema'

import type {

  CoachPollMessage,

} from '../../workout/types/websocket'


interface CoachFeedbackOptions {

  sessionId: number

  isConnected: boolean

  enabled: boolean

  workoutCompleted: boolean

  send: (message: CoachPollMessage) => boolean

}


const POLL_INTERVAL_MS = 1000

const POLL_TIMEOUT_MS = 10000

const COMPLETION_GRACE_MS = 15000

const MAX_VISIBLE_FEEDBACK = 20


export function useCoachFeedback({

  sessionId,

  isConnected,

  enabled,

  workoutCompleted,

  send,

}: CoachFeedbackOptions) {

  const [feedback, setFeedback] =

    useState<CoachFeedback[]>([])


  const [pollingError, setPollingError] =

    useState<string | null>(null)


  const seenEventIds =

    useRef(new Set<string>())


  const pendingPollAt =

    useRef<number | null>(null)


  const receive = useCallback((

    items: CoachFeedback[],

  ) => {

    pendingPollAt.current = null

    setPollingError(null)


    const newItems: CoachFeedback[] = []


    for (const item of items) {

      if (item.session_id !== sessionId) {

        continue

      }


      if (seenEventIds.current.has(item.event_id)) {

        continue

      }


      seenEventIds.current.add(item.event_id)

      newItems.push(item)

    }


    if (newItems.length === 0) {

      return

    }


    setFeedback((previous) => [

      ...newItems.reverse(),

      ...previous,

    ].slice(0, MAX_VISIBLE_FEEDBACK))


  }, [sessionId])


  useEffect(() => {

    if (!isConnected) {

      pendingPollAt.current = null

      return

    }


    if (!enabled) {

      return

    }


    const startedAt = performance.now()


    const interval = setInterval(() => {

      const now = performance.now()


      if (

        workoutCompleted &&

        now - startedAt >= COMPLETION_GRACE_MS

      ) {

        clearInterval(interval)

        return

      }


      // Allow only one outstanding coach poll.

      if (pendingPollAt.current !== null) {

        if (

          now - pendingPollAt.current >=

          POLL_TIMEOUT_MS

        ) {

          setPollingError(

            'Coaching feedback is taking longer than expected.',

          )

        }


        return

      }


      const sent = send(
        createCoachPollMessage(),
      )


      if (sent) {

        pendingPollAt.current = now

      }

    }, POLL_INTERVAL_MS)


    return () => {

      clearInterval(interval)

    }

  }, [

    isConnected,

    enabled,

    workoutCompleted,

    send,

  ])


  return {

    feedback,

    latestFeedback: feedback[0] ?? null,

    pollingError,

    receive,

  }
}