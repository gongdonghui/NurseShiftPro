from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.models import Subscription
from app.schemas.subscription import SubscriptionVerifyRequest


class SubscriptionService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def verify_and_store(self, user_id: str, payload: SubscriptionVerifyRequest) -> Subscription:
        # TODO: integrate App Store Server API verification
        expires_at = datetime.now(timezone.utc) + timedelta(days=30)
        subscription = await self.session.scalar(
            select(Subscription).where(Subscription.user_id == user_id)
        )
        if subscription:
            subscription.product_id = payload.product_id
            subscription.status = "active"
            subscription.expires_at = expires_at
            subscription.last_verified_at = datetime.now(timezone.utc)
        else:
            subscription = Subscription(
                user_id=user_id,
                product_id=payload.product_id,
                status="active",
                expires_at=expires_at,
            )
            self.session.add(subscription)
        await self.session.commit()
        await self.session.refresh(subscription)
        return subscription

    async def get_subscription(self, user_id: str) -> Subscription | None:
        return await self.session.scalar(select(Subscription).where(Subscription.user_id == user_id))
