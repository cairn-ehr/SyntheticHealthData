"""ANCA-associated vasculitis found in an adult's history: its days, the admission, its medicines
and its tests (issue 120, step D2).

`glomerular_course.drawn` says who has it. `begun` draws every day of the course and its values,
once, and puts the admission in the record. `played` then adds what depends on the record and on
results: what stops at the admission, the medicines of the discharge, the disease on the problem
list at the visit after it, what comes back at the nephrologist's first letter, and chronic kidney
disease where the kidneys have not recovered three months on. `with_reports` adds the report of the
antibodies, which reaches the practice while the patient is in hospital.

As for IgA nephropathy (glomerular_course.py), the collections and the action plan are in
`Baseline.kidney`, which monitoring.py follows, and every collection is measured from a stream of
its own day, so a later step never changes an earlier result. The kidney function of each day is
`vasculitis.usual`.

The design, with the maintainer's rulings, is
docs/superpowers/specs/2026-12-27-glomerular-adult-design.md; the values are in
data/glomerular.toml, `[anca]`.
"""

from __future__ import annotations

import random
from dataclasses import replace
from datetime import date, datetime, time, timedelta
from typing import Any

from synthetichealthdata.cohort import adult_onset, glomerular, kidney_diagnosis, vasculitis
from synthetichealthdata.cohort.analytes import ANALYTES
from synthetichealthdata.cohort.child_results import panel, result
from synthetichealthdata.cohort.equations import creatinine_for, kdigo_g, stage_of
from synthetichealthdata.cohort.kidney_diagnosis import _potassium_limit, added, free_day, span
from synthetichealthdata.cohort.medicines import min_egfr, moiety_of
from synthetichealthdata.cohort.model import (
    Admission,
    ConditionEntry,
    Episode,
    MedicationEntry,
    PatientRecord,
)
from synthetichealthdata.cohort.monitoring import CHECKED_AFTER_START, _episodes
from synthetichealthdata.cohort.physiology import Baseline
from synthetichealthdata.cohort.rendering import Context, albuminuria_category
from synthetichealthdata.cohort.spec import parameters, stream
from synthetichealthdata.cohort.workdays import working_day

REASON = glomerular.ANCA
"""The admission's reason: the key of the disease, as the other reasons are keys of cohort.toml."""
FIRST = "unwell with weight loss"
"""The reason of the first tests. No reason names the disease before the practice knows it."""
ADDED = "rapidly failing kidneys"
"""The reason of the antibodies, added to the first sample."""
MONITORING = "monitoring on immunosuppression"


def _days(
    rng: random.Random, record: PatientRecord, first: date, cfg: dict[str, Any]
) -> tuple[dict[str, Any], Admission]:
    """The days of the course that starts with the visit of `first`, by name, and its admission.
    One draw each, in this order. A visit or a collection is on a working day outside the stay; a
    laboratory's report on any working day. The stay lasts until the day after the antibodies are
    reported, where it would end sooner (the slowest report over Christmas)."""
    d = cfg["days"]

    def some(days: list[int]) -> timedelta:
        return span(rng.random(), days)

    collected = free_day(record, first + some(d["collected"]))
    admitted = free_day(record, collected + some(d["admitted"]))
    stay = some(cfg["stay"])
    urine = working_day(collected + some(d["urine"]))
    serology = working_day(collected + some(d["serology"]))
    # The summary states the antibodies, so they are reported before it is written.
    discharged = max(admitted + stay, serology + timedelta(days=1))
    rituximab = admitted + some(cfg["rituximab_day"])
    admission = Admission(REASON, admitted, discharged)
    # With the stay known, the days after it keep clear of it.
    staying = replace(record, admissions=(*record.admissions, admission))
    review = free_day(staying, discharged + some(d["review"]))
    (often, monthly), (until, last) = d["tests_every"], d["tests_until"]
    offsets = (*range(often, until + 1, often), *range(until + monthly, last + 1, monthly))
    tests = tuple(free_day(staying, discharged + timedelta(days=n)) for n in offsets)

    def letter(days: list[int]) -> date:
        """The day of a letter, which quotes the results on file: not a day of the tests nor the
        day after one, when the laboratory may not have issued its report yet."""
        day = free_day(staying, discharged + some(days))
        while any(0 <= (day - test).days <= 1 for test in tests):
            day = free_day(staying, day + timedelta(days=1))
        return day

    first_letter, second_letter = (letter(days) for days in d["letters"])
    # Kidney disease is chronic once it has lasted three months: the first tests that late.
    late = next(t for t in tests if t >= admitted + timedelta(days=90))
    return {
        "first": first,
        "collected": collected,
        "urine": urine,
        "admitted": admitted,
        "serology": serology,
        "discharged": discharged,
        "rituximab": rituximab,
        "review": review,
        "tests": tests,
        "letters": (first_letter, second_letter),
        "kidney_review": free_day(staying, late + some(d["kidney_review"])),
    }, admission


