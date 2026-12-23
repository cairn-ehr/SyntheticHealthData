"""The cohort's children: drawn on a path of their own beside the adults (`simulate.draw_patient`),
so that no adult is redrawn or altered by them. A child is drawn into the household of an adult
patient with a lower number where one fits, and otherwise without a parent in the cohort.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from functools import cache
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort import childdata, remote
from synthetichealthdata.cohort import identifiers as ids
from synthetichealthdata.cohort.acute import draw_flares, draw_illnesses
from synthetichealthdata.cohort.acute_tests import tests_for
from synthetichealthdata.cohort.acute_visits import acute_visits
from synthetichealthdata.cohort.apsgn_household import Contact, contact_record, drawn
from synthetichealthdata.cohort.apsgn_record import apsgn_record
from synthetichealthdata.cohort.child_conditions import draw_courses, influenza_risks
from synthetichealthdata.cohort.child_letters import fracture_letters
from synthetichealthdata.cohort.condition_visits import condition_visits
from synthetichealthdata.cohort.diabetes_admission import draw_admission
from synthetichealthdata.cohort.diabetes_admission_summary import admission_record
from synthetichealthdata.cohort.diabetes_course import diabetes_course
from synthetichealthdata.cohort.diabetes_letters import diabetes_record
from synthetichealthdata.cohort.ed_summaries import ed_record
from synthetichealthdata.cohort.ed_visits import childrens_hospital
from synthetichealthdata.cohort.growth import draw_growth
from synthetichealthdata.cohort.immunisation import _years_on, draw_immunisations
from synthetichealthdata.cohort.model import NextOfKin, PatientRecord, Person
from synthetichealthdata.cohort.nurse_visits import immunisation_visits
from synthetichealthdata.cohort.people import (
    _enrol,
    _first_of_household,
    _relation,
    _status,
    draw_name,
)
from synthetichealthdata.cohort.practice import Locality
from synthetichealthdata.cohort.skin_sores import sores_record, without_impetigo
from synthetichealthdata.cohort.spec import (
    STREET_KINDS,
    STREETS,
    ZONES,
    CohortSpec,
    is_child,
    parameters,
    stream,
    weighted,
)
from synthetichealthdata.cohort.ward_summaries import ward_record


def child_self(spec: CohortSpec, index: int) -> tuple[str, date]:
    """(sex, date of birth) of child `index`: an age band and a sex as children attend a GP
    ([population] in children.toml), and a birth on any day before `spec.as_of` that makes the
    child of that band on it."""
    cfg = childdata.parameters()["population"]
    rng = stream(spec.seed, "child", index, "self")
    band = weighted(rng, cfg["age_weights"])
    sex = "female" if rng.random() < cfg["female_share"][band] else "male"
    low, high = (int(x) for x in band.split("-"))
    first = _years_on(spec.as_of, -(high + 1)) + timedelta(days=1)
    last = _years_on(spec.as_of, -low) - timedelta(days=1)
    return sex, first + timedelta(days=rng.randint(0, (last - first).days))


@cache
def _families(spec: CohortSpec) -> dict[int, int | None]:
    """Each child's parent, by patient number, or None ([families] in children.toml). A child
    is offered only adults with a lower number, so a larger cohort keeps every family it had, and
    never one who died during the history: bereaved children are not modelled."""
    cfg = childdata.parameters()["families"]
    parents: dict[int, int | None] = {}
    births: dict[int, list[date]] = {}
    for i in range(1, spec.patients + 1):
        if not is_child(spec, i):
            continue
        birth = child_self(spec, i)[1]
        rng = stream(spec.seed, "child", i, "parent")
        parents[i] = None
        for _ in range(cfg["parent_tries"] if i > 1 else 0):
            j = rng.randrange(1, i)
            if is_child(spec, j) or _relation(spec, j) is not None:
                continue
            adult = _first_of_household(spec, j)[0]
            low, high = cfg["parent_age_at_birth"][adult.sex]
            had = births.get(j, [])
            # Nothing here may follow the identity noise, or a child would have another parent
            # with it (issue 47). So a person with only one name can be a parent: the child's
            # family name is then that one name (the maintainer's decision of 2026-12-02).
            if (
                adult.death_date is None
                and low <= adult.age_on(birth) <= high
                and len(had) < cfg["max_children"]
                and all(abs((birth - b).days) >= cfg["min_sibling_gap_days"] for b in had)
            ):
                parents[i] = j
                births.setdefault(j, []).append(birth)
                break
    return parents


def parent_of(spec: CohortSpec, index: int) -> int | None:
    """The patient number of child `index`'s parent, or None."""
    return _families(spec).get(index)


