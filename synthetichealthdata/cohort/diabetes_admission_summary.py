"""What the admission at the diagnosis of type 1 diabetes brings to a child's record.

`diabetes_admission.draw_admission` draws the stay; `admission_record` writes its documents:

- the GP's note of the visit before it, where there was one: the visit that sent the child in the
  same day (`-DMR-1`, with the fingerprick glucose where one was recorded), or a visit some days
  before at which the diagnosis was not made;
- the ward's discharge summary (`-DMA-1`), laid out as every ward summary of a child
  (`ward_summaries.summary_lines`), with the results on arrival, the days in intensive care, the
  insulin and the glucagon the child goes home on;
- the GP's note filing it on the next working day (`-DMAF-1`).

Each is in the record if its own day is in the history and before the as-of date, so a child
still in hospital then has the GP's note alone (as #96 rules for any stay). The condition and
its medicines are `condition_visits`'s: the summary reads them from the record, and states no
medicine that is not there. The wording is [admission.wording] of diabetes.toml, illustrative,
for test data. The design is docs/superpowers/specs/2026-12-15-diabetes-admission-design.md.
"""

from __future__ import annotations

import random
from datetime import date, datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort.acute import MONTH_DAYS
from synthetichealthdata.cohort.adhd_letters import FILED_EARLY
from synthetichealthdata.cohort.child_conditions import YEAR_DAYS
from synthetichealthdata.cohort.child_monitoring import ngsp
from synthetichealthdata.cohort.diabetes_admission import DiabetesAdmission
from synthetichealthdata.cohort.diabetes_letters import _printed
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
from synthetichealthdata.cohort.rendering import Context, _day, _person
from synthetichealthdata.cohort.ward_stays import WardStay
from synthetichealthdata.cohort.ward_summaries import medicine_lines, summary_lines
from synthetichealthdata.cohort.workdays import working_day

PRESENTATION = "new_type_1_diabetes"
"""The stay's `presentation` in a summary's facts: no key of ward.toml, whose stays are drawn
by ward_stays.py."""
DISCHARGE_CLASSES = ("insulin", "glucagon")
"""The drug classes of the medicines the child goes home on."""


def gp_note(
    record: PatientRecord,
    stay: DiabetesAdmission,
    gp: Clinician,
    kg: float,
    pick: int,
    cfg: dict[str, Any],
) -> tuple[Document, Encounter, list[Observation]]:
    """The note of the GP visit before the admission, its encounter and what was measured.

    A same-day referral's note suspects diabetes, gives the weight (`kg`, the hospital's: the
    child was weighed once that day) and the fingerprick glucose where one was recorded ("HI"
    over what a meter shows, [admission].meter_high), and sends the child in. A visit days
    before did not make the diagnosis: its note names another cause, orders nothing and records
    no weight (none is drawn for that day, so none can disagree with the weight lost since).
    `pick` chooses among the wording's alternatives; a delayed visit's history, findings,
    assessment and plan are one alternative, read across the four lists, of those whose
    `from_years` the child has reached."""
    assert stay.gp_seen is not None
    pid, words = record.person.id, cfg["admission"]["wording"]
    age = age_in_words(record.person.birth_date, stay.gp_seen.date())
    referred = stay.route == "same_day"
    reading = None
    if referred:
        w = words["referred"]
        history = w["history"][pick % len(w["history"])]
        findings = f"Weight {kg:g} kg. " + w["findings"][pick % len(w["findings"])]
        assessment, plan = w["assessment"], w["plan"]
        if stay.fingerprick is not None:
            limit = cfg["admission"]["meter_high"]
            high = stay.fingerprick > limit
            reading = "HI" if high else f"{stay.fingerprick:.1f}"
            text = w["glucose_high"] if high else w["glucose"]
            findings += " " + text.format(value=reading, limit=limit)
    else:
        w = words["delayed"]
        # Only the alternatives that fit the child's age: a toddler has no school, and no dry bed.
        years = (stay.gp_seen.date() - record.person.born).days / YEAR_DAYS
        fitting = [k for k, least in enumerate(w["from_years"]) if years >= least]
        k = fitting[pick % len(fitting)]
        history, findings = w["history"][k], w["findings"][k]
        assessment, plan = w["assessment"][k], w["plan"][k]
    lines = [
        f"Age {age}.",
        f"History: {history}",
        f"Examination: {findings}",
        f"Assessment: {assessment}",
        "Plan:",
        f" - {plan}",
    ]
    visit_id = f"{pid}-DA001"
    note = Document(
        id=f"{pid}-DMR-1",
        kind="progress_note",
        written=stay.gp_seen,
        author=gp,
        title=assessment.rstrip("."),
        text="\n".join(lines),
        facts={
            "age": age,
            "presentation": PRESENTATION,
            "problems": [assessment.rstrip(".")],
            "weight_kg": kg if referred else None,
            "fingerprick": reading,
            "referred_to": "emergency department" if referred else None,
        },
    )
    encounter = Encounter(visit_id, stay.gp_seen, gp, "in_person", "acute illness", note.id)
    weighed = Observation(stay.gp_seen, "weight", kg, "kg", None, visit_id, note.id)
    return note, encounter, [weighed] if referred else []


