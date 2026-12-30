"""The medicines a patient takes for their conditions: class, drug, strength and coding.

`_medicines` draws the classes each condition is treated with ([treatment] in cohort.toml) and
`_choose_drug` a drug of each class, by PBS dispensing shares where `cohort_calibration.toml` has
them, within the prescribing rules ([prescribing]: eGFR limits, classes not used together).
`_dose` then gives each medicine a strength and directions ([dosing]), and `_leave_uncoded` takes
the code off a realistic share of rows ([coding]).

Codes are looked up, never composed: a drugref moiety comes from the drug's UNII in [unii], a PBS
item from the calibration file.
"""

from __future__ import annotations

import math
import random
import re
import tomllib
from dataclasses import replace
from datetime import date, timedelta
from functools import cache
from importlib.resources import files
from typing import Any

from synthetichealthdata.cohort import identifiers as ids
from synthetichealthdata.cohort.model import MedicationEntry, PatientRecord
from synthetichealthdata.cohort.spec import _pick, parameters


@cache
def calibration_medicines() -> dict[str, Any]:
    """PBS-calibrated drug shares and items by class, or {} if none were generated."""
    path = files("synthetichealthdata.data").joinpath("cohort_calibration.toml")
    return tomllib.loads(path.read_text("utf-8")).get("medicines", {}) if path.is_file() else {}


def _medicines(
    rng: random.Random,
    has: dict[str, bool],
    onsets: dict[str, date],
    as_of: date,
    history_start: date,
    egfr_now: float,
    untreated_hba1c: float | None = None,
    also: frozenset[str] = frozenset(),
    treatment: dict[str, dict[str, float]] | None = None,
) -> tuple[MedicationEntry, ...]:
    """The medicines each condition is treated with.

    Each class is drawn on its own, so some patients take nothing for a condition. A
    condition may have classes that are commoner the worse it is ([treatment_intensity]:
    second-line glucose-lowering medicines by `untreated_hba1c`, and none at all for the
    mildest diabetes). Two classes that are not used together ([prescribing.not_together])
    are never both drawn.

    `egfr_now` is the kidney function at the end of the history, its lowest: a medicine is
    drawn only if it may still be taken then ([prescribing.min_egfr]), so nobody is left on
    metformin or a direct oral anticoagulant below its limit. The exception is a class in
    [prescribing.below_limit]: a share of patients take an SGLT2 inhibitor below its limit.

    A regimen ([treatment_regimen]) is drawn after the classes of the conditions: at most one
    of its classes, for the patients of its group ([treatment_groups]).

    `treatment` holds shares of [treatment] that are the patient's own ([rates.treatment] of
    remote.toml).
    """
    p = parameters()
    chosen: dict[str, MedicationEntry] = {}

    def start(drug_class: str, found: tuple[str, str | None], earliest: date) -> None:
        drug, pbs_code = found
        if rng.random() < p["prescribing"]["recent_start"]:
            started = as_of - timedelta(days=rng.randint(7, p["prescribing"]["recent_days"]))
            # Not before the condition it is for was diagnosed.
            started = max(started, min(earliest, as_of - timedelta(days=7)))
        else:
            span = max(1, (as_of - earliest).days - 30)
            started = earliest + timedelta(days=rng.randint(0, span))
        chosen[drug_class] = _entry(drug, drug_class, started, pbs_code)

    # `also` holds what narrows a drug choice without being a condition of its own, such as
    # heart_failure_reduced.
    conditions = {c for c, present in has.items() if present} | also
    apart = [set(pair) for pair in p["prescribing"].get("not_together", [])]
    # A kind of a condition (heart_failure_reduced) is treated from the condition's onset.
    onsets = onsets | {kind: onsets[kind.rsplit("_", 1)[0]] for kind in also}
    for condition, classes in p["treatment"].items():
        if condition not in conditions:
            continue
        classes = classes | (treatment or {}).get(condition, {})
        graded = p.get("treatment_intensity", {}).get(condition, {})
        factor = intensity(untreated_hba1c) if graded and untreated_hba1c is not None else 1.0
        for drug_class, probability in classes.items():
            if drug_class in chosen:
                continue
            if any(drug_class in pair and pair & set(chosen) for pair in apart):
                continue
            if untreated_hba1c is not None and drug_class in graded.get("classes", ()):
                probability = min(0.95, probability * factor)
            if (
                untreated_hba1c is not None
                and untreated_hba1c < graded.get("diet_alone_below", 0)
                and drug_class in (*graded.get("classes", ()), *graded.get("first_line", ()))
            ):
                continue  # mild enough to be managed without a glucose-lowering medicine
            if rng.random() >= probability:
                continue
            found = _choose_drug(rng, drug_class, conditions, egfr_now)
            if found is None:
                # Below its eGFR limit. A share take it all the same ([prescribing.below_limit]),
                # as happens in practice, but nobody on dialysis.
                despite = p["prescribing"].get("below_limit", {}).get(drug_class, 0.0)
                if has.get("haemodialysis") or rng.random() >= despite:
                    continue
                found = _choose_drug(rng, drug_class, conditions)
                if found is None:
                    continue
            start(drug_class, found, onsets[condition])
    for group, regimen in p.get("treatment_regimen", {}).items():
        rule = p["treatment_groups"][group]
        if not all(has.get(c) for c in rule["with"]) or any(
            has.get(c) for c in rule.get("without", ())
        ):
            continue
        # One draw decides which class of the regimen, if any; a second which drug of it.
        u = rng.random()
        picked = None
        for drug_class, share in regimen.items():
            u -= share
            if u < 0:
                picked = drug_class
                break
        found = _choose_drug(rng, picked, conditions, egfr_now) if picked else None
        if picked is None or found is None or picked in chosen:
            continue
        start(picked, found, onsets[rule["with"][0]])
    # A drug that already holds another class is not taken beside it ([prescribing] holds).
    for drug, held in p["prescribing"].get("holds", {}).items():
        if any(m.drug == drug for m in chosen.values()):
            for drug_class in held:
                chosen.pop(drug_class, None)
    return tuple(sorted(chosen.values(), key=lambda m: (m.started, m.drug)))


