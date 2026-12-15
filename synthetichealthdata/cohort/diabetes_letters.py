"""The diabetes clinic's letters to a child's GP, the GP's note filing a thyroxine start, and
both in the child's record.

Each visit of the child's diabetes course (diabetes_course.py) brings a letter, written by the
team's doctor on the visit day: the HbA1c (measured in clinic, or by the laboratory whose
report was copied to the GP), the weight and height, the blood pressure in words, the
complications screen done that visit, and a plan. The first letter also states the hospital's
screen at the diagnosis. Every value is printed as the laboratory prints it (rounded to the
analyte's `decimals`), so a letter and a report of one measurement agree. An abnormal result
is judged on the value as drawn, so the letter calls it "raised" or "above the target" and
never "over" a threshold its printed value may equal.

What the team does about an abnormal result (the maintainer, 2026-12-09): hypothyroidism
starts levothyroxine, which the GP files with a short note (`filing_note`) and adds to the
medicine list; a positive coeliac serology is referred for gastroscopy, with no condition
added; a raised albumin/creatinine ratio (ACR) or LDL is repeated at the next visit, with
advice, and no ACE inhibitor or statin is started. An IgA-deficient child's letter says that a
negative tTG-IgA does not exclude coeliac disease, and nothing more is done.

Pure functions over the course, the record and diabetes.toml; the wording is chosen by the
visit's day, not drawn. The design is
docs/superpowers/specs/2026-12-09-diabetes-care-letters-design.md, "The letters".
"""

from __future__ import annotations

import random
from collections.abc import Sequence
from dataclasses import replace
from datetime import date, datetime, time, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort.adhd_course import _filer
from synthetichealthdata.cohort.adhd_letters import FILED_EARLY
from synthetichealthdata.cohort.analytes import ANALYTES
from synthetichealthdata.cohort.child_monitoring import ngsp
from synthetichealthdata.cohort.child_results import years_old
from synthetichealthdata.cohort.condition_notes import _medicine
from synthetichealthdata.cohort.condition_visits import TO_PUMP
from synthetichealthdata.cohort.diabetes_course import (
    ENDOCRINOLOGY,
    DiabetesCourse,
    DiabetesVisit,
    Screen,
)
from synthetichealthdata.cohort.diabetes_reports import diabetes_episodes
from synthetichealthdata.cohort.ed_summaries import merged
from synthetichealthdata.cohort.model import Clinician, Document, MedicationEntry, PatientRecord
from synthetichealthdata.cohort.rendering import _day, patient_named
from synthetichealthdata.cohort.workdays import working_day

THYROXINE = "levothyroxine"
"""The [medicines] key of child_conditions.toml that a hypothyroid child is started on."""


def _printed(key: str, value: float) -> str:
    """`value` as the laboratory prints it: rounded to the analyte's decimals."""
    d = ANALYTES[key].decimals
    return f"{round(value, d):.{d}f}"


def _flag(key: str, value: float, sex: str, age: float) -> str:
    """The laboratory's flag of `value` as printed, at `age` years."""
    return ANALYTES[key].flag(round(value, ANALYTES[key].decimals), sex, age)


def _pick(options: list[str], day: date) -> str:
    """One of `options`, chosen by the day so that the letters take no draw."""
    return options[day.toordinal() % len(options)]


def _result(s: Screen, sex: str, age: float, day: date, wording: dict[str, list[str]]) -> str:
    """What one test of the screen found, as a phrase of the screen's paragraph."""
    v = {k: _printed(k, x) for k, x in s.values.items()}
    again = "repeat " if s.repeat else ""
    if s.test == "eyes":
        return _pick(wording["eyes"], day)
    if s.test == "tft":
        if not s.abnormal:
            return f"TSH {v['tsh']} mIU/L, free T4 {v['ft4']} pmol/L"
        low = ", low" if _flag("ft4", s.values["ft4"], sex, age) == "L" else ""
        return f"TSH {v['tsh']} mIU/L, raised, with free T4 {v['ft4']} pmol/L{low}: hypothyroidism"
    if s.test == "coeliac":
        values = f"tTG-IgA {v['ttg_iga']} U/mL, total IgA {v['iga']} g/L"
        if s.abnormal:
            return f"coeliac serology positive ({values})"
        if _flag("iga", s.values["iga"], sex, age) == "L":
            return f"coeliac serology ({values}, low); {_pick(wording['iga_deficient'], day)}"
        return f"coeliac serology negative ({values})"
    if s.test == "lipids":
        line = (
            f"{again}lipids (cholesterol {v['cholesterol']}, triglycerides {v['triglycerides']}, "
            f"HDL {v['hdl']}, LDL {v['ldl']} mmol/L)"
        )
        return line + (", LDL above the target" if s.abnormal else "")
    line = f"{again}urine albumin/creatinine ratio {v['uacr']} mg/mmol"
    return line + (", raised" if s.abnormal else "")


