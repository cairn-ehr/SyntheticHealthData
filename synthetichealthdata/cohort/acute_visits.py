"""The GP's visits for a child's acute illnesses, the note of each, and the courses written.

Each illness of acute.py is a first visit, with a note whose plan may write a short course of a
medicine, give a safety net and ask for a review. A review the child came back for is a second
visit with a note of its own that names the first; one not attended is left open in the record.
Every fact a note states is in the record (the medicine, the temperature, the weight) and in its
`facts`. The research is in "research_notes/Children, November 2026/acute_episodes.md".
"""

from __future__ import annotations

import random
from dataclasses import replace
from datetime import date, datetime, time, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort.acute import (
    MONTH_DAYS,
    Illness,
    _count,
    _years,
    histories,
    prescription,
)
from synthetichealthdata.cohort.growth import Growth, measure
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

COURSE_DONE = "course completed"
"""The reason_stopped of a short course that ran its days."""
TEMPERATURE_UNIT = "Cel"


def _course(
    rng: random.Random,
    drug: str,
    regimen: dict[str, Any],
    kg: float,
    years: int,
    day: date,
    indigenous: bool,
    cfg: dict[str, Any],
    uncoded: float,
) -> MedicationEntry | None:
    """The course of `drug` written on `day`, or None where it is not given at this weight."""
    coded = rng.random() >= uncoded  # taken whether or not the medicine is given
    written = prescription(drug, regimen, kg, years, indigenous, cfg)
    if written is None:
        return None
    form, strength, directions, pbs = written
    drug_class = cfg["medicines"][drug]["drug_class"]
    return MedicationEntry(
        drug=drug,
        drug_class=drug_class,
        concepts=(drug_class,),
        started=day,
        stopped=day + timedelta(days=regimen["days"]),
        drugref=moiety_of(drug) if coded else None,
        pbs_code=pbs,
        form=form,
        strength=strength,
        directions=directions,
        reason_stopped=COURSE_DONE,
    )


def _temperature(rng: random.Random, febrile: bool, cfg: dict[str, Any]) -> float:
    low, high = cfg["visits"]["febrile" if febrile else "afebrile"]
    return round(rng.uniform(low, high), 1)


def _weight_based(drug: str | None, cfg: dict[str, Any]) -> bool:
    med = cfg["medicines"].get(drug or "", {})
    return "liquids" in med or "by_weight" in med


