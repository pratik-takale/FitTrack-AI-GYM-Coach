import {

  Activity,

  CircleCheck,

  TriangleAlert,

  Scan,

} from 'lucide-react'

import type {

  DetectionResult,

} from '../websocket/server-message.schema'

import {

  formatMetricName,

  formatMetricValue,

  formatFormIssue,

} from '../utils/format-metrics'


interface FormFeedbackProps {

  detection: DetectionResult | null

}


const TRACKING_LABELS: Record<

  DetectionResult['tracking_status'],

  string

> = {

  initializing: 'Initializing',

  tracking: 'Tracking',

  recovering: 'Recovering tracking',

  low_confidence: 'Low confidence',

  invalid_pose: 'Invalid pose',

  no_pose: 'No pose detected',

}


export function FormFeedback({

  detection,

}: FormFeedbackProps) {

  if (!detection) {

    return (

      <section className="rounded-2xl border border-border bg-surface p-5">

        <div className="flex items-center gap-2">

          <Activity

            size={20}

            className="text-primary"

          />

          <h2 className="font-semibold">

            Form analysis

          </h2>

        </div>


        <p className="mt-3 text-sm text-muted">

          Waiting for exercise detection results.

        </p>

      </section>

    )

  }


  const confidence =
    detection.landmark_confidence


  const reliableTracking =

    detection.pose_detected &&

    detection.pose_valid &&

    detection.tracking_status === 'tracking' &&

    confidence?.level !== 'low'


  const confirmedIssues = [

    ...new Set(

      detection.confirmed_form_issues,

    ),

  ]


  const metrics =
    Object.entries(detection.metrics)


  return (

    <section className="space-y-5 rounded-2xl border border-border bg-surface p-5">


      {/* Form analysis heading */}

      <div className="flex flex-wrap items-center justify-between gap-3">


        <div className="flex items-center gap-2">

          <Activity

            size={22}

            className="text-primary"

          />

          <h2 className="text-lg font-semibold">

            Form analysis

          </h2>

        </div>


        <span

          role="status"

          className={`rounded-full px-3 py-1 text-xs font-medium ${

            reliableTracking

              ? 'bg-success/10 text-success'

              : 'bg-warning/10 text-warning'

          }`}

        >

          {TRACKING_LABELS[detection.tracking_status]}

        </span>

      </div>


      {/* Live exercise metrics */}

      {reliableTracking && metrics.length > 0 && (

        <div className="grid grid-cols-2 gap-3 sm:grid-cols-3">

          {metrics.map(([name, value]) => (

            <div

              key={name}

              className="rounded-xl border border-border bg-background p-4"

            >

              <p className="text-xs text-muted">

                {formatMetricName(name)}

              </p>


              <p className="mt-2 text-xl font-bold">

                {formatMetricValue(value)}

              </p>

            </div>

          ))}

        </div>

      )}


      {/* Landmark confidence */}

      {confidence && (

        <div className="rounded-xl border border-border bg-background p-4">


          <div className="mb-3 flex items-center justify-between">

            <p className="text-sm font-medium">

              Landmark confidence

            </p>

            <p className="font-semibold text-primary">

              {Math.round(confidence.score * 100)}%

            </p>

          </div>


          <div

            role="progressbar"

            aria-label="Landmark confidence"

            aria-valuemin={0}

            aria-valuemax={100}

            aria-valuenow={Math.round(
              confidence.score * 100,
            )}

            className="h-2 overflow-hidden rounded-full bg-surface-hover"

          >

            <div

              className="h-full rounded-full bg-primary transition-all"

              style={{

                width: `${confidence.score * 100}%`,

              }}

            />

          </div>


          <div className="mt-3 flex flex-wrap justify-between gap-2 text-xs text-muted">

            <span>

              Visible landmarks:

              {' '}

              {confidence.visible_count}/

              {confidence.required_count}

            </span>


            <span className="capitalize">

              Quality: {confidence.level}

            </span>


            <span className="capitalize">

              Side: {confidence.evaluated_side}

            </span>

          </div>

        </div>

      )}


      {/* Unreliable tracking */}

      {!reliableTracking ? (

        <div className="flex items-start gap-3 rounded-xl border border-warning/30 bg-warning/10 p-4">

          <Scan

            size={20}

            className="shrink-0 text-warning"

          />


          <div>

            <h3 className="text-sm font-semibold text-warning">

              Tracking needs attention

            </h3>


            <p className="mt-1 text-sm text-muted">

              Make sure the body joints needed for
              this exercise are visible in the camera.

            </p>

          </div>

        </div>

      ) : confirmedIssues.length > 0 ? (

        <div className="rounded-xl border border-warning/30 bg-warning/10 p-4">


          <div className="flex items-center gap-2 text-warning">

            <TriangleAlert size={20} />

            <h3 className="font-semibold">

              Confirmed form observations

            </h3>

          </div>


          <ul className="mt-3 space-y-2 text-sm text-warning">

            {confirmedIssues.map((issue) => (

              <li key={issue}>

                • {formatFormIssue(issue)}

              </li>

            ))}

          </ul>

        </div>

      ) : (

        <div className="flex items-start gap-3 rounded-xl border border-success/30 bg-success/10 p-4">

          <CircleCheck

            size={20}

            className="shrink-0 text-success"

          />


          <div>

            <h3 className="text-sm font-semibold text-success">

              No confirmed form issues

            </h3>

            <p className="mt-1 text-sm text-muted">

              The current detection has not identified
              a confirmed form issue.

            </p>

          </div>

        </div>

      )}

    </section>

  )
}