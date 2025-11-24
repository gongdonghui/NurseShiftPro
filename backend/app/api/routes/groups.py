import secrets

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_session, get_current_user
from app.models.models import (
    Group,
    GroupMember,
    GroupRole,
    SwapRequest,
    SwapStatus,
    User,
)
from app.schemas.group import (
    GroupCreate,
    GroupJoin,
    GroupMemberRead,
    GroupRead,
    SwapCreate,
    SwapRead,
)
from app.services.realtime import swap_manager

router = APIRouter(prefix="/groups", tags=["groups"])


@router.post("/", response_model=GroupRead)
async def create_group(
    payload: GroupCreate,
    session: AsyncSession = Depends(get_current_session),
    current_user: User = Depends(get_current_user),
):
    invite_code = secrets.token_hex(4)
    group = Group(name=payload.name, owner_user_id=current_user.id, invite_code=invite_code)
    session.add(group)
    await session.flush()
    session.add(GroupMember(group_id=group.id, user_id=current_user.id, role=GroupRole.owner))
    await session.commit()
    await session.refresh(group)
    return GroupRead.model_validate(group)


@router.post("/join", response_model=GroupRead)
async def join_group(
    payload: GroupJoin,
    session: AsyncSession = Depends(get_current_session),
    current_user: User = Depends(get_current_user),
):
    group = await session.scalar(select(Group).where(Group.invite_code == payload.invite_code))
    if not group:
        raise HTTPException(status_code=404, detail="Invalid invite code")
    membership = await session.get(GroupMember, {"group_id": group.id, "user_id": current_user.id})
    if not membership:
        session.add(GroupMember(group_id=group.id, user_id=current_user.id, role=GroupRole.member))
        await session.commit()
    return GroupRead.model_validate(group)


@router.get("/me", response_model=list[GroupRead])
async def my_groups(
    session: AsyncSession = Depends(get_current_session),
    current_user: User = Depends(get_current_user),
):
    stmt = (
        select(Group)
        .join(GroupMember, GroupMember.group_id == Group.id)
        .where(GroupMember.user_id == current_user.id)
    )
    groups = await session.scalars(stmt)
    return [GroupRead.model_validate(group) for group in groups]


@router.get("/{group_id}/members", response_model=list[GroupMemberRead])
async def group_members(
    group_id: str,
    session: AsyncSession = Depends(get_current_session),
    current_user: User = Depends(get_current_user),
):
    members = await session.scalars(select(GroupMember).where(GroupMember.group_id == group_id))
    return [GroupMemberRead.model_validate(member) for member in members]


@router.post("/{group_id}/swaps", response_model=SwapRead)
async def create_swap(
    group_id: str,
    payload: SwapCreate,
    session: AsyncSession = Depends(get_current_session),
    current_user: User = Depends(get_current_user),
):
    swap = SwapRequest(
        group_id=group_id,
        requester_user_id=current_user.id,
        type=payload.type,
        shift_event_snapshot=payload.shift_event_snapshot,
    )
    session.add(swap)
    await session.commit()
    await session.refresh(swap)
    await swap_manager.publish(group_id, {"event": "swap_created", "swap_id": str(swap.id)})
    return SwapRead.model_validate(swap)


@router.post("/swaps/{swap_id}/claim", response_model=SwapRead)
async def claim_swap(
    swap_id: str,
    session: AsyncSession = Depends(get_current_session),
    current_user: User = Depends(get_current_user),
):
    swap = await session.get(SwapRequest, swap_id)
    if not swap or swap.status != SwapStatus.open:
        raise HTTPException(status_code=404, detail="Swap unavailable")
    swap.claimed_by_user_id = current_user.id
    swap.status = SwapStatus.claimed
    await session.commit()
    await session.refresh(swap)
    await swap_manager.publish(str(swap.group_id), {"event": "swap_claimed", "swap_id": swap_id})
    return SwapRead.model_validate(swap)


@router.post("/swaps/{swap_id}/confirm", response_model=SwapRead)
async def confirm_swap(
    swap_id: str,
    session: AsyncSession = Depends(get_current_session),
    current_user: User = Depends(get_current_user),
):
    swap = await session.get(SwapRequest, swap_id)
    if not swap or swap.requester_user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Swap not found")
    swap.status = SwapStatus.confirmed
    await session.commit()
    await swap_manager.publish(str(swap.group_id), {"event": "swap_confirmed", "swap_id": swap_id})
    return SwapRead.model_validate(swap)


@router.post("/swaps/{swap_id}/cancel", response_model=SwapRead)
async def cancel_swap(
    swap_id: str,
    session: AsyncSession = Depends(get_current_session),
    current_user: User = Depends(get_current_user),
):
    swap = await session.get(SwapRequest, swap_id)
    if not swap or swap.requester_user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Swap not found")
    swap.status = SwapStatus.cancelled
    await session.commit()
    await swap_manager.publish(str(swap.group_id), {"event": "swap_cancelled", "swap_id": swap_id})
    return SwapRead.model_validate(swap)


@router.get("/{group_id}/swaps", response_model=list[SwapRead])
async def list_swaps(
    group_id: str,
    status: SwapStatus | None = None,
    session: AsyncSession = Depends(get_current_session),
    current_user: User = Depends(get_current_user),
):
    stmt = select(SwapRequest).where(SwapRequest.group_id == group_id)
    if status:
        stmt = stmt.where(SwapRequest.status == status)
    swaps = await session.scalars(stmt)
    return [SwapRead.model_validate(swap) for swap in swaps]