def _facts(screen: tuple[Screen, ...], sex: str, age: float) -> list[dict[str, Any]]:
    """The screen as the letter states it: the values as printed, each with the laboratory's
    flag at `age` years (analytes.Analyte.flag: "N" inside the interval)."""
    return [
        {
            "test": s.test,
            "values": {k: float(_printed(k, x)) for k, x in s.values.items()},
            "flags": {k: _flag(k, x, sex, age) for k, x in s.values.items()},
            "abnormal": s.abnormal,
            "repeat": s.repeat,
        }
        for s in screen
    ]


def _signed(course: DiabetesCourse) -> str:
    """The key of [letters] of diabetes.toml that the course's letterhead came from."""
    endocrinology = course.specialty == ENDOCRINOLOGY
    if course.route == "hospital":
        return "hospital" if endocrinology else "general"
    return "private" if endocrinology else "private_paediatrician"


def thyroxine_entry(
    record: PatientRecord, day: date, started: date, cfg: dict[str, Any],
    conditions: dict[str, Any], coded: bool,
) -> MedicationEntry:  # fmt: skip
    """The levothyroxine entry a letter of `day` advises, started on `started`: step 0 (25
    microgram) under [thyroxine].from_age years on `day`, else step 1 (50 microgram)."""
    step = 0 if years_old(record.person.birth_date, day) < cfg["thyroxine"]["from_age"] else 1
    return _medicine(THYROXINE, started, coded, conditions, step)


