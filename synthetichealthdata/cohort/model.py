"""The state of a synthetic patient: who they are, what they have, what they take, what was tested.

Every document about a patient is rendered from this one record, so a pathology report,
a progress note and a specialist letter can never disagree about the facts.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from datetime import date, datetime
from typing import Any


@dataclass(frozen=True)
class NextOfKin:
    """Whom the practice has recorded as the patient's next of kin."""

    family: str
    given: str
    relationship: str
    """spouse, child, parent, sibling, other_relative or friend: what they are to the
    patient."""
    patient_id: str | None = None
    """Their own patient number, where they are a patient of the cohort too."""


def _years_between(born: date, day: date) -> int:
    """Whole years from a date of birth to a day: one fewer before the birthday of the year."""
    return day.year - born.year - ((day.month, day.day) < (born.month, born.day))


@dataclass(frozen=True)
class Person:
    id: str
    """The cohort's own patient number, also sent as the laboratory's MRN."""
    family: str
    """The family name; for a person with only one name, that name."""
    given: str
    """The given name. Empty for a person with only one name: the name is then recorded as
    the family name and this is left blank, as Medicare records it (see [identity.single_name]
    in cohort.toml)."""
    sex: str
    """"female" or "male"."""
    birth_date: date
    ihi: str | None
    """None where the practice has not recorded it."""
    medicare: str | None
    """Eleven digits: card number, check digit, issue number and the individual reference
    number, so it identifies this person and not just their family's card. None for a person
    with no Medicare number."""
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
    middle: str | None = None
    birth_precision: str = "day"
    """day; year, where only the year is known (the day and month are then 1 January and
    mean nothing); or default, where the day and month are a default for an unknown date."""
    relative_of: str | None = None
    """The patient this one is a relative of, where the cohort drew them as one."""
    relation: str | None = None
    """twin; same_name (a parent or child with the same given and family name); or child (a
    child drawn into the household of `relative_of`, their parent)."""
    gender: str | None = None
    """male, female or non-binary: the person's gender, which for most is their `sex`. `sex`
    is the sex the record holds and messages carry, and what a reference interval follows."""
    preferred_name: str | None = None
    """The name the person goes by, where it is not their given name: a short form, a middle
    name, or a name of their gender."""
    next_of_kin: NextOfKin | None = None
    true_birth_date: date | None = None
    """The day the person was born, where `birth_date` is not it: with identity noise the
    practice may know only the year, or hold a default day. None where `birth_date` is the
    day they were born. It is never written to a file: a reader is given what the practice
    holds."""

    @property
    def birth_text(self) -> str:
        """The date of birth as far as it is known: YYYY-MM-DD, or YYYY."""
        return (
            str(self.birth_date.year)
            if self.birth_precision == "year"
            else (self.birth_date.isoformat())
        )

    @property
    def born(self) -> date:
        """The day the person was born, whatever date the practice has recorded."""
        return self.true_birth_date or self.birth_date

    def age_on(self, day: date) -> int:
        """The person's age in whole years: what their body and their history follow."""
        return _years_between(self.born, day)

    def recorded_age_on(self, day: date) -> int:
        """The age by the recorded date of birth: what a laboratory calculates an eGFR with
        and chooses a reference interval by. It is `age_on` unless the recorded date is
        imprecise (issue 45)."""
        return _years_between(self.birth_date, day)


@dataclass(frozen=True)
class Registration:
    """The same person as someone else holds them: a laboratory, an imaging practice, a
    specialist clinic or a hospital, or a second chart at the practice. `differences` names
    what differs from the practice's record, which is the truth."""

    kind: str
    """laboratory, imaging, clinic or hospital: the holder's own registration, which its
    messages carry. duplicate: a second chart at the practice. unidentified: how a hospital
    registered a patient who arrived unable to say who they were, until they were identified."""
    holder: str
    """The organisation whose registration it is."""
    id: str
    """The holder's own number for the patient."""
    family: str
    given: str
    middle: str | None
    sex: str
    birth: str
    """YYYY-MM-DD, or YYYY."""
    ihi: str | None
    medicare: str | None
    street: str
    suburb: str
    state: str
    postcode: str
    valid_from: date | None = None
    """For a laboratory's, an imaging practice's or a clinic's registration, the day its
    messages begin to carry it; for a hospital's, the day of admission, or the day the
    patient was identified if they arrived unidentified; for an unidentified patient's, the
    day of admission."""
    valid_to: date | None = None
    """The day the holder replaced it with the person's own record: for an unidentified
    patient's registration, the day they were identified."""
    differences: tuple[str, ...] = ()


@dataclass(frozen=True)
class Clinician:
    family: str
    given: str
    provider_number: str
    hpii: str
    practice: str
    role: str = "doctor"
    """"doctor" or "practice_nurse". A nurse has no Medicare provider number: it is empty."""

    @property
    def titled(self) -> str:
        if self.role == "practice_nurse":
            return f"{self.given} {self.family}, RN"
        return f"Dr {self.given} {self.family}"


