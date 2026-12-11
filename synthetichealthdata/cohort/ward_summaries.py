"""The ward's discharge summaries to a child's GP, and what they bring to the record: the GP's
referral note of a child the GP sent (route 2), the course the ward sends home, the GP's note
filing it, and the GP's own course of the same medicine stopped on admission where the ward took
it over.

Each stay of `ward_stays.draw_stays` brings one summary, written at discharge by a paediatric
resident for a named consultant (as discharge.py writes an adult's), to the GP who sent the child
(routes 2 and 4) or else the child's usual GP. Its sections follow the Commission's 2025 order
(the design's "The summary"): presentation details, problems and diagnoses, the recommendations
near the top, who saw the child before, the clinical summary, allergies, medicines on discharge,
the information given to the family and the investigations last.

Pure functions over a child's record, ed.toml (`ed`), ward.toml (`ward`, its header says how it
is read) and acute.toml (`acute`, for the medicines, temperatures and courses), on a stream of
their own. The design is docs/superpowers/specs/2026-12-08-children-admissions-design.md, "The
stay" and "The summary". The wording is ward.toml's, illustrative, for test data.
"""

from __future__ import annotations

import random
from dataclasses import replace
from datetime import date, datetime, time, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort.acute import MONTH_DAYS, _years
from synthetichealthdata.cohort.acute_visits import TEMPERATURE_UNIT, _course, _temperature
from synthetichealthdata.cohort.adhd_letters import FILED_EARLY
from synthetichealthdata.cohort.courses import restarted
from synthetichealthdata.cohort.ed_summaries import _doctor, merged, referral_note
from synthetichealthdata.cohort.ed_visits import EdVisit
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
from synthetichealthdata.cohort.ward_stays import WardStay, draw_stays
from synthetichealthdata.cohort.workdays import working_day

COURSE_WORDING = ("course", "investigations", "diagnosis", "recommendations", "information")
"""A course's lists of wording in ward.toml."""
DONE_WORDING = ("information_done", "recommendations_done")
"""A course's wording when the ward gave the whole course and sends none home, in place of
`information` and `recommendations` (the second only where a recommendation asks after the
course): ward.toml's header."""

TAKEN_OVER = "changed in hospital"
"""Why the GP's course of a medicine the ward took over was stopped on admission."""


def _lists(p: dict[str, Any], course: dict[str, Any]) -> dict[str, list[Any]]:
    """Every list of wording a stay reads: the course's, the presentation's `history`, and the
    GP's referral note's as "gp.history" and so on (where it has one)."""
    gp = {f"gp.{k}": v for k, v in p.get("gp", {}).items()}
    done = {k: course[k] for k in DONE_WORDING if k in course}
    return {k: course[k] for k in COURSE_WORDING} | done | {"history": p["history"]} | gp


def alternatives(p: dict[str, Any], course: dict[str, Any]) -> int:
    """N, the number of alternatives of a stay's wording: its longest list."""
    return max(len(v) for v in _lists(p, course).values())


def wording(p: dict[str, Any], course: dict[str, Any], i: int) -> dict[str, Any]:
    """Alternative `i` of each list of wording of presentation `p` and its `course`. Every list
    has length N or 1 (ward.toml's header), so that one index tells one story: a cellulitis of
    the forearm in the history is a cellulitis of the forearm in the diagnosis."""
    return {k: v[i % len(v)] for k, v in _lists(p, course).items()}


def iv_text(iv: list[dict[str, Any]], kg: float, days: int) -> str:
    """What was given intravenously, for a child of `kg` and `days` of age: each drug as
    "<drug> N mg every H hours", N being mg_per_kg x kg to 0.1 mg and at most max_mg, the drugs
    joined by " and ". A drug given `by_age` takes the last of its rows ([from days, mg_per_kg,
    max_mg, every_hours], ascending) that the child's age has reached."""
    out = []
    for d in iv:
        rows = d.get("by_age") or [[0, d["mg_per_kg"], d["max_mg"], d["every_hours"]]]
        _, per_kg, most, every = [r for r in rows if days >= r[0]][-1]
        mg = min(round(per_kg * kg, 1), most)
        out.append(f"{d['drug']} {mg:g} mg every {every} hours")
    return " and ".join(out)