def _results(stay: DiabetesAdmission) -> tuple[str, dict[str, Any]]:
    """The results on arrival, as the summary's line and as its facts (the same figures)."""
    ifcc = _printed("hba1c_ifcc", stay.hba1c)
    pct = _printed("hba1c_ngsp", ngsp(stay.hba1c))
    line = (
        f"On arrival: glucose {stay.glucose:.1f} mmol/L, venous pH {stay.ph:.2f}, bicarbonate"
        f" {stay.bicarbonate} mmol/L, blood ketones {stay.ketones:.1f} mmol/L."
        f" HbA1c {ifcc} mmol/mol ({pct}%)."
    )
    facts = {
        "glucose_mmol_l": stay.glucose,
        "ph": stay.ph,
        "bicarbonate_mmol_l": stay.bicarbonate,
        "ketones_mmol_l": stay.ketones,
        "hba1c_ifcc": float(ifcc),
        "hba1c_ngsp": float(pct),
    }
    return line, facts


def summary(
    record: PatientRecord,
    stay: DiabetesAdmission,
    hospital: str,
    gp: Clinician | None,
    kg: float,
    pick: int,
    doctors: tuple[Clinician, Clinician],
    cfg: dict[str, Any],
) -> Document:
    """The ward's discharge summary of `stay` at `hospital`, written at the discharge by
    `doctors` (the resident, for the consultant). `gp` is the GP who sent the child in that
    day, or None; `kg` the weight on arrival; `pick` chooses the history's wording.

    The medicines are read from `record`: new are the insulin and the glucagon started on the
    day of arrival (`condition_visits` starts them there), unchanged every other medicine the
    child is on at the discharge."""
    pid, words = record.person.id, cfg["admission"]["wording"]
    day, home = stay.arrived.date(), stay.home
    in_dka = stay.dka != "none"
    referred = stay.route == "same_day" and gp is not None
    ward_stay = WardStay(
        presentation=PRESENTATION,
        course=stay.dka,
        route="referred" if referred else "direct",
        arrived=stay.arrived,
        admitted=stay.admitted,
        discharged=stay.discharged,
        triage=stay.triage,
        hospital=hospital,
        gp=gp if referred else None,
        gp_seen=stay.gp_seen if referred else None,
        follows=None,
    )
    taking = [m for m in record.medications if m.active_on(home)]
    new = [m for m in taking if m.started == day and m.drug_class in DISCHARGE_CLASSES]
    # As the clinic's letters tell the regimen (diabetes_letters.py): injections have glargine.
    pump = not any(m.drug == "insulin glargine" for m in new)
    days = stay.intensive_care_days
    course = []
    if days:  # intensive care came first
        course.append(words["intensive_care"].format(days=f"{days} day{'s' if days != 1 else ''}"))
    course += [words["course"][stay.dka], words["regimen"]["pump" if pump else "injections"],
               words["taught"]]  # fmt: skip
    histories = words["history"]["dka" if in_dka else "none"]
    results, figures = _results(stay)
    diagnosis = words["diagnosis"][stay.dka] + "."
    recommendations = words["recommendations"]
    allergies = Context(record, day).allergies()  # as discharge.py states them
    lines = summary_lines(
        record,
        ward_stay,
        {"label": words["label"]},
        {
            "diagnosis": diagnosis,
            "recommendations": recommendations,
            "history": histories[pick % len(histories)],
            "information": words["information"],
            "investigations": f"{results} {words['screened']}",
        },
        f"Weight {kg:g} kg. {words['examined'][stay.dka]}",
        " ".join(course),
        medicine_lines(
            "; ".join(m.line for m in new) or None,
            None,
            None,
            [m.line for m in taking if m not in new],
        ),
        allergies,
        doctors,
    )
    return Document(
        id=f"{pid}-DMA-1",
        kind="discharge_summary",
        written=stay.discharged,
        author=doctors[0],
        title="Discharge summary",
        text="\n".join(lines),
        facts={
            # The keys of any ward summary of a child (ward_summaries.py), then the stay's own.
            "ward": {
                "route": ward_stay.route,
                "presentation": PRESENTATION,
                "course": stay.dka,
                "hospital": hospital,
                "arrived": stay.arrived.isoformat(),
                "admitted": stay.admitted.isoformat(),
                "discharged": stay.discharged.isoformat(),
                "triage": stay.triage,
                "temperature_c": None,
                "weight_kg": kg,
                "diagnosis": diagnosis,
                "iv": None,
                "continues": None,
                "stopped": None,
                "recommendations": recommendations,
                "answers": f"{pid}-DMR-1" if referred else None,
                "follows": None,
                "dka": stay.dka,
                "intensive_care_days": days,
                "regimen": "pump" if pump else "injections",
                "started": [m.line for m in new],
                **figures,
            },
            "medications": [m.line for m in taking],
            "allergies": allergies,
        },
        recipient=gp if referred else record.gp,
        specialty="Paediatrics",
    )


