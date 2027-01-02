import { z } from 'zod'


const workoutProgressSchema = z.object({

  session_id: z.number().int().positive(),

  exercise_slug: z.string(),

  status: z.enum([
    'active',
    'completed',
    'cancelled',
  ]),

  target_sets: z.number().int().positive(),

  sets_completed: z.number().int().nonnegative(),

  current_set_number:
    z.number().int().positive().nullable(),

  current_set_reps:
    z.number().int().nonnegative(),

  reps_per_set: z.number().int().positive(),

  total_reps: z.number().int().nonnegative(),

  progress_percent: z.number().min(0).max(100),

})


const landmarkConfidenceSchema = z.object({

  score: z.number().min(0).max(1),

  level: z.enum([
    'high',
    'medium',
    'low',
  ]),

  required_count: z.number().int().nonnegative(),

  visible_count: z.number().int().nonnegative(),

  evaluated_side: z.enum([
    'left',
    'right',
    'both',
  ]),

})


const formIssueEventSchema = z.object({

  code: z.string(),

  timestamp_ms: z.number().int().nonnegative(),

  duration_ms: z.number().int().nonnegative(),

})


export const detectionResultSchema = z.object({

  exercise: z.string(),

  reps: z.number().int().nonnegative(),

  stage: z.enum([
    'waiting',
    'start',
    'active',
  ]),

  pose_valid: z.boolean(),

  rep_completed: z.boolean(),

  metrics: z.record(

    z.string(),

    z.union([

      z.number(),

      z.string(),

      z.boolean(),

      z.null(),

    ]),

  ),

  issues: z.array(z.string()),

  landmark_confidence:
    landmarkConfidenceSchema.nullable(),

  pose_detected: z.boolean(),

  tracking_status: z.enum([

    'initializing',

    'tracking',

    'recovering',

    'low_confidence',

    'invalid_pose',

    'no_pose',

  ]),

  confirmed_form_issues:
    z.array(z.string()),

  form_events:
    z.array(formIssueEventSchema),

})


export const coachFeedbackSchema = z.object({

  event_id: z.string().uuid(),

  session_id: z.number().int().positive(),

  set_id: z.number().int().positive(),

  event_type: z.enum([

    'workout_started',

    'set_started',

    'set_completed',

    'workout_completed',

    'form_issue',

    'no_pose_detected',

  ]),

  message: z.string().min(1).max(180),

  source: z.enum([
    'llm',
    'fallback',
  ]),

  model_name: z.string().nullable(),

  created_at: z.string(),

})


export const serverMessageSchema =
  z.discriminatedUnion('type', [


    z.object({

      type: z.literal('authenticated'),

      user_id: z.number().int().positive(),

    }),


    z.object({

      type: z.literal('set_started'),

      session_id: z.number().int().positive(),

      set_id: z.number().int().positive(),

      smoothing_mode: z.enum([
        'raw',
        'landmark',
        'angle',
      ]),

      progress: workoutProgressSchema,

    }),


    z.object({

      type: z.literal('session_detection'),

      session_id: z.number().int().positive(),

      set_id: z.number().int().positive(),

      timestamp_ms:
        z.number().int().nonnegative(),

      result: detectionResultSchema,

      progress: workoutProgressSchema,

      set_completed: z.boolean(),

      workout_completed: z.boolean(),

    }),


    z.object({

      type: z.literal('session_stopped'),

      session_id: z.number().int().positive(),

      set_id: z.number().int().positive(),

    }),


    z.object({

      type: z.literal('coach_feedback'),

      items: z.array(coachFeedbackSchema),

    }),


    z.object({

      type: z.literal('pong'),

    }),


    z.object({

      type: z.literal('error'),

      code: z.string(),

      message: z.string(),

    }),


    z.object({

      type: z.literal('workout_started'),

      exercise_slug: z.string(),

      smoothing_mode: z.string(),

      reps: z.number().int().nonnegative(),

    }),


    z.object({

      type: z.literal('workout_stopped'),

      exercise_slug: z.string(),

      reps: z.number().int().nonnegative(),

    }),


    z.object({

      type: z.literal('detection'),

      timestamp_ms: z.number().int().nonnegative(),

      result: detectionResultSchema,

    }),

  ])


export type WorkoutServerMessage =
  z.infer<typeof serverMessageSchema>


export type DetectionResult =
  z.infer<typeof detectionResultSchema>


export type CoachFeedback =
  z.infer<typeof coachFeedbackSchema>


export function parseServerMessage(

  raw: unknown,

): WorkoutServerMessage | null {

  if (typeof raw !== 'string') {

    return null

  }


  try {

    const parsed = JSON.parse(raw)

    const result =
      serverMessageSchema.safeParse(parsed)


    return result.success

      ? result.data

      : null

  } catch {

    return null

  }
}