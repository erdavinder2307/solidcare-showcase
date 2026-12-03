# Appointment slot generator (sample module)

A small, dependency-free Python module that turns a doctor's working hours for one day into bookable slots.

- **Breaks** (lunch, rounds) split the day into segments; slots in each segment are counted from its start, so after
  a break the first slot begins when the break ends.
- **Only whole slots:** a slot that would run past the end of a segment is not offered.
- **Bookings of any length** remove every slot they overlap. Intervals are half-open, so a booking that ends at 10:15
  does not block the 10:15 slot.
- **Lead time:** pass `now` (and optionally `lead_minutes`) to hide slots that have started or are too soon.
- **Next free slot** across several days, skipping days off and full days.
- **Pure function:** no clock, no storage, no network. Bad input raises `ValueError` or `TypeError` with a clear message.

Written fresh for this showcase. It is not code from SolidCare.

## Use

```python
from datetime import date, datetime, time
from slots import generate_slots

day = date(2026, 1, 5)
free = generate_slots(
    day, time(10), time(13), 15,
    breaks=[(time(11, 30), time(11, 45))],
    booked=[(datetime(2026, 1, 5, 10, 15), datetime(2026, 1, 5, 10, 30))],
    now=datetime(2026, 1, 5, 9, 40),
    lead_minutes=15,
)
[s.label for s in free][:3]   # ['10:00-10:15', '10:30-10:45', '10:45-11:00']
```

## Test

From the repository root (Python 3.10+):

```bash
python -m pip install pytest
python -m pytest sample -q
```

## Files

| File | What it is |
|---|---|
| `slots.py` | The module: `Slot`, `generate_slots`, `next_free_slot` |
| `test_slots.py` | pytest tests: grid, breaks, bookings, lead time, multi-day search, bad input |
| `conftest.py` | Lets pytest import the module when run from the repository root |

## Not covered

Time zones and daylight-saving changes (all times are naive local times for one clinic day), recurring weekly
schedules, doctor leave, and how many patients fit in one slot. A real booking system must also guard against two
people booking the same slot at the same moment; that belongs in the database, not in this helper.