def diabetes_letter(
    record: PatientRecord,
    course: DiabetesCourse,
    visit: DiabetesVisit,
    zone: ZoneInfo,
    cfg: dict[str, Any],
    conditions: dict[str, Any],
) -> Document:
    """The letter after `visit` of `course` to the child's GP, dated the visit day at the
    visit's hour and minute. `cfg` is diabetes.toml, `conditions` child_conditions.toml (for
    the thyroxine's entry)."""
    gp, doctor, person = record.gp, course.team, record.person
    wording = cfg["letters"]["wording"]
    day = visit.day
    written = datetime.combine(day, time(visit.hour, visit.minute), zone)
    heading, called = patient_named(record, course.clinic, day)
    age = years_old(person.birth_date, day)
    # The screen's flags are the laboratory's, by the age at collection, where it collected.
    at = age if visit.collected is None else years_old(person.birth_date, visit.collected.date())
    ifcc, pct = _printed("hba1c_ifcc", visit.hba1c), _printed("hba1c_ngsp", ngsp(visit.hba1c))
    hba1c = f"HbA1c {ifcc} mmol/mol ({pct}%)"
    if visit.collected is None:
        measured = "point of care"
        hba1c += ", measured in clinic today."
    else:
        measured = f"{person.id}-H{visit.n:03d}"
        hba1c += (
            f", from the blood {record.laboratory} collected on {_day(visit.collected)}"
            " (copied to you)."
        )
    insulin = [m for m in record.medications if m.drug_class == "insulin" and m.active_on(day)]
    regimen = None
    if insulin:
        regimen = "injections" if any(m.drug == "insulin glargine" for m in insulin) else "pump"
    uses = {
        "pump": f" {called} uses an insulin pump.",
        "injections": f" {called} is on insulin glargine, with insulin aspart at meals.",
        None: "",
    }[regimen]

    at_diagnosis = course.at_diagnosis if visit.n == 1 else ()
    # The hospital's screen is flagged by the age on the day of the diagnosis, its samples' day.
    diagnosed = years_old(person.birth_date, course.diagnosed)
    paragraphs = []
    if at_diagnosis:
        found = "; ".join(_result(s, person.sex, diagnosed, day, wording) for s in at_diagnosis)
        paragraphs.append(f"At diagnosis in hospital: {found}.")
    if visit.screen:
        found = "; ".join(_result(s, person.sex, at, day, wording) for s in visit.screen)
        paragraphs.append(f"Screening: {found}.")

    when = "at the next visit" if visit.next_day else "by the adult diabetes service"
    plan = [_pick(wording["insulin"], day)]
    pump = None
    if visit.n == course.pump_visit:  # the change from injections, in place of "no change"
        key = conditions["treatment"]["type_1_diabetes"]["pump"]
        pump = _medicine(key, day, True, conditions).line
        plan = [_pick(wording["pump"], day).format(called=called, pump=pump)]
    thyroxine = None
    if visit.starts_thyroxine:
        thyroxine = thyroxine_entry(record, day, day, cfg, conditions, True).line
        plan.append(f"Start {thyroxine} for hypothyroidism.")
    screened = {s.test: s for s in (*at_diagnosis, *visit.screen)}
    for test, key in (("coeliac", "coeliac"), ("acr", "acr"), ("lipids", "ldl")):
        if test in screened and screened[test].abnormal:
            plan.append(_pick(wording[key], day).format(called=called, when=when))
    if visit.next_day is not None:
        plan.append(f"Next review on {_day(visit.next_day)}.")
    else:
        plan.append("No further paediatric review: care passes to adult services at 18.")
    eyes = next((s for s in visit.screen if s.test == "eyes"), None)

    text = "\n".join(
        [
            course.clinic,
            _day(written),
            "",
            f"Dr {gp.given} {gp.family}",
            gp.practice,
            "",
            f"Dear Dr {gp.family},",
            "",
            f"Re: {heading}",
            "",
            _pick(wording["opening"], day).format(called=called) + uses,
            "",
            hba1c,
            f"Weight {visit.weight:g} kg, height {visit.height:g} cm."
            " Blood pressure normal for age.",
            "",
            *(line for p in paragraphs for line in (p, "")),
            "Plan:",
            *(f" - {line}" for line in plan),
            "",
            "Kind regards,",
            "",
            f"Dr {doctor.given} {doctor.family}",
            cfg["letters"]["signed"][_signed(course)],
        ]
    )
    return Document(
        id=f"{person.id}-DM-{visit.n}",
        kind="specialist_letter",
        written=written,
        author=doctor,
        title="Diabetes clinic letter",
        text=text,
        facts={
            "visit": visit.n,
            "route": course.route,
            "regimen": regimen,
            "hba1c_ifcc": float(ifcc),
            "hba1c_ngsp": float(pct),
            "measured": measured,
            "screen": _facts(visit.screen, person.sex, at),
            "at_diagnosis": _facts(at_diagnosis, person.sex, diagnosed) or None,
            "eyes": _result(eyes, person.sex, at, day, wording) if eyes else None,
            "weight_kg": visit.weight,
            "height_cm": visit.height,
            "thyroxine": thyroxine,
            "pump": pump,
            "next_visit": visit.next_day.isoformat() if visit.next_day else None,
        },
        recipient=gp,
        specialty=course.specialty,
    )


def filing_note(
    letter: Document,
    entry: MedicationEntry | None,
    author: Clinician,
    filed: date,
    zone: ZoneInfo,
    changed: Sequence[MedicationEntry] = (),
) -> Document:
    """The GP's note filing what `letter` changed, on the filing day at `FILED_EARLY`, as
    ed_summaries.filing_note files a department's start: the thyroxine started (`entry`), and
    the change to a pump (`changed`: the entries stopped that day, and the one started)."""
    doctor = letter.author
    started = [m for m in (*changed, entry) if m is not None and m.stopped != filed]
    lines = [
        f"Correspondence: diabetes clinic letter from Dr {doctor.given} {doctor.family}"
        f" of {_day(letter.written)}, {doctor.practice}.",
        *(f"Stopped {m.line}: changed to an insulin pump." for m in changed if m.stopped == filed),
        *(f"Started {m.line}, as advised." for m in started),
        "Medication list updated.",
    ]
    return Document(
        id=letter.id.replace("-DM-", "-DMF-"),
        kind="progress_note",
        written=datetime.combine(filed, FILED_EARLY, zone),
        author=author,
        title="Correspondence: diabetes clinic",
        text="\n".join(lines),
        facts={
            "condition": "type_1_diabetes",
            "visit": "correspondence",
            "letter": letter.id,
            "medicine": entry.drug if entry else None,
            "pump": bool(changed),
        },
    )


