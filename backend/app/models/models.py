import enum
import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import (
    Boolean,
    DateTime,
    Enum,
    ForeignKey,
    Numeric,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    type_annotation_map = {dict[str, Any]: JSONB}


class ShiftType(str, enum.Enum):
    day = "day"
    night = "night"
    call_standby = "call_standby"


class SwapType(str, enum.Enum):
    swap = "swap"
    drop = "drop"


class SwapStatus(str, enum.Enum):
    open = "open"
    claimed = "claimed"
    confirmed = "confirmed"
    cancelled = "cancelled"


class GroupRole(str, enum.Enum):
    owner = "owner"
    member = "member"


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email: Mapped[str | None] = mapped_column(String, nullable=True, unique=True)
    display_name: Mapped[str] = mapped_column(String(50))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)

    pay_rule: Mapped["PayRule"] = relationship(back_populates="user", uselist=False)
    shifts: Mapped[list["ShiftEvent"]] = relationship(back_populates="user")


class PayRule(Base):
    __tablename__ = "pay_rules"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), unique=True)
    base_hourly_rate: Mapped[float] = mapped_column(Numeric(10, 2), default=0)
    night_differential: Mapped[float] = mapped_column(Numeric(10, 2), default=0)
    weekend_premium: Mapped[float] = mapped_column(Numeric(10, 2), default=0)
    holiday_multiplier: Mapped[float] = mapped_column(Numeric(4, 2), default=1.0)
    overtime_threshold_hours_per_week: Mapped[float] = mapped_column(Numeric(5, 2), default=40)
    overtime_multiplier: Mapped[float] = mapped_column(Numeric(4, 2), default=1.5)
    charge_differential: Mapped[float] = mapped_column(Numeric(10, 2), default=0)
    preceptor_differential: Mapped[float] = mapped_column(Numeric(10, 2), default=0)
    call_standby_rate: Mapped[float] = mapped_column(Numeric(10, 2), default=0)
    call_back_multiplier: Mapped[float] = mapped_column(Numeric(4, 2), default=1.5)
    break_deduct_minutes: Mapped[int] = mapped_column(default=30)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow
    )

    user: Mapped[User] = relationship(back_populates="pay_rule")


class ShiftEvent(Base):
    __tablename__ = "shift_events"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    shift_type: Mapped[ShiftType] = mapped_column(Enum(ShiftType))
    start_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    end_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    duration_hours: Mapped[float] = mapped_column(Numeric(5, 2))
    location_name: Mapped[str] = mapped_column(String(120))
    role_tags: Mapped[list[str]] = mapped_column(ARRAY(String))
    is_training: Mapped[bool] = mapped_column(Boolean, default=False)
    is_on_call: Mapped[bool] = mapped_column(Boolean, default=False)
    call_back_hours: Mapped[float | None] = mapped_column(Numeric(5, 2), nullable=True)
    break_minutes: Mapped[int] = mapped_column(default=30)
    notes: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow
    )

    user: Mapped[User] = relationship(back_populates="shifts")


class Group(Base):
    __tablename__ = "groups"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(120))
    invite_code: Mapped[str] = mapped_column(String(8), unique=True)
    owner_user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)

    members: Mapped[list["GroupMember"]] = relationship(back_populates="group")


class GroupMember(Base):
    __tablename__ = "group_members"

    group_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("groups.id"), primary_key=True)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), primary_key=True)
    role: Mapped[GroupRole] = mapped_column(Enum(GroupRole), default=GroupRole.member)
    joined_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)

    group: Mapped[Group] = relationship(back_populates="members")

    __table_args__ = (UniqueConstraint("group_id", "user_id", name="uq_group_member"),)


class SwapRequest(Base):
    __tablename__ = "swap_requests"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    group_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("groups.id"))
    requester_user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    type: Mapped[SwapType] = mapped_column(Enum(SwapType))
    status: Mapped[SwapStatus] = mapped_column(Enum(SwapStatus), default=SwapStatus.open)
    claimed_by_user_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    shift_event_snapshot: Mapped[dict[str, Any]] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow
    )


class Subscription(Base):
    __tablename__ = "subscriptions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), unique=True)
    product_id: Mapped[str] = mapped_column(String(40))
    status: Mapped[str] = mapped_column(String(20))
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    last_verified_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
