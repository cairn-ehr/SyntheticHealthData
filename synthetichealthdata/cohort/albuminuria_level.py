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

from synthetichealthdata.cohort import adult_onset
from synthetichealthdata.cohort.equations import kdigo_g
from synthetichealthdata.cohort.model import ConditionEntry, PatientRecord
from synthetichealthdata.cohort.spec import parameters

if TYPE_CHECKING:  # physiology.py is only needed for the type
    from synthetichealthdata.cohort.physiology import Baseline

CONCEPT = "ckd"


def factor(age: int, sex: str, table: dict[str, Any]) -> float:
    """What the median ACR is multiplied by for a patient's age and sex: the entry of the last of
    `ages` that is not above their own. `table` is [onset.albuminuria.hypertension_factor]."""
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
) -> tuple[bool, Baseline]:
    """Whether the patient is one with high blood pressure alone who has an ACR every year, and
    the usual values with the ratio of a patient who is tested.

    `diabetic`: with type 2 diabetes, on record or found during the history. `stage`: that of the
    kidney disease the patient was drawn with, on record or not yet (`kidney_onset`): its ratio is
    the stage's own and stays. `start`: the first day of the history. Every number is always
    drawn.

    shortcut: high blood pressure that begins during the history brings no yearly ACR; test from
    its first day if such patients come to matter (the ratio is followed from the first day of
    the history, and theirs would start in the middle of it).
    """
    cfg = parameters()["onset"]["albuminuria"]
    tested, among, place = rng.random(), rng.random(), rng.random()
    hypertensive = any(c.concept == "hypertension" and c.onset <= start for c in record.conditions)
    alone = hypertensive and not diabetic and not record.has(CONCEPT)
    yearly = alone and tested < cfg["tested_with_hypertension"]
    chemistry = baseline.chemistry
    assert chemistry is not None  # every adult's is drawn (simulate.draw_patient)
    if stage is not None or not (yearly or diabetic):
        return yearly, baseline
    times = 1.0 if diabetic else factor(age, record.person.sex, cfg["hypertension_factor"])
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


def fitted(patients: int = 24000, seed: int = 4) -> dict[str, list[float]]:
    """[onset.albuminuria.hypertension_factor] fitted again: for each sex and each of its `ages`,
    the factor with which the table's share of those with high blood pressure alone is raised on
    one test, spread over age and sex as the survey has albuminuria in all adults.

    It draws `patients` adults with every such person tested and no factor, then finds each
    factor by bisection on the chance that one test is raised: that of the usual ratio on the
    medicines of the first day, measured with `SPREAD`, or 1 for a ratio drawn above 30.
    """
    from synthetichealthdata.cohort.simulate import draw_patient
    from synthetichealthdata.cohort.spec import CohortSpec

    cfg = parameters()["onset"]["albuminuria"]
    table = cfg["hypertension_factor"]
    raised = parameters()["monitoring"]["albuminuria_a2"]
    spec = CohortSpec(seed=seed, patients=patients, child_share=0.0)
    start = spec.as_of - timedelta(days=round(spec.history_years * 365.25))
    plain = dict.fromkeys(table["ages"], 1.0)
    was = (cfg["tested_with_hypertension"], cfg["known_at_start"], cfg["above_30"], dict(table))
    cfg["tested_with_hypertension"], cfg["known_at_start"], cfg["above_30"] = 1.0, 0.0, 0.0
    table["male"] = table["female"] = list(plain.values())
    try:
        drawn = [draw_patient(spec, i) for i in range(1, patients + 1)]
    finally:
        cfg["tested_with_hypertension"], cfg["known_at_start"], cfg["above_30"] = was[:3]
        table.update(was[3])
    # (sex, age, usual ratio without a factor, what the medicines of the first day leave of it)
    alone = []
    for record, usual in drawn:
        course, chemistry = usual.kidney, usual.chemistry
        if course is None or not course.yearly or course.crosses is not None or chemistry is None:
            continue
        taken = {m.drug_class for m in record.taking(start)}
        left = (0.65 if "acei_arb" in taken else 1.0) * (0.7 if "sglt2_inhibitor" in taken else 1.0)
        person = record.person
        alone.append((person.sex, person.age_on(spec.as_of), chemistry.uacr, left))

    def survey(sex: str, age: int) -> float:
        band = max(n for n, low in enumerate(table["survey_ages"]) if age >= low)
        return float(table[f"survey_{sex}"][band])

    def one_test(group: list[tuple[str, int, float, float]], times: float) -> float:
        """The share of `group` raised on one test with the factor `times`."""
        total = 0.0
        for sex, _, uacr, left in group:
            z = math.log(uacr * times * left / table["survey_cut"][sex]) / SPREAD
            measured = 0.5 * math.erfc(-z / math.sqrt(2))
            above = cfg["above_30"] if uacr * times >= raised else 0.0
            total += above + (1 - above) * measured
        return total / len(group)

    mean = sum(survey(sex, age) for sex, age, _, _ in alone) / len(alone)
    out: dict[str, list[float]] = {"male": [], "female": []}
    bounds = [*table["ages"], 200]
    for sex in out:
        for low, high in pairwise(bounds):
            group = [p for p in alone if p[0] == sex and low <= p[1] < high]
            goal = table["raised_on_one_test"] * sum(survey(sex, p[1]) for p in group)
            goal /= len(group) * mean
            least, most = 0.2, 40.0
            for _ in range(30):
                middle = math.sqrt(least * most)
                least, most = (middle, most) if one_test(group, middle) < goal else (least, middle)
            out[sex].append(round(middle, 1))
    return out


if __name__ == "__main__":
    for name, row in fitted(*(int(a) for a in sys.argv[1:2])).items():
        print(name, "=", row)