def home_days(continues: dict[str, Any], admitted: date, discharged: date,
              running: MedicationEntry | None) -> int:  # fmt: skip
    """The days of the course sent home: `total_days` less the whole days from admission to
    discharge, or with `counting_home` from the start of the GP's `running` course (where there
    is one). 0 or less: the ward gave the whole course and sends none home (the maintainer's
    ruling of 2026-12-09: a child may go home on no medicine)."""
    first = running.started if continues.get("counting_home") and running else admitted
    return int(continues["total_days"]) - (discharged - first).days


def oral_regimen(continues: dict[str, Any], months: float, days: int) -> dict[str, Any]:
    """The regimen acute.prescription reads (`mg_per_kg`, `max_mg`, `times`, `days`): the
    presentation's `continues`, or its `young` dose and times for a child under `below_months`
    months on the day of discharge."""
    young = continues.get("young", {})
    dose = young if young and months < young["below_months"] else continues
    return {"mg_per_kg": dose["mg_per_kg"], "max_mg": dose["max_mg"], "times": dose["times"],
            "days": days}  # fmt: skip


def _stay_length(stay: WardStay) -> str:
    """The time on the ward: in hours under a day, else in days by the calendar."""
    hours = round((stay.discharged - stay.admitted) / timedelta(hours=1))
    if hours < 24:
        return f"{hours} hours"
    days = (stay.discharged.date() - stay.admitted.date()).days
    return f"{days} day{'s' if days != 1 else ''}"


def _before(stay: WardStay) -> list[str]:
    """Who saw the child before: the GP who referred (route 2), whose review sent the child in
    (route 4), or who saw the child and advised coming if worse (route 3)."""
    if stay.gp is None or stay.gp_seen is None:
        return []
    by, seen = f"{_doctor(stay.gp)}, {stay.gp.practice}", _day(stay.gp_seen)
    line = {
        "referred": f"Referred by {by}, seen there on {seen}.",
        "review": f"Referred by {by}, from the review on {seen}.",
        "advised": f"Seen by {by}, on {seen}, and advised to come if worse.",
    }[stay.route]
    return [line, ""]


def summary_lines(
    record: PatientRecord,
    stay: WardStay,
    p: dict[str, Any],
    words: dict[str, Any],
    examined: str,
    course: str,
    medicines: list[str],
    allergies: list[str],
    doctors: tuple[Clinician, Clinician],
) -> list[str]:
    """The summary's text, in the design's order ("The summary"): the header; presentation
    details; problems and diagnoses; the recommendations, each "For action by" who; who saw the
    child before (routes 2 to 4); the clinical summary; allergies; `medicines` (the lines on
    discharge); the information given; the investigations."""
    resident, consultant = doctors
    gp = stay.gp if stay.route in ("referred", "review") and stay.gp else record.gp
    day = stay.arrived.date()
    heading, _ = patient_named(record, stay.hospital, day)
    return [
        stay.hospital,
        "Discharge summary",
        _day(stay.discharged),
        "",
        _doctor(gp),
        gp.practice,
        "",
        f"Re: {heading}, age {age_in_words(record.person.birth_date, day)}",
        "",
        "Presentation details",
        f"Arrived in the emergency department {_day(stay.arrived)} {stay.arrived:%H:%M}, "
        f"triage category {stay.triage}. Admitted to the ward {_day(stay.admitted)} "
        f"{stay.admitted:%H:%M}. Discharged {_day(stay.discharged)} {stay.discharged:%H:%M}.",
        f"Length of stay: {_stay_length(stay)}. Episode: emergency admission, paediatrics.",
        f"Senior clinician: {_doctor(consultant)}, consultant paediatrician.",
        "",
        "Problems and diagnoses",
        f"Reason for presentation: {p['label']}.",
        f"Principal diagnosis: {words['diagnosis']}",
        "",
        "Recommendations",
        *(f" - {what} For action by: {who}." for who, what in words["recommendations"]),
        "",
        *_before(stay),
        "Clinical summary",
        f"Presenting problem: {words['history']}",
        f"On arrival: {examined}",
        f"Course on the ward: {course}",
        "",
        f"Allergies: {'; '.join(allergies)}.",
        "",
        "Medicines on discharge",
        *medicines,
        "",
        f"Information given: {words['information']}",
        "",
        f"Investigations: {words['investigations']}",
        "",
        f"{_doctor(resident)}, paediatric resident, for {_doctor(consultant)}",
        "Paediatrics",
    ]


