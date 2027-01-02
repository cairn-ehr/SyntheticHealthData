"""The course of atrial fibrillation that is found during an adult's history (issue 20), by the GP
or by a hospital.

`begins` says, for an adult who has atrial fibrillation on the as-of date, whether the GP found it
during the history, and if not when it began; `draw` takes every draw of the event. `played` then
plays the course on the patient's record, step by step, each reading the results so far: the ECG and
a medicine for the rate, the tests, the echocardiogram's day, the visit that decides about an
anticoagulant, the pain management review after an NSAID it stops, what is repeated, and another
anticoagulant where the kidneys no longer allow the first. Where a hospital finds it, its part comes
first (fibrillation_stay.py), and the GP goes on from the visit after it. `beside` plays it together
with the courses of diabetes and kidney disease found in the same history.

As for those two (adult_onset.py, kidney_onset.py), every collection of such a patient is measured
from a stream of its own day, so a later step never changes an earlier result. The rules are in
`fibrillation`, the values in cohort.toml, `[onset.atrial_fibrillation]`, and the rulings in
docs/superpowers/specs/2026-12-28-adult-onset-atrial-fibrillation-design.md.
"""

from __future__ import annotations

import math
import random
from collections.abc import Callable
from dataclasses import replace
from datetime import date, timedelta
from statistics import NormalDist
from typing import Any

from synthetichealthdata.cohort import onset_age
from synthetichealthdata.cohort.child_results import Z_QUARTILE
from synthetichealthdata.cohort.fibrillation import (
    CONCEPT,
    NEW,
    Course,
    Onset,
    Visit,
    applied,
    nsaid_stopped,
    rate_control,
    stopped,
)
from synthetichealthdata.cohort.fibrillation_decision import (
    BEFORE_AN_ANTICOAGULANT,
    TESTS,
    decided,
    owed,
    prescribed,
    read,
)
from synthetichealthdata.cohort.fibrillation_stay import (
    kidneys_settled,
    nsaid_taken_on,
    seen_after,
    stay_of,
    tested,
    treated,
)
from synthetichealthdata.cohort.kidney_diagnosis import free_day, pain_review, span
from synthetichealthdata.cohort.kidney_onset import ROUNDS
from synthetichealthdata.cohort.medicines import min_egfr
from synthetichealthdata.cohort.model import (
    ConditionEntry,
    Episode,
    PatientRecord,
    _years_between,
)
from synthetichealthdata.cohort.monitoring import _episodes
from synthetichealthdata.cohort.physiology import Baseline
from synthetichealthdata.cohort.rendering import unsettled
from synthetichealthdata.cohort.repeats import kidney_disease, sorted_out
from synthetichealthdata.cohort.spec import CohortSpec, _pick, parameters, stream

REPEAT = "repeat of an abnormal result"
"""The reason of the collection that repeats a panel with a clear abnormality (repeats.py)."""

Played = tuple[PatientRecord, Baseline]


def begins(
    spec: CohortSpec,
    index: int,
    age: int,
    sex: str,
    place: float,
    years_before: float,
    end: date,
    born: date,
) -> tuple[Onset | None, float]:
    """The event of a patient whom the GP diagnoses during the history, or None; and how many years
    before the as-of date the condition began where it is None.

    `place`, between 0 and 1, is where the draw already taken for the condition's onset fell, so no
    draw is added; `years_before` is the onset that draw gives without this function, and stays
    where the curve of the age at onset has no part before the history (a patient of 18 to 21).
    `end` is the last day of the record, and `born` the day of birth: the recorded one where that
    is later, as the laboratory reports no eGFR to one recorded as under 18. shortcut: a remote
    practice's patients have the city's rates; merge their own once `remote.toml` has any.
    """
    cfg = parameters()["onset"][CONCEPT]
    longest = int(min(25, max(1, age - 18)))
    w = onset_age.weights(cfg, cfg["excess_deaths"], sex, age, longest)
    gone = (spec.as_of - end).days / 365.25  # the years since a patient died
    inside = onset_age.share(w, gone, spec.history_years)
    before = onset_age.share(w, spec.history_years, longest)
    gp = inside / (inside + before) * cfg["gp_share"] if inside else 0.0
    if place < gp:
        quantile = place / gp
        ago = onset_age.years_ago(w, gone, spec.history_years, quantile)
        day = min(spec.as_of - timedelta(days=round(ago * 365.25)), end - timedelta(days=1))
        event = draw(stream(spec.seed, "fibrillation onset", index), day, cfg)
        # Under 65 on the day and with a symptom, a cardiologist sees the patient: a later step of
        # the design. Until then it began before the history (call 2 of the plan). So did one of a
        # day under 18 (call 11 of the plan): the course is an adult's.
        if _years_between(born, day) >= (18 if event.symptom is None else 65):
            return event, years_before
    else:
        quantile = (place - gp) / (1 - gp)
    if before == 0:
        return None, years_before
    return None, onset_age.years_ago(w, spec.history_years, longest, quantile)


