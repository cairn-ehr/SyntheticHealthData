"""What a condition visit's note holds.

A visit of child_conditions.py's courses (diagnosis, review or resolution) is written as an
encounter, the weight and height measured that day, and a progress note: the age, a history and
findings drawn from the condition's `[notes]` texts in child_conditions.toml, an assessment, and
a plan of the visit's medicines. `_group` and `_for` are the two small questions the note asks of
a course: which `[notes]` table it reads, and which current medicines belong to it. `_medicine`
writes a medicine's entry, here so that the notes and the paediatrician's letters share it.
"""

from __future__ import annotations

import random
from datetime import date, datetime, time
from typing import TYPE_CHECKING, Any
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort.child_conditions import Course
from synthetichealthdata.cohort.medicines import moiety_of
from synthetichealthdata.cohort.model import (
    Clinician,
    Document,
    Encounter,
    MedicationEntry,
    Observation,
    PatientRecord,
)
from synthetichealthdata.cohort.nurse_visits import age_in_words
from synthetichealthdata.cohort.spec import parameters

if TYPE_CHECKING:  # Visit lives in condition_visits, which imports this module
    from synthetichealthdata.cohort.condition_visits import Visit


def _group(course: Course) -> str:
    """The key of [notes] and of [visits.reviews]: food allergies share one."""
    return "food_allergy" if course.condition.endswith("_allergy") else course.condition


def _for(c: Course, m: MedicationEntry, cfg: dict[str, Any]) -> bool:
    """Whether medicine `m` is for the condition of course `c`."""
    group = _group(c)
    if treatment := cfg["conditions"][c.condition].get("treatment"):
        tables = cfg["treatment"][treatment]["medicines"].values()
        # A medicine's own, and those it is taken `with` (insulin's glucagon kit).
        keys = {x for t in tables for k in t for x in (k, *cfg["medicines"][k].get("with", ()))}
        return m.drug_class in {cfg["medicines"][k]["drug_class"] for k in keys}
    if group == "asthma":
        return m.drug_class in ("saba", "ics", "ltra", "ics_laba")
    if group == "eczema":
        return m.drug_class == "topical_corticosteroid"
    return group == "food_allergy" and m.drug_class == "adrenaline_autoinjector" and c.adrenaline


def _medicine(
    key: str, started: date, coded: bool, cfg: dict[str, Any], step: int = 0
) -> MedicationEntry:
    """The entry for medicine `key`, at dose `step` of its `steps` (lowest first) if it has any."""
    m = cfg["medicines"][key]
    if "steps" not in m and step:
        raise ValueError(f"{key} has no steps, so no step {step}")
    m = {**m, **m["steps"][step]} if "steps" in m else m
    return MedicationEntry(
        drug=m["drug"],
        drug_class=m["drug_class"],
        concepts=tuple(parameters()["drug_concepts"].get(m["drug"], [m["drug_class"]])),
        started=started,
        drugref=moiety_of(m["drug"]) if coded else None,
        pbs_code=m["pbs"],
        form=m["form"],
        strength=m.get("strength"),  # none for insulin, whose dose is the child's own
        directions=m["directions"],
    )


def _write(
    rng: random.Random,
    visit: Visit,
    record: PatientRecord,
    measured: dict[str, float],
    current: dict[str, MedicationEntry],
    cfg: dict[str, Any],
    zone: ZoneInfo,
    usual_gp: float,
    others: list[Clinician],
    encounters: list[Encounter],
    observations: list[Observation],
    documents: list[Document],
) -> None:
    """The visit's encounter, measurements and note."""
    person, c = record.person, visit.course
    group = _group(c)
    cc = cfg["conditions"][c.condition]
    text = cfg["notes"][group][visit.kind]
    fill = {"allergen": cc.get("allergen", ""), "label": cc["label"], "reaction": c.reaction}
    when = datetime.combine(visit.day, time(rng.randint(8, 17), rng.choice((0, 15, 30, 45))), zone)
    clinician = record.gp
    if others and rng.random() >= usual_gp:
        clinician = others[rng.randrange(len(others))]
    history = rng.choice(text["history"]).format(**fill)
    findings = rng.choice(text["findings"]).format(**fill)
    medicines = list(visit.lines)
    if visit.kind == "review" and not visit.lines:
        medicines = [f"Continue {m.line}." for m in current.values() if _for(c, m, cfg)]
    plan = [rng.choice(text["plan"]).format(**fill), *medicines]
    action_plan = (
        group == "asthma"
        and visit.kind != "resolved"
        and (rng.random() < cfg["visits"]["action_plan"])
    )
    if action_plan:
        plan.append("Written asthma action plan given and explained.")
    if visit.review_due:
        plan.append(f"Review in {(visit.review_due - visit.day).days // 7} weeks.")
    examined = []
    if measured:
        examined = [f"Weight {measured['weight']:g} kg.", f"Height {measured['height']:g} cm."]
    n = len(documents) + 1
    doc_id = f"{person.id}-CON-{n}"
    visit_id = f"{person.id}-C{n:03d}"
    age = age_in_words(person.birth_date, visit.day)
    title = cc["label"] if visit.kind == "diagnosis" else f"{visit.kind.title()}: {cc['label']}"
    lines = [f"Age {age}.", f"History: {history}",
             f"Examination: {' '.join([*examined, findings])}",
             f"Assessment: {cc['label']}" + (" (resolved)." if visit.kind == "resolved" else "."),
             "Plan:", *[f" - {x}" for x in plan]]  # fmt: skip
    doc = Document(
        id=doc_id,
        kind="progress_note",
        written=when,
        author=clinician,
        title=title,
        text="\n".join(lines),
        facts={
            "age": age,
            "condition": c.condition,
            "visit": visit.kind,
            "problems": [cc["label"]],
            "weight_kg": measured.get("weight"),
            "height_cm": measured.get("height"),
            "plan_medicines": medicines,
            "action_plan": action_plan,
            "review_due": visit.review_due.isoformat() if visit.review_due else None,
        },
    )
    encounters.append(Encounter(visit_id, when, clinician, "in_person", "consultation", doc_id))
    documents.append(doc)
    for kind, unit in (("weight", "kg"), ("height", "cm")):
        if kind in measured:
            observations.append(
                Observation(when, kind, measured[kind], unit, None, visit_id, doc_id)
            )
