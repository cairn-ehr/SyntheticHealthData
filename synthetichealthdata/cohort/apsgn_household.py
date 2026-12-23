"""The household of a child with post-streptococcal glomerulonephritis: the brothers and sisters
who are patients of the clinic are asked in, examined and given penicillin by their state's rule.

The clinic's note of the diagnosis (apsgn_notes.clinic_note) ends "Household to come in for skin
check, blood pressure and urine dipstick". `drawn` draws whether that household comes and when,
once for all of it, and `contact_record` writes each brother's or sister's visit: a weight, a
blood pressure, the skin, a dipstick, and one injection of penicillin where the state's protocol
gives it. Nothing is found: a case that only a urine test would show is not modelled.

The two halves are joined in children.with_households, as one child's illness changes another
child's record. Every figure is [household] of data/apsgn.toml (`cfg`) with its source or marked
as a judgement; the design is docs/superpowers/specs/2026-12-23-apsgn-design.md.
"""

from __future__ import annotations

import random
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort import apsgn
from synthetichealthdata.cohort.acute import MONTH_DAYS, _years
from synthetichealthdata.cohort.apsgn_notes import _note
from synthetichealthdata.cohort.apsgn_record import _pressure, busy_days
from synthetichealthdata.cohort.child_conditions import YEAR_DAYS
from synthetichealthdata.cohort.courses import _course
from synthetichealthdata.cohort.ed_summaries import merged
from synthetichealthdata.cohort.growth import Growth, measure
from synthetichealthdata.cohort.model import (
    Clinician,
    Document,
    Encounter,
    MedicationEntry,
    Observation,
    PatientRecord,
)
from synthetichealthdata.cohort.nurse_visits import age_in_words
from synthetichealthdata.cohort.rendering import _day
from synthetichealthdata.cohort.skin_sores import INJECTION, NUMBERS, _free, with_medicines
from synthetichealthdata.cohort.visits import BP_UNIT

PRESENTATION = "apsgn_contact"
"""`presentation` in the facts of a contact's note: the child does not have the illness."""


@dataclass(frozen=True)
class Contact:
    """A brother's or sister's illness, which brings a child to the clinic to be examined."""

    of: str
    """The id of the note of the diagnosis, in the brother's or sister's record."""
    due: date
    """The day the household is asked to come in."""


def drawn(rng: random.Random, note: Document, cfg: dict[str, Any]) -> Contact | None:
    """What the diagnosis in `note` (the clinic's `-GN-1`) asks of the child's household, or None
    for a household that does not come: none is asked where the note notified nobody, as no
    contact is traced in a state where the illness is not notifiable. Both draws are taken
    either way."""
    h = cfg["household"]
    comes, after = rng.random() < h["comes"], rng.randint(*h["days"])
    if not (comes and note.facts["notified"]):
        return None
    return Contact(note.id, note.written.date() + timedelta(days=after))


def contact_record(
    streams: Callable[..., random.Random],
    record: PatientRecord,
    growth: Growth,
    gps: tuple[Clinician, ...],
    zone: ZoneInfo,
    as_of: date,
    contacts: Sequence[Contact],
    cfg: dict[str, Any],
    sores: dict[str, Any],
    acute: dict[str, Any],
    growth_cfg: dict[str, Any],
    usual_gp: float,
    uncoded: float,
) -> PatientRecord:
    """`record` with the child's visit for each of `contacts` before `as_of`: the encounter
    (`-K001` on), its note (`-GNH-1` on), the weight, the blood pressure and the injection.
    `streams(contact.of)` is the stream of one visit, so that no visit moves another. `cfg` is
    apsgn.toml, `sores` skin_sores.toml (the injection, and where sores are); the rest is as in
    apsgn_record.py.

    A child who has the illness on record is not seen as a contact: the clinic's note of the
    child's own illness was drawn first and quotes the weights before it. Nor is one born after
    the day of the visit."""
    person, pid = record.person, record.person.id
    if any(d.id == f"{pid}-GN-1" for d in record.documents):
        return record
    h, w = cfg["household"], cfg["wording"]
    busy = busy_days(record, gps)
    others = [g for g in gps if g != record.gp]
    encounters: list[Encounter] = []
    observations: list[Observation] = []
    documents: list[Document] = []
    medications: list[MedicationEntry] = []
    for contact in sorted(contacts, key=lambda c: c.due):
        rng = streams(contact.of)
        day = _free(contact.due, busy.__contains__, as_of)
        if day >= as_of or day < person.birth_date:  # too late to be on record, or not yet born
            continue
        busy.add(day)
        n = len(encounters) + 1
        visit, id_ = f"{pid}-K{n:03d}", f"{pid}-GNH-{n}"
        gp = record.gp
        if others and rng.random() >= usual_gp:
            gp = others[rng.randrange(len(others))]
        at = datetime.combine(day, time(rng.randint(8, 16), rng.choice((0, 15, 30, 45))), zone)
        months = (day - person.birth_date).days / MONTH_DAYS
        kg = measure(growth, person.sex, months, rng, growth_cfg)["weight"]
        age = (day - person.birth_date).days / YEAR_DAYS
        systolic, diastolic = _pressure(rng, apsgn.p95(person.sex, age, cfg), None, cfg)
        # Every draw is taken, whatever the child is found with and given.
        has_sores = rng.random() < h["sores"]
        site = rng.choices(sores["sites"], [s["weight"] for s in sores["sites"]])[0]["back"]
        count = NUMBERS[rng.randint(2, 4)].capitalize()
        injection = _course(rng, INJECTION, sores["regimens"][INJECTION], kg,
                            _years(person.birth_date, day), day, True,
                            with_medicines(acute, sores), uncoded)  # fmt: skip
        assert injection is not None  # it is given at every weight
        # One injection lasts some weeks: a child given one that recently is not given another.
        last = max((m.started for m in (*record.medications, *medications)
                    if m.drug == INJECTION and m.started <= day), default=None)  # fmt: skip
        recent = last is not None and (day - last).days < sores["visits"]["apart_days"]
        low, high = h["penicillin"][person.state]
        due = has_sores or low <= age < high
        given = due and not recent
        if given:
            medications.append(injection)
            plan = f"{injection.line}, given today."
        elif due and last is not None:
            plan = w["contact_recent"].format(day=_day(last))
        else:
            plan = w["contact_none"]
        skin = w["contact_sores"].format(count=count, site=site) if has_sores else w["skin_clear"]
        encounters.append(Encounter(visit, at, gp, "in_person", "household contact", id_))
        observations += [
            Observation(at, "weight", kg, "kg", None, visit, id_),
            Observation(at, "blood_pressure", systolic, BP_UNIT, diastolic, visit, id_),
        ]
        lines = [
            f"Age {age_in_words(person.birth_date, day)}. {w['contact']}",
            f"Examination: Weight {kg:g} kg. BP {systolic}/{diastolic}. No oedema. {skin}",
            "Urine dipstick: no blood, no protein.",
            "Plan:",
            f" - {plan}",
            f" - {w['contact_return']}",
        ]
        documents.append(
            _note(id_, "Household contact: post-streptococcal glomerulonephritis", at, gp, lines, {
                "presentation": PRESENTATION,
                "contact_of": contact.of,
                "sores": has_sores,
                "weight_kg": kg,
                "bp": f"{systolic}/{diastolic}",
                "dipstick": {"blood": "none", "protein": "none"},
                "medications": [injection.line] if given else [],
            })
        )  # fmt: skip
    if not encounters:
        return record
    return merged(record, medications, encounters, observations, documents, as_of)
