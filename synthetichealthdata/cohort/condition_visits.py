"""What a child's conditions put in the record: the condition list, the medicines, the allergy
list, and the GP's visits with their notes.

Each course of child_conditions.py is a condition entry. A diagnosis during the history is a visit
with a note on the day; a resolution, a visit that records it; and while the condition is current
the child is reviewed at the rates of child_conditions.toml. An asthma regimen changes at a review
drawn within `band_change_days` after the birthday that changes the Asthma Handbook's band (and
after the second birthday of a child with severe asthma, who is then given montelukast), and an
inhaled steroid or montelukast started (for a child with severe asthma, a combination inhaler too)
is reviewed in 4 to 6 weeks, or left open where the child does not come back. A food allergy is on
the allergy list while it lasts. A child given an adrenaline device is given the larger one from 5
years; one on the smaller moves to the larger when weighed at 20 kg or more, or near the fifth
birthday. ADHD, anxiety, depression and type 1 diabetes bring the medicine of their `Treatment` at
diagnosis (one antidepressant serves anxiety and depression; insulin glargine comes with insulin
aspart and a glucagon kit). Type 1 diabetes is diagnosed in hospital (diabetes_admission.py): its
day is the arrival's, its medicines start there, its "diagnosis" visit is the GP's first after the
discharge, and a child drawn for a pump changes to it on the day the GP files the diabetes team's
letter (diabetes_letters.py writes that day's note). ADHD's medicine follows the paediatrician's
letters (adhd_course.py, adhd_letters.py): each change is made on the day the GP files its letter,
with a note in the history, and the letters of the history join the record. The GP reviews ADHD only
once writing its scripts, and not after the medicine stops. Every medicine, weight and height a note
states is in the record and in its `facts`.
"""

from __future__ import annotations

import heapq
import random
from dataclasses import dataclass, field, replace
from datetime import date, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort import childdata
from synthetichealthdata.cohort.acute import MONTH_DAYS, _years, band_of
from synthetichealthdata.cohort.adhd_course import AdhdCourse, PaedVisit, adhd_course
from synthetichealthdata.cohort.adhd_letters import (
    CHANGED_ON_ADVICE,
    STOPPED_ON_ADVICE,
    filing_note,
    paediatrician_letter,
    start_line,
)
from synthetichealthdata.cohort.child_conditions import (
    YEAR_DAYS,
    Course,
    Treatment,
    adrenaline_device,
    asthma_band,
    asthma_keys,
    asthma_medicines,
    draw_treatment,
    eczema_steroid,
)
from synthetichealthdata.cohort.condition_notes import _for, _group, _medicine, _write
from synthetichealthdata.cohort.diabetes_admission import DiabetesAdmission
from synthetichealthdata.cohort.growth import Growth, measure
from synthetichealthdata.cohort.model import (
    AllergyEntry,
    Clinician,
    ConditionEntry,
    Document,
    Encounter,
    MedicationEntry,
    Observation,
    PatientRecord,
)
from synthetichealthdata.cohort.visits import _poisson
from synthetichealthdata.cohort.workdays import working_day

CHANGED = "changed at asthma review"
"""The reason_stopped of an asthma medicine replaced as the child grew."""
STOPPED_ON_RESOLUTION = {
    "asthma": "asthma in remission",
    "eczema": "eczema resolved",
    "food_allergy": "food allergy resolved",
}
LARGER_DEVICE = "changed to the larger device for weight"
TO_PUMP = "changed to an insulin pump on the diabetes team's advice"
"""The reason_stopped of the insulin pens of a child who changes to a pump."""


@dataclass
class Visit:
    """One visit for a condition: drawn first, then written in order of day."""

    day: date
    course: Course
    kind: str
    """diagnosis, review or resolved."""
    reason: str = ""
    """For a review: band (a new asthma band), step (severe asthma after the second birthday),
    preventer (4-6 weeks after starting one), device (a food allergy review near the fifth
    birthday), or empty for a routine one."""
    review_due: date | None = None
    lines: list[str] = field(default_factory=list)


