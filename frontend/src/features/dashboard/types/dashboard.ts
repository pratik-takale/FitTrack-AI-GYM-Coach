export type WorkoutStatus =
  | 'active'
  | 'completed'
  | 'cancelled'


export interface DashboardStats {
  total_workouts: number
  active_workouts: number
  total_reps: number
  total_sets: number
  total_duration_seconds: number
}


export interface DailyActivity {
  date: string
  reps: number
  sets: number
  duration_seconds: number
}


export interface RecentWorkout {
  id: number
  exercise_name: string
  status: WorkoutStatus
  total_reps: number
  completed_sets: number
  target_sets: number
  duration_seconds: number
  started_at: string
  completed_at: string | null
}


export interface DashboardResponse {
  stats: DashboardStats
  weekly_activity: DailyActivity[]
  recent_workouts: RecentWorkout[]
  active_workout_id: number | null
}