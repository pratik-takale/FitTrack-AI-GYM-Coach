
import {
  useCallback,
  useEffect,
  useRef,
  useState,
} from 'react'

import { useCoachFeedback } from '../../coach/hooks/useCoachFeedback'

import { useQueryClient } from '@tanstack/react-query'

import { dashboardKeys } from '../../dashboard/hooks/useDashboard'

import { useWorkoutSocket } from './useWorkoutSocket'

import { useWorkoutProgress } from './useWorkouts'

import { createStartSessionMessage } from '../websocket/workout-messages'

import { WORKOUT_STREAM_CONFIG } from '../websocket/workout-stream.config'

import { createPoseMessage } from '../../pose/utils/pose-frame'

import type { PoseDetectionFrame } from '../../pose/types/pose'

import type {
  WorkoutSession,
  WorkoutProgress,
} from '../types/workout'

import type {
  WorkoutServerMessage,
  DetectionResult,
} from '../websocket/server-message.schema'


type StreamPhase =
  | 'idle'
  | 'starting'
  | 'streaming'
  | 'set_complete'
  | 'workout_complete'
  | 'error'


interface PendingRequest {
  kind: 'start' | 'pose'
  setId: number
  timestampMs?: number
  timeoutId: ReturnType<typeof setTimeout>
}


