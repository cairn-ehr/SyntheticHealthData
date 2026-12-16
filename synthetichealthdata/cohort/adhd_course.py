"""The paediatrician's course of a child with ADHD: the visits, the treatment after each, and the
days the GP files their letters.

A child diagnosed with ADHD is seen by one paediatrician. The assessment's letter is filed by the GP
on the diagnosis day. Where a medicine is started there, titration visits follow every few weeks,
each raising a stimulant one step until the child's settled step is reached (atomoxetine goes to its
target dose by weight at the first); the next visit confirms the dose and, where the GP writes the
scripts (`Treatment.reviewed`), hands them to the GP. Reviews follow, every 6 months while the
paediatrician writes the scripts and every 12 once the GP does, and a review may raise the dose as
the child grows. The letter of a stop visit is filed on the next working day on or after
`Treatment.stops` (or the visit's day, where that must come later to follow the visit before), and
no visit follows it: the first visit on or after the stop visit's day, or filed on or after
`Treatment.stops`, becomes the stop. A child given no medicine is assessed, then reviewed yearly. No
visit is drawn from the child's 18th birthday.

Pure: `adhd_course` reads [paediatrician] of child_letters.toml and the dose ladders (`steps`) of
child_conditions.toml, and draws from a stream of its own. Every draw is taken in a fixed order
whatever the as-of date, so that moving it changes how many visits are drawn and nothing else.
The design is docs/superpowers/specs/2026-12-07-adhd-paediatrician-letters-design.md.
"""

from __future__ import annotations

import random
from collections.abc import Collection
from dataclasses import dataclass, replace
from datetime import date, timedelta
from itertools import pairwise
from typing import Any

from synthetichealthdata.cohort.acute import MONTH_DAYS
from synthetichealthdata.cohort.child_conditions import Treatment
from synthetichealthdata.cohort.child_letters import clinic_day
from synthetichealthdata.cohort.growth import Growth, measure
from synthetichealthdata.cohort.model import Clinician, Person
from synthetichealthdata.cohort.rendering import _person
from synthetichealthdata.cohort.workdays import is_working_day, working_day


@dataclass(frozen=True)
class PaedVisit:
    """One visit to the paediatrician, and the treatment after it."""

    n: int
    """The visit's number, from 1, in order of day."""
    day: date
    """The day of the visit."""
    filed: date
    """The day the GP files the visit's letter: the day the medicine list changes."""
    kind: str
    """"assessment", "titration", "review" or "stop"."""
    medicine: str | None
    """The key of [medicines] taken after the visit; None for a child untreated or stopped."""
    step: int | None
    """The index into the medicine's `steps` after the visit; None with no medicine."""
    change: str | None
    """What the letter changes: "start", "increase", "stop", or None for no change."""
    dose_stated: bool
    """False only for a letter that starts a medicine without naming its dose. The course still
    records the lowest recommended starting dose, which the GP files: step 0, or for
    atomoxetine its starting capsule by weight."""
    scripts_by: str
    """Who writes the scripts after the visit: "paediatrician" or "gp". After a stop it keeps
    the value it had, though no scripts are written."""
    weight: float
    """The child's weight at the visit, in kg."""
    height: float
    """The child's height at the visit, in cm."""
    next_day: date | None
    """The day of the next visit; None after a stop, or where the next would fall on or after
    the child's 18th birthday."""
    filer: int
    """Who files the letter: an index into (the child's own GP, *the practice's other GPs)."""
    hour: int
    """The hour the paediatrician writes the letter. The GP's filing note has a time of its own
    (`FILED_EARLY` in adhd_letters.py)."""
    minute: int
    """The minute the paediatrician writes the letter."""


@dataclass(frozen=True)
class AdhdCourse:
    """A child's course with the paediatrician."""

    paediatrician: Clinician
    """The paediatrician who sees the child at every visit."""
    visits: tuple[PaedVisit, ...]
    """Every visit from the assessment up to and including the first on or after the as-of date
    (whose letter is not written, but whose day the letter before names)."""
    handover: date | None
    """The filing day from which the GP writes the scripts; None where the GP does not write the
    scripts by the last visit returned."""


