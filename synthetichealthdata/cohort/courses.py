"""A child's short courses against each other: no medicine is taken in two courses at once.

A visit that would write a medicine the child is already taking continues it (issue 101). The
maintainer, 2026-12-11: "usually continue, if residual symptoms late in the course, consider
change". The GP's visits are written first (acute_visits.py), so a course the department or the
ward starts may meet one a GP's later visit wrote, whose note does not know of it: such a
department visit or ward stay is dropped (`restarted`), as one is that crosses a GP's note.

Pure functions; `cfg` is the whole of acute.toml.
"""

from __future__ import annotations

from collections.abc import Iterable
from datetime import date, timedelta
from typing import Any

from synthetichealthdata.cohort.acute import Illness
from synthetichealthdata.cohort.model import MedicationEntry


def taking(medications: Iterable[MedicationEntry], drug: str, day: date) -> MedicationEntry | None:
    """The course of `drug` running on `day`, if one is."""
    return next((m for m in medications if m.drug == drug and m.active_on(day)), None)


def to_be_written(later: Iterable[Illness], drug: str, day: date, cfg: dict[str, Any]) -> bool:
    """Whether the first visit of one of the illnesses `later`, not yet written, starts `drug` by
    `day` and the course still runs then: a review can fall after the next illness began."""
    for ill in later:
        if ill.treatment == drug and ill.day <= day:
            regimen = cfg["presentations"][ill.presentation]["treatments"][drug]
            if day < ill.day + timedelta(days=regimen["days"]):
                return True
    return False


def late_in(course: MedicationEntry, day: date, cfg: dict[str, Any]) -> bool:
    """Whether `day` is late in `course`: less than `late_days` days, or less than `late_share`
    of the course, left ([taking] in acute.toml), `day` itself counted. A course opened by the
    as-of date is judged by its drawn end; a medicine with no end is never late."""
    end = course.stopped or course.planned_end
    if end is None:
        return False
    words, left = cfg["taking"], (end - day).days
    share: float = words["late_share"] * (end - course.started).days
    return left < max(float(words["late_days"]), share)


def continued_lines(
    running: MedicationEntry, residual: bool, day: date, cfg: dict[str, Any]
) -> list[str]:
    """The plan lines of a visit on `day` that continues `running` ([taking] in acute.toml).
    `residual` is whether the visit is for the illness the course was written for: late in it,
    the plan considers a change."""
    words, since = cfg["taking"], running.started
    lines = [words["continue"].format(line=running.line, started=f"{since.day} {since:%B %Y}")]
    if residual and late_in(running, day, cfg):
        lines.append(words["late"].format(day=(day - since).days + 1, drug=running.drug))
    return lines


def restarted(course: MedicationEntry, medications: Iterable[MedicationEntry]) -> bool:
    """Whether one of `medications` starts the drug of `course` again while `course` runs."""
    return any(
        m.drug == course.drug and course.started < m.started < (course.stopped or date.max)
        for m in medications
    )
