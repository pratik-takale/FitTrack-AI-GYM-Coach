import {

  Bot,

  Volume2,

  VolumeX,

} from 'lucide-react'

import {
  useVoiceCoach,
} from '../hooks/useVoiceCoach'

import type {

  CoachFeedback,

} from '../../workout/websocket/server-message.schema'


interface CoachFeedbackPanelProps {

  feedback: CoachFeedback[]

  isStreaming: boolean

  isConnected: boolean

  pollingError: string | null

}


export function CoachFeedbackPanel({

  feedback,

  isStreaming,

  isConnected,

  pollingError,

}: CoachFeedbackPanelProps) {

  const {

    enabled,

    isSupported,

    error,

    enableVoice,

    disableVoice,

  } = useVoiceCoach(

    feedback,

    isStreaming,

    isConnected,

  )


  const latest = feedback[0]


  return (

    <section className="space-y-4 rounded-2xl border border-primary/30 bg-surface p-5">


      <div className="flex flex-wrap items-center justify-between gap-3">


        <div className="flex items-center gap-3">

          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-primary/10 text-primary">

            <Bot size={24} />

          </div>


          <div>

            <h2 className="font-semibold">

              Apna AI Coach

            </h2>

            <p className="text-xs text-muted">

              Real-time coaching feedback

            </p>

          </div>

        </div>


        <button

          type="button"

          disabled={!isSupported}

          onClick={

            enabled

              ? disableVoice

              : enableVoice

          }

          className="flex items-center gap-2 rounded-xl border border-border px-4 py-2 text-sm font-medium disabled:opacity-50"

        >

          {enabled ? (

            <Volume2

              size={18}

              className="text-primary"

            />

          ) : (

            <VolumeX size={18} />

          )}


          {enabled

            ? 'Voice on'

            : 'Voice off'}

        </button>

      </div>


      {/* Latest coaching message */}

      <div

        aria-live="polite"

        className="rounded-xl border border-border bg-background p-4"

      >

        <p className="leading-relaxed">

          {latest?.message ??

            'Start a workout set to receive coaching feedback.'}

        </p>


        {latest && (

          <div className="mt-3 flex flex-wrap gap-2">

            <span className="rounded-full bg-primary/10 px-3 py-1 text-xs text-primary">

              {latest.source === 'llm'

                ? 'AI generated'

                : 'Local coaching'}

            </span>


            <span className="rounded-full bg-surface-hover px-3 py-1 text-xs capitalize text-muted">

              {latest.event_type.replace(/_/g, ' ')}

            </span>

          </div>

        )}

      </div>


      {!isSupported && (

        <p className="text-xs text-muted">

          Voice is unavailable in this browser.
          Text feedback remains available.

        </p>

      )}


      {(pollingError || error) && (

        <p

          role="alert"

          className="text-sm text-warning"

        >

          {pollingError ?? error}

        </p>

      )}


      {/* Recent coaching feedback */}

      {feedback.length > 1 && (

        <div className="space-y-3">

          <h3 className="text-sm font-medium">

            Recent feedback

          </h3>


          <ul className="space-y-2">

            {feedback.slice(1, 4).map((item) => (

              <li

                key={item.event_id}

                className="rounded-xl border border-border p-3 text-sm text-muted"

              >

                {item.message}

              </li>

            ))}

          </ul>

        </div>

      )}

    </section>

  )
}