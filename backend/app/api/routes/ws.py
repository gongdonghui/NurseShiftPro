from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect

from app.api.deps import get_current_user
from app.models.models import User
from app.services.realtime import swap_manager

router = APIRouter(tags=["realtime"])


@router.websocket("/groups/{group_id}/swaps/stream")
async def swaps_stream(websocket: WebSocket, group_id: str, user: User = Depends(get_current_user)):
    await swap_manager.connect(group_id, websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        swap_manager.disconnect(group_id, websocket)