def _birthday(birth: date, years: int) -> date:
    return birth + timedelta(days=round(years * YEAR_DAYS))


class _Days:
    """The days already taken by a visit, so that a child is seen once a day (issue 55)."""

    def __init__(self, busy: set[date]) -> None:
        self.taken = set(busy)

    def take(self, day: date) -> date:
        day = working_day(day)
        while day in self.taken:
            day = working_day(day + timedelta(days=1))
        self.taken.add(day)
        return day


def condition_visits(
    rng: random.Random,
    record: PatientRecord,
    courses: list[Course],
    growth: Growth,
    zone: ZoneInfo,
    busy: set[date],
    start: date,
    as_of: date,
    cfg: dict[str, Any],
    acute: dict[str, Any],
    growth_cfg: dict[str, Any],
    usual_gp: float,
    gps: tuple[Clinician, ...],
    coding: dict[str, Any],
    not_asked: float,
    paediatrician: random.Random,
    admission: DiabetesAdmission | None = None,
    pump: date | None = None,
) -> tuple[PatientRecord, list[tuple[date, date]]]:
    """The record with the child's conditions, medicines, allergy list and the visits
    for them, and the periods within the history in which asthma is current (for its flares).
    `busy` holds the days already taken by other visits; `coding` is cohort.toml's [coding],
    `not_asked` its share of patients never asked about allergies; `paediatrician` is the stream
    of a child's course with the paediatrician, for ADHD. `admission` is the stay at which a
    child's type 1 diabetes is diagnosed (the caller keeps its days in `busy`), and `pump` the
    day the GP files the letter that changes the child to a pump (`DiabetesCourse.pump_filed`)."""
    person = record.person
    birth, v = person.birth_date, cfg["visits"]
    days = _Days(busy)
    visits: list[Visit] = []
    silent: list[Visit] = []
    """Changes with age before the history: made on the day, with no visit or note."""
    entries: list[ConditionEntry] = []
    uncoded = coding["uncoded_conditions"]
    device_review = False
    """Whether a device review near the fifth birthday is drawn: for the first allergy given a
    device before that birthday and still current at the review."""
    plans: dict[str, Treatment] = {}
    """The treatment of each condition that has one, by condition."""
    others = [g for g in gps if g != record.gp]
    course: AdhdCourse | None = None
    """The paediatrician's course of a child with ADHD."""
    paed_cfg = childdata.letters()["paediatrician"]
    for c in courses:
        cc = cfg["conditions"][c.condition]
        # A diagnosis or a resolution in the history is on the day of the visit for it; one
        # moved onto the end of the history is not made yet.
        onset = days.take(c.onset) if c.onset >= start else c.onset
        # Type 1 diabetes is diagnosed in hospital, on the day of arrival, and is not in the
        # GP's record while the child is still there; the GP's first visit follows the discharge.
        stay = admission if c.condition == "type_1_diabetes" else None
        seen = onset
        if stay:
            onset = stay.arrived.date()
            seen = days.take(stay.gp_visit) if stay.gp_visit >= start else stay.gp_visit
            if stay.home >= as_of:
                continue
        if onset >= as_of:
            continue
        resolved = c.resolved
        if resolved is not None and resolved >= start:
            resolved = days.take(resolved)
        if resolved is not None and resolved >= as_of:
            resolved = None
        coded = rng.random() >= uncoded.get(c.condition, uncoded["default"])
        entries.append(
            ConditionEntry(
                c.condition, cc["label"], cc["icd11_entity"] if coded else None, onset, resolved
            )
        )
        c = replace(c, onset=onset, resolved=resolved)
        if start <= seen < as_of:
            visits.append(Visit(seen, c, "diagnosis"))
        if resolved is not None and resolved >= start:
            visits.append(Visit(resolved, c, "resolved"))
        rates = v["reviews"].get(_group(c))
        last = resolved or as_of
        if plan := draw_treatment(rng, c, birth, person.state, cfg):
            plans[c.condition] = plan
            rates = rates if plan.reviewed else None
            last = min(last, plan.stops or last)
            if c.condition == "adhd":
                course = adhd_course(paediatrician, onset, plan, person, growth, len(others) + 1,
                                     usual_gp, as_of, paed_cfg, cfg, growth_cfg,
                                     record.kept_free)  # fmt: skip
        block = max(start, seen + timedelta(days=1))
        while rates and block < last:
            length = min(30, (last - block).days)
            rate = rates[band_of(_years(birth, block))]
            for _ in range(_poisson(rng, rate * length / 365.25)):
                day = days.take(block + timedelta(days=rng.randrange(length)))
                # The GP reviews ADHD only once writing its scripts. A dropped review is drawn
                # and its day taken as before, so the other conditions' visit days are unchanged;
                # the notes' draws after it shift.
                handover = course.handover if course and c.condition == "adhd" else None
                if day < last and (c.condition != "adhd" or (handover and day > handover)):
                    visits.append(Visit(day, c, "review"))
            block += timedelta(days=length)
        forced: list[tuple[int, str]] = []
        if c.condition == "asthma":
            forced = [(6, "band"), (12, "band")]
            if c.severe:
                # Montelukast is not given before 2 (`from_years`): it is added then.
                forced.insert(0, (2, "step"))
        elif c.adrenaline and not device_review:
            forced = [(5, "device")]
        for years, reason in forced:
            day = _birthday(birth, years) + timedelta(days=rng.randint(*v["band_change_days"]))
            # A child diagnosed from the birthday on was given the new age's medicine then (#69).
            if _years(birth, onset) >= years or not onset < day < last:
                continue
            device_review = device_review or reason == "device"
            if day < start:
                silent.append(Visit(day, c, "review", reason))
            elif (day := days.take(day)) < last:
                visits.append(Visit(day, c, "review", reason))

    medications: list[MedicationEntry] = []
    current: dict[str, MedicationEntry] = {}
    """Medicine key to its open entry, while it is taken."""

    def kept() -> bool:
        return bool(rng.random() >= coding["uncoded_medicines"])

    def stop(key: str, day: date, why: str) -> MedicationEntry:
        entry = replace(current.pop(key), stopped=day, reason_stopped=why)
        medications.append(entry)
        return entry

    def begin(key: str, day: date, step: int = 0) -> MedicationEntry:
        current[key] = _medicine(key, day, kept(), cfg, step)
        return current[key]

    severe = any(c.severe for c in courses if c.condition == "asthma")

    def regimen(day: date, years: int) -> list[str]:
        """Put the asthma regimen of a child of `years` in place on `day`; its plan lines."""
        keys = asthma_medicines(rng, years, cfg, severe)
        lines = []
        for key in [k for k in current if k in asthma_keys(cfg) and k not in keys]:
            lines.append(f"Stop {stop(key, day, CHANGED).line}.")
        for key in keys:
            if key not in current:
                lines.append(f"Start {begin(key, day).line}.")
        return lines

    def larger_device(day: date) -> list[str]:
        small, large = cfg["food_allergy"]["devices"]
        if small not in current:
            return []
        return [f"Stop {stop(small, day, LARGER_DEVICE).line}.", f"Start {begin(large, day).line}."]

    entry_of = {e.concept: e for e in entries}
    courses = [c for c in courses if c.condition in entry_of]
    allergies = [c for c in courses if _group(c) == "food_allergy"]
    devices = [c for c in allergies if c.adrenaline]
    periods: list[tuple[date, date]] = []
    # Every change is made in order of day: the medicines started at diagnosis and stopped at
    # a resolution before the history, the changes with age before it, then the visits, each
    # of which may bring a preventer's review in 4 to 6 weeks.
    events: list[tuple[date, int, str, Visit | Course | PaedVisit]] = []
    for n, c in enumerate(courses):
        events.append((entry_of[c.condition].onset, n, "start", c))
        e = entry_of[c.condition]
        if e.resolved is not None and e.resolved < start:
            events.append((e.resolved, n, "end", c))
        if c.condition == "asthma" and (e.resolved or as_of) > start:
            periods.append((max(start, e.onset), e.resolved or as_of))
        if c.condition == "type_1_diabetes" and pump and pump < as_of:
            events.append((pump, -1, "pump", c))  # before any visit of that day, as a letter's
    for n, visit in enumerate([*silent, *visits], len(courses)):
        events.append((visit.day, n, "silent" if visit.day < start else "visit", visit))
    # A letter's change is made on its filing day before any visit of that day (keys below 0);
    # the assessment's start is the diagnosis day's own. Letters filed from `as_of` wait.
    letters: dict[int, Document] = {}
    if course:
        letters = {v.n: paediatrician_letter(record, course, v, zone, paed_cfg, cfg)
                   for v in course.visits if v.day < as_of}  # fmt: skip
        events += [(v.filed, -v.n, "letter", v) for v in course.visits[1:]
                   if v.change and v.filed < as_of]  # fmt: skip
    heapq.heapify(events)
    tie = len(events)
    encounters: list[Encounter] = []
    observations: list[Observation] = []
    documents: list[Document] = []
    while events:
        day, _, what, item = heapq.heappop(events)
        years = _years(birth, day)
        if isinstance(item, PaedVisit):
            key = plans["adhd"].medicine
            if key is None or (item.change != "stop" and item.step is None):
                raise ValueError(f"{record.person.id} letter {item.n}: {item.change} of no step")
            why = STOPPED_ON_ADVICE if item.change == "stop" else CHANGED_ON_ADVICE
            old = stop(key, day, why)
            new = None
            if item.change != "stop" and item.step is not None:
                new = current[key] = _medicine(key, day, old.drugref is not None, cfg, item.step)
            if day >= start:  # a change before the history is made with no note
                author = (record.gp, *others)[item.filer]
                documents.append(filing_note(letters[item.n], item, old, new, author,
                                             len(documents) + 1, zone))  # fmt: skip
            continue
        if isinstance(item, Course):
            if what == "end":
                _resolve(item, day, current, stop, entry_of, devices, cfg)
            elif what == "pump":
                # The pens stop and the pump starts; what both come with (glucagon) stays.
                new = cfg["treatment"]["type_1_diabetes"]["pump"]
                keep = (new, *cfg["medicines"][new].get("with", ()))
                for key in [k for k, m in current.items() if _for(item, m, cfg) and k not in keep]:
                    stop(key, day, TO_PUMP)
                if new not in current:
                    begin(new, day)
            elif item.condition == "asthma":
                regimen(day, years)
            elif item.condition == "eczema":
                begin(eczema_steroid(rng, years, cfg), day)
            elif plan := plans.get(item.condition):
                if plan.medicine and not any(_for(item, m, cfg) for m in current.values()):
                    # ADHD's starts at the dose its assessment's letter advised.
                    step = course.visits[0].step if course and item.condition == "adhd" else 0
                    for key in (plan.medicine, *cfg["medicines"][plan.medicine].get("with", ())):
                        begin(key, day, step or 0)
            elif item.adrenaline and not any(_for(item, m, cfg) for m in current.values()):
                begin(cfg["food_allergy"]["devices"][1 if years >= 5 else 0], day)
            continue
        visit, c = item, item.course
        group = _group(c)
        if what == "silent":
            if visit.reason in ("band", "step"):
                regimen(day, years)
            else:
                larger_device(day)
            continue
        measured: dict[str, float] = {}
        if group in ("asthma", "food_allergy") and visit.kind != "resolved":
            size = measure(growth, person.sex, (day - birth).days / MONTH_DAYS, rng, growth_cfg)
            measured = {"weight": size["weight"], "height": size["height"]}
        lines: list[str] = []
        if visit.kind == "diagnosis":
            lines = [f"Start {m.line}." for m in current.values()
                     if m.started == day and _for(c, m, cfg)]  # fmt: skip
            if stay:  # in hospital, days before: the GP records them, and starts none
                lines = [f"Continue {m.line} (started in hospital)." for m in current.values()
                         if _for(c, m, cfg)]  # fmt: skip
            if course and c.condition == "adhd":  # the start names the assessment's letter
                lines = [start_line(m, letters[1], course.visits[0].dose_stated) for m in
                         current.values() if m.started == day and _for(c, m, cfg)]  # fmt: skip
        elif visit.kind == "resolved":
            lines = _resolve(c, day, current, stop, entry_of, devices, cfg)
        elif visit.reason == "step" or (
            visit.reason == "band" and asthma_band(years, cfg) != asthma_band(years - 1, cfg)
        ):
            lines = regimen(day, years)
        if group == "food_allergy" and visit.kind == "review" and measured:
            large = cfg["food_allergy"]["devices"][1]
            if adrenaline_device(measured["weight"], cfg) == large:
                lines += larger_device(day)
        # A severe child's combination inhaler is a preventer started, like a steroid alone.
        classes = ("ics", "ltra", "ics_laba") if severe else ("ics", "ltra")
        preventer = any(m.started == day and m.drug_class in classes for m in current.values())
        if group == "asthma" and preventer and visit.kind != "resolved":
            back = days.take(day + timedelta(days=rng.randint(*v["preventer_review_days"])))
            visit.review_due = back
            if back < (c.resolved or as_of) and rng.random() < acute["visits"]["review_attended"]:
                heapq.heappush(events, (back, tie, "visit", Visit(back, c, "review", "preventer")))
                tie += 1
        visit.lines = lines
        _write(rng, visit, record, measured, current, cfg, zone, usual_gp, others,
               encounters, observations, documents)  # fmt: skip

    medications.extend(current.values())
    # A letter the GP filed in the history is in the record, even one written just before its
    # start; one written before `as_of` and not yet filed is mail awaiting action.
    if course:
        documents += [letters[v.n] for v in course.visits if v.n in letters and v.filed >= start]
    entries_now = [
        AllergyEntry(
            substance=cfg["conditions"][c.condition]["allergen"],
            category="food",
            group="foods",
            kind="allergy",
            reaction=c.reaction,
            source="documented" if c.adrenaline else "patient_stated",
            recorded=entry_of[c.condition].onset,
            severity="severe" if c.reaction == "anaphylaxis" else None,
        )
        for c in allergies
        if entry_of[c.condition].resolved is None
    ]
    asked = rng.random() >= not_asked or bool(allergies)
    status = "recorded" if entries_now else ("none_known" if asked else "not_asked")
    record = replace(
        record,
        conditions=tuple(sorted(entries, key=lambda e: e.onset)),
        medications=tuple(sorted((*record.medications, *medications), key=lambda m: m.started)),
        allergies=tuple(entries_now),
        allergy_status=status,
        encounters=tuple(sorted((*record.encounters, *encounters), key=lambda e: e.when)),
        observations=tuple(
            sorted((*record.observations, *observations), key=lambda o: (o.taken, o.kind))
        ),
        documents=tuple(sorted((*record.documents, *documents), key=lambda d: d.written)),
    )
    return record, periods


def _resolve(c, day, current, stop, entry_of, devices, cfg) -> list[str]:  # type: ignore[no-untyped-def]
    """Stop what the resolved condition was given: a device only once every allergy it was
    for has resolved."""
    if c.adrenaline and any(
        entry_of[d.condition].onset <= day
        and (entry_of[d.condition].resolved is None or entry_of[d.condition].resolved > day)
        for d in devices
        if d.condition != c.condition
    ):
        return []
    why = STOPPED_ON_RESOLUTION[_group(c)]
    return [f"Stop {stop(k, day, why).line}." for k, m in list(current.items()) if _for(c, m, cfg)]
