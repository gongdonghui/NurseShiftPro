from datetime import datetime

from pydantic import BaseModel, ConfigDict


class PayRulePayload(BaseModel):
    base_hourly_rate: float = 0
    night_differential: float = 0
    weekend_premium: float = 0
    holiday_multiplier: float = 1.0
    overtime_threshold_hours_per_week: float = 40
    overtime_multiplier: float = 1.5
    charge_differential: float = 0
    preceptor_differential: float = 0
    call_standby_rate: float = 0
    call_back_multiplier: float = 1.5
    break_deduct_minutes: int = 30


class PayRuleRead(PayRulePayload):
    model_config = ConfigDict(from_attributes=True)

    id: str
    updated_at: datetime


class PaySummary(BaseModel):
    total_hours: float
    total_pay: float
    overtime_hours: float
    per_shift_breakdown: list[dict]