def medicine_lines(new: str | None, kept: str | None, ceased: str | None,
                   usual: list[str]) -> list[str]:  # fmt: skip
    """The summary's medicines on discharge: the course `new` (or the GP's `kept` one, to
    continue), the medicines unchanged, and the GP's course `ceased` on admission (or none)."""
    if kept:
        first = f"Continue {kept}, already started by the GP."
    else:
        first = f"New: {new}." if new else "New: none."
    return [
        first,
        f"Unchanged: {'; '.join(usual) if usual else 'none'}.",
        f"Ceased: {ceased}, stopped on admission." if ceased else "No medicines ceased.",
    ]


def filing_note(summary: Document, drug: str, entry: MedicationEntry | None, stopped: str | None,
                author: Clinician, filed: date, zone: ZoneInfo) -> Document:  # fmt: skip
    """The GP's note filing the course `summary` sent home, on the filing day at `FILED_EARLY`,
    as ed_summaries.filing_note files the department's: "Started", or "Changed" where the GP's
    own course (its line `stopped`) was stopped on admission; "Ceased" where the ward gave the
    whole course and sent none home (`entry` None). `drug` is the course's."""
    hospital = summary.facts["ward"]["hospital"]
    if entry is None:
        what = f"Ceased: {stopped}, stopped on admission; the course was completed in hospital."
    elif stopped:
        what = f"Changed: {stopped} stopped on admission; {entry.line} from discharge, as advised."
    else:
        what = f"Started {entry.line}, as advised."
    lines = [
        f"Correspondence: discharge summary of {_day(summary.written)}, {hospital}.",
        what,
        "Medication list updated.",
    ]
    return Document(
        id=summary.id.replace("-WARD-", "-WF-"),
        kind="progress_note",
        written=datetime.combine(filed, FILED_EARLY, zone),
        author=author,
        title="Correspondence: discharge summary",
        text="\n".join(lines),
        facts={"visit": "correspondence", "letter": summary.id, "medicine": drug},
    )


def _referral(record: PatientRecord, stay: WardStay, n: int, p: dict[str, Any],
              words: dict[str, Any], reading: float | None,
              kg: float) -> tuple[Document, Encounter, list[Observation]]:  # fmt: skip
    """Route 2's GP visit: ed_summaries.referral_note's note (id `-WR-n`), its encounter
    (`-Wnnn`) and the temperature and weight taken there."""
    assert stay.gp is not None and stay.gp_seen is not None
    visit = EdVisit(stay.presentation, stay.route, stay.arrived, stay.discharged, stay.triage,
                    stay.hospital, stay.gp, stay.gp_seen, stay.follows)  # fmt: skip
    pid = record.person.id
    note = replace(referral_note(record, visit, n, p, words, reading, kg), id=f"{pid}-WR-{n}")
    visit_id = f"{pid}-W{n:03d}"
    encounter = Encounter(visit_id, stay.gp_seen, stay.gp, "in_person", "acute illness", note.id)
    taken = [
        Observation(stay.gp_seen, kind, value, unit, None, visit_id, note.id)
        for kind, value, unit in (("temperature", reading, TEMPERATURE_UNIT), ("weight", kg, "kg"))
        if value is not None
    ]
    return note, encounter, taken


