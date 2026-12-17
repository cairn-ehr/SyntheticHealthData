"""What a record holds from before the present: medicines that were stopped or replaced, and
the allergy and adverse reaction list.

The two belong together. A medicine stopped for an adverse effect (an ACE inhibitor for cough,
a statin for muscle aches) is both a past medicine and a line in the allergy list, and the
record must not say one without the other.
"""

from __future__ import annotations

import random
from collections.abc import Callable
from dataclasses import replace
from datetime import date, timedelta
from typing import Any

from synthetichealthdata.cohort.model import AllergyEntry, MedicationEntry, PatientRecord

ANAPHYLAXIS = "anaphylaxis"
SEVERE = frozenset({ANAPHYLAXIS, "severe skin reaction"})
MODERATE = frozenset({"urticaria", "facial swelling", "wheeze"})


def _pick(u: float, options: dict[str, float]) -> str:
    keys = sorted(options)
    target = u * sum(options[k] for k in keys)
    for k in keys:
        target -= options[k]
        if target < 0:
            return k
    return keys[-1]


def _between(rng: random.Random, low: date, high: date) -> date:
    return low + timedelta(days=rng.randint(0, max(0, (high - low).days)))


def past_medicines(
    rng: random.Random,
    record: PatientRecord,
    cfg: dict[str, Any],
    class_drugs: dict[str, dict[str, float]],
    entry: Any,
    end: date,
) -> PatientRecord:
    """Add the medicines the patient took before ([past_medicines] in cohort.toml).

    `class_drugs` gives each class's drugs with their shares, and `entry(drug, drug_class,
    started)` makes a medicine as the cohort makes them. A replaced medicine keeps the start
    of the one that replaced it, which starts on the day of the change instead.
    """
    medications = list(record.medications)
    conditions = {c.concept: c.onset for c in record.conditions}

    def stop(m: MedicationEntry, day: date, reason: str) -> MedicationEntry:
        return replace(m, stopped=day, reason_stopped=None if reason == "not recorded" else reason)

    # A direct oral anticoagulant started before its PBS listing was warfarin until then.
    for i, m in enumerate(list(medications)):
        listed = cfg["listed"].get(m.drug)
        if listed is None or m.started >= listed or m.stopped is not None:
            continue
        changed = min(listed + timedelta(days=rng.randint(0, cfg["changed_within_days"])), end)
        if changed <= m.started or changed >= end - timedelta(days=30):
            continue
        before = entry(cfg["before_listing"], m.drug_class, m.started)
        medications.append(stop(before, changed, cfg["changed_reason"]))
        medications[i] = replace(m, started=changed)

    for rule in cfg["switched"]:
        for i, m in enumerate(list(medications)):
            if m.drug_class != rule["drug_class"] or m.stopped is not None:
                continue
            u, which, reason, when = rng.random(), rng.random(), rng.random(), rng.random()
            if m.drug not in rule.get("now", [m.drug]) or u >= rule["share"]:
                continue
            options = {
                d: w
                for d, w in rule.get("before", class_drugs[m.drug_class]).items()
                if d != m.drug
            }
            if not options:
                continue
            room = (end - m.started).days - 44
            if room < 30:
                # A recent start is the change itself: the earlier medicine came before it.
                earlier = m.started - timedelta(days=180 + int(when * 1200))
                before = entry(_pick(which, options), m.drug_class, earlier)
                medications.append(stop(before, m.started, _pick(reason, rule["reasons"])))
                continue
            changed = m.started + timedelta(days=30 + int(when * min(room - 30, 700)))
            before = entry(_pick(which, options), m.drug_class, m.started)
            medications.append(stop(before, changed, _pick(reason, rule["reasons"])))
            medications[i] = replace(m, started=changed)

    for rule in cfg["ceased"]:
        u, reason, when, long = rng.random(), rng.random(), rng.random(), rng.random()
        onset = conditions.get(rule["condition"])
        if onset is None or any(m.drug_class == rule["drug_class"] for m in medications):
            continue
        room = (end - onset).days - 60
        if u >= rule["share"] or room < 60:
            continue
        started = onset + timedelta(days=int(when * (room - 30)))
        stopped = min(started + timedelta(days=30 + int(long * 690)), end - timedelta(days=14))
        drug = _pick(rng.random(), class_drugs[rule["drug_class"]])
        medications.append(
            stop(entry(drug, rule["drug_class"], started), stopped, _pick(reason, rule["reasons"]))
        )
    return replace(
        record, medications=tuple(sorted(medications, key=lambda m: (m.started, m.drug)))
    )