@dataclass(frozen=True)
class Immunisation:
    """One dose given, under the schedule in force on the day it fell due."""

    given: date
    vaccine: str
    """The schedule's key, e.g. "dtpa_hepb_ipv_hib"."""
    label: str
    """What it protects against, in words."""
    dose: int
    """Its number in the series."""
    point: str
    """The schedule point: "birth", "2 months", "year 7", "influenza 2026"."""
    brand: str
    setting: str
    """practice, other_provider, school or hospital."""
    batch: str | None = None
    """Practice doses within the history only, as is `site`."""
    site: str | None = None
    """None for an oral vaccine."""
    given_by: Clinician | None = None
    encounter_id: str | None = None


@dataclass(frozen=True)
class ConditionEntry:
    concept: str
    label: str
    icd11_entity: str | None
    onset: date
    resolved: date | None = None
    """The day the condition was recorded as resolved: a child's eczema or egg allergy that
    was outgrown. The entry stays, as past history. None while it is current."""

    def active_on(self, day: date) -> bool:
        return self.onset <= day and (self.resolved is None or day < self.resolved)


WITHHELD = "withheld in hospital during acute kidney injury"
"""The reason_stopped of a medicine a hospital withheld and the record never restarted."""


CEASED = "stopped in hospital after acute kidney injury"
"""The reason_stopped of a medicine a hospital stopped for good: an NSAID."""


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
    reason_stopped: str | None = None
    """Why a stopped medicine was stopped, in a few words, where the record says."""
    check_after: int | None = None
    """Days after its start that electrolytes are checked, where the medicine brings the
    number with it: one started on a specialist's advice, whose check must not take a draw
    from the stream of the tests before it. None for every other medicine: the tests'
    stream draws the day. It is how the record was drawn, not a fact of the record, and is
    not written anywhere."""
    planned_end: date | None = None
    """The day a course left open by `recorded_on` was drawn to stop: the record does not know
    it yet, but the ward reads it to decide whether a GP course runs past the ward's, so that
    the decision is the same whatever the as-of date. None for every other entry. Like
    `check_after`, it is how the record was drawn and is not written anywhere."""

    @property
    def line(self) -> str:
        """The medicine as a note lists it: "perindopril 5 mg daily"."""
        return " ".join(x for x in (self.drug, self.strength, self.directions) if x)

    def recorded_on(self, as_of: date) -> MedicationEntry:
        """The entry as the record holds it on `as_of`: a course still running then is open
        (its end is not yet in the record), the drawn end kept in `planned_end`."""
        if self.stopped and self.stopped <= as_of:
            return self
        return replace(self, stopped=None, reason_stopped=None, planned_end=self.stopped)

    def active_on(self, day: date) -> bool:
        return self.started <= day and (self.stopped is None or day < self.stopped)


@dataclass(frozen=True)
class AllergyEntry:
    """One line of the allergy and adverse reaction list."""

    substance: str
    """What the entry names, as written: a drug, a group of drugs, a food."""
    category: str
    """drug, food or other."""
    group: str | None
    """The group the substance belongs to (a key of [allergies.agents] in cohort.toml, such as
    penicillins), or None for a medicine the patient took and reacted to."""
    kind: str
    """allergy or adverse_effect, as recorded: a record often calls an intolerance an
    allergy."""
    reaction: str | None
    """What happened, or None where the entry does not say."""
    source: str
    """patient_stated or documented."""
    recorded: date
    severity: str | None = None
    drugref: str | None = None
    """The drugref moiety, for a single drug that has one."""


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
    registration: int | None = None
    """Which of the patient's registrations the laboratory sent this under (its place in
    PatientRecord.registrations), or None for the practice's own record."""
    requested_by: Clinician | None = None
    """The GP who requested the tests, where the record says who: the GP a child saw that
    day, who may be another GP of the practice. None for the patient's usual GP
    (PatientRecord.gp), who requests every adult's."""


@dataclass(frozen=True)
class Encounter:
    """A visit to the GP or the practice nurse, or a consultation by telehealth."""

    id: str
    when: datetime
    clinician: Clinician
    mode: str
    """in_person or telehealth."""
    reason: str
    """pathology request, results review, consultation or immunisation."""
    document_id: str | None = None
    """The progress note written at it, if one was."""


@dataclass(frozen=True)
class Observation:
    """Something measured at a visit or in a study, as data: a blood pressure, a pulse, an
    ejection fraction."""

    taken: datetime
    kind: str
    """blood_pressure (value over value2, mmHg), heart_rate (per minute), lvef (%), a child's
    weight (kg), height (cm; recumbent length under 24 months) or head_circumference (cm), or
    one of the hospital's results a discharge summary reports: hospital_creatinine,
    hospital_potassium, nt_probnp, weight, hospital_crp, hospital_white_cell_count, curb65."""
    value: float
    unit: str
    value2: float | None = None
    encounter_id: str | None = None
    document_id: str | None = None


