"""What every document's renderer shares: the `Context` of the day it is written on (what
the record held up to then), and the small helpers that write a date, a list, a result line,
the patient's name as the writer holds it, and the clinician who signs.

The documents themselves are in notes.py, letters.py, scans.py, reports.py and discharge.py;
documents.py decides which of them a record calls for.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort import apsgn_adult
from synthetichealthdata.cohort import identifiers as ids
from synthetichealthdata.cohort.analytes import ANALYTES
from synthetichealthdata.cohort.equations import kdigo_g
from synthetichealthdata.cohort.model import (
    Admission,
    AllergyEntry,
    Clinician,
    Episode,
    PatientRecord,
    Result,
)
from synthetichealthdata.cohort.note_plans import CONDITION_NAMES
from synthetichealthdata.cohort.sending import sent_under
from synthetichealthdata.cohort.spec import name_pool, parameters


def _day(d: date | datetime) -> str:
    return d.strftime("%d/%m/%Y")


AKI_RECOVERY_WINDOW = 60
"""Days after discharge from an acute kidney injury, or a decompensation of heart failure,
in which a result still shows it: an eGFR of those days does not stage chronic kidney
disease or prompt a nephrology referral."""


def unsettled(record: PatientRecord, day: date) -> Admission | None:
    """The admission whose effect on the creatinine a result of `day` still shows, if any:
    an acute kidney injury, or a decompensation of heart failure and its diuresis. Such a
    result is not the patient's usual kidney function."""
    for a in record.admissions:
        window = a.discharged + timedelta(days=AKI_RECOVERY_WINDOW)
        if a.creatinine_factors is not None and a.admitted <= day <= window:
            return a
    return None


def recovering(record: PatientRecord, day: date) -> Admission | None:
    """The acute kidney injury the patient is in or recovering from on `day`, if any."""
    a = unsettled(record, day)
    return a if a is not None and a.reason == "acute_kidney_injury" else None


def albuminuria_category(uacr: float) -> str:
    """A1, A2 or A3 for an albumin/creatinine ratio in mg/mmol."""
    m = parameters()["monitoring"]
    return "A3" if uacr > m["albuminuria_a3"] else "A2" if uacr >= m["albuminuria_a2"] else "A1"


@dataclass(frozen=True)
class Context:
    """What a document written on a given day can know: everything up to that day."""

    record: PatientRecord
    day: date

    def results(self) -> dict[str, tuple[Result, Episode]]:
        latest: dict[str, tuple[Result, Episode]] = {}
        for e in self.record.episodes:
            if e.collected.date() > self.day:
                break
            for p in e.panels:
                for r in p.results:
                    latest[r.analyte] = (r, e)
        return latest

    def first(self, analyte: str) -> tuple[Result, Episode] | None:
        for e in self.record.episodes:
            for p in e.panels:
                for r in p.results:
                    if r.analyte == analyte:
                        return r, e
        return None

    def medicines(self) -> list[str]:
        return [m.line for m in self.record.taking(self.day)]

    def allergies(self) -> list[str]:
        """The allergy list as a document states it on this day: one line per entry, or the
        statement that none are known, or that the patient has not been asked."""
        entries = [a for a in self.record.allergies if a.recorded <= self.day]
        if entries:
            return [allergy_line(a) for a in entries]
        if self.record.allergy_status == "not_asked":
            return ["allergy status not recorded"]
        return ["no known allergies"]

    def problems(self) -> list[str]:
        out = []
        for c in self.record.conditions:
            if c.active_on(self.day):
                name = CONDITION_NAMES.get(c.concept, c.label)
                if c.concept == "ckd":
                    stage = self.ckd_stage() or self.kdigo_stage()
                    name += f" stage {stage}" if stage else ""
                since = "" if c.concept == apsgn_adult.CONCEPT else "since "  # it is over
                out.append(f"{name} ({since}{c.onset.year})")
        return out

    def settled(self, analyte: str) -> Result | None:
        """The latest result of a kidney test that is not one of an acute kidney injury or its
        recovery, or of the weeks after a decompensation of heart failure."""
        usual = [
            r
            for e in self.record.episodes
            if e.collected.date() <= self.day and unsettled(self.record, e.collected.date()) is None
            for p in e.panels
            for r in p.results
            if r.analyte == analyte
        ]
        return usual[-1] if usual else None

    def ckd_stage(self) -> str | None:
        if self.record.has("haemodialysis"):
            return "G5D"
        r = self.settled("egfr")
        if r is None:
            return self.record.ckd_stage
        value = 91.0 if r.comparator else r.value
        for limit, stage in ((15, "G5"), (30, "G4"), (45, "G3b"), (60, "G3a")):
            if value < limit:
                return stage
        return None

    def kdigo_stage(self) -> str | None:
        """KDIGO's stage where the eGFR is 60 or more: "G2 A2". For kidney disease on record in an
        adult who had post-streptococcal glomerulonephritis as a child, however it was found, and
        None for any other patient (ruled 2026-12-19: stages 1 and 2 are for those with a
        glomerular disease only, until issue 134)."""
        if self.ckd_stage() or not self.record.has(apsgn_adult.CONCEPT):
            return None
        if not any(c.concept == "ckd" and c.active_on(self.day) for c in self.record.conditions):
            return None
        egfr, uacr = self.settled("egfr"), self.settled("uacr")
        if egfr is None or uacr is None:
            return None
        return f"{kdigo_g(egfr.value)} {albuminuria_category(uacr.value)}"


