"""The HbA1c of a child with type 1 diabetes, where a laboratory reports it to the GP.

The hospital's diabetes team measures a child's HbA1c at each clinic visit, mostly at the point
of care: those results reach the GP in the clinic's letters, which are not drawn yet. A share
is collected by a laboratory and copied to the GP, and those are the reports drawn here
([hba1c] in child_conditions.toml). A child's HbA1c has no reference interval (analytes.py), so
no result is flagged. The research is in
"research_notes/Children, November 2026/paediatric_reports.md", section 3.
"""

from __future__ import annotations

import random
from datetime import date, datetime, time, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort.child_results import panel, result, years_old
from synthetichealthdata.cohort.model import Episode, Person
from synthetichealthdata.cohort.visits import _poisson
from synthetichealthdata.cohort.workdays import working_day

REASON = "diabetes review"
"""Why the blood was taken, as the Episode records it: an adult's diabetes review says the same."""


def ngsp(ifcc: float) -> float:
    """HbA1c in % (NGSP) from mmol/mol (IFCC), by the master equation, as physiology.py."""
    return 0.0915 * ifcc + 2.15


def hba1c_episodes(
    rng: random.Random,
    person: Person,
    diagnosed: date,
    start: date,
    as_of: date,
    zone: ZoneInfo,
    cfg: dict[str, Any],
) -> tuple[Episode, ...]:
    """The HbA1c reports a laboratory sends the GP of a child with type 1 diabetes `diagnosed`
    on that day, from the later of the diagnosis and `start` (the history's) to before `as_of`,
    oldest first. `cfg` is [hba1c] of child_conditions.toml.

    The number is a Poisson count at `per_year` x `to_gp`. Each level is the mean of the
    child's age then (`mean_by_age`), plus the child's own distance from it, drawn once
    (`between_sd`), plus that measurement's (`within_sd`), and never below `floor`. It is
    reported in both units, as an adult's is."""
    first = max(diagnosed, start)
    span = (as_of - first).days
    if span <= 0:
        return ()
    own = rng.gauss(0, cfg["between_sd"])
    count = _poisson(rng, cfg["per_year"] * cfg["to_gp"] * span / 365.25)
    days = sorted({working_day(first + timedelta(days=rng.randrange(span))) for _ in range(count)})
    out: list[Episode] = []
    for day in days:
        age = years_old(person.birth_date, day)
        mean = next(m for a, m in reversed(cfg["mean_by_age"]) if age >= a)
        ifcc = max(cfg["floor"], mean + own + rng.gauss(0, cfg["within_sd"]))
        at = time(rng.randint(7, 11), rng.choice((0, 15, 30, 45)))
        collected = datetime.combine(day, at, zone)
        issued = (collected + timedelta(hours=rng.uniform(4, 30))).replace(second=0, microsecond=0)
        if issued.date() >= as_of:
            continue  # not yet reported
        values = {"hba1c_ifcc": ifcc, "hba1c_ngsp": ngsp(ifcc)}
        results = tuple(
            result(key, values[key], person.sex, age) for key in ("hba1c_ngsp", "hba1c_ifcc")
        )
        out.append(
            Episode(
                id=f"{person.id}-H{len(out) + 1:03d}",
                collected=collected,
                issued=issued,
                panels=(panel("HBA1C", results),),
                reasons=(REASON,),
            )
        )
    return tuple(out)
