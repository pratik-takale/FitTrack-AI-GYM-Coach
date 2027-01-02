import { z } from 'zod'


export const workoutSchema = z.object({

  exercise_slug: z

    .string()

    .min(1, 'Please select an exercise')

    .max(50)

    .regex(

      /^[a-z][a-z0-9_]*$/,

      'Invalid exercise',

    ),


  target_sets: z

    .number()

    .int('Sets must be a whole number')

    .min(1, 'Minimum 1 set is required')

    .max(20, 'Maximum 20 sets allowed'),


  reps_per_set: z

    .number()

    .int('Repetitions must be a whole number')

    .min(1, 'Minimum 1 repetition is required')

    .max(100, 'Maximum 100 repetitions allowed'),

})


export type WorkoutFormValues =
  z.infer<typeof workoutSchema>