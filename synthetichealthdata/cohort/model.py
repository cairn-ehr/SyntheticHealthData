"""The state of a synthetic patient: who they are, what they have, what they take, what was tested.

Every document about a patient is rendered from this one record, so a pathology report,
a progress note and a specialist letter can never disagree about the facts.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Any


@dataclass(frozen=True)
class Person:
    id: str
    """The cohort's own patient number, also sent as the laboratory's MRN."""
    family: str
    given: str
    sex: str
    """"female" or "male"."""
    birth_date: date
    ihi: str
    medicare: str
    """Eleven digits: card number, check digit, issue number and the individual reference
    number, so it identifies this person and not just their family's card."""
    street: str
    suburb: str
    state: str
    postcode: str
    indigenous_status: str = "9"
    """Aboriginal and Torres Strait Islander status as the practice has recorded it, in the
    national standard's codes: 1 Aboriginal, 2 Torres Strait Islander, 3 both, 4 neither,
    9 not stated."""
    concession_card: str | None = None
    """PCC, CSHC or HCC (see cohort.toml), or None."""
    death_date: date | None = None
    """The day the patient died, if they died during the history."""

    def age_on(self, day: date) -> int:
        years = day.year - self.birth_date.year
        return years - ((day.month, day.day) < (self.birth_date.month, self.birth_date.day))


@dataclass(frozen=True)
class Clinician:
    family: str
    given: str
    provider_number: str
    hpii: str
    practice: str


@dataclass(frozen=True)
class ConditionEntry:
    concept: str
    label: str
    icd11_entity: str | None
    onset: date


@dataclass(frozen=True)
class MedicationEntry:
    drug: str
    drug_class: str
    concepts: tuple[str, ...]
    started: date
    stopped: date | None = None
    drugref: str | None = None
    pbs_code: str | None = None
    form: str | None = None
    """The form and strength as the PBS item words it, such as "Tablet 40 mg"."""
    strength: str | None = None
    """The strength alone, such as "40 mg". None for an injected medicine, whose PBS item
    gives the content of a pen and not a dose."""
    directions: str | None = None
    """How it is taken, such as "daily" or "twice daily with meals"."""

    @property
    def line(self) -> str:
        """The medicine as a note lists it: "perindopril 5 mg daily"."""
        return " ".join(x for x in (self.drug, self.strength, self.directions) if x)

    def active_on(self, day: date) -> bool:
        return self.started <= day and (self.stopped is None or day < self.stopped)


@dataclass(frozen=True)
class Result:
    analyte: str
    value: float
    unit: str
    reference_low: float | None
    reference_high: float | None
    flag: str
    """N, H, L, HH or LL, as the synthetic laboratory flags it."""
    comparator: str | None = None
    """">" when the laboratory reports only a bound, as for an eGFR above 90."""


@dataclass(frozen=True)
class Panel:
    code: str
    """The laboratory's own code for what was requested, such as EUC or FBC."""
    title: str
    section: str
    """HL7 diagnostic service section: CH chemistry, HM haematology."""
    results: tuple[Result, ...]
    specimen: str = "Blood"


@dataclass(frozen=True)
class Episode:
    """One collection: the panels requested together, collected and reported at once."""

    id: str
    collected: datetime
    issued: datetime
    panels: tuple[Panel, ...]
    reasons: tuple[str, ...]
    """Why the tests were done, in words, for the record and for later narration."""


@dataclass(frozen=True)
class Document:
    """A narrative document about a patient, rendered from the record and never the source of it."""

    id: str
    kind: str
    """progress_note, specialist_letter, imaging_report or discharge_summary."""
    written: datetime
    author: Clinician
    title: str
    text: str
    facts: dict[str, Any]
    """Exactly what the text states, as data: the record it was rendered from, for checking a
    rewritten version and for labelling. Includes any incidental finding planted in it."""
    recipient: Clinician | None = None
    specialty: str | None = None


@dataclass(frozen=True)
class Admission:
    """A hospital stay, as the discharge summary will describe it."""

    reason: str
    """The admission's key in cohort.toml: heart_failure, acute_kidney_injury, pneumonia."""
    admitted: date
    discharged: date
    started: tuple[str, ...] = ()
    """Drug classes started at discharge (their entries start on the discharge day)."""
    withheld: tuple[str, ...] = ()
    """Drug classes withheld on admission (their entries stop on the admission day)."""


@dataclass(frozen=True)
class PatientRecord:
    person: Person
    gp: Clinician
    laboratory: str
    conditions: tuple[ConditionEntry, ...]
    medications: tuple[MedicationEntry, ...]
    ckd_stage: str | None
    """The eGFR category at the start of the history (G3a to G5), if the patient has CKD."""
    episodes: tuple[Episode, ...] = field(default=())
    documents: tuple[Document, ...] = field(default=())
    admissions: tuple[Admission, ...] = field(default=())

    def has(self, concept: str) -> bool:
        return any(c.concept == concept for c in self.conditions)

    def taking(self, day: date) -> list[MedicationEntry]:
        return [m for m in self.medications if m.active_on(day)]
