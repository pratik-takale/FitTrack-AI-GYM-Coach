import {

  useCallback,

  useEffect,

  useRef,

  useState,

} from 'react'

import type {

  CoachFeedback,

} from '../../workout/websocket/server-message.schema'


export function useVoiceCoach(

  feedback: CoachFeedback[],

  isStreaming: boolean,

  isConnected: boolean,

) {

  const [enabled, setEnabled] =

    useState(false)


  const [error, setError] =

    useState<string | null>(null)


  const spokenEvents =

    useRef(new Set<string>())


  const isSupported =

    typeof window !== 'undefined' &&

    'speechSynthesis' in window &&

    'SpeechSynthesisUtterance' in window


  const speak = useCallback((

    text: string,

    priority = false,

  ) => {

    if (!isSupported || !text.trim()) {

      return

    }


    const synthesis =
      window.speechSynthesis


    // Do not queue overlapping normal feedback.

    if (synthesis.speaking && !priority) {

      return

    }


    if (priority) {

      synthesis.cancel()

    }


    const utterance =
      new SpeechSynthesisUtterance(text)


    utterance.lang = 'en-IN'

    utterance.rate = 1

    utterance.pitch = 1

    utterance.volume = 1


    const voices = synthesis.getVoices()


    const voice =

      voices.find(

        (item) =>

          item.localService &&

          item.lang === 'en-IN',

      ) ??

      voices.find(

        (item) =>

          item.localService &&

          item.lang.startsWith('en'),

      )


    if (voice) {

      utterance.voice = voice

    }


    utterance.onerror = (event) => {

      if (

        event.error !== 'canceled' &&

        event.error !== 'interrupted'

      ) {

        setError(

          'Voice playback is unavailable on this device.',

        )

      }

    }


    synthesis.speak(utterance)

  }, [isSupported])


  function enableVoice() {

    if (!isSupported) {

      setError(

        'Speech synthesis is not supported by this browser.',

      )

      return

    }


    // Do not replay earlier coaching messages.

    feedback.forEach((item) => {

      spokenEvents.current.add(item.event_id)

    })


    setError(null)

    setEnabled(true)


    // Trigger playback directly from the user gesture.

    speak(

      'Voice coaching enabled.',

      true,

    )

  }


  function disableVoice() {

    setEnabled(false)


    if (isSupported) {

      window.speechSynthesis.cancel()

    }

  }


  useEffect(() => {

    const newFeedback = feedback.filter(

      (item) =>

        !spokenEvents.current.has(item.event_id),

    )


    newFeedback.forEach((item) => {

      spokenEvents.current.add(item.event_id)

    })


    if (

      !enabled ||

      !isConnected ||

      newFeedback.length === 0

    ) {

      return

    }


    const eligible = newFeedback.filter((item) => {

      if (

        item.event_type === 'form_issue' ||

        item.event_type === 'no_pose_detected'

      ) {

        return isStreaming

      }


      return true

    })


    // Give completion messages higher priority.

    const selected =

      eligible.find(

        (item) =>

          item.event_type === 'workout_completed',

      ) ??

      eligible.find(

        (item) =>

          item.event_type === 'set_completed',

      ) ??

      eligible[0]


    if (!selected) {

      return

    }


    const priority =

      selected.event_type === 'workout_completed' ||

      selected.event_type === 'set_completed'


    speak(

      selected.message,

      priority,

    )

  }, [

    feedback,

    enabled,

    isStreaming,

    isConnected,

    speak,

  ])


  useEffect(() => {

    if (!isConnected && isSupported) {

      window.speechSynthesis.cancel()

    }

  }, [

    isConnected,

    isSupported,

  ])


  useEffect(() => {

    return () => {

      if (isSupported) {

        window.speechSynthesis.cancel()

      }

    }

  }, [isSupported])


  return {

    enabled,

    isSupported,

    error,

    enableVoice,

    disableVoice,

  }
}