def min_egfr(drug: str, drug_class: str) -> float:
    """The eGFR below which a medicine is not taken ([prescribing.min_egfr]), by drug, else
    by class, else none."""
    limits = parameters()["prescribing"]["min_egfr"]
    return float(limits.get(drug, limits.get(drug_class, 0.0)))


@cache
def _excess_scale() -> tuple[float, float, float]:
    """(floor, cap, mean) of how far an untreated diabetic HbA1c lies above the floor of its
    range, capped: the mean is taken over the distribution the cohort draws it from
    (cohort.toml's [hba1c]), by numerical integration."""
    cfg = parameters()["hba1c"]
    mean, sd = float(cfg["untreated_mean"]), float(cfg["untreated_sd"])
    low, high = (float(x) for x in cfg["untreated_range"])
    step, steps = 0.001, 12000

    def expected(cap: float) -> float:
        total = weight = 0.0
        for i in range(steps + 1):
            z = -6.0 + i * step
            density = math.exp(-0.5 * z * z)
            h = min(high, max(low, mean + sd * z))
            total += min(cap, h - low) * density
            weight += density
        return total / weight

    ratio = float(parameters()["treatment_intensity"]["type_2_diabetes"].get("cap", 2.5))
    cap = ratio * expected(math.inf)
    return low, cap, expected(cap)


def intensity(untreated_hba1c: float) -> float:
    """How much commoner than average a second-line glucose-lowering medicine is at this
    untreated HbA1c: proportional to its distance above the bottom of the range, with a mean
    of 1 across diabetic patients, so each class keeps its overall share."""
    low, cap, mean = _excess_scale()
    return min(cap, max(0.0, untreated_hba1c - low)) / mean


