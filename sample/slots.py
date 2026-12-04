"""Appointment slot generator.

A small, dependency-free helper that turns a doctor's working hours for one day
into bookable appointment slots.

Rules
-----
* Working hours are split into segments by any breaks (lunch, rounds).
* Each segment is cut into slots of ``slot_minutes``, counted from the start of
  that segment, so slots after a break begin when the break ends.
* A slot is only offered if it fits completely inside its segment.
* A slot that overlaps an existing booking is left out. Intervals are
  half-open: a booking 10:00-10:15 does not block the 10:15 slot.
* With ``now`` given, slots that start before ``now + lead_minutes`` are left
  out, so a patient cannot book a slot that has already started or is too soon.

Everything is a pure function of its inputs: no clock, no storage, no network.
Times are naive local times for a single clinic day.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from typing import Callable, Iterable, Optional, Sequence

__all__ = ["Slot", "generate_slots", "next_free_slot"]


@dataclass(frozen=True, order=True)
class Slot:
    """One bookable interval, ``start`` inclusive and ``end`` exclusive."""

    start: datetime
    end: datetime

    def overlaps(self, other_start: datetime, other_end: datetime) -> bool:
        return self.start < other_end and other_start < self.end

    @property
    def label(self) -> str:
        return f"{self.start:%H:%M}-{self.end:%H:%M}"


Interval = tuple[time, time]
Booking = tuple[datetime, datetime]


def _check_interval(start: time, end: time, what: str) -> None:
    if not isinstance(start, time) or not isinstance(end, time):
        raise TypeError(f"{what} must be datetime.time values")
    if start >= end:
        raise ValueError(f"{what} must end after it starts ({start} to {end})")


def _segments(day: date, start: time, end: time, breaks: Sequence[Interval]) -> list[Booking]:
    """Working hours minus breaks, as (start, end) datetimes in time order."""
    segments: list[Booking] = [(datetime.combine(day, start), datetime.combine(day, end))]
    for b_start, b_end in sorted(breaks):
        _check_interval(b_start, b_end, "a break")
        bs, be = datetime.combine(day, b_start), datetime.combine(day, b_end)
        cut: list[Booking] = []
        for s, e in segments:
            if be <= s or bs >= e:  # no overlap
                cut.append((s, e))
                continue
            if s < bs:
                cut.append((s, bs))
            if be < e:
                cut.append((be, e))
        segments = cut
    return segments


def generate_slots(
    day: date,
    start: time,
    end: time,
    slot_minutes: int,
    *,
    breaks: Sequence[Interval] = (),
    booked: Iterable[Booking] = (),
    now: datetime | None = None,
    lead_minutes: int = 0,
) -> list[Slot]:
    """Return the free slots for one doctor on one day, earliest first.

    >>> from datetime import date, time
    >>> [s.label for s in generate_slots(date(2026, 1, 5), time(9), time(10), 20)]
    ['09:00-09:20', '09:20-09:40', '09:40-10:00']
    """
    if not isinstance(day, date) or isinstance(day, datetime):
        raise TypeError("day must be a datetime.date")
    _check_interval(start, end, "working hours")
    if isinstance(slot_minutes, bool) or not isinstance(slot_minutes, int) or slot_minutes <= 0:
        raise ValueError("slot_minutes must be a positive whole number")
    if isinstance(lead_minutes, bool) or not isinstance(lead_minutes, int) or lead_minutes < 0:
        raise ValueError("lead_minutes must be zero or a positive whole number")

    bookings = list(booked)
    for b_start, b_end in bookings:
        if not isinstance(b_start, datetime) or not isinstance(b_end, datetime):
            raise TypeError("bookings must be (datetime, datetime) pairs")
        if b_start >= b_end:
            raise ValueError(f"a booking must end after it starts ({b_start} to {b_end})")

    earliest = None if now is None else now + timedelta(minutes=lead_minutes)
    step = timedelta(minutes=slot_minutes)

    slots: list[Slot] = []
    for seg_start, seg_end in _segments(day, start, end, breaks):
        current = seg_start
        while current + step <= seg_end:
            slot = Slot(current, current + step)
            current += step
            if earliest is not None and slot.start < earliest:
                continue
            if any(slot.overlaps(bs, be) for bs, be in bookings):
                continue
            slots.append(slot)
    return slots


def next_free_slot(
    days: Iterable[date],
    hours_for: Callable[[date], Optional[Interval]],
    slot_minutes: int,
    **kwargs,
) -> Slot | None:
    """First free slot across several days.

    ``hours_for(day)`` returns that day's (start, end) working hours, or None
    for a day off. Other keyword arguments go to :func:`generate_slots`.
    """
    for day in days:
        hours = hours_for(day)
        if hours is None:
            continue
        slots = generate_slots(day, hours[0], hours[1], slot_minutes, **kwargs)
        if slots:
            return slots[0]
    return None
