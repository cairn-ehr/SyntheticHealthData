"""Days on which outpatient care happens: collections, consultations, imaging.

A routine collection or a GP review dated Christmas Day or a Sunday reads as an error in a
demonstration. Sundays and the fixed-date national public holidays move to the next working
day. Saturdays stay: Australian collection centres and many practices open on Saturday
morning. Easter, state holidays and substitute days are not modelled.
"""

from __future__ import annotations

from collections.abc import Collection
from datetime import date, timedelta

FIXED_HOLIDAYS = frozenset({(1, 1), (1, 26), (4, 25), (12, 25), (12, 26)})
"""New Year's Day, Australia Day, Anzac Day, Christmas Day and Boxing Day, as (month, day)."""


def is_working_day(day: date) -> bool:
    return day.weekday() != 6 and (day.month, day.day) not in FIXED_HOLIDAYS


def working_day(day: date, away: Collection[date] = ()) -> date:
    """`day`, or the next day that is neither a Sunday nor a fixed national holiday, nor one of
    `away`, the days the patient cannot come (`PatientRecord.kept_free`)."""
    while not is_working_day(day) or day in away:
        day += timedelta(days=1)
    return day