def filing_note(
    letter: Document, started: list[MedicationEntry], author: Clinician, filed: date, zone: ZoneInfo
) -> Document:
    """The GP's note filing the discharge summary `letter` on `filed`, at `FILED_EARLY`: the
    diagnosis and the medicines `started` in hospital join the record."""
    lines = [
        f"Correspondence: discharge summary of {_day(letter.written)},"
        f" {letter.facts['ward']['hospital']}.",
        "Type 1 diabetes diagnosed in hospital: added to the problem list.",
        *(f"Started in hospital: {m.line}." for m in started),
        "Medication list updated.",
    ]
    return Document(
        id=letter.id.replace("-DMA-", "-DMAF-"),
        kind="progress_note",
        written=datetime.combine(filed, FILED_EARLY, zone),
        author=author,
        title="Correspondence: discharge summary",
        text="\n".join(lines),
        facts={
            "condition": "type_1_diabetes",
            "visit": "correspondence",
            "letter": letter.id,
            "medicines": [m.drug for m in started],
        },
    )


def admission_record(
    rng: random.Random,
    record: PatientRecord,
    stay: DiabetesAdmission,
    growth: Growth,
    gps: tuple[Clinician, ...],
    zone: ZoneInfo,
    start: date,
    as_of: date,
    childrens: bool,
    cfg: dict[str, Any],
    ward: dict[str, Any],
    growth_cfg: dict[str, Any],
    usual_gp: float,
) -> PatientRecord:
    """The record with the documents of `stay` (this module's header), each where its own day
    is on or after `start` and before `as_of`. `record` already holds the condition and its
    medicines (`condition_visits`); `childrens` is whether the child's hospital is the
    children's (`ed_visits.childrens_hospital`); `cfg` is diabetes.toml, `ward` ward.toml (the
    hospitals' names), `growth_cfg` [growth] of children.toml; the child's own GP is the one
    seen before the admission for `usual_gp` of children.

    Always drawn, in this order, whatever is written: the wording, the weight on arrival, who
    the GP was, the resident and the consultant."""
    person = record.person
    name = ward["ward"]["childrens" if childrens else "general"]
    hospital = name.format(state=person.state)
    pick = rng.randrange(60)  # a multiple of every list's length: each alternative as likely
    months = (stay.arrived.date() - person.born).days / MONTH_DAYS
    kg = measure(growth, person.sex, months, rng, growth_cfg)["weight"]
    others = [g for g in gps if g != record.gp]
    gp = record.gp
    if rng.random() >= usual_gp and others:
        gp = others[rng.randrange(len(others))]
    doctors = _person(rng, hospital), _person(rng, hospital)

    documents: list[Document] = []
    encounters: list[Encounter] = []
    observations: list[Observation] = []
    noted = stay.gp_seen is not None and start <= stay.gp_seen.date() < as_of
    if noted:
        note, encounter, measured = gp_note(record, stay, gp, kg, pick, cfg)
        documents.append(note)
        encounters.append(encounter)
        observations += measured
    if start <= stay.home < as_of:
        # A referral before the history is not in the record: the summary then names no note.
        letter = summary(record, stay, hospital, gp if noted else None, kg, pick, doctors, cfg)
        documents.append(letter)
        filed = working_day(stay.home + timedelta(days=1))
        if filed < as_of:
            started = [m for m in record.medications if m.line in letter.facts["ward"]["started"]]
            documents.append(filing_note(letter, started, record.gp, filed, zone))
    return merged(record, [], encounters, observations, documents, as_of)
