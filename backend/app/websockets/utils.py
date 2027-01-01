
from fastapi import WebSocket, WebSocketDisconnect


async def safe_close(
    websocket: WebSocket,
    code: int = 1000,
) -> None:

    try:

        await websocket.close(code=code)

    except (
        WebSocketDisconnect,
        RuntimeError,
        OSError,
    ):

        pass
