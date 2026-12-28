"""IgA nephropathy found in an adult's history: its days, its tests and its treatment (issue 120,
step D1).

`drawn` says who has it, and `begun` draws every day of the course and the patient's usual values,
once. `played` then takes the results so far and adds what depends on them: the diagnosis at the
visit for the nephrologist's second letter, its stage, the ACE inhibitor or ARB started there, and
the prednisolone some are given at the third.
`with_serology` adds the report of the complement and the antibodies.

The course uses the shared machinery of kidney disease found in a history where it fits
(kidney_diagnosis.py): the collections, the stage and the action plan are in `Baseline.kidney`,
which monitoring.py follows, and the rest in `Baseline.glomerular`, for the documents. As there,
every collection is measured from a stream of its own day, so a later step never changes an earlier
result.

The design, with the maintainer's rulings, is
docs/superpowers/specs/2026-12-27-glomerular-adult-design.md; the values are in
data/glomerular.toml, `[iga]`.
"""

from __future__ import annotations

import random
from collections.abc import Sequence
from dataclasses import replace
from datetime import date, datetime, time, timedelta
from statistics import NormalDist
from typing import Any

from synthetichealthdata.cohort import (
    adult_onset,
    glomerular,
    kidney_diagnosis,
    vasculitis,
    vasculitis_course,
)
from synthetichealthdata.cohort.advice import _started_on_advice
from synthetichealthdata.cohort.analytes import ANALYTES
from synthetichealthdata.cohort.child_results import from_quartiles, healthy, panel, result
from synthetichealthdata.cohort.equations import kdigo_g
from synthetichealthdata.cohort.kidney_diagnosis import (
    _potassium_limit,
    _start,
    _without_nsaids,
    added,
    free_day,
    pressure_allows,
    span,
)
from synthetichealthdata.cohort.medicines import moiety_of
from synthetichealthdata.cohort.model import (
    ConditionEntry,
    Episode,
    MedicationEntry,
    PatientRecord,
)
from synthetichealthdata.cohort.monitoring import _episodes
from synthetichealthdata.cohort.physiology import NON_CKD_FLOOR, Baseline
from synthetichealthdata.cohort.rendering import Context, albuminuria_category
from synthetichealthdata.cohort.spec import CohortSpec, parameters, stream
from synthetichealthdata.cohort.visits import blood_pressure, untreated_pressure

FOUND = "blood and protein in the urine"
"""The reason of the first tests. No reason names the disease before the practice knows it."""
REPEAT = "repeat after blood and protein in the urine"
BEFORE_CLINIC = "before the renal clinic"
ON_PREDNISOLONE = "monitoring on prednisolone"


def adult_from(record: PatientRecord) -> date:
    """The patient's 18th birthday; 1 March for one born on 29 February."""
    born = record.person.born
    try:
        return born.replace(year=born.year + 18)
    except ValueError:
        return date(born.year + 18, 3, 1)


def drawn(
    spec: CohortSpec,
    record: PatientRecord,
    baseline: Baseline,
    age: int,
    hypertension: float,
    start: date,
    end: date,
) -> tuple[PatientRecord, Baseline]:
    """The record and the usual values of an adult, with a glomerular disease that shows between
    `start` and `end` for the few who are drawn to have one (`glomerular.drawn`), at `age` years.

    Not drawn for a resident of a remote community (no rate for them was found), nor for one with
    kidney disease on record or drawn to cross an eGFR of 60, or with an admission: each has a
    course or changes of its own that this one would not agree with. One whose yearly uACR is
    followed has this course instead. The caller leaves out those whose diabetes is found in the
    history.

    IgA nephropathy begins here (`begun`), ANCA-associated vasculitis in `vasculitis_course`.
    """
    person, kidney = record.person, baseline.kidney
    crosses = kidney is not None and kidney.crosses is not None
    if spec.remote or crosses or record.has(kidney_diagnosis.CONCEPT) or record.admissions:
        return record, baseline
    onset = glomerular.drawn(
        stream(spec.seed, "glomerular", person.id),
        spec.glomerular_disease,
        age,
        person.sex,
        max(start, adult_from(record)),
        end,
    )
    if onset is None:
        return record, baseline
    if onset.disease == glomerular.ANCA:
        return vasculitis_course.begun(spec.seed, record, baseline, onset, start, end)
    assert onset.disease == glomerular.IGA  # a third disease needs a course of its own
    return begun(spec.seed, record, baseline, onset, hypertension, start, end)


