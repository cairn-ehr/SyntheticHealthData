"""Chronic kidney disease found by an albumin/creatinine ratio (ACR) that stays raised.

KDIGO (2024, doi:10.1016/j.kint.2023.10.018) calls an ACR of 3 mg/mmol or more kidney disease once
it has lasted three months, whatever the eGFR, and warns against taking one raised ratio for it
(practice points 1.1.3.1 and 1.1.3.2). `played` follows that: a GP repeats a first raised ratio at
about three months or leaves it to the next yearly one, a ratio below 3 starts the count again, and
two raised ones three months apart make the diagnosis. The rest is that of any kidney disease found
during a history (`kidney_diagnosis`), and the note names what may have caused it, but no cause.

Only an adult who had post-streptococcal glomerulonephritis as a child is followed so (ruled
2026-12-24): albuminuria with a normal eGFR in everyone else is a part of its own (issue 134).

As in `kidney_onset`, every collection is measured from a stream of its own day, so no step changes
an earlier result. shortcut: an adult who is also drawn to cross an eGFR of 60 has the course of
`kidney_onset` alone, which reads no ACR; join the two with issue 134.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date, datetime

from synthetichealthdata.cohort import apsgn_adult, kidney_failure
from synthetichealthdata.cohort.equations import kdigo_g
from synthetichealthdata.cohort.kidney_diagnosis import (
    CONCEPT,
    Course,
    Visit,
    added,
    diagnosed,
    free_day,
    span,
    visit_day,
)
from synthetichealthdata.cohort.model import Episode, PatientRecord
from synthetichealthdata.cohort.monitoring import _episodes
from synthetichealthdata.cohort.physiology import Baseline
from synthetichealthdata.cohort.rendering import Context
from synthetichealthdata.cohort.spec import parameters, stream
from synthetichealthdata.cohort.visits import REPEAT_UACR as REPEAT

ALBUMINURIA = "albuminuria"
"""The kind of the visit at which the diagnosis is made (`kidney_diagnosis.Visit`)."""


def followed(record: PatientRecord, baseline: Baseline) -> Baseline:
    """`baseline` with the course at its start, for a patient whose ratio is followed: one who had
    the illness as a child and has no kidney disease on record, now or later in the history."""
    if not record.has(apsgn_adult.CONCEPT) or record.has(CONCEPT) or baseline.kidney is not None:
        return baseline
    return replace(baseline, kidney=Course(None, parameters()["onset"][CONCEPT]))


def played(
    seed: int,
    record: PatientRecord,
    baseline: Baseline,
    history_start: date,
    end: date,
    egfr_now: float,
) -> tuple[PatientRecord, Baseline]:
    """The record with what the course brings before `end`, and the usual values with the course as
    far as it got: `kidney_onset.played`, for the ratio in place of the eGFR.

    The GP repeats as many first raised ratios as first low eGFRs ([onset.ckd] `by_the_handbook`
    and `one_repeat` together), a judgement: Li 2025 (doi:10.1136/bmjopen-2024-096730) counted 30.3%
    of first raised ratios repeated within 6 months, which waits for a ruling (issue 134).
    """
    course = baseline.kidney
    assert course is not None
    cfg, person = course.cfg, record.person
    limit = parameters()["monitoring"]["albuminuria_a2"]

    def measured(course: Course) -> tuple[Episode, ...]:
        return _episodes(seed, record, replace(baseline, kidney=course), history_start, end)

    def raised(episodes: tuple[Episode, ...]) -> list[tuple[datetime, bool]]:
        """Whether each ratio that counts is raised, oldest first: from 18 on, the age from which
        the check is asked for and the laboratory reports an eGFR to stage it by."""
        results = kidney_failure.usual_results(replace(record, episodes=episodes), "uacr")
        return [
            (at, value >= limit) for at, value in sorted(results) if person.age_on(at.date()) >= 18
        ]

    # Each first raised ratio is answered before the results after it are read.
    while True:
        episodes = measured(course)
        ratios = raised(episodes)
        starts = kidney_failure.run_starts(ratios)
        confirmed = kidney_failure.lasted(ratios, cfg["confirmed_after_days"])
        answered = course.responses[-1][0] if course.responses else date.min
        first = next((s for s in starts if s.date() > answered), None)
        if first is None or (confirmed is not None and first > confirmed):
            break
        rng = stream(seed, "albuminuria course", person.id, first.date().isoformat())
        repeats = rng.random() < cfg["by_the_handbook"] + cfg["one_repeat"]
        at_3_months = free_day(record, first.date() + span(rng.random(), cfg["second_repeat_days"]))
        answer = (first.date(), "repeat" if repeats else "none")
        course = replace(course, responses=(*course.responses, answer))
        if repeats:
            course = added(course, at_3_months, ("ACR", "EUC"), REPEAT)
    if confirmed is None:
        return record, replace(baseline, kidney=course)

    rng = stream(seed, "albuminuria course", person.id, "diagnosis")
    course = replace(course, confirmed=confirmed.date())
    on = next(e for e in episodes if e.collected == confirmed)
    day = visit_day(record, episodes, on, rng.random())
    if day >= end:
        return record, replace(baseline, kidney=course)
    began = max(s for s in starts if s <= confirmed)
    visit = Visit(
        day, ALBUMINURIA, tuple(at.date() for at, _ in ratios if began <= at <= confirmed)
    )
    # The latest eGFR: a ratio requested at a new diagnosis of diabetes comes without one.
    known = Context(replace(record, episodes=episodes), day)
    stage = kdigo_g((known.settled("egfr") or known.results()["egfr"][0]).value)
    return diagnosed(rng, record, baseline, course, episodes, visit, stage, end, egfr_now)
