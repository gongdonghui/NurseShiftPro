from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.models import ShiftType


class ShiftBase(BaseModel):
    shift_type: ShiftType
    start_at: datetime
    end_at: datetime
    duration_hours: float
    location_name: str
    role_tags: list[str] = []
    is_training: bool = False
    is_on_call: bool = False
    call_back_hours: float | None = None
    break_minutes: int = 30
    notes: str | None = None


class ShiftCreate(ShiftBase):
    pass


class ShiftUpdate(ShiftBase):
    pass


class ShiftRead(ShiftBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: str
    created_at: datetime
    updated_at: datetime
