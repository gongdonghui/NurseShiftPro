from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_session
from app.core.security import create_access_token, create_refresh_token, decode_token
from app.models.models import PayRule, User
from app.schemas.auth import AnonymousLoginRequest, RefreshRequest, TokenPair
from app.schemas.user import UserRead

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/anonymous", response_model=TokenPair)
async def anonymous_login(
    payload: AnonymousLoginRequest, session: AsyncSession = Depends(get_current_session)
):
    user = User(display_name=payload.display_name, email=None)
    session.add(user)
    await session.flush()
    session.add(PayRule(user_id=user.id))
    await session.commit()
    await session.refresh(user)
    return TokenPair(
        access_token=create_access_token(str(user.id)),
        refresh_token=create_refresh_token(str(user.id)),
        user=UserRead.model_validate(user),
    )


@router.post("/refresh", response_model=TokenPair)
async def refresh_token(
    payload: RefreshRequest, session: AsyncSession = Depends(get_current_session)
):
    try:
        token_payload = decode_token(payload.refresh_token)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token") from exc
    user = await session.scalar(select(User).where(User.id == token_payload.sub))
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return TokenPair(
        access_token=create_access_token(str(user.id)),
        refresh_token=create_refresh_token(str(user.id)),
        user=UserRead.model_validate(user),
    )