def _choose_drug(
    rng: random.Random,
    drug_class: str,
    conditions: set[str] | frozenset[str] = frozenset(),
    egfr: float | None = None,
) -> tuple[str, str | None] | None:
    """A drug of the class, by PBS dispensing shares where calibrated, and its PBS item.

    A condition can narrow the class to the drugs indicated for it ([prescribing.indicated]:
    only some beta blockers are for heart failure), or add a drug used only with it
    ([prescribing.added]: sacubitril with valsartan in heart failure, at the share given),
    and `egfr` rules out the drugs whose limit it is below. None if no drug of the class is
    left. One draw is always taken from `rng`, so a rule never shifts the draws that follow.
    """
    calibrated = calibration_medicines().get(drug_class)
    options = dict(
        calibrated["drugs"] if calibrated else parameters()["medicines"][drug_class]["drugs"]
    )
    for condition, classes in parameters()["prescribing"].get("indicated", {}).items():
        if condition in conditions and drug_class in classes:
            narrowed = {d: w for d, w in options.items() if d in classes[drug_class]}
            options = narrowed or options
    for condition, classes in parameters()["prescribing"].get("added", {}).items():
        if condition in conditions and drug_class in classes:
            extra = {d: float(w) for d, w in classes[drug_class].items()}
            scale = (1 - sum(extra.values())) / sum(options.values())
            options = {d: w * scale for d, w in options.items()} | extra
    u = rng.random()
    if egfr is not None:
        options = {d: w for d, w in options.items() if egfr >= min_egfr(d, drug_class)}
        if not options:
            return None
    drug = _pick(u, options)
    item = calibrated["items"].get(drug) if calibrated else None
    return drug, item["code"] if item else None


def _entry(drug: str, drug_class: str, started: date, pbs_code: str | None) -> MedicationEntry:
    p = parameters()
    return MedicationEntry(
        drug=drug,
        drug_class=drug_class,
        concepts=tuple(p.get("drug_concepts", {}).get(drug, [drug_class])),
        started=started,
        drugref=moiety_of(drug),
        pbs_code=pbs_code,
    )


def moiety_of(drug: str) -> str | None:
    """The drugref moiety a drug is coded with, from its UNII in cohort.toml's [unii]. None
    for a fixed-dose combination of two substances, which has no single moiety."""
    p = parameters()
    if drug in p["coding"]["uncoded_combinations"]:
        return None
    return ids.drugref_moiety(p["unii"][drug])


def substance_moiety(substance: str) -> str | None:
    """The drugref moiety of something an allergy entry names, or None where it is a group, a
    combination or a substance with no UNII in [unii]."""
    unii = parameters()["unii"].get(substance)
    return ids.drugref_moiety(unii) if unii else None


def class_drugs() -> dict[str, dict[str, float]]:
    """Each class's drugs with their shares: PBS-calibrated where possible."""
    calibrated = calibration_medicines()
    return {
        cls: dict(calibrated[cls]["drugs"] if cls in calibrated else m["drugs"])
        for cls, m in parameters()["medicines"].items()
    }


def _past_entry(drug: str, drug_class: str, started: date) -> MedicationEntry:
    item = calibration_medicines().get(drug_class, {}).get("items", {}).get(drug)
    return _entry(drug, drug_class, started, item["code"] if item else None)


STRENGTH = re.compile(r"(\d+(?:\.\d+)?)\s*(mg|micrograms?|g)\b")


@cache
def _strengths() -> dict[str, list[dict[str, Any]]]:
    """Each drug's forms and strengths with their PBS prescription shares, where calibrated."""
    return {
        drug: found
        for cls in calibration_medicines().values()
        for drug, found in cls.get("strengths", {}).items()
    }


def strength_of(form: str, drug: str = "") -> str | None:
    """The strength a PBS form states: "Tablet 40 mg" gives "40 mg".

    A combination's strengths are joined in the order of its name, whatever the order of the
    form: "codeine phosphate hemihydrate 30 mg with paracetamol 500 mg" gives "500 mg/30 mg"
    for paracetamol + codeine. Those of a drug in [dosing] `rounded` are rounded to whole
    numbers, as it is prescribed and labelled: "sacubitril 48.6 mg with valsartan 51.4 mg"
    gives "49 mg/51 mg".
    """
    found = STRENGTH.findall(form)
    if not found:
        return None
    parts = drug.split(" + ")
    if len(parts) == 1:
        return f"{found[0][0]} {found[0][1]}"
    pieces = re.split(r" with | and ", form)
    ordered = []
    for ingredient in parts:
        stated = [STRENGTH.search(x) for x in pieces if ingredient.split()[-1] in x.lower()]
        if len(stated) == 1 and stated[0] is not None:
            ordered.append(stated[0].groups())
    if len(ordered) == len(parts):
        found = ordered
    if drug in parameters()["dosing"].get("rounded", ()):
        return "/".join(f"{round(float(n))} {unit}" for n, unit in found)
    return "/".join(f"{n} {unit}" for n, unit in found)


