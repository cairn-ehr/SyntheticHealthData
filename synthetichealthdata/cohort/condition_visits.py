"""What a child's conditions put in the record: the condition list, the medicines, the allergy
list, and the GP's visits with their notes.

Each course of child_conditions.py is a condition entry. A diagnosis during the history is a
visit with a note on the day; a resolution, a visit that records it; and while the condition is
current the child is reviewed at the rates of child_conditions.toml. An asthma regimen changes
at a review drawn within `band_change_days` after the birthday that changes the Asthma
Handbook's band (and after the second birthday of a child with severe asthma, who is then
given montelukast), and an inhaled steroid or montelukast started (for a child with severe
asthma, a combination inhaler too) is reviewed in 4 to 6 weeks, or left open where the child
does not come back. A food allergy is on the allergy list while it
lasts. A child given an adrenaline device is given the larger one from 5 years; one on the
smaller moves to the larger when weighed at 20 kg or more, or near the fifth birthday. ADHD,
anxiety, depression and type 1 diabetes bring the medicine of their `Treatment` at diagnosis
(one antidepressant serves anxiety and depression; insulin glargine comes with insulin
aspart), stopped on its day without a visit; ADHD is reviewed only while the GP writes
its scripts, and not after the medicine stops. Every medicine, weight and height a note states
is in the record and in its `facts`.
"""

from __future__ import annotations

import heapq
import random
from dataclasses import dataclass, field, replace
from datetime import date, datetime, time, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort.acute import MONTH_DAYS, _years, band_of
from synthetichealthdata.cohort.child_conditions import (
    YEAR_DAYS,
    Course,
    Treatment,
    adrenaline_device,
    asthma_band,
    asthma_medicines,
    draw_treatment,
    eczema_steroid,
)
from synthetichealthdata.cohort.growth import Growth, measure
from synthetichealthdata.cohort.medicines import moiety_of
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
from synthetichealthdata.cohort.nurse_visits import age_in_words
from synthetichealthdata.cohort.spec import parameters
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
NO_LONGER_TAKEN = "no longer taken"
"""The reason_stopped of an ADHD medicine stopped at the persistence rates of [treatment]."""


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


def _group(course: Course) -> str:
    """The key of [notes] and of [visits.reviews]: food allergies share one."""
    return "food_allergy" if course.condition.endswith("_allergy") else course.condition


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


