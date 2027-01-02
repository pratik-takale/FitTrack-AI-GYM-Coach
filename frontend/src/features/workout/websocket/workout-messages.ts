import type {

  AuthMessage,

  StartSessionMessage,

  SmoothingMode,

  PingMessage,

  StopWorkoutMessage,

  CoachPollMessage,

} from '../types/websocket'


export function createAuthMessage(

  accessToken: string,

): AuthMessage {

  if (!accessToken) {

    throw new Error(
      'Authentication token is required',
    )

  }


  return {

    type: 'auth',

    access_token: accessToken,

  }
}


export function createStartSessionMessage(

  sessionId: number,

  setId: number,

  smoothingMode: SmoothingMode = 'landmark',

): StartSessionMessage {

  if (

    !Number.isSafeInteger(sessionId) ||

    sessionId <= 0 ||

    !Number.isSafeInteger(setId) ||

    setId <= 0

  ) {

    throw new Error(
      'Invalid workout session or set ID',
    )

  }


  return {

    type: 'start_session',

    session_id: sessionId,

    set_id: setId,

    smoothing_mode: smoothingMode,

  }
}


export function createPingMessage(): PingMessage {

  return {

    type: 'ping',

  }
}


export function createStopMessage(): StopWorkoutMessage {

  return {

    type: 'stop',

  }
}


export function createCoachPollMessage(): CoachPollMessage {

  return {

    type: 'coach_poll',

  }
}