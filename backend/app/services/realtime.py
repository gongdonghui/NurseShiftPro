from collections import defaultdict
from typing import DefaultDict, Set

from fastapi import WebSocket


class SwapConnectionManager:
    def __init__(self) -> None:
        self._connections: DefaultDict[str, Set[WebSocket]] = defaultdict(set)

    async def connect(self, group_id: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self._connections[group_id].add(websocket)

    def disconnect(self, group_id: str, websocket: WebSocket) -> None:
        self._connections[group_id].discard(websocket)

    async def publish(self, group_id: str, payload: dict) -> None:
        leftover: list[WebSocket] = []
        for ws in list(self._connections[group_id]):
            try:
                await ws.send_json(payload)
            except Exception:  # pragma: no cover - cleanup only
                leftover.append(ws)
        for ws in leftover:
            self.disconnect(group_id, ws)


swap_manager = SwapConnectionManager()