@cache
def _children_of(spec: CohortSpec) -> dict[int, list[int]]:
    """Each parent's children, by patient number, lowest first."""
    out: dict[int, list[int]] = {}
    for child, parent in _families(spec).items():
        if parent is not None:
            out.setdefault(parent, []).append(child)
    return out


def _medicare(spec: CohortSpec, index: int, parent: int, card: str) -> str:
    """The parent's card number with an individual reference number of the child's own: the
    next free digit after the parent's, and after an adult twin's who shares the card, going on
    from 9 to 1."""
    taken = {int(card[10])}
    if _relation(spec, parent + 1) == "twin":
        taken.add(int(card[10]) % 9 + 1)
    top = max(taken)
    free = [d for d in (*range(top + 1, 10), *range(1, top)) if d not in taken]
    return card[:10] + str(free[_children_of(spec)[parent].index(index)])


def _person(spec: CohortSpec, index: int, parent: int | None, home: Locality) -> Person:
    sex, birth = child_self(spec, index)
    identity = parameters()["identity"]
    families = childdata.parameters()["families"]
    rng = stream(spec.seed, "child", index, "person")
    # Every draw is taken whoever the child is, linked or not.
    family, given = draw_name(rng, sex)
    middle, has_middle, short_form = draw_name(rng, sex)[1], rng.random(), rng.random()
    ihi = ids.ihi(rng)
    street = f"{rng.randint(1, 240)} {rng.choice(STREETS)} {rng.choice(STREET_KINDS)}"
    # Drawn as an adult of a parent's age would be: a stated simplification.
    status, card = _status(rng, sex, 35, home.state, remote.community(spec))
    medicare: str | None = ids.medicare_card(rng) + "2"
    mother = rng.random() < families["mother_named"]
    kin = NextOfKin(family, draw_name(rng, "female" if mother else "male")[1], "parent")
    relative_of = relation = None
    if parent is not None:
        adult = _first_of_household(spec, parent)[0]
        family, street, status = adult.family, adult.street, adult.indigenous_status
        # A child is covered by a parent's pension or health care card, not a seniors card.
        card = adult.concession_card if adult.concession_card in ("PCC", "HCC") else None
        medicare = _medicare(spec, index, parent, adult.medicare) if adult.medicare else None
        kin = NextOfKin(adult.family, adult.given, "parent", adult.id)
        relative_of, relation = adult.id, "child"
    short = identity["nicknames"].get(given)
    preferred = short if short and short_form < identity["preferred_name"]["short_form"] else None
    return Person(
        id=f"SHD{index:06d}",
        family=family,
        given=given,
        sex=sex,
        birth_date=birth,
        ihi=ihi,
        medicare=medicare,
        street=street,
        suburb=home.suburb,
        state=home.state,
        postcode=home.postcode,
        indigenous_status=status,
        concession_card=card,
        middle=middle if has_middle < identity["middle_name"] else None,
        relative_of=relative_of,
        relation=relation,
        gender=sex,
        preferred_name=preferred,
        next_of_kin=kin,
    )