def _medicine(key: str, started: date, coded: bool, cfg: dict[str, Any]) -> MedicationEntry:
    m = cfg["medicines"][key]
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
) -> tuple[PatientRecord, list[tuple[date, date]]]:
    """The record with the child's conditions, medicines, allergy list and the visits
    for them, and the periods within the history in which asthma is current (for its flares).
    `busy` holds the days already taken by other visits; `coding` is cohort.toml's [coding],
    `not_asked` its share of patients never asked about allergies."""
    person = record.person
    birth, v = person.birth_date, cfg["visits"]
    days = _Days(busy)
    visits: list[Visit] = []
    silent: list[Visit] = []
    """Changes with age before the history: made on the day, with no visit or note."""
    entries: list[ConditionEntry] = []
    uncoded = coding["uncoded_conditions"]
    device_review = False
    """Whether a device review near the fifth birthday is drawn: for the first allergy given one."""
    plans: dict[str, Treatment] = {}
    """The treatment of each condition that has one, by condition."""
    for c in courses:
        cc = cfg["conditions"][c.condition]
        # A diagnosis or a resolution in the history is on the day of the visit for it; one
        # moved onto the end of the history is not made yet.
        onset = days.take(c.onset) if c.onset >= start else c.onset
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
        if onset >= start:
            visits.append(Visit(onset, c, "diagnosis"))
        if resolved is not None and resolved >= start:
            visits.append(Visit(resolved, c, "resolved"))
        rates = v["reviews"].get(_group(c))
        last = resolved or as_of
        if plan := draw_treatment(rng, c, birth, person.state, cfg):
            plans[c.condition] = plan
            rates = rates if plan.reviewed else None
            last = min(last, plan.stops or last)
        block = max(start, onset + timedelta(days=1))
        while rates and block < last:
            length = min(30, (last - block).days)
            rate = rates[band_of(_years(birth, block))]
            for _ in range(_poisson(rng, rate * length / 365.25)):
                day = days.take(block + timedelta(days=rng.randrange(length)))
                if day < last:
                    visits.append(Visit(day, c, "review"))
            block += timedelta(days=length)
        forced: list[tuple[int, str]] = []
        if c.condition == "asthma":
            forced = [(6, "band"), (12, "band")]
            if c.severe:
                # Montelukast is not given before 2 (`from_years`): it is added then.
                forced.insert(0, (2, "step"))
        elif c.adrenaline and not device_review:
            forced, device_review = [(5, "device")], True
        for years, reason in forced:
            day = _birthday(birth, years) + timedelta(days=rng.randint(*v["band_change_days"]))
            if not onset < day < last:
                continue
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

    def begin(key: str, day: date) -> MedicationEntry:
        current[key] = _medicine(key, day, kept(), cfg)
        return current[key]

    severe = any(c.severe for c in courses if c.condition == "asthma")

    def regimen(day: date, years: int) -> list[str]:
        """Put the asthma regimen of a child of `years` in place on `day`; its plan lines."""
        keys = asthma_medicines(rng, years, cfg, severe)
        lines = []
        for key in [k for k in current if k in _asthma_keys(cfg) and k not in keys]:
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
    events: list[tuple[date, int, str, Visit | Course]] = []
    for n, c in enumerate(courses):
        events.append((entry_of[c.condition].onset, n, "start", c))
        e = entry_of[c.condition]
        if e.resolved is not None and e.resolved < start:
            events.append((e.resolved, n, "end", c))
        if c.condition == "asthma" and (e.resolved or as_of) > start:
            periods.append((max(start, e.onset), e.resolved or as_of))
    for n, visit in enumerate([*silent, *visits], len(courses)):
        events.append((visit.day, n, "silent" if visit.day < start else "visit", visit))
    heapq.heapify(events)
    tie = len(events)
    encounters: list[Encounter] = []
    observations: list[Observation] = []
    documents: list[Document] = []
    others = [g for g in gps if g != record.gp]
    while events:
        day, _, what, item = heapq.heappop(events)
        years = _years(birth, day)
        if isinstance(item, Course):
            if what == "end":
                _resolve(item, day, current, stop, entry_of, devices, cfg)
            elif item.condition == "asthma":
                regimen(day, years)
            elif item.condition == "eczema":
                begin(eczema_steroid(rng, years, cfg), day)
            elif what == "stop":
                stop(next(k for k, m in current.items() if _for(item, m, cfg)), day,
                     NO_LONGER_TAKEN)  # fmt: skip
            elif plan := plans.get(item.condition):
                if plan.medicine and not any(_for(item, m, cfg) for m in current.values()):
                    for key in (plan.medicine, *cfg["medicines"][plan.medicine].get("with", ())):
                        begin(key, day)
                    if plan.stops and plan.stops < as_of:
                        heapq.heappush(events, (plan.stops, tie, "stop", item))
                        tie += 1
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


def _asthma_keys(cfg: dict[str, Any]) -> set[str]:
    return {
        k for band in cfg["asthma"]["regimens"].values() for r in band.values()
        for k in r["medicines"]
    }  # fmt: skip


def _for(c: Course, m: MedicationEntry, cfg: dict[str, Any]) -> bool:
    """Whether medicine `m` is for the condition of course `c`."""
    group = _group(c)
    if treatment := cfg["conditions"][c.condition].get("treatment"):
        tables = cfg["treatment"][treatment]["medicines"].values()
        return m.drug_class in {cfg["medicines"][k]["drug_class"] for t in tables for k in t}
    if group == "asthma":
        return m.drug_class in ("saba", "ics", "ltra", "ics_laba")
    if group == "eczema":
        return m.drug_class == "topical_corticosteroid"
    return group == "food_allergy" and m.drug_class == "adrenaline_autoinjector" and c.adrenaline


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