def diabetes_record(
    rng: random.Random,
    record: PatientRecord,
    course: DiabetesCourse,
    start: date,
    as_of: date,
    zone: ZoneInfo,
    cfg: dict[str, Any],
    conditions: dict[str, Any],
    coded: bool,
    gps: tuple[Clinician, ...],
    usual_gp: float,
) -> PatientRecord:
    """The record with the course's laboratory reports, its letters, and a thyroxine start
    with the GP's note filing it. `cfg` is diabetes.toml, `conditions` child_conditions.toml;
    `coded` is whether the thyroxine entry carries its code; `gps` are the practice's GPs and
    `usual_gp` the share of letters the child's own GP files.

    A letter of a visit before `as_of` is in the record as 4b's are: one that starts thyroxine
    where the GP files it on or after `start`, every other where its visit is on or after
    `start`. A report collected before `start` is not in the record, as any earlier document,
    though a letter may cite it. The thyroxine joins the medicine list on the filing day,
    [thyroxine].filed_days after the visit (moved to the next working day where it is not one),
    if that is before `as_of`, with the GP's note where the filing day is on or after `start`;
    filed before it, the thyroxine is on the list with neither the letter nor the note. `rng`
    draws, for the one visit that starts thyroxine, the days to filing and then who files.

    The letter of the visit that changes the child to a pump (`course.pump_visit`) is filed on
    `course.pump_filed`, the day `condition_visits` changed the medicine list, with a note of
    the insulin stopped and started read from the record; `rng` draws who files. Where that
    visit starts thyroxine too, both are filed that day in one note (the thyroxine's own days
    are drawn and not used)."""
    documents: list[Document] = []
    medications: list[MedicationEntry] = []
    others = [g for g in gps if g != record.gp]
    for visit in course.visits:
        if visit.day >= as_of:
            break
        letter = diabetes_letter(record, course, visit, zone, cfg, conditions)
        pumped = visit.n == course.pump_visit and course.pump_filed is not None
        if not (visit.starts_thyroxine or pumped):
            if visit.day >= start:
                documents.append(letter)
            continue
        if visit.starts_thyroxine:
            days = rng.randint(*cfg["thyroxine"]["filed_days"])
            filed = working_day(visit.day + timedelta(days=days))
        if pumped and course.pump_filed is not None:
            filed = course.pump_filed
        author = (record.gp, *others)[_filer(rng, len(others) + 1, usual_gp)]
        if filed >= start:
            documents.append(letter)
        if filed >= as_of:
            continue  # not yet filed
        entry = None
        if visit.starts_thyroxine:
            entry = thyroxine_entry(record, visit.day, filed, cfg, conditions, coded)
            medications.append(entry)
        # The pump's change is in the record already: the pens stopped, the pump started.
        changed = [m for m in record.medications if pumped and m.drug_class == "insulin"
                   and (m.started == filed or (m.stopped, m.reason_stopped) == (filed, TO_PUMP))
                   ]  # fmt: skip
        if pumped and not changed:
            raise ValueError(f"{letter.id} changes to a pump the medicine list does not have")
        if filed >= start:
            documents.append(filing_note(letter, entry, author, filed, zone, changed))
    episodes = diabetes_episodes(course, record.person, start, as_of, zone)
    out = merged(record, medications, [], [], documents, as_of)
    episodes = tuple(sorted((*out.episodes, *episodes), key=lambda e: e.collected))
    return replace(out, episodes=episodes)
