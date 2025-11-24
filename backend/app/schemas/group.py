from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.models import GroupRole, SwapStatus, SwapType


class GroupCreate(BaseModel):
    name: str


class GroupRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    invite_code: str


class GroupJoin(BaseModel):
    invite_code: str


class GroupMemberRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_id: str
    role: GroupRole
    joined_at: datetime


class SwapCreate(BaseModel):
    shift_event_snapshot: dict
    type: SwapType


class SwapRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    group_id: str
    requester_user_id: str
    claimed_by_user_id: str | None
    type: SwapType
    status: SwapStatus
    shift_event_snapshot: dict
    created_at: datetime