def _dose(rng: random.Random, record: PatientRecord) -> PatientRecord:
    """Give every medicine its strength and directions ([dosing] in cohort.toml).

    The strength is drawn from the drug's PBS prescription shares by form and strength, and
    the PBS item becomes that strength's. One draw is taken per medicine.
    """
    return replace(record, medications=tuple(_dosed(m, rng.random()) for m in record.medications))


def _dosed(m: MedicationEntry, u: float, lowest: bool = False) -> MedicationEntry:
    """The medicine with a strength and directions: `u`, a uniform draw, picks the strength.

    `lowest`: the lowest strength listed, whatever its share. An ACE inhibitor or ARB a GP
    starts during the history starts low (ruled 2026-12-18: irbesartan at 75 mg), and stays
    there: an adult's doses do not change yet.
    """
    cfg = parameters()["dosing"]
    options = [
        o
        for o in _strengths().get(m.drug, [])
        if not any(words in o["form"] for words in cfg.get("not_drawn_forms", ()))
    ]
    if lowest and options:
        options = [min(options, key=lambda o: float(STRENGTH.findall(o["form"])[0][0]))]
    u *= sum(o["share"] for o in options)
    directions = cfg["directions"].get(m.drug, cfg["directions"].get(m.drug_class))
    if not options:
        return replace(m, directions=directions or cfg["default"])
    chosen = options[-1]
    for option in options:
        u -= option["share"]
        if u < 0:
            chosen = option
            break
    form = chosen["form"]
    strength = None if m.drug_class in cfg["no_strength"] else strength_of(form, m.drug)
    if any(words in form for words in cfg.get("no_strength_forms", ())):
        strength = None
    for words, how in cfg.get("forms", {}).get(m.drug, {}).items():
        if words in form:
            directions = how
    if "extended release" in form and m.drug in cfg["extended_release"]:
        strength = f"XR {strength}" if strength else "XR"
        directions = cfg["extended_release"][m.drug]
    return replace(
        m,
        pbs_code=chosen["code"],
        form=chosen["form"],
        strength=strength,
        directions=directions or cfg["default"],
    )


def at_strength(
    m: MedicationEntry, strength: str, directions: str | None = None
) -> MedicationEntry:
    """The medicine at `strength` ("5 mg"), for a start whose dose is a rule and not a draw: the
    PBS item and form of the drug at that strength, taken as `directions` say, or else as
    [dosing] in cohort.toml does. Where several items share a strength, the first listed (the most
    supplied) is taken. A ValueError where the PBS lists no such strength."""
    cfg = parameters()["dosing"]
    usual = cfg["directions"].get(m.drug, cfg["directions"].get(m.drug_class, cfg["default"]))
    for option in _strengths().get(m.drug, []):
        if strength_of(option["form"], m.drug) == strength:
            return replace(
                m,
                pbs_code=option["code"],
                form=option["form"],
                strength=strength,
                directions=directions or usual,
            )
    raise ValueError(f"no PBS item of {m.drug} at {strength}")


def _leave_uncoded(rng: random.Random, record: PatientRecord) -> PatientRecord:
    """Take the code off a chosen share of conditions and medicines ([coding] in cohort.toml).

    The label, the concept keys and the PBS item stay, so the record still says what the row
    is: only the ICD-11 entity or the drugref moiety goes, as on a row a clinician typed
    without picking a term. One draw is taken per row, coded or not.
    """
    cfg = parameters()["coding"]
    shares = cfg["uncoded_conditions"]
    conditions = tuple(
        replace(c, icd11_entity=None)
        if rng.random() < shares.get(c.concept, shares["default"])
        else c
        for c in record.conditions
    )
    medications = tuple(
        replace(m, drugref=None) if rng.random() < cfg["uncoded_medicines"] else m
        for m in record.medications
    )
    return replace(record, conditions=conditions, medications=medications)
