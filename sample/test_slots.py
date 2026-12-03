from datetime import date, datetime, time, timedelta

import pytest

from slots import Slot, generate_slots, next_free_slot

DAY = date(2026, 1, 5)  # a Monday, made-up clinic day


def at(h, m=0):
    return datetime.combine(DAY, time(h, m))


def labels(slots):
    return [s.label for s in slots]


# --- basic grid ---------------------------------------------------------------

def test_even_split():
    assert labels(generate_slots(DAY, time(9), time(10), 15)) == [
        "09:00-09:15", "09:15-09:30", "09:30-09:45", "09:45-10:00",
    ]


def test_partial_last_slot_is_dropped():
    assert labels(generate_slots(DAY, time(9), time(9, 50), 20)) == ["09:00-09:20", "09:20-09:40"]


def test_slot_longer_than_hours_gives_nothing():
    assert generate_slots(DAY, time(9), time(9, 10), 15) == []


def test_slots_are_on_the_given_day_and_sorted():
    slots = generate_slots(DAY, time(9), time(12), 30)
    assert all(s.start.date() == DAY for s in slots)
    assert slots == sorted(slots)
    assert all(s.end - s.start == timedelta(minutes=30) for s in slots)


def test_odd_start_time_is_respected():
    assert labels(generate_slots(DAY, time(9, 5), time(9, 45), 20)) == ["09:05-09:25", "09:25-09:45"]


# --- breaks -------------------------------------------------------------------

def test_lunch_break_is_skipped():
    slots = generate_slots(DAY, time(12), time(15), 30, breaks=[(time(13), time(14))])
    assert labels(slots) == ["12:00-12:30", "12:30-13:00", "14:00-14:30", "14:30-15:00"]


def test_slots_restart_when_an_off_grid_break_ends():
    slots = generate_slots(DAY, time(9), time(11), 30, breaks=[(time(9, 40), time(10, 5))])
    assert labels(slots) == ["09:00-09:30", "10:05-10:35"]  # 10:35-11:05 would overrun


def test_several_breaks_in_any_order():
    slots = generate_slots(
        DAY, time(9), time(12), 60,
        breaks=[(time(11), time(11, 15)), (time(9, 30), time(9, 45))],
    )
    assert labels(slots) == ["09:45-10:45"]


def test_overlapping_breaks_merge_naturally():
    slots = generate_slots(
        DAY, time(9), time(11), 30,
        breaks=[(time(9, 30), time(10, 15)), (time(10), time(10, 30))],
    )
    assert labels(slots) == ["09:00-09:30", "10:30-11:00"]


def test_break_outside_hours_changes_nothing():
    a = generate_slots(DAY, time(9), time(10), 30)
    b = generate_slots(DAY, time(9), time(10), 30, breaks=[(time(18), time(19))])
    assert a == b


def test_break_covering_the_whole_day():
    assert generate_slots(DAY, time(9), time(10), 15, breaks=[(time(8), time(11))]) == []


# --- bookings -----------------------------------------------------------------

def test_booked_slot_is_removed():
    slots = generate_slots(DAY, time(9), time(10), 15, booked=[(at(9, 15), at(9, 30))])
    assert labels(slots) == ["09:00-09:15", "09:30-09:45", "09:45-10:00"]


def test_touching_booking_does_not_block_neighbours():
    slots = generate_slots(DAY, time(9), time(9, 30), 15, booked=[(at(8, 45), at(9))])
    assert labels(slots) == ["09:00-09:15", "09:15-09:30"]


def test_long_booking_blocks_every_slot_it_overlaps():
    slots = generate_slots(DAY, time(9), time(10), 15, booked=[(at(9, 10), at(9, 35))])
    assert labels(slots) == ["09:45-10:00"]


def test_booking_with_a_different_length_still_counts():
    slots = generate_slots(DAY, time(9), time(10), 20, booked=[(at(9, 25), at(9, 30))])
    assert labels(slots) == ["09:00-09:20", "09:40-10:00"]


def test_bookings_can_be_a_generator():
    gen = ((at(9), at(9, 15)) for _ in range(1))
    assert labels(generate_slots(DAY, time(9), time(9, 30), 15, booked=gen)) == ["09:15-09:30"]


# --- lead time ----------------------------------------------------------------

def test_past_slots_are_hidden():
    slots = generate_slots(DAY, time(9), time(10), 15, now=at(9, 20))
    assert labels(slots) == ["09:30-09:45", "09:45-10:00"]


def test_lead_time_hides_slots_that_are_too_soon():
    slots = generate_slots(DAY, time(9), time(10), 15, now=at(9), lead_minutes=30)
    assert labels(slots) == ["09:30-09:45", "09:45-10:00"]


def test_slot_starting_exactly_at_the_cutoff_is_kept():
    slots = generate_slots(DAY, time(9), time(9, 30), 15, now=at(9, 15))
    assert labels(slots) == ["09:15-09:30"]


def test_now_on_an_earlier_day_hides_nothing():
    slots = generate_slots(DAY, time(9), time(10), 30, now=at(9) - timedelta(days=1))
    assert len(slots) == 2


# --- next free slot -----------------------------------------------------------

def test_next_free_slot_skips_days_off_and_full_days():
    days = [DAY + timedelta(days=i) for i in range(4)]

    def hours_for(d):
        return None if d.weekday() == 1 else (time(9), time(9, 30))  # Tuesday off

    full = [(at(9), at(9, 30))]
    slot = next_free_slot(days, hours_for, 15, booked=full)
    assert slot == Slot(datetime(2026, 1, 7, 9), datetime(2026, 1, 7, 9, 15))


def test_next_free_slot_none_when_nothing_free():
    assert next_free_slot([DAY], lambda d: None, 15) is None


# --- bad input ----------------------------------------------------------------

@pytest.mark.parametrize("minutes", [0, -15, 7.5, "15", True])
def test_bad_slot_length(minutes):
    with pytest.raises(ValueError):
        generate_slots(DAY, time(9), time(10), minutes)


@pytest.mark.parametrize("lead", [-1, 2.5, True])
def test_bad_lead_time(lead):
    with pytest.raises(ValueError):
        generate_slots(DAY, time(9), time(10), 15, now=at(9), lead_minutes=lead)


def test_hours_must_end_after_start():
    with pytest.raises(ValueError):
        generate_slots(DAY, time(10), time(9), 15)
    with pytest.raises(ValueError):
        generate_slots(DAY, time(9), time(9), 15)


def test_break_must_end_after_start():
    with pytest.raises(ValueError):
        generate_slots(DAY, time(9), time(12), 15, breaks=[(time(11), time(10))])


def test_booking_must_end_after_start():
    with pytest.raises(ValueError):
        generate_slots(DAY, time(9), time(12), 15, booked=[(at(10), at(9))])


def test_types_are_checked():
    with pytest.raises(TypeError):
        generate_slots(at(9), time(9), time(10), 15)
    with pytest.raises(TypeError):
        generate_slots(DAY, "09:00", time(10), 15)
    with pytest.raises(TypeError):
        generate_slots(DAY, time(9), time(10), 15, booked=[(time(9), time(10))])