export function useLiveWorkout(
  workout: WorkoutSession,
) {

  const queryClient = useQueryClient()

  const progressQuery =
    useWorkoutProgress(workout.id)

  const [phase, setPhase] =
    useState<StreamPhase>('idle')

  const [progress, setProgress] =
    useState<WorkoutProgress | null>(null)

  const [detection, setDetection] =
    useState<DetectionResult | null>(null)

  const [streamError, setStreamError] =
    useState<string | null>(null)

  const phaseRef =
    useRef<StreamPhase>('idle')

  const activeSetRef =
    useRef<number | null>(null)

  // Tracks the set associated with coach feedback.
  const coachSetRef =
    useRef<number | null>(null)

  const pendingRef =
    useRef<PendingRequest | null>(null)

  const operationRef = useRef(0)

  const lastSentAtRef = useRef(-Infinity)

  const lastTimestampRef = useRef(-1)


  // --------------------------------------------------
  // Clear Pending Requests
  // --------------------------------------------------

  const clearPending = useCallback(() => {

    if (pendingRef.current) {

      clearTimeout(
        pendingRef.current.timeoutId,
      )

      pendingRef.current = null

    }

  }, [])


  // --------------------------------------------------
  // Phase Transition
  // --------------------------------------------------

  function transition(next: StreamPhase) {

    phaseRef.current = next

    setPhase(next)

  }


  // --------------------------------------------------
  // Dashboard Invalidation
  // --------------------------------------------------

  function invalidateDashboard() {

    void queryClient.invalidateQueries({
      queryKey: dashboardKeys.all,
    })

  }


  // --------------------------------------------------
  // Reset Stream
  // --------------------------------------------------

  function resetStream() {

    operationRef.current += 1

    clearPending()

    activeSetRef.current = null

    coachSetRef.current = null

    lastTimestampRef.current = -1

    lastSentAtRef.current = -Infinity

    setDetection(null)

    setStreamError(null)

    transition('idle')

  }


  // --------------------------------------------------
  // Fail Stream
  // --------------------------------------------------

  function failStream(message: string) {

    operationRef.current += 1

    clearPending()

    activeSetRef.current = null

    coachSetRef.current = null

    socket.disconnect()

    setStreamError(message)

    transition('error')

    invalidateDashboard()

  }


  // --------------------------------------------------
  // Arm Pending Request
  // --------------------------------------------------

  function armPending(
    kind: 'start' | 'pose',
    setId: number,
    timestampMs?: number,
  ) {

    const timeoutId = setTimeout(() => {

      failStream(
        'Workout response timed out. Reconnect to continue from saved progress.',
      )

    }, WORKOUT_STREAM_CONFIG.RESPONSE_TIMEOUT_MS)

    pendingRef.current = {
      kind,
      setId,
      timestampMs,
      timeoutId,
    }

  }


  // --------------------------------------------------
  // Handle Server Messages
  // --------------------------------------------------

  function handleMessage(
    message: WorkoutServerMessage,
  ) {

    // Handle AI coach feedback.
    // Ignore feedback belonging to older sets.

    if (message.type === 'coach_feedback') {

      coach.receive(

        message.items.filter(

          (item) =>
            item.set_id === coachSetRef.current,

        ),

      )

      return

    }


    // Handle Server Errors

    if (message.type === 'error') {

      failStream(message.message)

      return

    }


    // Handle Set Started

    if (message.type === 'set_started') {

      const pending = pendingRef.current

      if (
        pending?.kind !== 'start' ||
        message.session_id !== workout.id ||
        message.progress.session_id !== workout.id ||
        message.set_id !== pending.setId
      ) {

        failStream(
          'Unexpected workout set response.',
        )

        return

      }

      clearPending()

      activeSetRef.current = message.set_id

      // Keep coach feedback synchronized with active set.
      coachSetRef.current = message.set_id

      lastTimestampRef.current = -1

      lastSentAtRef.current = -Infinity

      setProgress(message.progress)

      setDetection(null)

      transition('streaming')

      return

    }


    // Handle Pose Detection Response

    if (message.type === 'session_detection') {

      const pending = pendingRef.current

      if (
        pending?.kind !== 'pose' ||
        message.session_id !== workout.id ||
        message.progress.session_id !== workout.id ||
        message.set_id !== pending.setId ||
        message.timestamp_ms !== pending.timestampMs
      ) {

        failStream(
          'Unexpected or mismatched detection response.',
        )

        return

      }

      // Acknowledge corresponding pose frame.

      clearPending()

      // Use server-authoritative repetition counts.

      setProgress(message.progress)

      setDetection(message.result)


      // Workout Completed

      if (message.workout_completed) {

        activeSetRef.current = null

        transition('workout_complete')

        invalidateDashboard()

        return

      }


      // Set Completed

      if (message.set_completed) {

        activeSetRef.current = null

        transition('set_complete')

        invalidateDashboard()

      }

    }

  }


  // --------------------------------------------------
  // Workout WebSocket
  // --------------------------------------------------

  const socket =
    useWorkoutSocket(handleMessage)


  // --------------------------------------------------
  // AI Coach Feedback Polling
  // --------------------------------------------------

  const coach = useCoachFeedback({

    sessionId: workout.id,

    isConnected: socket.isConnected,

    enabled:
      phase === 'streaming' ||
      phase === 'set_complete' ||
      phase === 'workout_complete',

    workoutCompleted:
      phase === 'workout_complete',

    send: socket.send,

  })


  // --------------------------------------------------
  // Connect
  // --------------------------------------------------

  function connect() {

    resetStream()

    void socket.connect()

  }


  // --------------------------------------------------
  // Disconnect
  // --------------------------------------------------

  function disconnect() {

    resetStream()

    socket.disconnect()

    invalidateDashboard()

  }


  // --------------------------------------------------
  // Start Current Workout Set
  // --------------------------------------------------

  async function startCurrentSet() {

    if (
      !socket.isConnected ||
      (
        phaseRef.current !== 'idle' &&
        phaseRef.current !== 'set_complete'
      )
    ) {

      return

    }

    transition('starting')

    setStreamError(null)

    const operation = ++operationRef.current

    try {

      // Retrieve authoritative workout progress.

      const response =
        await progressQuery.refetch()

      if (operation !== operationRef.current) {

        return

      }

      if (response.isError || !response.data) {

        setStreamError(
          'Unable to retrieve workout progress.',
        )

        transition('idle')

        return

      }

      const latestProgress = response.data

      setProgress(latestProgress)

      if (latestProgress.status === 'completed') {

        transition('workout_complete')

        return

      }

      if (latestProgress.status !== 'active') {

        failStream(
          'Workout is no longer active.',
        )

        return

      }

      const currentSet = workout.workout_sets.find(
        (item) =>
          item.set_number ===
          latestProgress.current_set_number,
      )

      if (!currentSet) {

        failStream(
          'The current workout set could not be found.',
        )

        return

      }

      const message = createStartSessionMessage(
        workout.id,
        currentSet.id,
        'landmark',
      )

      const sent = socket.send(message)

      if (!sent) {

        failStream(
          'Unable to start the workout set.',
        )

        return

      }

      armPending(
        'start',
        currentSet.id,
      )

    } catch {

      if (operation !== operationRef.current) {

        return

      }

      failStream(
        'Unable to initialize the workout set.',
      )

    }

  }


  // --------------------------------------------------
  // Send Pose Frames
  // --------------------------------------------------

  function sendPoseFrame(
    frame: PoseDetectionFrame,
  ) {

    if (
      !socket.isConnected ||
      phaseRef.current !== 'streaming' ||
      activeSetRef.current === null ||
      pendingRef.current !== null
    ) {

      return

    }

    if (
      frame.timestampMs <=
      lastTimestampRef.current
    ) {

      return

    }

    const now = performance.now()

    const interval =
      1000 /
      WORKOUT_STREAM_CONFIG.TARGET_TRANSMISSION_FPS

    if (
      now - lastSentAtRef.current < interval
    ) {

      return

    }

    const message = createPoseMessage(frame)

    if (!message) {

      return

    }

    const currentSetId = activeSetRef.current

    const sent = socket.send(message)

    if (!sent) {

      return

    }

    lastSentAtRef.current = now

    lastTimestampRef.current = frame.timestampMs

    armPending(
      'pose',
      currentSetId,
      frame.timestampMs,
    )

  }


  // --------------------------------------------------
  // WebSocket Connection Monitoring
  // --------------------------------------------------

  useEffect(() => {

    if (!socket.isConnected) {

      clearPending()

    }

  }, [
    socket.isConnected,
    clearPending,
  ])


  // --------------------------------------------------
  // Component Cleanup
  // --------------------------------------------------

  useEffect(() => {

    return () => {

      operationRef.current += 1

      clearPending()

      void queryClient.invalidateQueries({
        queryKey: dashboardKeys.all,
      })

    }

  }, [
    clearPending,
    queryClient,
  ])


  // --------------------------------------------------
  // Return Workout and Coach Data
  // --------------------------------------------------

  return {

    connectionStatus: socket.status,

    connectionError: socket.error,

    isConnected: socket.isConnected,

    phase:
      socket.isConnected ||
      phase === 'workout_complete'
        ? phase
        : 'idle',

    progress:
      progress ??
      progressQuery.data ??
      null,

    detection,

    streamError,

    // AI Coach Feedback
    coachFeedback: coach.feedback,

    latestCoachFeedback: coach.latestFeedback,

    coachPollingError: coach.pollingError,

    // Workout Controls
    connect,

    disconnect,

    startCurrentSet,

    sendPoseFrame,

  }

}