def begun(
    seed: int,
    record: PatientRecord,
    baseline: Baseline,
    onset: glomerular.Onset,
    start: date,
    end: date,
) -> tuple[PatientRecord, Baseline]:
    """The record and the usual values of a patient whose vasculitis shows at `onset`, with the
    course at its start; both unchanged where the first visit, on a working day, would not be
    before `end`. `start` is the first day of the history.

    The record gets the admission, if it begins before `end`. The usual values keep the patient's
    own eGFR: what the illness does to it is in the course (`vasculitis.usual`).
    """
    cfg, person = glomerular.parameters()["anca"], record.person
    first = free_day(record, onset.day)
    if first >= end:
        return record, baseline
    days, admission = _days(stream(seed, "glomerular course", person.id), record, first, cfg)
    # Every value is drawn here, in this order, whatever comes of it.
    rng = stream(seed, "glomerular values", person.id)
    weeks, lost = rng.randint(*cfg["symptom_weeks"]), rng.randint(*cfg["weight_loss_kg"])
    nose, cough, rash = (rng.random() < cfg[k] for k in ("nose", "cough", "rash"))
    times, share = rng.uniform(*cfg["creatinine_times"]), rng.uniform(*cfg["discharge_creatinine"])
    place = rng.random()
    crp, haemoglobin = rng.uniform(*cfg["crp"]), rng.uniform(*cfg["haemoglobin"])
    cells = rng.randint(*(n // 10 for n in cfg["red_cells"])) * 10
    antibody = "anti_mpo" if rng.random() < cfg["mpo"] else "anti_pr3"
    titre = rng.uniform(*cfg["positive"])
    glomeruli, crescentic = rng.randint(*cfg["glomeruli"]), rng.uniform(*cfg["crescents"])

    def own(day: date) -> float:
        """The eGFR of the patient's own kidneys on `day`."""
        return baseline.egfr - baseline.egfr_decline * (day - start).days / 365.25

    # The creatinine settles between its level at the discharge and the patient's own, and never
    # so high that the usual eGFR would stay under `egfr_least`: nobody stays on dialysis. The
    # patient's own eGFR is lowest on the last day, so that day decides.
    age, sex = person.age_on(first), person.sex
    out = times * share
    most = creatinine_for(cfg["egfr_least"], age, sex) / creatinine_for(own(end), age, sex)
    settled = min(1 + place * (out - 1), max(1.0, most))
    course = vasculitis.Course(
        **days,
        start=start,
        sex=sex,
        age=age,
        weeks=weeks,
        weight_loss=lost,
        nose=nose,
        cough=cough,
        rash=rash,
        antibody=antibody,
        titre=titre,
        times=times,
        out=out,
        leaves_with=out * creatinine_for(own(days["discharged"]), age, sex),
        settled=settled,
        settles_days=cfg["settles_days"],
        haemoglobin=haemoglobin,
        crp=crp,
        red_cells=cells,
        glomeruli=glomeruli,
        crescents=max(1, round(crescentic * glomeruli)),
    )
    # The haemoglobin drawn is the one measured at the first tests. Failing kidneys lower every
    # measurement by their stage ([effects.haemoglobin]), so the usual value is that much higher.
    low = stage_of(vasculitis.egfr(course, own(course.collected), course.collected))
    drop = parameters()["effects"]["haemoglobin"].get(low or "", 0.0)
    course = replace(course, haemoglobin=haemoglobin - drop)

    kidney = kidney_diagnosis.Course(None, parameters()["onset"]["ckd"])
    kidney = added(kidney, course.collected, ("EUC", "FBC", "LFT", "CRP"), FIRST)
    before_review = max(t for t in course.tests if t < course.kidney_review)
    for day in course.tests:
        # With a uACR before the kidney review, which stages by it (KDIGO).
        ratio = ("ACR",) if day == before_review else ()
        kidney = added(kidney, day, ("EUC", "FBC", "CRP", *ratio), MONITORING)
    if admission.admitted < end:
        record = replace(record, admissions=(*record.admissions, admission))
    return record, replace(baseline, kidney=kidney, glomerular=course)


def _lowest(baseline: Baseline, course: vasculitis.Course, day: date, end: date) -> float:
    """The lowest usual eGFR from `day`, on or after the admission, to `end`: on one of those two
    days, as the creatinine only falls after the stay while the patient's own kidneys age."""

    def on(at: date) -> float:
        years = (at - course.start).days / 365.25
        return vasculitis.egfr(course, baseline.egfr - baseline.egfr_decline * years, at)

    return min(on(day), on(end))


def _admitted(
    record: PatientRecord, baseline: Baseline, course: vasculitis.Course, end: date
) -> tuple[PatientRecord, list[MedicationEntry]]:
    """The record with what the admission does to its medicines, and those it stopped.

    A medicine of a class the hospital withholds or ceases stops that day. Of the medicines that
    would start from that day on, three kinds are left out: one of a class that is ceased for good;
    one of a class that is withheld, if it would start before the nephrologist's first letter,
    which decides on that class (`played`); and any that the kidneys will not allow
    ([prescribing.min_egfr]).
    """
    cfg, day = glomerular.parameters()["anca"], course.admitted
    stopped = [
        replace(
            m,
            stopped=day,
            reason_stopped=cfg[
                "ceased_reason" if m.drug_class in cfg["ceased"] else "withheld_reason"
            ],
        )
        for m in record.medications
        if m.drug_class in (*cfg["withheld"], *cfg["ceased"])
        and m.started < day
        and (m.stopped is None or m.stopped > day)
    ]
    ours = {(m.drug, m.started): m for m in stopped}
    kept: list[MedicationEntry] = []
    for m in record.medications:
        if m.started < day:
            kept.append(ours.get((m.drug, m.started), m))
            continue
        too_early = m.drug_class in cfg["withheld"] and m.started < course.letters[0]
        allowed = _lowest(baseline, course, m.started, end) >= min_egfr(m.drug, m.drug_class)
        if m.drug_class not in cfg["ceased"] and not too_early and allowed:
            kept.append(m)
    # The admission names the ceased classes with the withheld ones: the summary tells them apart.
    classes = tuple(sorted({m.drug_class for m in stopped}))
    admissions = tuple(
        replace(a, withheld=classes) if a.reason == REASON else a for a in record.admissions
    )
    return replace(record, medications=tuple(kept), admissions=admissions), stopped


def discharge_medicines(
    record: PatientRecord, course: vasculitis.Course, low: bool, uncoded: list[float]
) -> list[MedicationEntry]:
    """What the hospital starts, from the day of the discharge ([anca.medicines]): prednisolone on
    its reducing plan with calcium and vitamin D, rituximab, and trimethoprim with sulfamethoxazole
    unless the record has an allergy to sulfonamides or the eGFR at the discharge is `low`.
    `uncoded` is a uniform draw for each medicine of the table: whether its row has no code."""
    cfg, share = glomerular.parameters()["anca"], parameters()["coding"]["uncoded_medicines"]
    # The prednisolone ends with week 52, counted from the methylprednisolone in hospital.
    last = course.admitted + timedelta(days=1 + cfg["prednisolone_days"])
    out = []
    for (drug, m), u in zip(cfg["medicines"].items(), uncoded, strict=True):
        if record.allergic_to(m.get("not_with_allergy", "")) or (low and m.get("not_if_low")):
            continue
        out.append(
            MedicationEntry(
                drug=drug,
                drug_class=m["drug_class"],
                concepts=tuple(m.get("concepts", [m["drug_class"]])),
                started=course.discharged,
                stopped=last if m.get("with_prednisolone") else None,
                reason_stopped=cfg["completed"] if m.get("with_prednisolone") else None,
                drugref=None if u < share else moiety_of(drug),
                pbs_code=m.get("pbs"),
                form=m.get("form"),
                strength=m.get("strength"),
                directions=m["directions"],
            )
        )
    return out


def _listed(record: PatientRecord, entries: list[MedicationEntry]) -> PatientRecord:
    """The record with `entries` on its medicine list, in the list's order."""
    both = sorted((*record.medications, *entries), key=lambda m: (m.started, m.drug))
    return replace(record, medications=tuple(both))


def played(
    seed: int, record: PatientRecord, baseline: Baseline, history_start: date, end: date
) -> tuple[PatientRecord, Baseline]:
    """The record with what the course brings before `end`, and the usual values with the course as
    far as it got: the same shape as `glomerular_course.played`. `baseline` is that of `begun`, and
    `history_start` the first day of the history. Both unchanged where the admission is not before
    `end`."""
    course, kidney = baseline.glomerular, baseline.kidney
    assert isinstance(course, vasculitis.Course) and kidney is not None
    cfg, p, person = glomerular.parameters()["anca"], parameters(), record.person
    # Every draw is taken here, whatever comes of it.
    rng = stream(seed, "glomerular course", person.id, "played")
    uncoded = {concept: rng.random() for concept in (glomerular.ANCA, kidney_diagnosis.CONCEPT)}
    uncoded_medicines = [rng.random() for _ in cfg["medicines"]]
    checks = random.Random(rng.random())

    def condition(concept: str, day: date) -> ConditionEntry:
        """The row of the problem list, typed without a code as often as any ([coding])."""
        row, shares = p["conditions"][concept], p["coding"]["uncoded_conditions"]
        coded = uncoded[concept] >= shares.get(concept, shares["default"])
        return ConditionEntry(concept, row["label"], row["icd11_entity"] if coded else None, day)

    def known(day: date) -> dict[str, Any]:
        """The latest results on file on `day`, of the record as it is by then."""
        episodes = _episodes(seed, record, baseline, history_start, end)
        return Context(replace(record, episodes=episodes), day).results()

    if course.admitted >= end:
        return record, baseline
    # The stop each medicine had before the admission took it over: one that comes back keeps it.
    planned = {(m.drug, m.started): m for m in record.medications}
    record, stopped = _admitted(record, baseline, course, end)
    course = replace(course, stopped=tuple(m.drug for m in stopped))

    if course.discharged < end:
        low = _lowest(baseline, course, course.discharged, course.discharged)
        low_now = low < cfg["no_prophylaxis_below_egfr"]
        new = discharge_medicines(record, course, low_now, uncoded_medicines)
        # A course that runs past the end is open in the record, its end planned.
        record = _listed(record, [m.recorded_on(end) for m in new])

    # The disease goes on the problem list on the day the practice files the summary.
    if course.review < end:
        record = adult_onset.with_condition(record, condition(glomerular.ANCA, course.review))

    # What was withheld comes back with the nephrologist's first letter, if the latest results on
    # file allow it: the eGFR by the medicine's own limit, and the potassium for an ACE inhibitor or
    # ARB. The same medicine again, at the strength it had and until the day it was to stop anyway
    # (changed for another of its class, say): one that was to stop by now does not come back.
    # What does not come back is stopped, and nothing of its class follows it.
    day = course.letters[0]
    held = [m for m in stopped if m.drug_class in cfg["withheld"]]
    after = [checks.randint(*p["monitoring"]["after_start_days"]) for _ in held]
    if day < end and held:
        latest = known(day)
        egfr, potassium = latest["egfr"][0].value, latest["potassium"][0].value
        again = []
        for m, check in zip(held, after, strict=True):
            was = planned[m.drug, m.started]
            allowed = egfr >= min_egfr(m.drug, m.drug_class)
            allowed = allowed and (was.stopped is None or was.stopped > day)
            if m.drug_class == "acei_arb":
                allowed = allowed and potassium < _potassium_limit()
            if allowed:
                # Its check of electrolytes is planned here, so the tests' stream takes no draw.
                checked = check if m.drug_class in CHECKED_AFTER_START else None
                again.append(replace(was, started=day, check_after=checked))
        names = {m.drug for m in again}
        refused = {m.drug_class for m in held if m.drug not in names}
        record = replace(
            record,
            medications=tuple(
                replace(m, reason_stopped=cfg["not_restarted"])
                if m in held and m.drug not in names
                else m
                for m in record.medications
                if m.started < course.admitted or m.drug_class not in refused
            ),
        )
        record = _listed(record, again)
        course = replace(course, back=tuple(m.drug for m in again))
    baseline = replace(baseline, glomerular=course)

    # Three months on: kidney disease that has lasted is chronic, and goes on record with KDIGO's
    # stage. It follows the vasculitis: no search for a cause. Kidneys that recovered: nothing.
    # The visit reads the latest results on file, so it is on a day with none to come: no blood
    # is collected on it, and no report of an earlier collection is still to be issued.
    day, episodes = course.kidney_review, _episodes(seed, record, baseline, history_start, end)
    while any(e.collected.date() <= day <= e.issued.date() for e in episodes):
        day = free_day(record, day + timedelta(days=1))
    course = replace(course, kidney_review=day)
    if day < end:
        latest = known(day)
        egfr, uacr = latest["egfr"][0].value, latest["uacr"][0].value
        if egfr < 60:
            stage, category = kdigo_g(egfr), albuminuria_category(uacr)
            record = adult_onset.with_condition(record, condition(kidney_diagnosis.CONCEPT, day))
            kidney = replace(
                kidney, diagnosed=day, stage=stage, category=category, plan_category=category
            )
            course = replace(course, stage=(stage, category))
    return record, replace(baseline, kidney=kidney, glomerular=course)


def with_reports(
    rng: random.Random,
    record: PatientRecord,
    course: vasculitis.Course,
    episodes: tuple[Episode, ...],
    end: date,
) -> tuple[Episode, ...]:
    """`episodes` with the report of ANCA and anti-GBM, which the GP added to the first sample on
    the day of the admission: a report of its own (`-G001`) with that collection's date, issued
    some days later, while the patient is in hospital. One antibody is raised, the other and
    anti-GBM are normal. Without it where the history ends before the report.

    The first collection itself is issued the day it is taken: a laboratory reports a creatinine
    like this the same day, and the GP's visit of the next working day follows it.
    """
    drawn = next((e for e in episodes if e.collected.date() == course.collected), None)
    # The same draws, whatever comes of them.
    hours, at = rng.uniform(4, 8), time(rng.randint(15, 17), rng.randrange(60))
    low, high = glomerular.parameters()["iga"]["antibodies"]
    normal = {key: rng.uniform(low, high) for key in ("anti_mpo", "anti_pr3", "anti_gbm")}
    if drawn is None:
        return episodes
    issued = (drawn.collected + timedelta(hours=hours)).replace(second=0, microsecond=0)
    first = replace(drawn, issued=issued)
    out = [first if e is drawn else e for e in episodes]
    if course.serology < end:
        sex = record.person.sex
        age = record.person.recorded_age_on(course.collected)  # the laboratory's, for the interval
        values = {}
        for key, part in normal.items():
            most = ANALYTES[key].interval(sex, age)[1]
            assert most is not None
            values[key] = course.titre if key == course.antibody else most * part
        panels = (("ANCA", ("anti_mpo", "anti_pr3")), ("GBM", ("anti_gbm",)))
        out.append(
            replace(
                drawn,
                id=f"{record.person.id}-G001",
                issued=datetime.combine(course.serology, at, drawn.collected.tzinfo),
                panels=tuple(
                    panel(code, tuple(result(k, values[k], sex, age) for k in keys))
                    for code, keys in panels
                ),
                reasons=(ADDED,),
            )
        )
    return tuple(sorted(out, key=lambda e: (e.collected, e.issued)))
