from collections import defaultdict
from datetime import datetime
from typing import Iterable

from app.models.models import PayRule, ShiftEvent


def is_weekend(dt: datetime) -> bool:
    return dt.weekday() >= 5


class PayCalculator:
    def __init__(self, rules: PayRule):
        self.rules = rules

    def calculate_shift_pay(self, shift: ShiftEvent, weekly_hours_prior: float) -> dict:
        hours = float(shift.duration_hours) - (shift.break_minutes / 60)
        base_rate = float(self.rules.base_hourly_rate)
        base_pay = hours * base_rate
        night_pay = float(self.rules.night_differential) * hours if shift.shift_type == shift.shift_type.night else 0
        weekend_pay = float(self.rules.weekend_premium) * hours if is_weekend(shift.start_at) else 0
        charge_pay = float(self.rules.charge_differential) * hours if "Charge" in shift.role_tags else 0
        preceptor_pay = float(self.rules.preceptor_differential) * hours if "Precept" in shift.role_tags else 0
        call_pay = (
            float(self.rules.call_standby_rate) * hours if shift.shift_type == shift.shift_type.call_standby else 0
        )
        callback_pay = base_rate * float(self.rules.call_back_multiplier) * float(shift.call_back_hours or 0)
        holiday_multiplier = float(self.rules.holiday_multiplier) if shift.is_on_call else 1.0
        subtotal = (
            base_pay
            + night_pay
            + weekend_pay
            + charge_pay
            + preceptor_pay
            + call_pay
            + callback_pay
        )
        subtotal *= holiday_multiplier
        overtime_hours = max(
            0,
            (weekly_hours_prior + hours) - float(self.rules.overtime_threshold_hours_per_week),
        )
        overtime_hours = min(overtime_hours, hours)
        overtime_pay = overtime_hours * base_rate * (float(self.rules.overtime_multiplier) - 1)
        total = subtotal + overtime_pay
        return {
            "shift_id": str(shift.id),
            "hours": round(hours, 2),
            "base_pay": round(base_pay, 2),
            "total_pay": round(total, 2),
            "overtime_hours": round(overtime_hours, 2),
        }

    def summarize(self, shifts: Iterable[ShiftEvent]) -> dict:
        weekly_hours = defaultdict(float)
        breakdown = []
        for shift in sorted(shifts, key=lambda s: s.start_at):
            week = shift.start_at.isocalendar()[1]
            data = self.calculate_shift_pay(shift, weekly_hours[week])
            weekly_hours[week] += data["hours"]
            breakdown.append(data)
        total_hours = sum(item["hours"] for item in breakdown)
        overtime_hours = sum(item["overtime_hours"] for item in breakdown)
        total_pay = sum(item["total_pay"] for item in breakdown)
        return {
            "total_hours": round(total_hours, 2),
            "total_pay": round(total_pay, 2),
            "overtime_hours": round(overtime_hours, 2),
            "per_shift_breakdown": breakdown,
        }