def adverse_effects(cfg: dict[str, Any]) -> set[str]:
    """Every reason for stopping a medicine that is an adverse effect of it."""
    rules = [*cfg["switched"], *cfg["ceased"]]
    return {reason for rule in rules for reason in rule.get("adverse_effects", [])}


def allergy_list(
    rng: random.Random,
    record: PatientRecord,
    age: int,
    band: int,
    cfg: dict[str, Any],
    past: dict[str, Any],
    moiety: Any,
    end: date,
) -> PatientRecord:
    """Give the record its allergy and adverse reaction list ([allergies] in cohort.toml).

    Every medicine stopped for an adverse effect has an entry, recorded the day it was
    stopped. Further entries are drawn: how many, what each names, what happened, and how it
    was recorded. `moiety(drug)` gives a drug's drugref moiety, or None.
    """
    p = record.person
    entries: list[AllergyEntry] = []
    effects = adverse_effects(past)
    for m in record.medications:
        if m.stopped is not None and m.reason_stopped in effects:
            entries.append(
                AllergyEntry(
                    substance=m.drug,
                    category="drug",
                    group=None,
                    kind="adverse_effect",
                    reaction=m.reason_stopped,
                    source="documented",
                    recorded=m.stopped,
                    drugref=m.drugref,
                )
            )
    taken_classes = {m.drug_class for m in record.medications}
    taken_drugs = {m.drug for m in record.medications}
    any_entry, count, asked = rng.random(), rng.random(), rng.random()
    if any_entry < cfg["any_by_age"][band] * cfg["sex_factor"][p.sex]:
        adult = date(p.born.year + 18, p.born.month, min(p.born.day, 28))
        agents = cfg["agents"]
        seen: set[str] = set()
        for _ in range(int(_pick(count, cfg["entries"]))):
            draws = [rng.random() for _ in range(6)]
            group = _pick(draws[0], {k: a["share"] for k, a in agents.items()})
            agent = agents[group]
            substance = _pick(draws[1], agent["substances"])
            recorded = _between(rng, adult, end)
            if substance in seen:
                continue
            seen.add(substance)
            # Not an entry against what the patient takes: the list never contradicts the
            # medicines ([allergies.agents] `not_with_classes` and `not_with_drugs`).
            if taken_classes & set(agent.get("not_with_classes", ())) or taken_drugs & set(
                agent.get("not_with_drugs", ())
            ):
                continue
            reaction = _pick(draws[2], cfg["reactions"][agent["reactions"]])
            as_allergy = agent.get("recorded_as_allergy", cfg["recorded_as_allergy"])
            severity = None
            if reaction != "not known" and draws[4] < cfg["severity_recorded"]:
                severity = (
                    "severe"
                    if reaction in SEVERE
                    else "moderate"
                    if reaction in MODERATE
                    else "mild"
                )
            category = agent.get("category", "drug")
            entries.append(
                AllergyEntry(
                    substance=substance,
                    category=category,
                    group=group,
                    kind="allergy" if draws[3] < as_allergy else "adverse_effect",
                    reaction=None if reaction == "not known" else reaction,
                    source="patient_stated" if draws[5] < cfg["patient_stated"] else "documented",
                    recorded=recorded,
                    severity=severity,
                    drugref=moiety(substance) if category == "drug" else None,
                )
            )
    unasked = "not_asked" if asked < cfg["not_asked"] else "none_known"
    status = "recorded" if entries else unasked
    return replace(
        record,
        allergies=tuple(sorted(entries, key=lambda a: (a.recorded, a.substance))),
        allergy_status=status,
    )


def with_adrenaline_device(
    record: PatientRecord, device: Callable[[date], MedicationEntry]
) -> PatientRecord:
    """Add one adrenaline device for an adult whose allergy list has a food anaphylaxis.

    ASCIA recommends a device for a history of anaphylaxis at continuing risk, and a food may
    be met again (the maintainer, 2026-12-16, #105; a child's is in child_conditions.py). It
    starts on the day the first such entry was recorded: `device(day)` makes the medicine. An
    anaphylaxis to a drug brings none, as the drug is avoided.
    """
    days = [
        a.recorded for a in record.allergies if a.group == "foods" and a.reaction == ANAPHYLAXIS
    ]
    if not days:
        return record
    held = (*record.medications, device(min(days)))
    return replace(record, medications=tuple(sorted(held, key=lambda m: (m.started, m.drug))))
