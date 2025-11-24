from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_session, get_current_user
from app.models.models import User
from app.schemas.subscription import SubscriptionRead, SubscriptionVerifyRequest
from app.services.subscriptions import SubscriptionService

router = APIRouter(prefix="/subscriptions", tags=["subscriptions"])


@router.post("/verify", response_model=SubscriptionRead)
async def verify_subscription(
    payload: SubscriptionVerifyRequest,
    session: AsyncSession = Depends(get_current_session),
    current_user: User = Depends(get_current_user),
):
    service = SubscriptionService(session)
    subscription = await service.verify_and_store(str(current_user.id), payload)
    return SubscriptionRead.model_validate(subscription)


@router.get("/me", response_model=SubscriptionRead | None)
async def subscription_me(
    session: AsyncSession = Depends(get_current_session),
    current_user: User = Depends(get_current_user),
):
    service = SubscriptionService(session)
    subscription = await service.get_subscription(str(current_user.id))
    if not subscription:
        raise HTTPException(status_code=404, detail="Subscription not found")
    return SubscriptionRead.model_validate(subscription)
