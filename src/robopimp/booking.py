"""Booking: calendar, buffers, weekly cap."""
from dataclasses import dataclass, field

WEEK = 7 * 24 * 3600


@dataclass
class Calendar:
    slots: list = field(default_factory=list)   # (start, end, client)

    def can_book(self, start: float, end: float, limits) -> bool:
        buf = limits.buffer_minutes * 60
        if any(s - buf < end and start < e + buf for s, e, _ in self.slots):
            return False
        week = [1 for s, _, _ in self.slots if abs(s - start) < WEEK]
        return len(week) < limits.max_per_week

    def book(self, start: float, end: float, client: str) -> None:
        self.slots.append((start, end, client))

    def export(self) -> list:
        return list(self.slots)
