import {

  Wifi,

  WifiOff,

  RefreshCw,

  CircleAlert,

} from 'lucide-react'

import type {

  SocketConnectionStatus,

} from '../types/websocket'


interface ConnectionStatusProps {

  status: SocketConnectionStatus

  error: string | null

  onConnect: () => void

  onDisconnect: () => void

}


export function ConnectionStatus({

  status,

  error,

  onConnect,

  onDisconnect,

}: ConnectionStatusProps) {

  const connected =
    status === 'connected'


  const connecting =

    status === 'connecting' ||

    status === 'authenticating' ||

    status === 'reconnecting'


  return (

    <section className="space-y-4 rounded-2xl border border-border bg-surface p-4">


      <div className="flex flex-wrap items-center justify-between gap-4">


        <div className="flex items-center gap-3">

          {connected ? (

            <Wifi
              size={22}
              className="text-success"
            />

          ) : connecting ? (

            <RefreshCw

              size={22}

              className="animate-spin text-primary"

            />

          ) : (

            <WifiOff

              size={22}

              className="text-muted"

            />

          )}


          <div>

            <h2 className="font-semibold">

              Workout server

            </h2>

            <p

              role="status"

              className={`text-sm capitalize ${

                connected

                  ? 'text-success'

                  : 'text-muted'

              }`}

            >

              {status}

            </p>

          </div>

        </div>


        {connected || connecting ? (

          <button

            type="button"

            onClick={onDisconnect}

            className="rounded-xl border border-border px-4 py-2 text-sm font-medium"

          >

            Disconnect

          </button>

        ) : (

          <button

            type="button"

            onClick={onConnect}

            className="rounded-xl bg-primary px-4 py-2 text-sm font-semibold text-background"

          >

            {status === 'error'

              ? 'Reconnect'

              : 'Connect server'}

          </button>

        )}

      </div>


      {error && (

        <div

          role="alert"

          className="flex items-start gap-3 rounded-xl bg-danger/10 p-3 text-sm text-danger"

        >

          <CircleAlert size={18} />

          <span>{error}</span>

        </div>

      )}

    </section>

  )
}