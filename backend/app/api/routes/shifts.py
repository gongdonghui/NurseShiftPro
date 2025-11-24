from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_session, get_current_user
from app.models.models import ShiftEvent, User
from app.schemas.shift import ShiftCreate, ShiftRead, ShiftUpdate

router = APIRouter(prefix="/shifts", tags=["shifts"])


@router.get("/", response_model=list[ShiftRead])
async def list_shifts(
    from_: str,
    to: str,
    session: AsyncSession = Depends(get_current_session),
    current_user: User = Depends(get_current_user),
):
    stmt = select(ShiftEvent).where(
        ShiftEvent.user_id == current_user.id,
        ShiftEvent.start_at >= from_,
        ShiftEvent.end_at <= to,
    )
    rows = await session.scalars(stmt)
    return [ShiftRead.model_validate(row) for row in rows]


@router.post("/", response_model=ShiftRead)
async def create_shift(
    payload: ShiftCreate,
    session: AsyncSession = Depends(get_current_session),
    current_user: User = Depends(get_current_user),
):
    shift = ShiftEvent(user_id=current_user.id, **payload.model_dump())
    session.add(shift)
    await session.commit()
    await session.refresh(shift)
    return ShiftRead.model_validate(shift)


@router.put("/{shift_id}", response_model=ShiftRead)
async def update_shift(
    shift_id: str,
    payload: ShiftUpdate,
    session: AsyncSession = Depends(get_current_session),
    current_user: User = Depends(get_current_user),
):
    shift = await session.get(ShiftEvent, shift_id)
    if not shift or shift.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Shift not found")
    for key, value in payload.model_dump().items():
        setattr(shift, key, value)
    await session.commit()
    await session.refresh(shift)
    return ShiftRead.model_validate(shift)


@router.delete("/{shift_id}")
async def delete_shift(
    shift_id: str,
    session: AsyncSession = Depends(get_current_session),
    current_user: User = Depends(get_current_user),
):
    shift = await session.get(ShiftEvent, shift_id)
    if not shift or shift.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Shift not found")
    await session.delete(shift)
    await session.commit()
    return {"status": "deleted"}
