"""The emergency department's discharge summaries to a child's GP, and what they bring to the
record: the GP's referral note of a child the GP sent, and the GP's note filing a medicine the
department started.

Each visit of `ed_visits.draw_ed_visits` that ends in going home brings one summary, written at
the departure time by an emergency medicine registrar, to the GP who referred the child (route
2) or else the child's usual GP. A referral (route 2) is also a GP visit on the day, with a note
whose plan sends the child. A medicine the department starts to continue at home joins the
child's medicine list from the visit day, and the GP files it with a short note on the next
working day (the maintainer's decision 2, 2026-12-08, as built for ADHD letters).

Pure functions over a child's record, ed.toml (`cfg`) and acute.toml (`acute`, for the medicines,
the temperatures and the courses), on a stream of their own. The design is
docs/superpowers/specs/2026-12-08-emergency-department-summaries-design.md, "The summary" and
"Decided". The wording is illustrative, for test data, and for clinical review like everything
else in the cohort.
"""

from __future__ import annotations

import random
from dataclasses import replace
from datetime import date, datetime, time, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort.acute import MONTH_DAYS, _years
from synthetichealthdata.cohort.acute_visits import TEMPERATURE_UNIT, _temperature
from synthetichealthdata.cohort.adhd_letters import FILED_EARLY
from synthetichealthdata.cohort.courses import _course, restarted
from synthetichealthdata.cohort.ed_visits import EdVisit, draw_ed_visits, given_mg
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
from synthetichealthdata.cohort.rendering import Context, _day, _person, patient_named
from synthetichealthdata.cohort.workdays import working_day

WORDING = (
    "history", "findings", "investigations", "department", "department_young", "diagnosis",
    "advice", "follow_up", "follow_up_course",
)  # fmt: skip
"""A presentation's lists of wording in ed.toml; its `gp` table has three more."""


def wording(p: dict[str, Any], i: int) -> dict[str, str]:
    """Alternative `i` of each list of wording of presentation `p` (the GP note's as "gp.history"
    and so on). Within a presentation every list has the same length N, or length 1, which
    serves every index (ed.toml's header): so a wound's site is the same in every section."""
    lists = {k: p[k] for k in WORDING if k in p} | {f"gp.{k}": v for k, v in p["gp"].items()}
    return {k: v[i % len(v)] for k, v in lists.items()}


def alternatives(p: dict[str, Any]) -> int:
    """N, the number of alternatives of presentation `p`'s wording: its longest list."""
    return max(len(v) for v in (*(p[k] for k in WORDING if k in p), *p["gp"].values()))


def department_line(
    p: dict[str, Any], words: dict[str, str], kg: float, years: int, started: bool = False
) -> str:
    """What the department did, with the dose of its `given` for the child's weight and age
    written in ("{dose}" as "N mg"); `department_young`'s line where no dose is given. A child
    younger than `from_years` whom the department still sends home on the drug (`started`, by
    `young_regimen`) was given the dose too."""
    if "given" not in p:
        return words["department"]
    given = {k: v for k, v in p["given"].items() if k != "from_years"} if started else p["given"]
    mg = given_mg(given, kg, years)
    if mg is None:
        return words["department_young"]
    return words["department"].format(dose=f"{mg:g} mg")


def continued_drug(rng: random.Random, continues: dict[str, Any]) -> str | None:
    """The medicine the department starts to continue at home, by the shares of the
    presentation's `continues`: one draw, read against the shares added up in key order; None
    past their sum (or where the presentation continues none, the draw still taken)."""
    u, total = rng.random(), 0.0
    for drug, regimen in continues.items():
        total += regimen["share"]
        if u < total:
            return str(drug)
    return None


def young_regimen(
    rng: random.Random, continues: dict[str, Any], years: int
) -> tuple[str, dict[str, Any]] | None:
    """For a child younger than a regimen's `from_years` whose regimen has `young` ({share,
    days: [least, most]}): with `young`'s share, that drug and its regimen for a whole number of
    days drawn from `young`'s days; else None. The draws are taken only for such a child, so an
    older child's draws are as they were. The maintainer's ruling of 2026-12-09: RCH's "Avoid
    steroids" under 6 cautions against needless use; about half of them go home on 1 to 3 days
    of prednisolone after a moderate attack."""
    for drug, regimen in continues.items():
        young = regimen.get("young")
        if young and years < regimen.get("from_years", 0):
            if rng.random() >= young["share"]:
                return None
            return str(drug), {**regimen, "days": rng.randint(*young["days"])}
    return None