@dataclass(frozen=True)
class RiskFactor:
    """What a practice recorded of how an adult lives, at a visit (risk_factors.py)."""

    recorded: datetime
    kind: str
    """smoking; alcohol has a place in the files and is not drawn yet."""
    status: str
    """current, former or never."""
    encounter_id: str


@dataclass(frozen=True)
class Document:
    """A narrative document about a patient, rendered from the record and never the source of it."""

    id: str
    kind: str
    """progress_note, specialist_letter, imaging_report, pathology_report (histology or
    microbiology, as text) or discharge_summary."""
    written: datetime
    author: Clinician
    title: str
    text: str
    facts: dict[str, Any]
    """Exactly what the text states, as data: the record it was rendered from, for checking a
    rewritten version and for labelling. Includes any incidental finding planted in it."""
    recipient: Clinician | None = None
    specialty: str | None = None
    registration: int | None = None
    """Which of the patient's registrations the sender sent this under (its place in
    PatientRecord.registrations), or None for the practice's own record: a progress note
    always, and every document of a cohort without identity noise."""


@dataclass(frozen=True)
class Admission:
    """A hospital stay, as the discharge summary will describe it."""

    reason: str
    """The admission's key in cohort.toml: heart_failure, acute_kidney_injury, pneumonia. Or the
    condition whose course brings it: anca_vasculitis, atrial_fibrillation."""
    admitted: date
    discharged: date
    started: tuple[str, ...] = ()
    """Drug classes started at discharge (their entries start on the discharge day)."""
    withheld: tuple[str, ...] = ()
    """Drug classes withheld on admission (their entries stop on the admission day)."""
    creatinine_factors: tuple[float, float] | None = None
    """Creatinine during the stay and at discharge, each as a multiple of the patient's usual
    creatinine: its peak for an acute kidney injury, its level on admission for a
    decompensation of heart failure. The discharge summary states them, and the GP's results
    after discharge start from the second. None for an admission that does not move it."""
    restarted: date | None = None
    """The day the GP restarted the withheld medicines, if they were restarted."""
    restart_planned: date | None = None
    """For an acute kidney injury: the day the GP would restart a withheld medicine, drawn
    whether or not anything was withheld when the admission was drawn. A medicine started
    on a specialist's advice before the admission is withheld too, and restarted on this
    day, which then becomes `restarted`. None where the GP never restarts."""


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
    registrations: tuple[Registration, ...] = field(default=())
    encounters: tuple[Encounter, ...] = field(default=())
    observations: tuple[Observation, ...] = field(default=())
    risk_factors: tuple[RiskFactor, ...] = field(default=())
    """What the practice has on record, for an adult: what it never asked is not here."""
    untreated_bp: tuple[float, float] = (122.0, 77.0)
    """The patient's usual blood pressure without medicines. Not written out: what is
    recorded is each reading."""
    heart_failure_reduced: bool | None = None
    """With heart failure: whether the ejection fraction is reduced. None without it."""
    lvef: int | None = None
    """With heart failure: the left ventricular ejection fraction, %, as an echocardiogram
    measures it."""
    allergies: tuple[AllergyEntry, ...] = field(default=())
    allergy_status: str = "not_asked"
    """recorded (there are entries), none_known ("no known allergies" was recorded), or
    not_asked."""
    immunisations: tuple[Immunisation, ...] = field(default=())
    """Oldest first."""
    immunisation_status: str = "not_applicable"
    """recorded (there are entries), none_recorded, declined; not_applicable for an adult,
    whose immunisations are not drawn."""
    kept_free: frozenset[date] = frozenset()
    """Days on which no other visit, clinic visit, collection, film, department visit or stay is
    drawn, because a child's stay drawn before them holds the day: the admission at the diagnosis
    of type 1 diabetes (diabetes_admission.py), and the GP visit before it. Not written out."""
    irregular_from: tuple[date, int, date | None, int, tuple[tuple[date, float], ...]] | None = None
    """Atrial fibrillation found during the history (fibrillation_course.py): the day, the
    ventricular rate on the ECG, the day the course started a medicine for the rate, or None, and
    the rate the later days go by: that of the ECG again, or the one on leaving hospital; and by how
    much it rose, after which days, as the GP stopped or reduced a medicine for the rate. What the
    pulse of a note follows (`fibrillation.pulse`). None for everyone else, who had it before or
    never. It is how the record was drawn, and is not written anywhere."""

    def allergic_to(self, group: str) -> bool:
        """Whether any entry, of either kind, names this group of substances."""
        return any(a.group == group for a in self.allergies)

    def has(self, concept: str) -> bool:
        """Whether the condition is on record at all, resolved or not. Its callers ask about
        adults' conditions that predate the history and never resolve. Type 2 diabetes may
        begin in it and may go into remission (issue 20): whether a condition is current on a
        day is `ConditionEntry.active_on` (issue 58)."""
        return any(c.concept == concept for c in self.conditions)

    def taking(self, day: date) -> list[MedicationEntry]:
        return [m for m in self.medications if m.active_on(day)]
