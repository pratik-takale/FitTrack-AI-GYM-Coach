export type WorkoutSessionStatus =

  | 'active'

  | 'completed'

  | 'cancelled'


export type WorkoutSetStatus =

  | 'pending'

  | 'active'

  | 'completed'

  | 'cancelled'


export interface WorkoutCreate {

  exercise_slug: string

  target_sets: number

  reps_per_set: number

}


export interface WorkoutSet {

  id: number

  session_id: number

  exercise_id: number

  set_number: number

  target_reps: number

  completed_reps: number

  duration_seconds: number

  status: WorkoutSetStatus

  started_at: string | null

  completed_at: string | null

  created_at: string

}


export interface WorkoutSession {

  id: number

  user_id: number

  status: WorkoutSessionStatus

  started_at: string

  completed_at: string | null

  workout_sets: WorkoutSet[]

}


export interface WorkoutProgress {

  session_id: number

  exercise_slug: string

  status: WorkoutSessionStatus

  target_sets: number

  sets_completed: number

  current_set_number: number | null

  current_set_reps: number

  reps_per_set: number

  total_reps: number

  progress_percent: number

}