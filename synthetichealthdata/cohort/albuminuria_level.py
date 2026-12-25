"""How high the urine albumin/creatinine ratio (ACR) usually is in an adult without kidney disease
who has one every year, and who has one.

Everyone with diabetes has an ACR each year (monitoring.py). Of those with high blood pressure and
neither diabetes nor kidney disease, a share has one too (ruled 2026-12-25): the same people every
year, drawn here. Their usual ratio is the one everyone has times a factor for their age and sex,
as diabetes has a factor of its own, and one raised ratio in eight is far above 30 mg/mmol.

A ratio that stays raised is then recorded as kidney disease (`kidney_albuminuria`). The values are
`[onset.albuminuria]` of cohort.toml, with their sources; the design is
docs/superpowers/specs/2026-12-24-albuminuria-design.md (issue 134).
"""

from __future__ import annotations

import math
import random
import sys
from dataclasses import replace
from datetime import date, timedelta
from itertools import pairwise
from typing import TYPE_CHECKING, Any

from synthetichealthdata.cohort import adult_onset, apsgn_adult
from synthetichealthdata.cohort.equations import kdigo_g
from synthetichealthdata.cohort.model import ConditionEntry, PatientRecord
from synthetichealthdata.cohort.spec import CohortSpec, parameters, remote_parameters

if TYPE_CHECKING:  # physiology.py is only needed for the type
    from synthetichealthdata.cohort.physiology import Baseline

CONCEPT = "ckd"


def factor(age: int, sex: str, table: dict[str, Any]) -> float:
    """What the median ACR is multiplied by for a patient's age and sex: the entry of the last of
    `ages` that is not above their own. `table` is [onset.albuminuria.hypertension_factor], or
    any table of its shape (those of [rates.albuminuria] in remote.toml)."""
    band = max(n for n, low in enumerate(table["ages"]) if age >= low)
    return float(table[sex][band])


def level(uacr: float, among: float, place: float, cfg: dict[str, Any], raised: float) -> float:
    """A usual ACR in mg/mmol with the severely raised among them: `uacr` itself, or where it is
    `raised` or more and the uniform draw `among` falls under [onset.albuminuria] `above_30`, a
    ratio from `above_30_range`. There `place`, a second uniform draw, says where: every doubling
    is as likely as another."""
    if uacr < raised or among >= cfg["above_30"]:
        return uacr
    low, high = cfg["above_30_range"]
    return float(low * (high / low) ** place)


def usual(
    rng: random.Random,
    record: PatientRecord,
    baseline: Baseline,
    age: int,
    diabetic: bool,
    stage: str | None,
    start: date,
    remote: dict[str, Any] | None = None,
) -> tuple[float, Baseline]:
    """The chance that the patient has an ACR each year it is due for no other reason than to
    look for kidney disease, and the usual values with the ratio of a patient who is tested. The
    chance is 1 for one with high blood pressure alone who has an ACR every year, and 0 for
    everyone else in a city.

    `diabetic`: with type 2 diabetes, on record or found during the history. `stage`: that of the
    kidney disease the patient was drawn with, on record or not yet (`kidney_onset`): its ratio is
    the stage's own and stays. `start`: the first day of the history. Every number is always
    drawn.

    `remote`: [rates.albuminuria] of remote.toml for an Aboriginal or Torres Strait Islander
    adult of a remote community (ruled 2026-12-25 and 26). There everyone without kidney
    disease has a chance: that of their age, in place of the city's share of high blood pressure,
    or that of diabetes, in place of a ratio every year. The factors on the ratio are the
    community's.

    shortcut: high blood pressure that begins during the history brings no yearly ACR; test from
    its first day if such patients come to matter (the ratio is followed from the first day of
    the history, and theirs would start in the middle of it).
    """
    cfg = parameters()["onset"]["albuminuria"]
    tested, among, place = rng.random(), rng.random(), rng.random()
    hypertensive = any(c.concept == "hypertension" and c.onset <= start for c in record.conditions)
    free = not diabetic and not record.has(CONCEPT)
    sex = record.person.sex
    if remote is not None:
        yearly = remote["tested_with_diabetes"] if diabetic else factor(age, sex, remote["tested"])
        yearly = 0.0 if record.has(CONCEPT) else yearly
        times = remote["diabetes_factor"] if diabetic else factor(age, sex, remote["factor"])
    else:
        yearly = float(hypertensive and free and tested < cfg["tested_with_hypertension"])
        times = 1.0 if diabetic else factor(age, sex, cfg["hypertension_factor"])
    chemistry = baseline.chemistry
    assert chemistry is not None  # every adult's is drawn (simulate.draw_patient)
    if stage is not None or not (yearly or diabetic):
        return yearly, baseline
    raised = parameters()["monitoring"]["albuminuria_a2"]
    uacr = level(chemistry.uacr * times, among, place, cfg, raised)
    return yearly, replace(baseline, chemistry=replace(chemistry, uacr=uacr))


