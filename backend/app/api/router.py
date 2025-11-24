from fastapi import APIRouter

from app.api.routes import auth, groups, pay, payrules, shifts, subscriptions, ws

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(shifts.router)
api_router.include_router(payrules.router)
api_router.include_router(pay.router)
api_router.include_router(groups.router)
api_router.include_router(subscriptions.router)
api_router.include_router(ws.router)