def _doctor(c: Clinician) -> str:
    return f"Dr {c.given} {c.family}"


def examination(reading: float | None, kg: float, findings: str) -> str:
    """The examination as a note gives it: the temperature (where one is taken), the weight,
    then the findings in words."""
    taken = f"Temperature {reading:.1f} C. " if reading is not None else ""
    return f"{taken}Weight {kg:g} kg. {findings}"


def summary_lines(
    record: PatientRecord,
    visit: EdVisit,
    words: dict[str, str],
    examined: str,
    given: str,
    medicines: str,
    usual: list[str],
    allergies: list[str],
    doctor: Clinician,
) -> list[str]:
    """The summary's text, by the design's "The summary": the header, who saw the child before
    (route 2 or 3), the presenting problem, examination, investigations, treatment in the
    department, diagnosis, medicines (the one started or continued, then `usual`, the others the
    child takes that day), allergies, advice and the follow-up asked of the GP."""
    gp = visit.gp if visit.route == "referred" and visit.gp else record.gp
    day = visit.arrived.date()
    heading, _ = patient_named(record, visit.hospital, day)
    years = record.person.age_on(day)
    age = str(years) if years >= 18 else age_in_words(record.person.birth_date, day)
    left = f"{visit.departed:%H:%M}"
    if visit.departed.date() != day:  # past midnight: the day is stated
        left = f"{_day(visit.departed)} {left}"
    before = []
    if visit.gp is not None and visit.gp_seen is not None:
        by, seen = visit.gp, _day(visit.gp_seen)
        if visit.route == "referred":
            before = [f"Referred by {_doctor(by)}, {by.practice}, seen there on {seen}."]
        else:
            before = [f"Seen by {_doctor(by)}, {by.practice}, on {seen}, and advised to come "
                      "if worse."]  # fmt: skip
    return [
        visit.hospital,
        "Emergency department discharge summary",
        _day(visit.departed),
        "",
        _doctor(gp),
        gp.practice,
        "",
        f"Re: {heading}, age {age}",
        "",
        f"Arrived {_day(visit.arrived)} {visit.arrived:%H:%M}. Departed {left}. "
        f"Triage category {visit.triage}.",
        *before,
        f"Presenting problem: {words['history']}",
        f"Examination: {examined}",
        f"Investigations: {words['investigations']}",
        f"Treatment in the department: {given}",
        f"Diagnosis: {words['diagnosis']}",
        f"Medicines: {medicines}",
        f"Usual medicines: {'; '.join(usual) if usual else 'none'}.",
        f"Allergies: {'; '.join(allergies)}.",
        f"Advice: {words['advice']}",
        f"Follow-up: {words['follow_up']}",
        "",
        _doctor(doctor),
        "Emergency medicine registrar",
    ]


def referral_note(
    record: PatientRecord,
    visit: EdVisit,
    n: int,
    p: dict[str, Any],
    words: dict[str, str],
    reading: float | None,
    kg: float,
) -> Document:
    """The GP's note of the visit that sent the child to the department (route 2), as
    acute_visits.py writes a first visit's: age, history, examination, assessment and a plan
    that refers, with the GP's reason."""
    assert visit.gp is not None and visit.gp_seen is not None
    age = age_in_words(record.person.birth_date, visit.gp_seen.date())
    lines = [
        f"Age {age}.",
        f"History: {words['gp.history']}",
        f"Examination: {examination(reading, kg, words['gp.findings'])}",
        f"Assessment: {p['label']}.",
        "Plan:",
        f" - Referred to the emergency department {words['gp.reason']}",
    ]
    return Document(
        id=f"{record.person.id}-EDR-{n}",
        kind="progress_note",
        written=visit.gp_seen,
        author=visit.gp,
        title=p["label"],
        text="\n".join(lines),
        facts={
            "age": age,
            "presentation": visit.presentation,
            "problems": [p["label"]],
            "temperature_c": reading,
            "weight_kg": kg,
            "referred_to": "emergency department",
        },
    )