def allergy_line(a: AllergyEntry) -> str:
    """An entry as a clinician writes it: "penicillin (rash)", "codeine (adverse effect:
    nausea and vomiting)", "shellfish (reaction not known)"."""
    reaction = a.reaction or "reaction not known"
    if a.kind == "adverse_effect":
        reaction = f"adverse effect: {reaction}" if a.reaction else "adverse effect, not described"
    return f"{a.substance} ({reaction})"


def _value(results: dict[str, tuple[Result, Episode]], analyte: str) -> str | None:
    found = results.get(analyte)
    if found is None:
        return None
    r = found[0]
    # As the laboratory prints it: an HbA1c of 8.0%, a potassium of 4.0, not "8" and "4".
    return f"{r.comparator or ''}{r.value:.{ANALYTES[r.analyte].decimals}f}"


RESULT_LINES = (
    ("egfr", "eGFR", ""),
    ("creatinine", "creatinine", "umol/L"),
    ("potassium", "K", "mmol/L"),
    ("sodium", "Na", "mmol/L"),
    ("hba1c", "HbA1c", ""),
    ("ldl", "LDL", "mmol/L"),
    ("uacr", "uACR", "mg/mmol"),
    ("haemoglobin", "Hb", "g/L"),
)


ADDED_LINES = (
    ("tsh", "TSH", "mIU/L"),
    ("ferritin", "ferritin", "ug/L"),
    ("vitamin_d", "vitamin D", "nmol/L"),
    ("b12", "B12", "pmol/L"),
    ("psa", "PSA", "ug/L"),
)
"""The added tests a GP's note also quotes, where one was done in the year before it."""


def result_summary(
    results: dict[str, tuple[Result, Episode]], added_since: date | None = None
) -> tuple[list[str], dict[str, str]]:
    """The results a note or letter quotes, in words, and the same as facts. With
    `added_since`, also the added tests ([requests] in cohort.toml) collected since that
    day: a GP's review quotes them, a specialist's letter does not."""
    shown: list[str] = []
    facts: dict[str, str] = {}
    lines: tuple[tuple[str, str, str], ...] = RESULT_LINES
    if added_since is not None:
        lines += tuple(
            line
            for line in ADDED_LINES
            if line[0] in results and results[line[0]][1].collected.date() >= added_since
        )
    for analyte, label, unit in lines:
        if analyte == "hba1c":
            pct, ifcc = _value(results, "hba1c_ngsp"), _value(results, "hba1c_ifcc")
            if pct and ifcc:
                facts["hba1c_ngsp"], facts["hba1c_ifcc"] = pct, ifcc
                # % first: most Australian reports still lead with it.
                shown.append(f"HbA1c {pct}% ({ifcc} mmol/mol)")
            continue
        v = _value(results, analyte)
        if v is not None:
            facts[analyte] = v
            shown.append(f"{label} {v}{' ' + unit if unit else ''}")
    return shown, facts


def patient_named(record: PatientRecord, holder: str, day: date) -> tuple[str, str]:
    """(the patient's name and date of birth as a document's heading gives them, the name
    its writer calls them by), as `holder` has the patient on `day`.

    A letter is printed from its sender's own system, so it names the patient as the sender's
    registration holds them, and agrees with the PID of its message. Where the sender holds
    no registration, as in a cohort without identity noise, it is the practice's record.
    A person held under one name is named once, and called by that name. A date of birth
    known only to the year is given as the year.
    """
    k = sent_under(record, holder, day)
    if k is None:
        p = record.person
        family, given, born = p.family, p.given, p.birth_text
    else:
        x = record.registrations[k]
        family, given, born = x.family, x.given, x.birth
    name = " ".join(part for part in (given, family) if part)
    birth = _day(date.fromisoformat(born)) if len(born) > 4 else born
    return f"{name}, DOB {birth}", given or family


def _listed(items: list[str], empty: str) -> list[str]:
    return [f" - {x}" for x in items] if items else [f" - {empty}"]


def _person(rng: random.Random, title_practice: str) -> Clinician:
    female, male, surnames = name_pool()
    return Clinician(
        family=rng.choice(surnames),
        given=rng.choice(female + male),
        provider_number=ids.provider_number(rng),
        hpii=ids.hpii(rng),
        practice=title_practice,
    )


def _moment(rng: random.Random, day: date, zone: ZoneInfo) -> datetime:
    return datetime.combine(day, time(rng.randint(9, 16), rng.choice((0, 15, 30, 45))), zone)


def _planted_facts(planted: list[dict[str, Any]]) -> dict[str, Any]:
    """`findings`: every planted finding, actionable or decoy. `incidental`: the actionable
    one, or None, as before (the database's incidental_finding view reads it)."""
    return {
        "findings": planted,
        "incidental": next((f for f in planted if f["actionable"]), None),
    }