def clinic_day_before(day: date, away: Collection[date] = ()) -> date:
    """`day`, or the last day before it on which a clinic runs (Monday to Friday, and not a fixed
    national holiday) and the child can come: not one of `away`. The backward twin of
    `clinic_day`."""
    while not is_working_day(day) or day.weekday() == 5 or day in away:
        day -= timedelta(days=1)
    return day


def atomoxetine_step(kg: float, dose: int, med: dict[str, Any]) -> int:
    """The step (capsule) of atomoxetine for a child of `kg`, where `med` is its [medicines]
    entry. `dose` 0 is the starting dose and 1 the target dose: up to `adult_kg`, `mg_per_kg` of
    the dose a kg; over it, `adult_mg` of the dose. The capsule nearest to that, never above
    `max_mg_per_kg` a kg nor `max_mg`; the smallest capsule where none is under that limit."""
    mg = med["adult_mg"][dose] if kg > med["adult_kg"] else med["mg_per_kg"][dose] * kg
    limit = min(med["max_mg_per_kg"] * kg, med["max_mg"])
    steps = med["steps"]
    allowed = [i for i, s in enumerate(steps) if s["mg"] <= limit] or [0]
    return min(allowed, key=lambda i: abs(steps[i]["mg"] - mg))


def ceiling_step(kg: float, med: dict[str, Any]) -> int:
    """The highest step of a stimulant for a child of `kg`, where `med` is its [medicines] entry:
    at most `max_mg_per_kg` a kg, the first step where none is. The top step is the adult dose, the
    ceiling of a dose by weight (the maintainer, 2026-12-08)."""
    limit = med["max_mg_per_kg"] * kg
    return max((i for i, s in enumerate(med["steps"]) if s["mg"] <= limit), default=0)


def _filer(rng: random.Random, gps: int, usual_gp: float) -> int:
    """Who files a letter: the child's own GP (0) with `usual_gp`, else another of the `gps`."""
    return 0 if gps == 1 or rng.random() < usual_gp else rng.randint(1, gps - 1)