def known(
    rng: random.Random, record: PatientRecord, baseline: Baseline, start: date
) -> PatientRecord:
    """The record of a patient whose kidney disease was found by the ratio before the history
    began on `start`: the condition, dated some years before, and KDIGO's stage of the usual eGFR
    on that day. Nothing else: the medicines are as they were drawn."""
    cfg = parameters()["onset"]["albuminuria"]
    row = parameters()["conditions"][CONCEPT]
    years, uncoded = rng.uniform(*cfg["known_years_before"]), rng.random()
    share = parameters()["coding"]["uncoded_conditions"][CONCEPT]
    entity = None if uncoded < share else row["icd11_entity"]
    onset = start - timedelta(days=round(years * 365.25))
    entry = ConditionEntry(CONCEPT, row["label"], entity, onset)
    return replace(adult_onset.with_condition(record, entry), ckd_stage=kdigo_g(baseline.egfr))


SPREAD = 0.35
"""How far one measured ACR lies from the usual one, as the standard deviation of its logarithm
(`physiology.measure`)."""

Tested = tuple[str, int, float, float]
"""One patient of a fit: sex, age, the usual ratio without a factor, and what the medicines of
the first day leave of it."""


def _drawn(spec: CohortSpec) -> list[tuple[PatientRecord, Baseline, Tested]]:
    """The adults of `spec` drawn with no factor on the ratio of anyone followed, none of them
    above 30 for it, none known at the start and everyone with high blood pressure alone tested:
    what a fit starts from."""
    from synthetichealthdata.cohort.simulate import draw_patient

    cfg = parameters()["onset"]["albuminuria"]
    table, remote = cfg["hypertension_factor"], remote_parameters()["rates"]["albuminuria"]
    plain = [1.0] * len(table["ages"])
    flat = [1.0] * len(remote["ages"])
    was = [
        (cfg, dict(cfg)),
        (table, dict(table)),
        (remote, dict(remote)),
        (remote["factor"], dict(remote["factor"])),
        (remote["known_at_start"], dict(remote["known_at_start"])),
    ]
    cfg.update(tested_with_hypertension=1.0, known_at_start=0.0, above_30=0.0)
    table.update(male=plain, female=plain)
    remote["diabetes_factor"] = 1.0
    remote["factor"].update(male=flat, female=flat)
    remote["known_at_start"].update(with_diabetes=0.0, others=0.0)
    try:
        drawn = [draw_patient(spec, i) for i in range(1, spec.patients + 1)]
    finally:
        for target, values in was:
            target.update(values)
    start = spec.as_of - timedelta(days=round(spec.history_years * 365.25))
    out = []
    for record, usual in drawn:
        if usual.chemistry is None:
            continue
        taken = {m.drug_class for m in record.taking(start)}
        left = (0.65 if "acei_arb" in taken else 1.0) * (0.7 if "sglt2_inhibitor" in taken else 1.0)
        person = record.person
        row = (person.sex, person.age_on(spec.as_of), usual.chemistry.uacr, left)
        out.append((record, usual, row))
    return out


def one_test(group: list[Tested], times: float) -> float:
    """The share of `group` raised on one test with the factor `times`, at the survey's
    cut-offs: the chance for the usual ratio on the medicines of the first day, measured with
    `SPREAD`, or 1 for a ratio drawn above 30."""
    cfg = parameters()["onset"]["albuminuria"]
    cuts = cfg["hypertension_factor"]["survey_cut"]
    raised = parameters()["monitoring"]["albuminuria_a2"]
    total = 0.0
    for sex, _, uacr, left in group:
        z = math.log(uacr * times * left / cuts[sex]) / SPREAD
        measured = 0.5 * math.erfc(-z / math.sqrt(2))
        above = cfg["above_30"] if uacr * times >= raised else 0.0
        total += above + (1 - above) * measured
    return total / len(group)