def _days(rng: random.Random, record: PatientRecord, first: date, cfg: dict[str, Any]) -> Any:
    """The days of the course that starts with the visit of `first`, by name: each some days after
    another ([iga.days]), then the next working day. One draw each, in the table's order."""

    def after(day: date, name: str) -> date:
        return free_day(record, day + span(rng.random(), cfg[name]))

    collected = after(first, "collected")
    serology, urine = after(collected, "serology"), after(collected, "urine")
    ultrasound = after(first, "ultrasound")
    results = after(max(serology, urine, ultrasound), "results")
    repeat = after(results, "repeat")
    seen = after(results, "first_letter")
    biopsy = after(seen, "biopsy")
    reported = after(biopsy, "second_letter")
    diagnosis = after(reported, "diagnosis")
    third = after(diagnosis, "third_letter")
    return {
        "first": first,
        "collected": collected,
        "serology": serology,
        "urine": urine,
        "ultrasound": ultrasound,
        "results": results,
        "repeat": repeat,
        "letters": (seen, reported, third),
        "biopsy": biopsy,
        "diagnosis": diagnosis,
        "before_third": after(third, "before_third"),
    }


def _cut_normal(u: float, mean_sd: Sequence[float], least: float) -> float:
    """The value a uniform draw `u` picks from a normal distribution cut off below `least`."""
    curve = NormalDist(*mean_sd)
    below = curve.cdf(least)
    return curve.inv_cdf(below + u * (1 - below))