def draw(rng: random.Random, due: date, cfg: dict[str, Any]) -> Onset:
    """The event of a diagnosis on `due`: ten draws, whatever the patient.

    The rate at the ECG is read off the log-normal curve with the quartiles of its kind, at one
    uniform point of the part at or under `rate_at_most`: a faster one goes to hospital, so the
    curve is cut there, and nobody is moved to the limit.
    """
    none, which, rate, start, drug = (rng.random() for _ in range(5))
    symptom = None if none < cfg["without_symptoms"] else _pick(which, cfg["symptoms"])
    median, low, high = cfg["rate_with_symptoms" if symptom else "rate_without_symptoms"]
    curve = NormalDist(math.log(median), math.log(high / low) / (2 * Z_QUARTILE))
    # 1 less the draw, which may be 0: the curve has no point there.
    point = (1 - rate) * curve.cdf(math.log(cfg["rate_at_most"]))
    return Onset(
        due=due,
        symptom=symptom,
        rate=round(math.exp(curve.inv_cdf(point))),
        start=start,
        drug=drug,
        days=(rng.random(), rng.random(), rng.random(), rng.random()),
        uncoded=rng.random(),
    )


def played(
    seed: int,
    onset: Onset,
    record: PatientRecord,
    usual: Baseline,
    history_start: date,
    end: date,
    egfr_now: float,
) -> Played:
    """The record with what the course of `onset` brings before `end`, and the usual values with
    the course as far as it got: the same shape as `kidney_onset.played`.

    `egfr_now` is the kidney function at the end of the history, which the medicine for the rate
    and the paracetamol must allow; the anticoagulant goes by the kidneys of its day. `usual` may
    hold a course already (`beside`): this one starts anew whatever it is.
    """
    cfg = parameters()["onset"][CONCEPT]
    # Every draw is taken here, whatever comes of it, and a stream each for what may take more.
    rng = stream(seed, "fibrillation course", record.person.id)
    for_rate, for_pressure = random.Random(rng.random()), random.Random(rng.random())
    strength, coded = rng.random(), rng.random()
    # For the pain management review: last, so that the draws above are as they were without it.
    wait, for_paracetamol = rng.random(), random.Random(rng.random())

    def reached(course: Course) -> Played:
        return applied(record, course), replace(usual, fibrillation=course)

    def measured(course: Course, until: date = end) -> tuple[Episode, ...]:
        return _episodes(seed, *reached(course), history_start, until)

    # The days of the visits of the courses of diabetes and kidney disease beside this one: no
    # visit about results is on one of them.
    beside_it = {v.day for c in (usual.diabetes, usual.kidney) if c is not None for v in c.visits}

    course, hospital = Course(onset, cfg), onset.hospital
    if hospital is None:
        day = free_day(record, onset.due)
    else:
        day = onset.due if hospital.left is not None else end
    if day >= end:
        return reached(course)

    # 1. The ECG: the condition, and a medicine for a fast rate.
    row, shares = parameters()["conditions"][CONCEPT], parameters()["coding"]["uncoded_conditions"]
    uncoded = onset.uncoded < shares.get(CONCEPT, shares["default"])
    entry = ConditionEntry(CONCEPT, row["label"], None if uncoded else row["icd11_entity"], day)
    course = replace(course, diagnosed=day, entry=entry)
    if hospital is None:
        course = replace(course, visits=(Visit(day, "diagnosis"),))
        started = rate_control(reached(course)[0], day, onset.rate, for_rate, egfr_now)
        course = replace(course, started=tuple(started))
    else:
        # In hospital, where an anticoagulant may start too. Then the first visit to the GP.
        if hospital.sent_in:
            course = replace(course, visits=(Visit(day, "sent in"),))
        stay, tests = stay_of(record, hospital), None
        if stay is None or stay.creatinine_factors is None:
            tests = tested(course, lambda c: measured(c, end + timedelta(days=7)))
        own = stream(seed, "fibrillation hospital", record.person.id)
        course = treated(record, course, tests, own, strength, coded, egfr_now)
        collecting = {e.collected.date() for e in measured(course)}
        day = seen_after(record, hospital, collecting | beside_it, cfg)
        course = nsaid_taken_on(course, day, end)
        if day >= end:
            return reached(course)
        course = replace(course, visits=(*course.visits, Visit(day, "after hospital")))
    of_hospital = () if course.tests is None else (course.tests,)

    # 2. The tests that were not done lately, and 3. the day of the echocardiogram, which an
    # admission for it has in hospital.
    def decides(collected: date, episodes: tuple[Episode, ...]) -> date:
        """The day of the visit for the results of `collected`."""
        visit = free_day(record, day + span(onset.days[1], cfg["results_days"]))
        taken = {e.collected.date() for e in episodes} | beside_it
        issued = max((e.issued.date() for e in episodes if e.collected.date() == collected),
                     default=end)  # fmt: skip
        while visit <= issued or visit in taken:
            visit = free_day(record, visit + timedelta(days=1))
        return visit

    def asking(asked: tuple[str, ...], collected: date) -> Course:
        if not asked or collected >= end:
            return course
        return replace(course, collections=((collected, asked, NEW),))

    deciding = course.decision is None
    episodes = _in_order(measured(course), of_hospital)
    asked = owed(reached(course)[0], day, episodes, deciding)
    collected = free_day(record, day + span(onset.days[0], cfg["collected_days"]))
    echo = free_day(record, day + span(onset.days[2], cfg["echo_days"]))
    if hospital is not None and hospital.route == "admission":
        echo = onset.due
    course = replace(course, echo=echo if echo < end else None)
    if hospital is not None and deciding:
        # A stay that moved the creatinine, this one or another since: its effect passes first.
        by = decides(collected, measured(asking(asked, collected))) if asked else day
        settled = kidneys_settled(record, collected if asked else day, by, cfg)
        if settled is not None:
            asked = tuple(p for p in (*TESTS, *BEFORE_AN_ANTICOAGULANT) if p in {*asked, "EUC"})
            collected = free_day(record, settled)
    course = asking(asked, collected)
    episodes = measured(course)

    # 4. The visit that decides about an anticoagulant, where the hospital has not: this one, where
    # no test is owed.
    visit = day
    if deciding:
        if asked:
            visit = decides(collected, episodes)
            if visit >= end:
                return reached(course)
            course = replace(course, visits=(*course.visits, Visit(visit, "results", (collected,))))
        found, _ = reached(course)
        results = read(found, _in_order(episodes, of_hospital), visit)
        course = decided(found, course, results, visit, for_pressure, strength, coded)

    # 5. The pain management review, where an NSAID stopped.
    found, _ = reached(course)
    if nsaid_stopped(found, course) is not None:
        reviewed, relief = pain_review(found, visit, wait, for_paracetamol, egfr_now)
        if reviewed < end:
            course = replace(
                course,
                visits=(*course.visits, Visit(reviewed, "pain review")),
                started=(*course.started, *relief),
            )

    # 6. A panel with a clear abnormality, again: of the GP's tests, and of the hospital's.
    first = collected if asked else day
    repeated = free_day(record, first + timedelta(days=cfg["repeat_days"]))
    ill = kidney_disease(record, first)
    ours = [
        p
        for e in episodes
        if asked and e.collected.date() == collected
        for p in e.panels
        if p.code in asked
    ]
    ours += [p for e in of_hospital for p in e.panels if p.code not in {x.code for x in ours}]
    abnormal = tuple(p.code for p in ours if sorted_out(p.results, ill)[0])
    if abnormal and repeated < end:
        course = replace(course, collections=(*course.collections, (repeated, abnormal, REPEAT)))

    # 7. Another anticoagulant, each time the kidneys no longer allow the one taken.
    while (due := barred(reached(course)[0], course, episodes := measured(course))) is not None:
        result, seen = due
        seen = max(seen, day)  # not before the GP has seen the patient after the hospital
        taken = {e.collected.date() for e in episodes} | {v.day for v in course.visits} | beside_it
        while seen in taken:
            seen = free_day(record, seen + timedelta(days=1))
        if seen >= end:
            break
        course = _changed(reached(course)[0], course, result, seen, strength, coded)
    return reached(course)


