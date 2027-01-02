import type {

  PoseClientMessage,

} from '../../pose/types/backend-pose'

import type {

  WorkoutProgress,

} from './workout'


export type SmoothingMode =

  | 'raw'

  | 'landmark'

  | 'angle'


export interface AuthMessage {

  type: 'auth'

  access_token: string

}


export interface StartSessionMessage {

  type: 'start_session'

  session_id: number

  set_id: number

  smoothing_mode: SmoothingMode

}


export interface PingMessage {

  type: 'ping'

}


export interface StopWorkoutMessage {

  type: 'stop'

}


export interface CoachPollMessage {

  type: 'coach_poll'

}


export type WorkoutClientMessage =

  | AuthMessage

  | StartSessionMessage

  | PoseClientMessage

  | PingMessage

  | StopWorkoutMessage

  | CoachPollMessage


export interface AuthenticatedMessage {

  type: 'authenticated'

  user_id: number

}


export interface SetStartedMessage {

  type: 'set_started'

  session_id: number

  set_id: number

  smoothing_mode: SmoothingMode

  progress: WorkoutProgress

}


export interface SessionStoppedMessage {

  type: 'session_stopped'

  session_id: number

  set_id: number

}


export interface ErrorMessage {

  type: 'error'

  code: string

  message: string

}


export interface PongMessage {

  type: 'pong'

}


export type SocketConnectionStatus =

  | 'disconnected'

  | 'connecting'

  | 'authenticating'

  | 'connected'

  | 'reconnecting'

  | 'error'