def filing_note(summary: Document, entry: MedicationEntry, author: Clinician, filed: date,
                zone: ZoneInfo) -> Document:  # fmt: skip
    """The GP's note filing the medicine `summary` started, on the filing day at `FILED_EARLY`,
    as adhd_letters.filing_note files a paediatrician's start."""
    hospital = summary.facts["emergency"]["hospital"]
    lines = [
        f"Correspondence: emergency department summary of {_day(summary.written)}, {hospital}.",
        f"Started {entry.line}, as advised.",
        "Medication list updated.",
    ]
    return Document(
        id=summary.id.replace("-ED-", "-EDF-"),
        kind="progress_note",
        written=datetime.combine(filed, FILED_EARLY, zone),
        author=author,
        title="Correspondence: emergency department",
        text="\n".join(lines),
        facts={"visit": "correspondence", "letter": summary.id, "medicine": entry.drug},
    )


def merged(record: PatientRecord, medications: list[MedicationEntry], encounters: list[Encounter],
           observations: list[Observation], documents: list[Document],
           as_of: date) -> PatientRecord:  # fmt: skip
    """`record` with the new courses, encounters, observations and documents added in time
    order; a new course still running at `as_of` is left open (its end is not yet recorded)."""
    medications = [m.recorded_on(as_of) for m in medications]
    return replace(
        record,
        medications=tuple(sorted((*record.medications, *medications), key=lambda m: m.started)),
        encounters=tuple(sorted((*record.encounters, *encounters), key=lambda e: e.when)),
        observations=tuple(
            sorted((*record.observations, *observations), key=lambda o: (o.taken, o.kind))
        ),
        documents=tuple(sorted((*record.documents, *documents), key=lambda d: d.written)),
    )