def adhd_course(
    rng: random.Random,
    onset: date,
    plan: Treatment,
    person: Person,
    growth: Growth,
    gps: int,
    usual_gp: float,
    as_of: date,
    cfg: dict[str, Any],
    conditions: dict[str, Any],
    growth_cfg: dict[str, Any],
    away: Collection[date] = (),
) -> AdhdCourse:
    """The course of `person`, diagnosed with ADHD on `onset` (a day the GP is free) and given
    `plan`, as far as the first visit on or after `as_of`. `cfg` is [paediatrician] of
    child_letters.toml, `conditions` the whole of child_conditions.toml, `growth_cfg` [growth] of
    children.toml; `gps` is the number of the practice's GPs, of whom the child's own files a
    letter with `usual_gp`. No visit is on a day of `away` (`PatientRecord.kept_free`)."""
    paediatrician = _person(rng, cfg["clinic"].format(state=person.state))
    medicine = plan.medicine
    med = conditions["medicines"][medicine] if medicine else {}
    by_weight = "mg_per_kg" in med  # atomoxetine: dosed by weight, with no settled shares
    # A stimulant without its shares is a KeyError here, not a silent settle on the first step.
    shares = cfg["settled"][medicine] if medicine and not by_weight else []
    # The step the dose settles on; atomoxetine's is set by weight at its first titration visit.
    settled: int | None = rng.choices(range(len(shares)), weights=shares)[0] if shares else None
    dose_stated = rng.random() >= cfg["undosed"]
    stop_delay = rng.randint(*cfg["filed_days"])
    stop_day = None
    # A stop a day or two after the diagnosis puts this visit before the GP's note of the
    # diagnosis: "fine as is" (the maintainer, 2026-12-11; issue 80).
    if medicine and plan.stops:
        stop_day = clinic_day_before(plan.stops - timedelta(days=stop_delay), away)

    step: int | None = None
    scripts_by, titrating = "paediatrician", medicine is not None
    drawn: list[PaedVisit] = []
    while True:
        # Each visit takes the same draws in the same order, used or not.
        gap = rng.randint(*cfg["titration_days"])
        delay = rng.randint(*cfg["filed_days"])
        up = rng.random()
        months = float(
            cfg["review_months"][scripts_by] if medicine else cfg["untreated_review_months"]
        )
        if not drawn:
            kind, filed = "assessment", onset
            day = clinic_day_before(onset - timedelta(days=delay), away)
        else:
            last = drawn[-1].day
            wait = gap if titrating else round(months * MONTH_DAYS)
            # Never before the diagnosis, though a long stay moved the assessment well before it.
            day = clinic_day(max(last + timedelta(days=wait), onset), away)
            kind, filed = (
                ("titration" if titrating else "review"),
                working_day(day + timedelta(days=delay)),
            )
            if (
                stop_day is not None
                and plan.stops is not None
                and (day >= stop_day or filed >= plan.stops)
            ):
                # The stop takes the place of a visit on or after it, or whose letter would be
                # filed on or after the stop's, so that visits and filing days stay in order.
                # Only the assessment comes before the stop without both being before it.
                kind = "stop"
                day = stop_day if stop_day > last else clinic_day(last + timedelta(days=1), away)
                # A stop drawn on a Sunday or a holiday is filed on the next working day.
                filed = working_day(max(plan.stops, day))
            if person.age_on(day) >= 18:
                break
        size = measure(growth, person.sex, (day - person.born).days / MONTH_DAYS, rng, growth_cfg)
        filer = _filer(rng, gps, usual_gp)
        hour, minute = rng.randint(9, 16), rng.choice((0, 15, 30, 45))

        change: str | None = None
        if kind == "assessment" and medicine:
            change = "start"
            # The lowest recommended starting dose, whether or not the letter states it.
            step = atomoxetine_step(size["weight"], 0, med) if by_weight else 0
        elif kind == "titration":
            if settled is None:  # atomoxetine's first titration visit: the target dose
                settled = max(step or 0, atomoxetine_step(size["weight"], 1, med))
            # A stimulant stops short of its settled step at its ceiling for the child's weight.
            cap = settled if by_weight else min(settled, ceiling_step(size["weight"], med))
            if step is not None and step < cap:
                step, change = (settled if by_weight else step + 1), "increase"
            else:  # the dose has settled: this visit confirms it
                titrating = False
                if plan.reviewed:
                    scripts_by = "gp"
        elif kind == "review" and medicine and step is not None:
            top = len(med["steps"]) - 1
            if by_weight:  # never lowered: a measured weight a little down keeps the capsule
                target = max(step, atomoxetine_step(size["weight"], 1, med))
            else:
                most = min(top, ceiling_step(size["weight"], med))
                rise = up < cfg["growth_step"] * months / 12 and step < most
                target = step + 1 if rise else step
            if target != step:
                step, change = target, "increase"
        elif kind == "stop":
            medicine, step, change = None, None, "stop"

        drawn.append(
            PaedVisit(
                n=len(drawn) + 1,
                day=day,
                filed=filed,
                kind=kind,
                medicine=medicine,
                step=step,
                change=change,
                dose_stated=dose_stated or change != "start",
                scripts_by=scripts_by,
                weight=size["weight"],
                height=size["height"],
                next_day=None,
                filer=filer,
                hour=hour,
                minute=minute,
            )
        )
        # Stop after a stop, or once the visit after the first on or after `as_of` is drawn.
        if kind == "stop" or (len(drawn) > 1 and drawn[-2].day >= as_of):
            break

    visits = [replace(v, next_day=w.day) for v, w in pairwise(drawn)]
    visits.append(drawn[-1])
    past = next((i for i, v in enumerate(visits) if v.day >= as_of), len(visits) - 1)
    visits = visits[: past + 1]
    handover = next((v.filed for v in visits if v.scripts_by == "gp"), None)
    return AdhdCourse(paediatrician, tuple(visits), handover)
