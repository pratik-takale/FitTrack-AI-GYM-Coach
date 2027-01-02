import {
  useEffect,
  type PropsWithChildren,
} from 'react'

import {
  QueryClientProvider,
} from '@tanstack/react-query'

import {
  queryClient,
} from '../../lib/query-client'

import {
  authSession,
} from '../../features/auth/services/auth-session'


export function AppProviders({
  children,
}: PropsWithChildren) {

  useEffect(() => {

    const unsubscribe =
      authSession.subscribe()

    void authSession.initialize()

    return unsubscribe

  }, [])


  return (
    <QueryClientProvider client={queryClient}>

      {children}

    </QueryClientProvider>
  )
}