def draw_child(spec: CohortSpec, index: int, contacts: tuple[Contact, ...] = ()) -> PatientRecord:
    """The record of child `index`: who they are, their household and their usual GP, their
    growth, their immunisations since birth (influenza offered every season to a child
    medically at risk), the nurse's visits at which the practice gave them during the history,
    their long-term conditions with the GP's visits for them, and the GP's visits for their
    acute illnesses, asthma flares among them, with the tests those visits send and their
    reports, the visits for skin sores and the post-streptococcal glomerulonephritis of a remote
    community, the fracture clinic's letters, the diabetes clinic's letters and laboratory
    reports of a child with type 1 diabetes, the emergency department's summaries, and the
    ward's discharge summaries.

    `contacts` are the illnesses of the child's brothers and sisters for which the household is
    asked in (`with_households`, which alone knows them: a child drawn here without them has no
    such visit)."""
    parent = parent_of(spec, index)
    practice, gp, laboratory, home = _enrol(spec, index, household=parent)
    person = _person(spec, index, parent, home)
    cfg, rows = childdata.parameters(), childdata.schedule()
    growth = draw_growth(stream(spec.seed, "child", index, "growth"), cfg["growth"])
    history = timedelta(days=round(spec.history_years * 365.25))
    history_start = max(spec.as_of - history, person.birth_date)
    acute, conditions = childdata.acute(), childdata.conditions()
    # In a remote community an Aboriginal or Torres Strait Islander child has skin sores at its
    # rate, in place of impetigo; so has one whose status is not stated, as nearly all are.
    has_sores = spec.remote is not None and person.indigenous_status != "4"
    # The conditions come first: severe asthma and type 1 diabetes bring influenza doses.
    courses = draw_courses(
        stream(spec.seed, "child", index, "conditions"),
        person.birth_date,
        person.sex,
        spec.as_of,
        conditions,
    )
    immunisations, status = draw_immunisations(
        stream(spec.seed, "child", index, "immunisation"),
        person.birth_date,
        person.indigenous_status in ("1", "2", "3"),
        person.state,
        history_start,
        spec.as_of,
        cfg["immunisation"],
        rows,
        influenza_risks(courses, conditions),
    )
    record = PatientRecord(
        person=person,
        gp=gp,
        laboratory=laboratory,
        conditions=(),
        medications=(),
        ckd_stage=None,
        immunisations=immunisations,
        immunisation_status=status,
    )
    zone = ZoneInfo(ZONES.get(person.state, "Australia/Sydney"))
    record = immunisation_visits(
        stream(spec.seed, "child", index, "visits"),
        record,
        growth,
        practice.nurses,
        zone,
        history_start,
        spec.as_of,
        cfg,
        rows,
    )
    # Type 1 diabetes is diagnosed at an admission, drawn before every other visit: its days are
    # kept free (`kept_free`), and the diabetes team's course starts at its discharge. A child
    # still in hospital at the as-of date has no course yet, and no condition.
    diabetes = next((c for c in courses if c.condition == "type_1_diabetes"), None)
    admission = course = None
    childrens = childrens_hospital(stream(spec.seed, "child", index, "ed"), childdata.ed())
    if diabetes is not None:
        admission = draw_admission(
            stream(spec.seed, "child", index, "diabetes", "admission"),
            person.born,
            diabetes.onset,
            # A dose given at school or by another provider has no encounter.
            {e.when.date() for e in record.encounters} | {i.given for i in record.immunisations},
            zone,
            childdata.diabetes(),
            childdata.ed(),
            childdata.ward(),
        )
        seen = {admission.gp_seen.date()} if admission.gp_seen else set()
        record = replace(record, kept_free=admission.away | seen)
        if admission.home < spec.as_of:
            course = diabetes_course(stream(spec.seed, "child", index, "diabetes"), person, growth,
                                     admission.arrived.date(), spec.as_of, childrens, person.state,
                                     childdata.diabetes(), conditions["hba1c"], cfg["growth"],
                                     zone, admission)  # fmt: skip
    record, asthma = condition_visits(
        stream(spec.seed, "child", index, "condition visits"),
        record,
        courses,
        growth,
        zone,
        {e.when.date() for e in record.encounters} | record.kept_free,
        history_start,
        spec.as_of,
        conditions,
        acute,
        cfg["growth"],
        parameters()["encounters"]["usual_gp"],
        practice.gps,
        parameters()["coding"],
        parameters()["allergies"]["not_asked"],
        stream(spec.seed, "child", index, "paediatrician"),
        admission,
        course.pump_filed if course else None,
    )
    busy = {e.when.date() for e in record.encounters} | record.kept_free
    flares = draw_flares(
        stream(spec.seed, "child", index, "flares"),
        person.birth_date,
        asthma,
        conditions["visits"]["flares_per_year"],
        busy,
        acute,
    )
    busy |= {d for f in flares for d in (f.day, f.review) if d is not None}
    illnesses = draw_illnesses(
        stream(spec.seed, "child", index, "illnesses"),
        person.birth_date,
        person.sex,
        history_start,
        spec.as_of,
        busy,
        without_impetigo(acute) if has_sores else acute,
    )
    ill = sorted([*flares, *illnesses], key=lambda i: i.day)
    # The tests have a stream of their own, and so has what follows the tests of each illness
    # (a result's visit, call or course: #94): sending a test moves no other draw of the child.
    sent = tests_for(
        stream(spec.seed, "child", index, "tests"), record, ill, zone, spec.as_of, acute
    )
    record = acute_visits(
        stream(spec.seed, "child", index, "acute"),
        record,
        ill,
        growth,
        practice.gps,
        zone,
        spec.as_of,
        acute,
        cfg["growth"],
        parameters()["encounters"]["usual_gp"],
        parameters()["coding"]["uncoded_medicines"],
        sent,
        lambda n, *more: stream(spec.seed, "child", index, "results", n, *more),
    )
    if has_sores:
        record = sores_record(
            lambda *step: stream(spec.seed, "child", index, "skin sores", *step),
            record,
            growth,
            practice.gps,
            zone,
            history_start,
            spec.as_of,
            childdata.skin_sores(),
            acute,
            cfg["growth"],
            parameters()["encounters"]["usual_gp"],
            parameters()["coding"]["uncoded_medicines"],
        )
    # Post-streptococcal glomerulonephritis follows the skin sores, and keeps the days of its stay
    # in hospital free of what comes after. Not in a child with type 1 diabetes, whose clinic's
    # visits are not among the record's encounters.
    if spec.remote is not None and has_sores and diabetes is None:
        uncoded = parameters()["coding"]["uncoded_conditions"]
        record = apsgn_record(
            lambda *step: stream(spec.seed, "child", index, "apsgn", *step),
            record,
            growth,
            practice.gps,
            zone,
            history_start,
            spec.as_of,
            childrens,
            spec.remote,
            childdata.apsgn(),
            childdata.skin_sores(),
            acute,
            childdata.ward(),
            cfg["growth"],
            parameters()["encounters"]["usual_gp"],
            parameters()["coding"]["uncoded_medicines"],
            uncoded.get("apsgn", uncoded["default"]),
        )
    # Examined as the brother or sister of a child with it, before the department and the ward,
    # whose draws keep clear of the visit. Not with type 1 diabetes, as above.
    if contacts and diabetes is None:
        record = contact_record(
            lambda *step: stream(spec.seed, "child", index, "apsgn", "contact", *step),
            record,
            growth,
            practice.gps,
            zone,
            spec.as_of,
            contacts,
            childdata.apsgn(),
            childdata.skin_sores(),
            acute,
            cfg["growth"],
            parameters()["encounters"]["usual_gp"],
            parameters()["coding"]["uncoded_medicines"],
        )
    # The fracture clinic's letters, after the GP's notes that referred: a stream of their own.
    letters = fracture_letters(
        stream(spec.seed, "child", index, "letters"), record, zone, spec.as_of, childdata.letters()
    )
    documents = sorted((*record.documents, *letters), key=lambda d: d.written)
    record = replace(record, documents=tuple(documents))
    # The admission's documents, then the diabetes team's letters and reports, each on a stream
    # of its own, at the hospital the department names, before the department and the ward:
    # their summaries list the thyroxine the team may start. The thyroxine is coded as the
    # child's insulin is.
    if admission is not None:
        record = admission_record(
            stream(spec.seed, "child", index, "diabetes", "admission", "documents"), record,
            admission, growth, practice.gps, zone, history_start, spec.as_of, childrens,
            childdata.diabetes(), childdata.ward(), cfg["growth"],
            parameters()["encounters"]["usual_gp"],
        )  # fmt: skip
    if course is not None:
        coded = any(m.drugref is not None for m in record.medications
                    if m.drug_class == "insulin")  # fmt: skip
        record = diabetes_record(stream(spec.seed, "child", index, "diabetes", "filing"), record,
                                 course, history_start, spec.as_of, zone, childdata.diabetes(),
                                 conditions, coded, practice.gps,
                                 parameters()["encounters"]["usual_gp"])  # fmt: skip
    # The emergency department's summaries, GP notes and courses: a stream of their own.
    record = ed_record(
        stream(spec.seed, "child", index, "ed"),
        record,
        growth,
        practice.gps,
        zone,
        history_start,
        spec.as_of,
        childdata.ed(),
        acute,
        conditions,
        cfg["growth"],
        parameters()["encounters"]["usual_gp"],
        parameters()["coding"]["uncoded_medicines"],
    )
    # The ward's discharge summaries, after the department's: a stream of their own. The child
    # is admitted to the hospital the department drew, the first draw of a fresh "ed" stream.
    record = ward_record(
        stream(spec.seed, "child", index, "ward"),
        record,
        growth,
        practice.gps,
        zone,
        history_start,
        spec.as_of,
        childrens,
        childdata.ed(),
        childdata.ward(),
        acute,
        conditions,
        cfg["growth"],
        parameters()["encounters"]["usual_gp"],
        parameters()["coding"]["uncoded_medicines"],
    )
    return record