def _in_order(
    episodes: tuple[Episode, ...], of_hospital: tuple[Episode, ...]
) -> tuple[Episode, ...]:
    """What the GP has to go by: the episodes of the record and the hospital's results, in the
    order they were collected, as `rendering.Context` reads them."""
    return tuple(sorted((*episodes, *of_hospital), key=lambda e: e.collected))


def barred(
    record: PatientRecord, course: Course, episodes: tuple[Episode, ...]
) -> tuple[Episode, date] | None:
    """The first of `episodes` whose eGFR is below the limit of the direct anticoagulant that the
    course started last ([prescribing.min_egfr]), while it is taken, and the day the GP acts on it:
    the first free one after the report. None where there is none.

    A result that a stay in hospital still moves (`rendering.unsettled`) decides nothing: the
    guideline quoted in the ruling of 2026-12-30 calls the eGFR unreliable "while creatinine is
    changing rapidly".
    """
    ours = [m for m in course.started if m.drug_class == "anticoagulant"]
    if not ours:
        return None
    limit = min_egfr(ours[-1].drug, "anticoagulant")
    for e in episodes:
        on = e.collected.date()
        low = any(r.analyte == "egfr" and r.value < limit for p in e.panels for r in p.results)
        # The visit that started it has read what was reported before its day, and nothing else.
        unread = e.issued.date() >= ours[-1].started
        if low and unread and unsettled(record, on) is None:
            day = free_day(record, e.issued.date() + timedelta(days=1))
            taken = {(m.drug, m.started) for m in record.taking(day)}
            return (e, day) if (ours[-1].drug, ours[-1].started) in taken else None
    return None


