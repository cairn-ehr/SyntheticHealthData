"""What the tests of atrial fibrillation found by the GP share (issue 20): the cohort they look at,
an adult of it with the event forced to a day (`forced`), and readers of a record and a course.

The 9,000 adults are drawn once for all of the test files (`everyone`)."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import replace
from datetime import date, timedelta
from functools import cache
from typing import Any

import pytest

from synthetichealthdata.cohort import fibrillation_course
from synthetichealthdata.cohort.fibrillation import CONCEPT, Course, Hospital, Onset, Route
from synthetichealthdata.cohort.fibrillation_course import begins
from synthetichealthdata.cohort.model import Episode, PatientRecord, Result
from synthetichealthdata.cohort.physiology import Baseline
from synthetichealthdata.cohort.prevalence import calibration
from synthetichealthdata.cohort.rendering import Context
from synthetichealthdata.cohort.simulate import draw_patient
from synthetichealthdata.cohort.spec import CohortSpec, parameters

SPEC = CohortSpec(seed=4, patients=9000, child_share=0.0)
START = SPEC.as_of - timedelta(days=round(SPEC.history_years * 365.25))
CFG = parameters()["onset"][CONCEPT]

Drawn = list[tuple[PatientRecord, Course]]


@cache
def everyone() -> tuple[
    list[tuple[PatientRecord, Baseline]], list[str], list[int], set[tuple[str, str]]
]:
    """Every adult with a course; the ids of those without one who have a coagulation profile all
    the same; the index of every adult with atrial fibrillation, found or there before; and each
    (kind, fact) of the documents of those without a course."""
    found, strays, having, facts = [], [], [], set()
    for i in range(1, SPEC.patients + 1):
        record, usual = draw_patient(SPEC, i)
        if usual.fibrillation is not None:
            found.append((record, usual))
        elif any(p.code == "COAG" for e in record.episodes for p in e.panels):
            strays.append(record.person.id)
        if usual.fibrillation is None:
            facts |= {(d.kind, key) for d in record.documents for key in d.facts}
        if record.has(CONCEPT):
            having.append(i)
    return found, strays, having, facts


@cache
def drawn() -> Drawn:
    """Every adult whose atrial fibrillation the GP finds, with the course as it was played."""
    return [
        (r, b.fibrillation) for r, b in everyone()[0] if b.fibrillation and b.fibrillation.diagnosed
    ]


@cache
def forced_on_all() -> Drawn:
    """Every adult of SPEC with atrial fibrillation, the GP finding it on a day of the last three
    years but the first two months, with and without symptoms and at every rate: those who are
    diagnosed, with the course."""
    out = []
    for n, i in enumerate(everyone()[2]):
        with pytest.MonkeyPatch.context() as patch:
            draws = {
                "rate": 70 + n % 41,
                "symptom": (None, *CFG["symptoms"])[n % 5],
                "start": (n * 7 % 10) / 10,
            }
            record, _, course = forced(patch, i, before_end(3 + n * 37 % 1030), **draws)
        if course.diagnosed is not None:
            out.append((record, course))
    return out


def at(route: Route, **draws: Any) -> Hospital:
    """The hospital that finds it: not sent in by the GP, a rate of 80 on leaving, every uniform
    draw in the middle, an NSAID taken on and the diagnosis named, but for `draws`."""
    plain = Hospital(route, False, 80, 0.5, 0.5, 0.5, True, 0.5, True)
    return replace(plain, **draws)


def forced(
    monkeypatch: pytest.MonkeyPatch, index: int, due: date, seed: int = SPEC.seed, **draws: Any
) -> tuple[PatientRecord, Baseline, Course]:
    """The adult `index` of SPEC (or of another seed), who has atrial fibrillation, with the GP
    finding it on `due`: without symptoms, at a rate of 80 and with every other draw in the middle,
    but for `draws`."""
    onset = Onset(due, None, 80, 0.5, 0.5, (0.5, 0.5, 0.5, 0.5), 0.5)

    def stand_in(
        spec: CohortSpec,
        i: int,
        age: int,
        sex: str,
        place: float,
        years: float,
        end: date,
        born: date,
    ) -> tuple[Onset | None, float]:
        if i != index:
            return begins(spec, i, age, sex, place, years, end, born)
        return replace(onset, **draws), years

    monkeypatch.setattr(fibrillation_course, "begins", stand_in)
    record, usual = draw_patient(replace(SPEC, seed=seed), index)
    assert usual.fibrillation is not None, "this adult has no atrial fibrillation"
    found, who = usual.fibrillation.diagnosed, record.person
    assert found is None or min(who.age_on(found), who.recorded_age_on(found)) >= 18, (
        "`begins` finds nobody under 18"
    )
    return record, usual, usual.fibrillation


@cache
def hospital_on_all() -> Drawn:
    """Every adult of SPEC with atrial fibrillation who is 65 by then, a hospital finding it by the
    three routes in turn, at every rate and with every other draw spread: those whose visit or stay
    was over before the record ends, with the course."""
    routes: tuple[Route, ...] = ("emergency", "admission", "other admission")
    out = []
    for n, i in enumerate(everyone()[2]):
        route, due = routes[n % 3], before_end(4 + n * 37 % 1030)
        who = everyone_by_index(i).person
        if min(who.age_on(due), who.recorded_age_on(due)) < 65:
            continue
        sent = route != "other admission" and n % 4 == 1
        rate = (111 if sent else 65) + n * 7 % 80
        draws = {
            "rate": rate,
            "symptom": None if route == "other admission" else [*CFG["symptoms"]][n % 4],
            "start": (n * 7 % 10) / 10,
            "hospital": at(
                route, sent_in=sent, rate_out=min(rate, 60 + n * 11 % 51), length=n * 3 % 10 / 10,
                found=n * 7 % 9 / 9, starts=n % 7 / 7, keeps_nsaid=n % 5 > 0,
                visit=n * 3 % 8 / 8, named=n % 2 > 0,
            ),
        }  # fmt: skip
        with pytest.MonkeyPatch.context() as patch:
            record, _, course = forced(patch, i, due, **draws)
        if course.diagnosed is not None:
            out.append((record, course))
    return out


@cache
def everyone_by_index(index: int) -> PatientRecord:
    """The adult `index` of SPEC as drawn."""
    return draw_patient(SPEC, index)[0]


def common(monkeypatch: pytest.MonkeyPatch, shares: dict[str, float]) -> None:
    """Gives these shares of the adults each condition, whatever their age and sex."""
    for concept, share in shares.items():
        row = parameters()["conditions"][concept]
        monkeypatch.setitem(row, "prevalence", [share] * 4)
        if "prevalence_by_sex" in row:
            by_sex = {"male": [share] * 4, "female": [share] * 4}
            monkeypatch.setitem(row, "prevalence_by_sex", by_sex)
        monkeypatch.delitem(calibration(), concept, raising=False)


def before_end(days: int) -> date:
    """The day so many days before the end of the history."""
    return SPEC.as_of - timedelta(days=days)


def end_of(r: PatientRecord) -> date:
    return r.person.death_date or SPEC.as_of


def collection_on(r: PatientRecord, day: date) -> Episode:
    return next(e for e in r.episodes if e.collected.date() == day)


def panel_of(e: Episode, code: str) -> dict[str, Result]:
    return {x.analyte: x for p in e.panels if p.code == code for x in p.results}


def read_on(r: PatientRecord, day: date) -> dict[str, Result]:
    """The latest result of each test that a GP has on `day`: issued before it."""
    issued = tuple(e for e in r.episodes if e.issued.date() < day)
    return {k: v for k, (v, _) in Context(replace(r, episodes=issued), day).results().items()}


def days_of(c: Course) -> Iterator[date]:
    """Every day of the course."""
    yield from (v.day for v in c.visits)
    yield from (day for day, _, _ in c.collections)
    yield from (m.started for m in c.started)
    yield from (day for _, day in c.stopped)
    yield from (d for d in (c.diagnosed, c.echo, c.decision and c.decision.day) if d)
    yield from (c.kidney_every[:1] if c.kidney_every else ())


def anticoagulant_of(c: Course) -> Any:
    return next((m for m in c.started if m.drug_class == "anticoagulant"), None)