def with_households(spec: CohortSpec, records: list[PatientRecord]) -> list[PatientRecord]:
    """The cohort `records` (patient 1 first) with the household of each child who has
    post-streptococcal glomerulonephritis seen: the brothers and sisters who are patients are
    drawn again with the visit (apsgn_household.py). Only a remote cohort has any.

    A household comes whole or not at all, drawn on a stream of the ill child's. The illness of a
    child never depends on a brother's or sister's, so the first draw has every case. A larger
    cohort can hold one more brother or sister, whose illness then adds a visit to a child the
    smaller cohort has too."""
    if spec.remote is None:
        return records
    asked: dict[int, list[Contact]] = {}
    for index, record in enumerate(records, 1):
        note = next((d for d in record.documents if d.id == f"{record.person.id}-GN-1"), None)
        parent = parent_of(spec, index)
        if note is None or parent is None:
            continue
        rng = stream(spec.seed, "child", index, "apsgn", "household")
        contact = drawn(rng, note, childdata.apsgn())
        if contact is None:
            continue
        for other in _children_of(spec)[parent]:
            if other != index:
                asked.setdefault(other, []).append(contact)
    out = list(records)
    for index, contacts in asked.items():
        out[index - 1] = draw_child(spec, index, tuple(contacts))
    return out