def ward_record(
    rng: random.Random,
    record: PatientRecord,
    growth: Growth,
    gps: tuple[Clinician, ...],
    zone: ZoneInfo,
    start: date,
    as_of: date,
    childrens: bool,
    ed: dict[str, Any],
    ward: dict[str, Any],
    acute: dict[str, Any],
    conditions: dict[str, Any],
    growth_cfg: dict[str, Any],
    usual_gp: float,
    uncoded: float,
) -> PatientRecord:
    """The record with each stay's summary, route 2's GP encounter and note, the courses the ward
    sent home and their filing notes, and the GP's courses it took over stopped on admission.

    `childrens` is whether the child's hospital is the children's (as the department drew it),
    `conditions` child_conditions.toml, `growth_cfg` [growth] of children.toml; `usual_gp` and
    `uncoded` as ed_summaries.ed_record takes them. The stays first (`draw_stays`, on `rng`);
    then for each, always and in this order: the wording's index, the weight, whether febrile
    and the temperature, the resident, the consultant, and the course sent home (where the
    ward's course has one). Only then is anything left out, so that moving `as_of` only drops
    what falls after it.

    The course sent home starts on the discharge day (`home_days`, `oral_regimen`). A GP course
    of the same medicine running on the day of admission is stopped that day (`TAKEN_OVER`),
    unless it already runs to the ward's end or past it: then it is kept, the summary says to
    continue it, and the ward adds no course and no filing note. A stay is left out where a GP's
    later note starts the medicine it sent home again while it runs, or continues the course it
    stopped: the note does not know of the stay (#101). The filing note is written on
    the next working day after discharge, if that is before `as_of`.

    A child the GP sent who is still in hospital at `as_of` (#96) has the GP's encounter and
    note alone: the summary is written at discharge, and until it comes the record starts no
    course and stops none of the GP's.
    """
    person = record.person
    pid = person.id
    indigenous = person.indigenous_status in ("1", "2", "3")
    stays = draw_stays(rng, record, gps, zone, start, as_of, childrens, ed, ward, conditions,
                       usual_gp, acute)  # fmt: skip
    end = datetime.combine(as_of, time(), zone)
    documents: list[Document] = []
    encounters: list[Encounter] = []
    observations: list[Observation] = []
    held = list(record.medications)  # the record's, a GP course taken over stopped in place
    added: list[MedicationEntry] = []  # the ward's courses
    n = 0
    for stay in stays:
        p = ed["presentations"].get(stay.presentation) or ward["presentations"][stay.presentation]
        course = ward["presentations"][stay.presentation]["courses"][stay.course]
        day, admitted, home = stay.arrived.date(), stay.admitted.date(), stay.discharged.date()
        words = wording(p, course, rng.randrange(alternatives(p, course)))
        kg = measure(growth, person.sex, (day - person.birth_date).days / MONTH_DAYS, rng,
                     growth_cfg)["weight"]  # fmt: skip
        febrile = rng.random() < p["febrile"]
        # Drawn always; stated only for a presentation that can bring a fever, as ed_summaries.
        reading: float | None = _temperature(rng, febrile, acute)
        if p["febrile"] == 0:
            reading = None
        doctors = _person(rng, stay.hospital), _person(rng, stay.hospital)
        # Sent by the GP and still in hospital at as_of (#96): the GP's visit is on record; the
        # summary is not written yet, so no course is started or stopped by it. The last stay
        # (`draw_stays`): the course's draw it skips moves no other.
        in_hospital = stay.discharged >= end
        continues = None if in_hospital else course.get("continues")
        entry = running = ward_end = None  # ward_end: the last day of the ward's course
        if continues:
            drug = continues["drug"]
            running = next((m for m in (*held, *added)
                            if m.drug == drug and m.active_on(admitted)), None)  # fmt: skip
            days = home_days(continues, admitted, home, running)
            if days > 0:
                regimen = oral_regimen(continues, (home - person.birth_date).days / MONTH_DAYS,
                                       days)  # fmt: skip
                entry = _course(rng, drug, regimen, kg, _years(person.birth_date, home), home,
                                indigenous, acute, uncoded)  # fmt: skip
                ward_end = (entry.stopped or date.max) if entry else None
            else:
                ward_end = home  # the whole course given on the ward: none sent home
        # A GP's later note that starts the ward's medicine again, or continues the course the
        # ward stopped, does not know of the stay: it is left out (#101).
        if entry and restarted(entry, record.medications):
            continue
        if running and any(d.facts.get("continued") == running.line and d.written > stay.admitted
                           for d in record.documents):  # fmt: skip
            continue
        n += 1
        if stay.route == "referred":
            note, encounter, taken = _referral(record, stay, n, p, words, reading, kg)
            documents.append(note)
            encounters.append(encounter)
            observations += taken
        if in_hospital:
            continue
        kept = stopped = None
        # A GP course still running at as_of is open in the record: planned_end is its drawn end.
        ends = (running.stopped or running.planned_end or date.max) if running else date.min
        if ward_end and running and ends >= ward_end:
            kept, entry = running.line, None
        elif ward_end and running:
            stopped = running.line
            gone = replace(running, stopped=admitted, reason_stopped=TAKEN_OVER, planned_end=None)
            for kind in (held, added):
                kind[:] = [gone if m is running else m for m in kind]
        if entry:
            added.append(entry)
        elif ward_end == home and not kept:  # nothing to finish at home: the done wording
            words = words | {k.removesuffix("_done"): v for k, v in words.items()
                             if k in DONE_WORDING}  # fmt: skip
        taking = [m for m in (*held, *added) if m.active_on(home)]
        new = entry.line if entry else None
        usual = [m.line for m in taking if m.line not in (new, kept)]
        age = (admitted - person.birth_date).days
        iv = iv_text(course["iv"], kg, age) if "iv" in course else None
        temperature = f"Temperature {reading:.1f} C. " if reading is not None else ""
        allergies = Context(record, day).allergies()  # as discharge.py states them
        lines = summary_lines(
            record, stay, p, words, f"{temperature}Weight {kg:g} kg.",
            words["course"].format(iv=iv),
            medicine_lines(new, kept, stopped, usual), allergies, doctors,
        )  # fmt: skip
        summary = Document(
            id=f"{pid}-WARD-{n}",
            kind="discharge_summary",
            written=stay.discharged,
            author=doctors[0],
            title="Discharge summary",
            text="\n".join(lines),
            facts={
                "ward": {
                    "route": stay.route,
                    "presentation": stay.presentation,
                    "course": stay.course,
                    "hospital": stay.hospital,
                    "arrived": stay.arrived.isoformat(),
                    "admitted": stay.admitted.isoformat(),
                    "discharged": stay.discharged.isoformat(),
                    "triage": stay.triage,
                    "temperature_c": reading,
                    "weight_kg": kg,
                    "diagnosis": words["diagnosis"],
                    "iv": iv,
                    "continues": new or kept,
                    "stopped": stopped,
                    "recommendations": words["recommendations"],
                    "answers": f"{pid}-WR-{n}" if stay.route == "referred" else None,
                    "follows": stay.follows,
                },
                "medications": [m.line for m in taking],
                "allergies": allergies,
            },
            recipient=stay.gp if stay.route in ("referred", "review") else record.gp,
            specialty="Paediatrics",
        )
        documents.append(summary)
        filed = working_day(home + timedelta(days=1))
        if (entry or stopped) and filed < as_of:
            drug = course["continues"]["drug"]
            documents.append(filing_note(summary, drug, entry, stopped, record.gp, filed, zone))
    # The record's own courses with a GP course the ward took over stopped in place.
    taken_over = replace(record, medications=tuple(held))
    return merged(taken_over, added, encounters, observations, documents, as_of)