def ed_record(
    rng: random.Random,
    record: PatientRecord,
    growth: Growth,
    gps: tuple[Clinician, ...],
    zone: ZoneInfo,
    start: date,
    as_of: date,
    cfg: dict[str, Any],
    acute: dict[str, Any],
    conditions: dict[str, Any],
    growth_cfg: dict[str, Any],
    usual_gp: float,
    uncoded: float,
) -> PatientRecord:
    """The record with each visit's summary, route 2's GP encounter and note, and the courses
    the department started with their filing notes.

    `cfg` is ed.toml, `acute` acute.toml, `conditions` child_conditions.toml, `growth_cfg`
    [growth] of children.toml; `usual_gp` and `uncoded` as acute_visits.acute_visits takes them.
    After the visits, for each, always and in this order: the wording's index, the weight, whether
    febrile and the temperature, the department's doctor, the medicine continued, the younger
    child's draws (`young_regimen`, taken only for a child younger than a regimen with `young`),
    and the course (when a medicine is chosen and the child is old enough for it, or
    `young_regimen` gave one). Only then is anything left out, so
    that moving `as_of` only drops what falls after it. A medicine the child is already taking
    (as a route 3 child the GP started it for) is continued, not started again. A visit whose
    course a GP's later visit started again while it ran (`courses.restarted`) is left out, as the
    GP's note does not know of it (#101). A child the GP
    sent who is still in the department at `as_of` (#96) has the GP's encounter and note alone:
    the summary is written when the child departs."""
    person = record.person
    pid = person.id
    indigenous = person.indigenous_status in ("1", "2", "3")
    visits = draw_ed_visits(rng, record, gps, zone, start, as_of, cfg, conditions, usual_gp, acute)
    end = datetime.combine(as_of, time(), zone)
    documents: list[Document] = []
    encounters: list[Encounter] = []
    observations: list[Observation] = []
    medications: list[MedicationEntry] = []
    n = 0
    for visit in visits:
        p = cfg["presentations"][visit.presentation]
        day = visit.arrived.date()
        years = _years(person.birth_date, day)
        words = wording(p, rng.randrange(alternatives(p)))
        months = (day - person.birth_date).days / MONTH_DAYS
        kg = measure(growth, person.sex, months, rng, growth_cfg)["weight"]
        febrile = rng.random() < p["febrile"]
        # Drawn always; stated only for a presentation that can bring a fever, as acute_visits.
        reading: float | None = _temperature(rng, febrile, acute)
        if p["febrile"] == 0:
            reading = None
        doctor = _person(rng, visit.hospital)
        continues = p.get("continues", {})
        drug = continued_drug(rng, continues)
        regimen = continues[drug] if drug else None
        if regimen and years < regimen.get("from_years", 0):
            regimen = None  # too young for it, but for `young`'s share, drawn next
        young = young_regimen(rng, continues, years)
        if young:
            drug, regimen = young
        course = None
        if drug and regimen:
            course = _course(rng, drug, regimen, kg, years, day, indigenous, acute, uncoded)
        if course and restarted(course, record.medications):
            continue
        n += 1
        if visit.route == "referred":
            note = referral_note(record, visit, n, p, words, reading, kg)
            assert visit.gp is not None and visit.gp_seen is not None
            visit_id = f"{pid}-E{n:03d}"
            encounters.append(
                Encounter(visit_id, visit.gp_seen, visit.gp, "in_person", "acute illness", note.id)
            )
            for kind, value, unit in (
                ("temperature", reading, TEMPERATURE_UNIT),
                ("weight", kg, "kg"),
            ):
                if value is not None:
                    observations.append(
                        Observation(visit.gp_seen, kind, value, unit, None, visit_id, note.id)
                    )
            documents.append(note)
        if visit.departed >= end:
            # Sent by the GP and still in the department at as_of (#96): the GP's visit is on
            # record, and the summary, its course and its filing note are not written yet.
            continue
        taking = [m for m in (*record.medications, *medications) if m.active_on(day)]
        already = next((m for m in taking if course and m.drug == course.drug), None)
        if already:
            medicines = f"Continue {already.line}, already started by the GP."
            continued = already.line
            course = None
            # Stated on the "Medicines:" line, not again among the usual ones.
            usual = [m.line for m in taking if m is not already]
        elif course:
            medicines, continued = f"Started {course.line}.", course.line
            usual = [m.line for m in taking]
            medications.append(course)
            taking.append(course)
        else:
            medicines, continued = "no new medicines.", None
            usual = [m.line for m in taking]
        if continued and "follow_up_course" in words:  # sent home on a course: reviewed sooner
            words["follow_up"] = words["follow_up_course"]
        given = department_line(p, words, kg, years, started=young is not None)
        allergies = Context(record, day).allergies()  # as discharge.py states them
        examined = examination(reading, kg, words["findings"])
        lines = summary_lines(
            record, visit, words, examined, given, medicines, usual, allergies, doctor
        )
        summary = Document(
            id=f"{pid}-ED-{n}",
            kind="discharge_summary",
            written=visit.departed,
            author=doctor,
            title="Emergency department discharge summary",
            text="\n".join(lines),
            facts={
                "emergency": {
                    "route": visit.route,
                    "presentation": visit.presentation,
                    "hospital": visit.hospital,
                    "arrived": visit.arrived.isoformat(),
                    "departed": visit.departed.isoformat(),
                    "triage": visit.triage,
                    "temperature_c": reading,
                    "weight_kg": kg,
                    "diagnosis": words["diagnosis"],
                    "given": given,
                    "continues": continued,
                    "follow_up": words["follow_up"],
                    "answers": f"{pid}-EDR-{n}" if visit.route == "referred" else None,
                    "follows": visit.follows,
                },
                "medications": [m.line for m in taking],
                "allergies": allergies,
            },
            recipient=visit.gp if visit.route == "referred" else record.gp,
            specialty="Emergency medicine",
        )
        documents.append(summary)
        filed = working_day(visit.departed.date() + timedelta(days=1))
        if course and filed < as_of:
            documents.append(filing_note(summary, course, record.gp, filed, zone))
    return merged(record, medications, encounters, observations, documents, as_of)