def _changed(
    record: PatientRecord,
    course: Course,
    result: Episode,
    day: date,
    strength: float,
    coded: float,
) -> Course:
    """The course with its anticoagulant changed on `day` for one that the kidneys of `result`
    allow, and the visit that does so."""
    values = {r.analyte: r.value for p in result.panels for r in p.results}
    creatinine, egfr = values["creatinine"], values["egfr"]
    new = prescribed(record, day, course.onset.drug, creatinine, egfr, strength, coded)
    why = course.cfg["reason_changed"].format(drug=new.drug)
    old = [m for m in course.started if m.drug_class == "anticoagulant"][-1]
    started = tuple(
        replace(m, stopped=day, reason_stopped=why) if m is old else m for m in course.started
    )
    visit = Visit(day, "kidneys", (result.collected.date(),))
    return replace(course, started=(*started, new), visits=(*course.visits, visit))


def beside(
    onset: Onset | None,
    others: Callable[[PatientRecord, Course | None], Played],
    play: Callable[[PatientRecord, Baseline], Played],
    record: PatientRecord,
) -> Played:
    """`record` and its usual values with this course beside those of diabetes and kidney disease
    found in the same history; without this one where there is no `onset`.

    `others` plays those two on a record, beside a course of atrial fibrillation whose tests they
    read, and `play` plays this one on what they give. Each is played again until this course is
    the one the others read. From the second round on, the others are given the record without the
    classes the course stops: an NSAID moves the creatinine that they read, and nothing else the
    course changes moves a result they read ([effects] in cohort.toml). A step changes nothing
    before its own day, so this settles in a few rounds (`kidney_onset.beside`).
    """
    if onset is None:
        return others(record, None)
    course: Course | None = None
    for _ in range(ROUNDS):
        # shortcut: a kidney visit reads its pressure without the fall of our beta blocker,
        # fix if an ACE inhibitor is ever started on such a reading
        found = play(*others(stopped(record, course) if course else record, course))
        if found[1].fibrillation == course:
            return found
        course = found[1].fibrillation
    raise RuntimeError(f"{record.person.id}: the course of atrial fibrillation does not settle")
