from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_session, get_current_user
from app.models.models import PayRule, User
from app.schemas.pay import PayRulePayload, PayRuleRead

router = APIRouter(prefix="/payrules", tags=["payrules"])


@router.get("/me", response_model=PayRuleRead)
async def get_my_payrules(
    session: AsyncSession = Depends(get_current_session),
    current_user: User = Depends(get_current_user),
):
    pay_rule = await session.scalar(select(PayRule).where(PayRule.user_id == current_user.id))
    return PayRuleRead.model_validate(pay_rule)


@router.put("/me", response_model=PayRuleRead)
async def update_my_payrules(
    payload: PayRulePayload,
    session: AsyncSession = Depends(get_current_session),
    current_user: User = Depends(get_current_user),
):
    pay_rule = await session.scalar(select(PayRule).where(PayRule.user_id == current_user.id))
    for key, value in payload.model_dump().items():
        setattr(pay_rule, key, value)
    await session.commit()
    await session.refresh(pay_rule)
    return PayRuleRead.model_validate(pay_rule)
