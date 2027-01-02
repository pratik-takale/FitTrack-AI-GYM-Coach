export const LANDMARKS = {

  NOSE: 0,

  LEFT_SHOULDER: 11,

  RIGHT_SHOULDER: 12,

  LEFT_ELBOW: 13,

  RIGHT_ELBOW: 14,

  LEFT_WRIST: 15,

  RIGHT_WRIST: 16,

  LEFT_HIP: 23,

  RIGHT_HIP: 24,

  LEFT_KNEE: 25,

  RIGHT_KNEE: 26,

  LEFT_ANKLE: 27,

  RIGHT_ANKLE: 28,

  LEFT_HEEL: 29,

  RIGHT_HEEL: 30,

  LEFT_FOOT_INDEX: 31,

  RIGHT_FOOT_INDEX: 32,

} as const


export const POSE_CONNECTIONS = [

  [11, 12],

  [11, 13],
  [13, 15],

  [12, 14],
  [14, 16],

  [11, 23],
  [12, 24],
  [23, 24],

  [23, 25],
  [25, 27],

  [24, 26],
  [26, 28],

  [27, 29],
  [29, 31],
  [27, 31],

  [28, 30],
  [30, 32],
  [28, 32],

] as const