def begun(
    seed: int,
    record: PatientRecord,
    baseline: Baseline,
    onset: glomerular.Onset,
    hypertension: float,
    start: date,
    end: date,
) -> tuple[PatientRecord, Baseline]:
    """The record and the usual values of a patient whose IgA nephropathy shows at `onset`, with the
    course at its start; both unchanged where the first visit, on a working day, would not be before
    `end`. `start` is the first day of the history, and `hypertension` the prevalence of high blood
    pressure at the patient's age and sex.

    The eGFR is on one line through the whole history, since the disease was there before it showed.
    It is never above the patient's own on the first day, and stays at 30 or more to the end, so
    that no medicine taken already comes below its kidney limit. A patient with an eGFR on file from
    before the first visit has one from 70 up on that day, as everyone without kidney disease on
    record has: no low result was passed over.
    """
    cfg, person = glomerular.parameters()["iga"], record.person
    first = free_day(record, onset.day)
    if first >= end:
        return record, baseline
    rng = stream(seed, "glomerular values", person.id)
    days = _days(stream(seed, "glomerular course", person.id), record, first, cfg["days"])
    visible, place, ratio = rng.random() < cfg["visible"], rng.random(), rng.random()
    casts, cells = rng.random() < cfg["casts"], rng.randint(*(n // 10 for n in cfg["red_cells"]))
    raised, for_pressure = rng.random(), random.Random(rng.random())

    # The usual ratio is the one before medicines, and the published one was measured on them.
    uacr = max(float(cfg["uacr_least"]), from_quartiles(random.Random(ratio), *cfg["uacr"]))
    classes = {m.drug_class for m in record.taking(first)}
    uacr /= 0.65 if "acei_arb" in classes else 1.0
    uacr /= 0.7 if "sglt2_inhibitor" in classes else 1.0

    # High blood pressure in 65%: those who have it on record, and as many of the others as that
    # takes. It treats itself with the ACE inhibitor or ARB, and is no row of the problem list.
    missing = (cfg["high_blood_pressure"] - hypertension) / (1 - hypertension)
    pressure = untreated_pressure(for_pressure, True, parameters()["blood_pressure"])
    if raised < missing and not record.has("hypertension"):
        record = replace(record, untreated_bp=pressure)

    stopped = None
    if days["results"] < end:
        record, stopped = _without_nsaids(record, days["results"], cfg["nsaid_stopped"])
    kidney = kidney_diagnosis.Course(None, parameters()["onset"]["ckd"])
    kidney = added(kidney, days["collected"], ("EUC", "FBC", "ACR"), FOUND)
    kidney = added(kidney, days["repeat"], ("EUC", "ACR"), REPEAT)
    course = glomerular.Course(
        **days, visible=visible, uacr=uacr, casts=casts, red_cells=cells * 10, stopped=stopped
    )
    baseline = replace(baseline, kidney=kidney, glomerular=course)

    years, left = (first - start).days / 365.25, (end - first).days / 365.25
    own, fall = baseline.egfr - baseline.egfr_decline * years, float(cfg["decline"])
    least = cfg["egfr_least"] + fall * left
    earlier = _episodes(seed, record, baseline, start, first)
    if any(r.analyte == "egfr" for e in earlier for p in e.panels for r in p.results):
        least = max(least, NON_CKD_FLOOR)
    egfr = min(own, _cut_normal(place, cfg["egfr"], least))
    return record, replace(baseline, egfr=egfr + fall * years, egfr_decline=fall)


def staged(known: Context) -> tuple[str, str]:
    """KDIGO's stage and albuminuria category ("G2", "A3") by the latest results of a day. Asked for
    only after the first tests, which measured both."""
    egfr, uacr = known.settled("egfr"), known.settled("uacr")
    assert egfr is not None and uacr is not None
    return kdigo_g(egfr.value), albuminuria_category(uacr.value)


def played(
    seed: int,
    record: PatientRecord,
    baseline: Baseline,
    history_start: date,
    end: date,
    egfr_now: float,
) -> tuple[PatientRecord, Baseline]:
    """The record with what the course brings before `end`, and the usual values with the course as
    far as it got: the same shape as `kidney_onset.played`.

    `baseline` is that of `begun`, and `egfr_now` the kidney function at the end of the history,
    which a medicine started must allow. A patient with vasculitis has the course of
    `vasculitis_course.played`.
    """
    course, kidney = baseline.glomerular, baseline.kidney
    if isinstance(course, vasculitis.Course):
        return vasculitis_course.played(seed, record, baseline, history_start, end)
    assert isinstance(course, glomerular.Course) and kidney is not None
    cfg, person = glomerular.parameters()["iga"], record.person
    episodes = _episodes(seed, record, baseline, history_start, end)
    # Not on a day blood is collected: what starts at the visit acts from its day on, and would move
    # a result that the GP reads at it. The days after the visit move with it.
    day = course.diagnosis
    while any(e.collected.date() == day for e in episodes):
        day = free_day(record, day + timedelta(days=1))
    moved = day - course.diagnosis
    course = replace(
        course,
        diagnosis=day,
        letters=(*course.letters[:2], free_day(record, course.letters[2] + moved)),
        before_third=free_day(record, course.before_third + moved),
    )
    if day >= end:
        return record, replace(baseline, glomerular=course)

    # Every draw is taken here, whatever comes of it.
    rng = stream(seed, "glomerular course", person.id, "diagnosis")
    uncoded = {concept: rng.random() for concept in (glomerular.IGA, kidney_diagnosis.CONCEPT)}
    prescribed = rng.random() < cfg["acei_arb"]
    for_pressure, for_acei = random.Random(rng.random()), random.Random(rng.random())
    steroid, uncoded_medicines = rng.random(), [rng.random() for _ in cfg["medicines"]]

    # Both conditions, dated on the day the practice was told, as a clinician would type them.
    p = parameters()
    shares = p["coding"]["uncoded_conditions"]
    for concept, u in uncoded.items():
        row = p["conditions"][concept]
        entity = None if u < shares.get(concept, shares["default"]) else row["icd11_entity"]
        record = adult_onset.with_condition(
            record, ConditionEntry(concept, row["label"], entity, day)
        )

    # KDIGO's stage by the latest results, which the action plan and the note go by.
    known = Context(replace(record, episodes=episodes), day)
    stage, category = staged(known)
    kidney = replace(kidney, diagnosed=day, stage=stage, category=category, plan_category=category)
    kidney = added(kidney, course.before_third, ("EUC", "ACR"), BEFORE_CLINIC)

    # The ACE inhibitor or ARB the nephrologist asked for, at its lowest strength. The potassium and
    # the blood pressure must allow it, as at any diagnosis of kidney disease; the disease itself is
    # the reason, so a normal pressure does not stop it ("A3").
    pressure = blood_pressure(record, day, for_pressure, p["blood_pressure"])
    # One the GP would have started later for something else is this one, sooner.
    later = [m for m in record.medications if m.drug_class == "acei_arb" and m.started > day]
    had = any(m.drug_class == "acei_arb" and m.started <= day for m in record.medications)
    potassium = known.results()["potassium"][0].value
    allowed = potassium < _potassium_limit() and pressure_allows(False, pressure, "A3", kidney.cfg)
    others = replace(record, medications=tuple(m for m in record.medications if m not in later))
    begun = _start(others, "acei_arb", day, for_acei, egfr_now, low=True)
    started = begun if prescribed and allowed and not had else []
    for entry in started:
        record = _started_on_advice(others, entry)
    course = replace(course, pressure=pressure, started=tuple(started))
    baseline = replace(baseline, kidney=kidney, glomerular=course)

    # Prednisolone at the third letter, by the results it quotes.
    third, rule = course.letters[2], cfg["steroid"]
    if third >= end or steroid >= rule["share"]:
        return record, baseline
    episodes = _episodes(seed, record, baseline, history_start, end)
    if not steroid_allowed(Context(replace(record, episodes=episodes), third)):
        return record, baseline
    # A course that runs past the end is open in the record, its end planned.
    ours = [m.recorded_on(end) for m in immunosuppression(record, third, uncoded_medicines)]
    both = sorted((*record.medications, *ours), key=lambda m: (m.started, m.drug))
    for days in range(rule["tests_every_days"], rule["days"], rule["tests_every_days"]):
        day = free_day(record, third + timedelta(days=days))
        kidney = added(kidney, day, ("EUC", "FBC"), ON_PREDNISOLONE)
    course = replace(course, started=(*started, *ours), steroid=True)
    return (
        replace(record, medications=tuple(both)),
        replace(baseline, kidney=kidney, glomerular=course),
    )


def steroid_allowed(known: Context) -> bool:
    """Whether the results and medicines of a day are ones at which some patients are given
    prednisolone ([iga.steroid]; ruled 2026-12-27, question 5)."""
    rule, latest = glomerular.parameters()["iga"]["steroid"], known.results()
    long, taking = timedelta(days=rule["acei_arb_days"]), known.record.taking(known.day)
    return (
        latest["uacr"][0].value > rule["uacr_above"]
        and latest["egfr"][0].value >= rule["egfr_least"]
        and not known.record.has(adult_onset.CONCEPT)
        and not any(m.drug_class == "sglt2_inhibitor" for m in taking)
        and any(m.drug_class == "acei_arb" and m.started + long <= known.day for m in taking)
    )


def immunosuppression(
    record: PatientRecord, day: date, uncoded: Sequence[float]
) -> list[MedicationEntry]:
    """Prednisolone and what goes with it from `day` on, for nine months ([iga.medicines]): without
    trimethoprim and sulfamethoxazole where the record has an allergy to sulfonamides. `uncoded` is
    a uniform draw for each medicine of the table: whether its row is left without a code."""
    cfg, share = glomerular.parameters()["iga"], parameters()["coding"]["uncoded_medicines"]
    return [
        MedicationEntry(
            drug=drug,
            drug_class=m["drug_class"],
            concepts=tuple(m.get("concepts", [m["drug_class"]])),
            started=day,
            stopped=day + timedelta(days=cfg["steroid"]["days"]),
            reason_stopped=cfg["steroid"]["completed"],
            drugref=None if u < share else moiety_of(drug),
            pbs_code=m.get("pbs"),
            form=m.get("form"),
            strength=m.get("strength"),
            directions=m["directions"],
        )
        for (drug, m), u in zip(cfg["medicines"].items(), uncoded, strict=True)
        if not record.allergic_to(m.get("not_with_allergy", ""))
    ]


def with_serology(
    rng: random.Random,
    record: PatientRecord,
    course: glomerular.Course | vasculitis.Course,
    episodes: tuple[Episode, ...],
    end: date,
) -> tuple[Episode, ...]:
    """`episodes` with the complement, ANCA and anti-GBM of the first tests, all normal: a report of
    its own (`-G001`) some days after the others of that collection. Without it where the history
    ends before the report. A patient with vasculitis has the report of
    `vasculitis_course.with_reports`."""
    if isinstance(course, vasculitis.Course):  # its own antibodies, one of them raised
        return vasculitis_course.with_reports(rng, record, course, episodes, end)
    drawn = next((e for e in episodes if e.collected.date() == course.collected), None)
    if drawn is None or course.serology >= end:
        return episodes
    day, sex = drawn.collected.date(), record.person.sex
    age = record.person.recorded_age_on(day)  # the laboratory's, for the interval
    low, high = glomerular.parameters()["iga"]["antibodies"]
    values = {}
    for key in ("c3", "c4"):
        least, most = ANALYTES[key].interval(sex, age)
        assert least is not None and most is not None
        values[key] = min(max(healthy(rng, key, sex, age), least), most)
    for key in ("anti_mpo", "anti_pr3", "anti_gbm"):
        most = ANALYTES[key].interval(sex, age)[1]
        assert most is not None
        values[key] = most * rng.uniform(low, high)
    panels = (
        ("COMPLEMENT", ("c3", "c4")),
        ("ANCA", ("anti_mpo", "anti_pr3")),
        ("GBM", ("anti_gbm",)),
    )
    # In the afternoon, as the reports of a child's serology (apsgn_reports.first_reports).
    at = time(rng.randint(15, 17), rng.randrange(60))
    report = replace(
        drawn,
        id=f"{record.person.id}-G001",
        issued=datetime.combine(course.serology, at, drawn.collected.tzinfo),
        panels=tuple(
            panel(code, tuple(result(k, values[k], sex, age) for k in keys))
            for code, keys in panels
        ),
        reasons=(FOUND,),
    )
    return tuple(sorted((*episodes, report), key=lambda e: (e.collected, e.issued)))
