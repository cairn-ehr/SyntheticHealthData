"""The course of atrial fibrillation that the GP finds during an adult's history (issue 20).

`begins` says, for an adult who has atrial fibrillation on the as-of date, whether the GP found it
during the history, and if not when it began; `draw` takes every draw of the event. `played` then
plays the course on the patient's record, step by step, each reading the results so far: the ECG
and a medicine for the rate, the tests, the echocardiogram's day, the visit that decides about an
anticoagulant, the pain management review after an NSAID it stops, what is repeated, and another
anticoagulant where the kidneys no longer allow the first. `beside` plays it together with the
courses of diabetes and kidney disease found in the same history.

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
    Decision,
    Onset,
    Visit,
    anticoagulant,
    anticoagulated,
    applied,
    bleeding_score,
    chance,
    label_dose,
    nsaid_stopped,
    rate_control,
    reason,
    score,
    stopped,
)
from synthetichealthdata.cohort.kidney_diagnosis import free_day, pain_review, span
from synthetichealthdata.cohort.kidney_onset import ROUNDS
from synthetichealthdata.cohort.medicines import min_egfr
from synthetichealthdata.cohort.model import (
    ConditionEntry,
    Episode,
    MedicationEntry,
    PatientRecord,
    _years_between,
)
from synthetichealthdata.cohort.monitoring import _episodes
from synthetichealthdata.cohort.physiology import Baseline
from synthetichealthdata.cohort.rendering import Context, unsettled
from synthetichealthdata.cohort.repeats import kidney_disease, sorted_out
from synthetichealthdata.cohort.spec import CohortSpec, _pick, parameters, stream
from synthetichealthdata.cohort.visits import blood_pressure

REPEAT = "repeat of an abnormal result"
"""The reason of the collection that repeats a panel with a clear abnormality (repeats.py)."""
TESTS = ("FBC", "EUC", "TFT")
"""The panels requested for everyone newly found (design, question 5)."""
BEFORE_AN_ANTICOAGULANT = ("LFT", "COAG")
"""The panels added where an anticoagulant is considered: at a stroke score of 1 or more."""
STOPS = ("antiplatelet", "nsaid")
"""The classes that are not taken beside an anticoagulant: they stop the day it starts."""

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

    def measured(course: Course) -> tuple[Episode, ...]:
        return _episodes(seed, *reached(course), history_start, end)

    # The days of the visits of the courses of diabetes and kidney disease beside this one: no
    # visit about results is on one of them.
    beside_it = {v.day for c in (usual.diabetes, usual.kidney) if c is not None for v in c.visits}

    course = Course(onset, cfg)
    day = free_day(record, onset.due)
    if day >= end:
        return reached(course)

    # 1. The ECG: the condition, and a medicine for a fast rate.
    row, shares = parameters()["conditions"][CONCEPT], parameters()["coding"]["uncoded_conditions"]
    uncoded = onset.uncoded < shares.get(CONCEPT, shares["default"])
    entry = ConditionEntry(CONCEPT, row["label"], None if uncoded else row["icd11_entity"], day)
    course = replace(course, diagnosed=day, entry=entry, visits=(Visit(day, "diagnosis"),))
    found, _ = reached(course)
    course = replace(
        course, started=tuple(rate_control(found, day, onset.rate, for_rate, egfr_now))
    )

    # 2. The tests that were not done lately, and 3. the day of the echocardiogram.
    asked = owed(found, day, measured(course))
    collected = free_day(record, day + span(onset.days[0], cfg["collected_days"]))
    echo = free_day(record, day + span(onset.days[2], cfg["echo_days"]))
    course = replace(course, echo=echo if echo < end else None)
    if asked and collected < end:
        course = replace(course, collections=((collected, asked, NEW),))
    episodes = measured(course)

    # 4. The visit that decides about an anticoagulant: the diagnosis, where no test is owed.
    visit = day
    if asked:
        visit = free_day(record, day + span(onset.days[1], cfg["results_days"]))
        taken = {e.collected.date() for e in episodes} | beside_it
        issued = max((e.issued.date() for e in episodes if e.collected.date() == collected),
                     default=end)  # fmt: skip
        while visit <= issued or visit in taken:
            visit = free_day(record, visit + timedelta(days=1))
        if visit >= end:
            return reached(course)
        course = replace(course, visits=(*course.visits, Visit(visit, "results", (collected,))))
    course = _decided(reached(course)[0], course, episodes, visit, for_pressure, strength, coded)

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

    # 6. A panel with a clear abnormality, again.
    repeated = free_day(record, collected + timedelta(days=cfg["repeat_days"]))
    ill = kidney_disease(record, collected)
    abnormal = tuple(
        p.code
        for e in episodes
        if asked and e.collected.date() == collected
        for p in e.panels
        if p.code in asked and sorted_out(p.results, ill)[0]
    )
    if abnormal and repeated < end:
        course = replace(course, collections=(*course.collections, (repeated, abnormal, REPEAT)))

    # 7. Another anticoagulant, each time the kidneys no longer allow the one taken.
    while (due := barred(reached(course)[0], course, episodes := measured(course))) is not None:
        result, seen = due
        taken = {e.collected.date() for e in episodes} | {v.day for v in course.visits} | beside_it
        while seen in taken:
            seen = free_day(record, seen + timedelta(days=1))
        if seen >= end:
            break
        course = _changed(reached(course)[0], course, result, seen, strength, coded)
    return reached(course)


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


def owed(record: PatientRecord, day: date, episodes: tuple[Episode, ...]) -> tuple[str, ...]:
    """The panels the GP asks for at a diagnosis on `day`: those of everyone, and at a stroke score
    of 1 or more those before an anticoagulant, but for one collected lately (`recent_test_days`)
    in `episodes`. Empty where all of them were.

    A kidney panel that reports no eGFR, as one from before 18, is not recent (part of call 11 of
    the plan): the GP needs the kidney function to choose the anticoagulant and its dose."""
    lately = parameters()["onset"][CONCEPT]["recent_test_days"]
    recent = {
        p.code
        for e in episodes
        if 0 <= (day - e.collected.date()).days <= lately
        for p in e.panels
        if p.code != "EUC" or any(r.analyte == "egfr" for r in p.results)
    }
    wanted = TESTS + (BEFORE_AN_ANTICOAGULANT if score(record, day)[0] >= 1 else ())
    return tuple(p for p in wanted if p not in recent)


def _decided(
    record: PatientRecord,
    course: Course,
    episodes: tuple[Episode, ...],
    day: date,
    for_pressure: random.Random,
    strength: float,
    coded: float,
) -> Course:
    """The course with what the GP decides about an anticoagulant on `day`, on `record` as the
    course has left it, and what follows from a start: what stops, and the kidneys watched.

    `episodes` are the collections so far, of which the GP has read those reported before that
    day. `for_pressure` gives the blood pressure of the visit, `strength` a warfarin tablet's
    strength and `coded` whether the medicine is written without a code: drawn in every case.
    """
    cfg, onset, age = course.cfg, course.onset, record.person.age_on(day)
    known = replace(record, episodes=tuple(e for e in episodes if e.issued.date() < day))
    results = {key: found for key, (found, _) in Context(known, day).results().items()}
    pressure = blood_pressure(record, day, for_pressure, parameters()["blood_pressure"])
    stroke, bleeding = score(record, day), bleeding_score(record, day, pressure[0], results)
    drug = None
    if onset.start < chance(stroke[0], bleeding[0], age, cfg):
        creatinine, egfr = results["creatinine"].value, results["egfr"].value
        entry = _prescribed(record, day, onset.drug, creatinine, egfr, strength, coded)
        drug = entry.drug
        low, high = cfg["kidney_every_egfr"]
        watched = drug != "warfarin" and low <= egfr <= high
        course = replace(
            course,
            started=(*course.started, entry),
            # Both, taken or not, so that the course is the same on a record in which they have
            # stopped already (`beside`).
            stopped=tuple((drug_class, day) for drug_class in STOPS),
            kidney_every=(day, cfg["kidney_every_days"]) if watched else None,
        )
    why = None if drug else reason(stroke[0], bleeding[0], age)
    return replace(course, pressure=pressure, decision=Decision(day, stroke, bleeding, drug, why))


def _prescribed(
    record: PatientRecord,
    day: date,
    which: float,
    creatinine: float,
    egfr: float,
    strength: float,
    coded: float,
) -> MedicationEntry:
    """The anticoagulant for a patient with these results on `day`, at the label's dose. `which`,
    `strength` and `coded` are the patient's draws: for the drug, for a warfarin tablet's strength
    and for whether it is written without a code."""
    age = record.person.age_on(day)
    drug = anticoagulant(which, age, creatinine, egfr)
    dose = label_dose(drug, age, creatinine, egfr) if drug != "warfarin" else None
    entry = anticoagulated(record, day, drug, dose, strength)
    if coded < parameters()["coding"]["uncoded_medicines"]:
        entry = replace(entry, drugref=None)
    return entry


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
    new = _prescribed(record, day, course.onset.drug, creatinine, egfr, strength, coded)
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