def _factor_for(group: list[Tested], goal: float) -> float:
    """The factor with which `goal` of `group` is raised on one test, by bisection."""
    least, most = 0.2, 40.0
    for _ in range(30):
        middle = math.sqrt(least * most)
        least, most = (middle, most) if one_test(group, middle) < goal else (least, middle)
    return round(middle, 1)


def fitted(patients: int = 24000, seed: int = 4) -> dict[str, list[float]]:
    """[onset.albuminuria.hypertension_factor] fitted again: for each sex and each of its `ages`,
    the factor with which the table's share of those with high blood pressure alone is raised on
    one test, spread over age and sex as the survey has albuminuria in all adults."""
    table = parameters()["onset"]["albuminuria"]["hypertension_factor"]
    alone = [
        row
        for _, usual, row in _drawn(CohortSpec(seed=seed, patients=patients, child_share=0.0))
        if usual.kidney is not None and usual.kidney.yearly and usual.kidney.crosses is None
    ]

    def survey(sex: str, age: int) -> float:
        band = max(n for n, low in enumerate(table["survey_ages"]) if age >= low)
        return float(table[f"survey_{sex}"][band])

    mean = sum(survey(sex, age) for sex, age, _, _ in alone) / len(alone)
    out: dict[str, list[float]] = {"male": [], "female": []}
    for sex in out:
        for low, high in pairwise([*table["ages"], 200]):
            group = [p for p in alone if p[0] == sex and low <= p[1] < high]
            goal = table["raised_on_one_test"] * sum(survey(sex, p[1]) for p in group)
            out[sex].append(_factor_for(group, goal / (len(group) * mean)))
    return out


def fitted_remote(
    patients: int = 24000, seed: int = 4, *, place: str = "Aurukun"
) -> dict[str, float | list[float]]:
    """`diabetes_factor` and the row of [rates.albuminuria.factor] of remote.toml fitted again,
    on the Aboriginal and Torres Strait Islander adults of a remote practice: the factor with
    which `with_diabetes` of those with diabetes and no kidney disease are raised on one test,
    and for each of `ages` the one for those with neither that brings all adults of the age to
    `all_adults`. Those with kidney disease when the history begins, and those who had
    glomerulonephritis as a child, count with the ratio they have. No factor is below 1. Any
    community gives the same, as the rates behind it are every community's."""
    table = remote_parameters()["rates"]["albuminuria"]
    spec = CohortSpec(seed=seed, patients=patients, child_share=0.0, remote=place)
    start = spec.as_of - timedelta(days=round(spec.history_years * 365.25))
    kept: list[Tested] = []
    diabetes: list[Tested] = []
    free: list[Tested] = []
    for record, usual, row in _drawn(spec):
        if record.person.indigenous_status not in OWN:
            continue
        held = {c.concept for c in record.conditions if c.onset <= start}
        crosses = usual.kidney is not None and usual.kidney.crosses is not None
        if CONCEPT in held or crosses or apsgn_adult.CONCEPT in held:
            kept.append(row)
        elif "type_2_diabetes" in held or usual.diabetes is not None:
            diabetes.append(row)
        else:
            free.append(row)
    with_diabetes = _factor_for(diabetes, table["with_diabetes"])
    factors = []
    for (low, high), goal in zip(pairwise([*table["ages"], 200]), table["all_adults"], strict=True):
        groups = [[p for p in g if low <= p[1] < high] for g in (kept, diabetes, free)]
        raised = goal * sum(map(len, groups))
        raised -= one_test(groups[0], 1.0) * len(groups[0])
        raised -= one_test(groups[1], with_diabetes) * len(groups[1])
        # Never below 1: no one has a lower ratio for living there. The cohort's young adults
        # have more diabetes than the survey's, which alone would ask for less.
        factors.append(max(1.0, _factor_for(groups[2], raised / len(groups[2]))))
    return {"diabetes_factor": with_diabetes, "factor": factors}


OWN = ("1", "2", "3")
"""The Aboriginal and Torres Strait Islander statuses a record states (METEOR 602543)."""


if __name__ == "__main__":
    fit = fitted_remote if "remote" in sys.argv else fitted
    for name, row in fit(*(int(a) for a in sys.argv[1:] if a.isdigit())).items():
        print(name, "=", row)