def acute_visits(
    rng: random.Random,
    record: PatientRecord,
    illnesses: list[Illness],
    growth: Growth,
    gps: tuple[Clinician, ...],
    zone: ZoneInfo,
    as_of: date,
    cfg: dict[str, Any],
    growth_cfg: dict[str, Any],
    usual_gp: float,
    uncoded: float,
) -> PatientRecord:
    """The record with a visit and a note for each illness and each review attended, and the
    courses written at them; a course still running at `as_of` is left open. `cfg` is the whole
    of acute.toml; `usual_gp` the share of visits with the child's own GP, `uncoded` the share
    of medicines left without a drugref code ([encounters] and [coding] in cohort.toml)."""
    person = record.person
    indigenous = person.indigenous_status in ("1", "2", "3")
    others = [g for g in gps if g != record.gp]
    encounters, observations, documents = [], [], []
    medications: list[MedicationEntry] = []
    visit = 0

    def seen(when: datetime, clinician: Clinician, reason: str, doc: Document,
             measured: dict[str, float]) -> None:  # fmt: skip
        nonlocal visit
        visit += 1
        visit_id = f"{person.id}-A{visit:03d}"
        encounters.append(Encounter(visit_id, when, clinician, "in_person", reason, doc.id))
        documents.append(doc)
        for kind, (value, unit) in {
            "temperature": (measured.get("temperature"), TEMPERATURE_UNIT),
            "weight": (measured.get("weight"), "kg"),
        }.items():
            if value is not None:
                observations.append(Observation(when, kind, value, unit, None, visit_id, doc.id))

    for n, ill in enumerate(illnesses, 1):
        p = cfg["presentations"][ill.presentation]
        months = (ill.day - person.birth_date).days / MONTH_DAYS
        years = _years(person.birth_date, ill.day)
        when = datetime.combine(
            ill.day, time(rng.randint(8, 17), rng.choice((0, 15, 30, 45))), zone
        )
        clinician = record.gp
        if others and rng.random() >= usual_gp:
            clinician = others[rng.randrange(len(others))]
        kg = measure(growth, person.sex, months, rng, growth_cfg)["weight"]
        weighed = years < cfg["visits"]["weighed_under_years"] or _weight_based(ill.treatment, cfg)
        # No temperature is taken for an illness that never brings a fever: a cut, impetigo.
        taken = p["febrile"] > 0
        reading = _temperature(rng, ill.febrile, cfg)
        measured = {"temperature": reading} if taken else {}
        if weighed:
            measured["weight"] = kg
        history = rng.choice(histories(p, months)).format(days=_count(ill.days_ill, "day"))
        findings, plan_line = rng.choice(p["findings"]), rng.choice(p["plan"])
        netted = rng.random() < cfg["visits"]["safety_net"]
        course = None
        if ill.treatment:
            regimen = p["treatments"][ill.treatment]
            course = _course(rng, ill.treatment, regimen, kg, years, ill.day, indigenous, cfg,
                             uncoded)  # fmt: skip
        examined = [f"Temperature {reading:.1f} C."] if taken else []
        if weighed:
            examined.append(f"Weight {kg:g} kg.")
        examination = " ".join([*examined, findings])
        plan = [plan_line]
        if course:
            medications.append(course)
            plan.append(f"{course.line}.")
        if netted:
            plan.append(p["advice"])
        if ill.review:
            plan.append(f"Review in {_count((ill.review - ill.day).days, 'day')}.")
        first_id = f"{person.id}-ACU-{n}"
        age = age_in_words(person.birth_date, ill.day)
        lines = [f"Age {age}.", f"History: {history}", f"Examination: {examination}",
                 f"Assessment: {p['label']}.", "Plan:", *[f" - {x}" for x in plan]]  # fmt: skip
        doc = Document(
            id=first_id,
            kind="progress_note",
            written=when,
            author=clinician,
            title=p["label"],
            text="\n".join(lines),
            facts={
                "age": age,
                "presentation": ill.presentation,
                "problems": [p["label"]],
                "temperature_c": measured.get("temperature"),
                "weight_kg": measured.get("weight"),
                "medications": [course.line] if course else [],
                "safety_net": netted,
                "review_due": ill.review.isoformat() if ill.review else None,
            },
        )
        seen(when, clinician, "acute illness", doc, measured)
        if not (ill.review and ill.reviewed):
            continue
        # The review, with the GP who asked for it.
        back = datetime.combine(
            ill.review, time(rng.randint(8, 17), rng.choice((0, 15, 30, 45))), zone
        )
        hot = ill.febrile and not ill.settling
        reading = _temperature(rng, hot, cfg)
        again = {"temperature": reading} if taken else {}
        plan = []
        later = None
        if ill.settling:
            plan.append("Settling as expected; no further review needed.")
        elif ill.treatment is None and p.get("treatments"):
            drug, regimen = next(iter(p["treatments"].items()))
            later = _course(rng, drug, regimen, kg, years, ill.review, indigenous, cfg, uncoded)
        if later:
            medications.append(later)
            plan.append(f"Not settling: {later.line}.")
            if _weight_based(later.drug, cfg):  # the dose is the weight's: the note gives it
                again["weight"] = kg
        elif not ill.settling:
            plan.append("Not settling: supportive care continues.")
            plan.append(p["advice"])
        examination = f"Temperature {reading:.1f} C. " if taken else ""
        if "weight" in again:
            examination += f"Weight {kg:g} kg. "
        lines = [f"Review of {p['label'].lower()}, seen {ill.day.day} {ill.day:%B %Y}.",
                 f"Examination: {examination}{p['settled' if ill.settling else 'unsettled']}",
                 "Plan:", *[f" - {x}" for x in plan]]  # fmt: skip
        doc = Document(
            id=f"{person.id}-ACU-{n}R",
            kind="progress_note",
            written=back,
            author=clinician,
            title=f"Review: {p['label']}",
            text="\n".join(lines),
            facts={
                "review_of": first_id,
                "presentation": ill.presentation,
                "problems": [p["label"]],
                "settling": ill.settling,
                "temperature_c": again.get("temperature"),
                "weight_kg": again.get("weight"),
                "medications": [later.line] if later else [],
            },
        )
        seen(back, clinician, "review", doc, again)
    # A course still running at the as-of date is current: its end is not yet in the record.
    medications = [
        m if m.stopped and m.stopped <= as_of else replace(m, stopped=None, reason_stopped=None)
        for m in medications
    ]
    return replace(
        record,
        medications=tuple(sorted((*record.medications, *medications), key=lambda m: m.started)),
        encounters=tuple(sorted((*record.encounters, *encounters), key=lambda e: e.when)),
        observations=tuple(
            sorted((*record.observations, *observations), key=lambda o: (o.taken, o.kind))
        ),
        documents=tuple(sorted((*record.documents, *documents), key=lambda d: d.written)),
    )
