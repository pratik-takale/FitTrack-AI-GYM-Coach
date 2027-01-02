export function formatMetricName(

  name: string,

): string {

  return name

    .replace(/_/g, ' ')

    .replace(

      /\b\w/g,

      (character) => character.toUpperCase(),

    )
}


export function formatMetricValue(

  value: number | string | boolean | null,

): string {

  if (value === null) {

    return 'N/A'

  }


  if (typeof value === 'boolean') {

    return value ? 'Yes' : 'No'

  }


  if (typeof value === 'number') {

    return Number.isInteger(value)

      ? String(value)

      : value.toFixed(1)

  }


  return value
}


const FORM_ISSUE_LABELS: Record<string, string> = {

  HIP_BELOW_BODY_LINE:

    'Hip position detected below body line',

  HIP_ABOVE_BODY_LINE:

    'Hip position detected above body line',

  UPPER_ARM_DRIFT:

    'Upper arm movement detected',

  TORSO_TILT_CHANGE:

    'Torso tilt change detected',

}


export function formatFormIssue(

  code: string,

): string {

  return FORM_ISSUE_LABELS[code] ??

    formatMetricName(
      code.toLowerCase(),
    )
}