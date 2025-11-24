from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "20240601_0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("email", sa.String(), unique=True, nullable=True),
        sa.Column("display_name", sa.String(length=50), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()")),
    )
    op.create_table(
        "pay_rules",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), unique=True),
        sa.Column("base_hourly_rate", sa.Numeric(10, 2), nullable=False, server_default="0"),
        sa.Column("night_differential", sa.Numeric(10, 2), nullable=False, server_default="0"),
        sa.Column("weekend_premium", sa.Numeric(10, 2), nullable=False, server_default="0"),
        sa.Column("holiday_multiplier", sa.Numeric(4, 2), nullable=False, server_default="1"),
        sa.Column(
            "overtime_threshold_hours_per_week",
            sa.Numeric(5, 2),
            nullable=False,
            server_default="40",
        ),
        sa.Column("overtime_multiplier", sa.Numeric(4, 2), nullable=False, server_default="1.5"),
        sa.Column("charge_differential", sa.Numeric(10, 2), nullable=False, server_default="0"),
        sa.Column("preceptor_differential", sa.Numeric(10, 2), nullable=False, server_default="0"),
        sa.Column("call_standby_rate", sa.Numeric(10, 2), nullable=False, server_default="0"),
        sa.Column("call_back_multiplier", sa.Numeric(4, 2), nullable=False, server_default="1.5"),
        sa.Column("break_deduct_minutes", sa.Integer(), nullable=False, server_default="30"),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()")),
    )
    op.create_table(
        "shift_events",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id")),
        sa.Column("shift_type", sa.Enum("day", "night", "call_standby", name="shifttype")),
        sa.Column("start_at", sa.DateTime(timezone=True)),
        sa.Column("end_at", sa.DateTime(timezone=True)),
        sa.Column("duration_hours", sa.Numeric(5, 2)),
        sa.Column("location_name", sa.String(120)),
        sa.Column("role_tags", postgresql.ARRAY(sa.String)),
        sa.Column("is_training", sa.Boolean(), server_default="false"),
        sa.Column("is_on_call", sa.Boolean(), server_default="false"),
        sa.Column("call_back_hours", sa.Numeric(5, 2)),
        sa.Column("break_minutes", sa.Integer(), server_default="30"),
        sa.Column("notes", sa.Text()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()")),
    )
    op.create_table(
        "groups",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(120)),
        sa.Column("invite_code", sa.String(8), unique=True),
        sa.Column("owner_user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()")),
    )
    op.create_table(
        "group_members",
        sa.Column("group_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("groups.id"), primary_key=True),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), primary_key=True),
        sa.Column("role", sa.Enum("owner", "member", name="grouprole")),
        sa.Column("joined_at", sa.DateTime(timezone=True), server_default=sa.text("now()")),
    )
    op.create_table(
        "swap_requests",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("group_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("groups.id")),
        sa.Column("requester_user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id")),
        sa.Column("type", sa.Enum("swap", "drop", name="swaptype")),
        sa.Column("status", sa.Enum("open", "claimed", "confirmed", "cancelled", name="swapstatus")),
        sa.Column("claimed_by_user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id")),
        sa.Column("shift_event_snapshot", postgresql.JSONB()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()")),
    )
    op.create_table(
        "subscriptions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), unique=True),
        sa.Column("product_id", sa.String(40)),
        sa.Column("status", sa.String(20)),
        sa.Column("expires_at", sa.DateTime(timezone=True)),
        sa.Column("last_verified_at", sa.DateTime(timezone=True), server_default=sa.text("now()")),
    )


def downgrade() -> None:
    op.drop_table("subscriptions")
    op.drop_table("swap_requests")
    op.drop_table("group_members")
    op.drop_table("groups")
    op.drop_table("shift_events")
    op.drop_table("pay_rules")
    op.drop_table("users")
    op.execute("DROP TYPE shifttype")
    op.execute("DROP TYPE swaptype")
    op.execute("DROP TYPE swapstatus")
    op.execute("DROP TYPE grouprole")
