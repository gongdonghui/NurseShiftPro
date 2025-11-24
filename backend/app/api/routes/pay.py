from datetime import datetime

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_session, get_current_user
from app.models.models import PayRule, ShiftEvent, User
from app.schemas.pay import PaySummary
from app.services.pay_calculator import PayCalculator

router = APIRouter(prefix="/pay", tags=["pay"])


@router.get("/summary", response_model=PaySummary)
async def pay_summary(
    start: datetime,
    end: datetime,
    session: AsyncSession = Depends(get_current_session),
    current_user: User = Depends(get_current_user),
):
    pay_rule = await session.scalar(select(PayRule).where(PayRule.user_id == current_user.id))
    shifts = await session.scalars(
        select(ShiftEvent).where(
            ShiftEvent.user_id == current_user.id,
            ShiftEvent.start_at >= start,
            ShiftEvent.end_at <= end,
        )
    )
    calculator = PayCalculator(pay_rule)
    return PaySummary(**calculator.summarize(list(shifts)))
