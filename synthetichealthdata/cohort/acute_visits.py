"""The GP's visits for a child's acute illnesses, the note of each, and the courses written.

Each illness of acute.py is a first visit, with a note whose plan may write a short course of a
medicine, give a safety net and ask for a review. A review the child came back for is a second
visit with a note of its own that names the first; one not attended is left open in the record.
Every fact a note states is in the record (the medicine, the temperature, the weight) and in its
`facts`. The research is in "research_notes/Children, November 2026/acute_episodes.md".

A first visit may send a test (acute_tests.py). Its note names the test; a review states the
result if the report is in by then, and says it is awaited if not. A result that needs action
is answered on the next working day the child has no other visit, at a visit of its own (a
"results review") or at the review if that falls no later; one that is missed is answered
nowhere, and stays in the record for a reader to find.
"""

from __future__ import annotations

import random
from collections.abc import Callable
from dataclasses import replace
from datetime import date, datetime, time, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort.acute import (
    MONTH_DAYS,
    Illness,
    _count,
    _years,
    histories,
    not_settling,
    prescription,
)
from synthetichealthdata.cohort.acute_tests import (
    Sent,
    medicine_for,
    needs,
    report_id,
    requested_by,
    says,
)
from synthetichealthdata.cohort.courses import continued_lines, taking, to_be_written
from synthetichealthdata.cohort.growth import Growth, measure
from synthetichealthdata.cohort.medicines import moiety_of
from synthetichealthdata.cohort.model import (
    Clinician,
    Document,
    Encounter,
    Episode,
    MedicationEntry,
    Observation,
    PatientRecord,
)
from synthetichealthdata.cohort.nurse_visits import age_in_words
from synthetichealthdata.cohort.workdays import working_day

COURSE_DONE = "course completed"
"""The reason_stopped of a short course that ran its days."""
RESISTANT = "resistant organism on culture"
"""The reason_stopped of an antibiotic changed after a urine culture."""
TEMPERATURE_UNIT = "Cel"


def _course(
    rng: random.Random,
    drug: str,
    regimen: dict[str, Any],
    kg: float,
    years: int,
    day: date,
    indigenous: bool,
    cfg: dict[str, Any],
    uncoded: float,
) -> MedicationEntry | None:
    """The course of `drug` written on `day`, or None where it is not given at this weight."""
    coded = rng.random() >= uncoded  # taken whether or not the medicine is given
    written = prescription(drug, regimen, kg, years, indigenous, cfg)
    if written is None:
        return None
    form, strength, directions, pbs = written
    drug_class = cfg["medicines"][drug]["drug_class"]
    return MedicationEntry(
        drug=drug,
        drug_class=drug_class,
        concepts=(drug_class,),
        started=day,
        stopped=day + timedelta(days=regimen["days"]),
        drugref=moiety_of(drug) if coded else None,
        pbs_code=pbs,
        form=form,
        strength=strength,
        directions=directions,
        reason_stopped=COURSE_DONE,
    )


def _temperature(rng: random.Random, febrile: bool, cfg: dict[str, Any]) -> float:
    low, high = cfg["visits"]["febrile" if febrile else "afebrile"]
    return round(rng.uniform(low, high), 1)


def _weight_based(drug: str | None, cfg: dict[str, Any]) -> bool:
    med = cfg["medicines"].get(drug or "", {})
    return "liquids" in med or "by_weight" in med


def acute_visits(
    rng: random.Random,
    record: PatientRecord,
    illnesses: list[Illness],
    growth: Growth,
    gps: tuple[Clinician, ...],
    zone: ZoneInfo,
    as_of: date,
    cfg: dict[str, Any],
    growth_cfg: dict[str, Any],
    usual_gp: float,
    uncoded: float,
    sent: list[tuple[Sent, ...]],
    after: Callable[[int], random.Random],
) -> PatientRecord:
    """The record with a visit and a note for each illness and each review attended, and the
    courses written at them; a course still running at `as_of` is left open. `cfg` is the whole
    of acute.toml; `usual_gp` the share of visits with the child's own GP, `uncoded` the share
    of medicines left without a drugref code ([encounters] and [coding] in cohort.toml).
    `sent` is the tests each illness sent (acute_tests.tests_for), one tuple for each of
    `illnesses`: their reports join the record, and the notes follow them. `after(n)` is the
    stream of what follows a test of the `n`-th illness (the visit or the telephone call that
    answers a result, the course a result starts): a stream of the illness's own, so that
    sending a test, or an as-of date that cuts off its answer, moves no other visit (#94).

    A medicine the child is already taking is continued, not written again (#101): its draws
    are taken all the same."""
    person = record.person
    indigenous = person.indigenous_status in ("1", "2", "3")
    others = [g for g in gps if g != record.gp]
    encounters, observations, documents = [], [], []
    reports: list[Document | Episode] = []  # of the tests sent, addressed to the GP who sent them
    medications: list[MedicationEntry] = []
    visit = 0
    # The days the child is seen anyway: a result is not answered at a visit of its own on one.
    busy = {e.when.date() for e in record.encounters}
    busy |= {d for i in illnesses for d in (i.day, i.review) if d is not None}

    of: dict[tuple[str, date], str] = {}
    """The presentation each first visit's course was written for, by medicine and first day."""

    def seen(when: datetime, clinician: Clinician, reason: str, doc: Document,
             measured: dict[str, float], mode: str = "in_person") -> None:  # fmt: skip
        nonlocal visit
        visit += 1
        visit_id = f"{person.id}-A{visit:03d}"
        encounters.append(Encounter(visit_id, when, clinician, mode, reason, doc.id))
        documents.append(doc)
        for kind, (value, unit) in {
            "temperature": (measured.get("temperature"), TEMPERATURE_UNIT),
            "weight": (measured.get("weight"), "kg"),
        }.items():
            if value is not None:
                observations.append(Observation(when, kind, value, unit, None, visit_id, doc.id))

    def answer(
        s: Sent,
        action: str,
        p: dict[str, Any],
        first: MedicationEntry | None,
        day: date,
        kg: float,
        years: int,
    ) -> tuple[list[str], MedicationEntry | None]:
        """The plan lines that act on the result of `s` on `day`, and the course written if
        the action writes one. A switch stops `first`, the course of the first visit, unless
        it has run its days by then."""
        assert s.finding is not None
        lines = [s.finding["act"]]
        drug = medicine_for(s, action, p.get("treatments", {}), cfg)
        new = None
        if drug:
            regimen = p["treatments"][drug]
            new = _course(follow, drug, regimen, kg, years, day, indigenous, cfg, uncoded)
        if action == "switch" and first and first.stopped and first.stopped > day:
            stopped = replace(first, stopped=day, reason_stopped=RESISTANT)
            medications[medications.index(first)] = stopped
            lines.append(f"{first.drug} ceased.")
        # Its `act` says a medicine is started: test_acute.py checks there is one to write.
        assert new or action not in ("treat", "switch"), (s.kind, action)
        if new:
            medications.append(new)
            lines.append(f"{new.line}.")
        return lines, new

    def results_visit(n: int, ill: Illness, first: Document, course: MedicationEntry | None,
                      kg: float, years: int, s: Sent, action: str, day: date) -> bool:  # fmt: skip
        """The visit that answers the result of `s` on `day`, with the GP who sent the test at
        the `n`-th illness (`first` is that visit's note, `course` what it wrote, `kg` and
        `years` the child's then), and its note; whether it wrote a medicine."""
        p, clinician = cfg["presentations"][ill.presentation], first.author
        at = datetime.combine(
            day, time(follow.randint(8, 17), follow.choice((0, 15, 30, 45))), zone
        )
        acts, new = answer(s, action, p, course, day, kg, years)
        # The dose is the weight's: the child is weighed, and the note gives it.
        weighed = {"weight": kg} if new and _weight_based(new.drug, cfg) else {}
        lines = [f"Recalled for a result: {p['label'].lower()}, seen {ill.day.day} "
                 f"{ill.day:%B %Y}.",
                 f"Results: {says(s, cfg)}",
                 *([f"Examination: Weight {kg:g} kg."] if weighed else []),
                 "Plan:", *[f" - {x}" for x in acts]]  # fmt: skip
        note = Document(
            id=f"{person.id}-ACU-{n}C",
            kind="progress_note",
            written=at,
            author=clinician,
            title=f"Results: {p['label']}",
            text="\n".join(lines),
            facts={
                "first_visit": first.id,
                "result_of": report_id(s),
                "presentation": ill.presentation,
                "problems": [p["label"]],
                "action": action,
                "temperature_c": None,
                "weight_kg": weighed.get("weight"),
                "medications": [new.line] if new else [],
            },
        )
        seen(at, clinician, "results review", note, weighed)
        return new is not None

    def telephone(ill: Illness, first: Document, tests: tuple[Sent, ...],
                  back: datetime | None, drug: str | None) -> None:  # fmt: skip
        """The telephone call that tells the results of `tests` that ask for no change in
        management, by the GP who sent them (`first` is that visit's note): on the next
        working day the child has no other visit, once the last of them is in. Most are never
        told: a call is made for [results].told_share of illnesses. A result that the review
        at `back` states by that day is left to it. `drug` is the antibiotic the child is on,
        by which a result needs action or not."""
        quiet = [s for s in tests if s.report and needs(s, drug, cfg) is None]
        if not quiet:
            return
        day = working_day(max(s.issued for s in quiet).date() + timedelta(days=1))
        while day in busy:
            day = working_day(day + timedelta(days=1))
        told = [s for s in quiet if not (back and s.issued < back and back.date() <= day)]
        if not told or day >= as_of or follow.random() >= cfg["results"]["told_share"]:
            return
        busy.add(day)
        p = cfg["presentations"][ill.presentation]
        at = datetime.combine(
            day, time(follow.randint(8, 17), follow.choice((0, 15, 30, 45))), zone
        )
        lines = [f"Telephone call with a result: {p['label'].lower()}, seen {ill.day.day} "
                 f"{ill.day:%B %Y}.",
                 f"Results: {' '.join(says(s, cfg) for s in told)}",
                 "Plan:", f" - {cfg['results']['told']}"]  # fmt: skip
        note = Document(
            id=f"{first.id}T",
            kind="progress_note",
            written=at,
            author=first.author,
            title=f"Telephone: {p['label']}",
            text="\n".join(lines),
            facts={
                "first_visit": first.id,
                "results": [report_id(s) for s in told],
                "presentation": ill.presentation,
                "problems": [p["label"]],
                "action": None,
                "temperature_c": None,
                "weight_kg": None,
                "medications": [],
            },
        )
        seen(at, first.author, "results review", note, {}, "telehealth")

    for n, ill in enumerate(illnesses, 1):
        follow = after(n)  # read by `answer`, `results_visit` and `telephone` above
        p = cfg["presentations"][ill.presentation]
        months = (ill.day - person.birth_date).days / MONTH_DAYS
        years = _years(person.birth_date, ill.day)
        when = datetime.combine(
            ill.day, time(rng.randint(8, 17), rng.choice((0, 15, 30, 45))), zone
        )
        clinician = record.gp
        if others and rng.random() >= usual_gp:
            clinician = others[rng.randrange(len(others))]
        kg = measure(growth, person.sex, months, rng, growth_cfg)["weight"]
        weighed = years < cfg["visits"]["weighed_under_years"] or _weight_based(ill.treatment, cfg)
        # No temperature is taken for an illness that never brings a fever: a cut, impetigo.
        taken = p["febrile"] > 0
        reading = _temperature(rng, ill.febrile, cfg)
        measured = {"temperature": reading} if taken else {}
        if weighed:
            measured["weight"] = kg
        told = histories(p, months, cfg["visits"]["tells_from_months"])
        history = rng.choice(told).format(days=_count(ill.days_ill, "day"))
        findings, plan_line = rng.choice(p["findings"]), rng.choice(p["plan"])
        netted = rng.random() < cfg["visits"]["safety_net"]
        course = running = None
        if ill.treatment:
            regimen = p["treatments"][ill.treatment]
            course = _course(rng, ill.treatment, regimen, kg, years, ill.day, indigenous, cfg,
                             uncoded)  # fmt: skip
            running = taking(medications, ill.treatment, ill.day)
            if running:
                course = None
        examined = [f"Temperature {reading:.1f} C."] if taken else []
        if weighed:
            examined.append(f"Weight {kg:g} kg.")
        examination = " ".join([*examined, findings])
        plan = [plan_line]
        if course:
            medications.append(course)
            of[course.drug, course.started] = ill.presentation
            plan.append(f"{course.line}.")
        if running:
            residual = of.get((running.drug, running.started)) == ill.presentation
            plan += continued_lines(running, residual, ill.day, cfg)
        tests = tuple(requested_by(s, clinician) for s in sent[n - 1])
        reports.extend(s.report for s in tests if s.report is not None)
        plan.extend(cfg["tests"][s.kind]["plan"] for s in tests)
        if netted:
            plan.append(p["advice"])
        if ill.review:
            plan.append(f"Review in {_count((ill.review - ill.day).days, 'day')}.")
        first_id = f"{person.id}-ACU-{n}"
        age = age_in_words(person.birth_date, ill.day)
        lines = [f"Age {age}.", f"History: {history}", f"Examination: {examination}",
                 f"Assessment: {p['label']}.", "Plan:", *[f" - {x}" for x in plan]]  # fmt: skip
        doc = Document(
            id=first_id,
            kind="progress_note",
            written=when,
            author=clinician,
            title=p["label"],
            text="\n".join(lines),
            facts={
                "age": age,
                "presentation": ill.presentation,
                "problems": [p["label"]],
                "temperature_c": measured.get("temperature"),
                "weight_kg": measured.get("weight"),
                "medications": [course.line] if course else [],
                **({"continued": running.line} if running else {}),
                "tests": [s.kind for s in tests],
                "safety_net": netted,
                "review_due": ill.review.isoformat() if ill.review else None,
            },
        )
        seen(when, clinician, "acute illness", doc, measured)
        course = course or running  # what the child is on for this illness from here
        # The review, with the GP who asked for it: when it is, if the child comes back.
        back = None
        if ill.review and ill.reviewed:
            back = datetime.combine(
                ill.review, time(rng.randint(8, 17), rng.choice((0, 15, 30, 45))), zone
            )
        # A result that needs action and is not missed is answered at the review, if that
        # falls after the report and no later than a visit for the result would; else at a
        # visit of its own, unless that would fall on or after the as-of date. Only one test of
        # an illness can need action (test_acute.py), so one slot of each is enough.
        first_drug = course.drug if course else None
        at_review = contact = None
        for s in tests:
            action = needs(s, first_drug, cfg)
            if action is None or not s.answered:
                continue
            day = working_day(s.issued.date() + timedelta(days=1))
            while day in busy:
                day = working_day(day + timedelta(days=1))
            if back is not None and s.issued < back and back.date() <= day:
                at_review = (s, action)
            elif day < as_of:
                busy.add(day)
                contact = (s, action, day)
        treated = False  # whether a visit for a result has written the antibiotic held back
        first_note = doc  # `doc` is the review's note further down
        mine = (n, ill, first_note, course, kg, years)
        if contact and (back is None or contact[2] < back.date()):
            treated = results_visit(*mine, *contact)
            contact = None
        if back is None:
            telephone(ill, first_note, tests, None, first_drug)
            continue
        hot = ill.febrile and not ill.settling
        reading = _temperature(rng, hot, cfg)
        again = {"temperature": reading} if taken else {}
        # What the review says of each test: its result, or that it is awaited. It says nothing
        # of a result that needed action and was missed.
        results, stated, awaited = [], [], []
        for s in tests:
            if s.report is None or s.issued >= back:
                results.append(cfg["tests"][s.kind]["awaited"])
                awaited.append(s.kind)
            elif s.answered or needs(s, first_drug, cfg) is None:
                results.append(says(s, cfg))
                stated.append(report_id(s))
        plan, later = [], None
        continued = None  # the medicine the review would start, where the child is on it already
        # A child sent home untreated and no better: the review starts the first treatment,
        # unless a result has started one or starts one now.
        untreated = ill.treatment is None and bool(p.get("treatments")) and not ill.settling
        if untreated and (at_review or treated):
            rng.random()  # the draw that course would take, so that a test moves no later visit
        if at_review:
            plan, later = answer(*at_review, p, course, back.date(), kg, years)
        elif ill.settling:
            plan.append("Settling as expected; no further review needed.")
        elif untreated and not treated:
            drug, regimen = next(iter(p["treatments"].items()))
            later = _course(rng, drug, regimen, kg, years, back.date(), indigenous, cfg, uncoded)
            if later and (
                taking(medications, drug, back.date())
                or to_be_written(illnesses[n:], drug, back.date(), cfg)
            ):
                later, continued = None, drug
            if later:
                medications.append(later)
                plan.append(f"Not settling: {later.line}.")
        unsettled = None  # which line of [unsettled] the review writes, if it starts nothing
        if later is None and not ill.settling:
            day = back.date()
            # What the child is still on that treats this illness, whichever visit wrote it.
            on = [
                m.drug
                for m in medications
                if m.active_on(day) and m.drug in p.get("treatments", {})
            ]
            if continued and continued not in on:
                on.append(continued)  # of an illness whose first visit is written next
            months = (day - person.birth_date).days / MONTH_DAYS
            care = " and ".join(on) or None
            line, unsettled = not_settling(p, care, (day - ill.day).days, months, cfg)
            plan.append(line)
            if unsettled != "hospital":
                plan.append(p["advice"])
        if later and _weight_based(later.drug, cfg):  # the dose is the weight's: the note gives it
            again["weight"] = kg
        examination = f"Temperature {reading:.1f} C. " if taken else ""
        if "weight" in again:
            examination += f"Weight {kg:g} kg. "
        lines = [f"Review of {p['label'].lower()}, seen {ill.day.day} {ill.day:%B %Y}.",
                 *([f"Results: {' '.join(results)}"] if results else []),
                 f"Examination: {examination}{p['settled' if ill.settling else 'unsettled']}",
                 "Plan:", *[f" - {x}" for x in plan]]  # fmt: skip
        doc = Document(
            id=f"{person.id}-ACU-{n}R",
            kind="progress_note",
            written=back,
            author=clinician,
            title=f"Review: {p['label']}",
            text="\n".join(lines),
            facts={
                "review_of": first_id,
                "presentation": ill.presentation,
                "problems": [p["label"]],
                "settling": ill.settling,
                "temperature_c": again.get("temperature"),
                "weight_kg": again.get("weight"),
                "medications": [later.line] if later else [],
                "results": stated,
                "awaited": awaited,
                "action": at_review[1] if at_review else None,
                "not_settling": unsettled,
            },
        )
        seen(back, clinician, "review", doc, again)
        if contact:
            # The review may have started the antibiotic: the result then asks for no more.
            s, _, day = contact
            now = later or course
            action = needs(s, now.drug if now else None, cfg)
            if action:
                results_visit(n, ill, first_note, now, kg, years, s, action, day)
        telephone(ill, first_note, tests, back, later.drug if later else first_drug)
    # The reports of the tests sent: narrative ones are documents, blood results an episode.
    documents.extend(r for r in reports if isinstance(r, Document))
    episodes = [r for r in reports if isinstance(r, Episode)]
    # A course still running at the as-of date is current: its end is not yet in the record.
    medications = [m.recorded_on(as_of) for m in medications]
    return replace(
        record,
        medications=tuple(sorted((*record.medications, *medications), key=lambda m: m.started)),
        encounters=tuple(sorted((*record.encounters, *encounters), key=lambda e: e.when)),
        episodes=tuple(sorted((*record.episodes, *episodes), key=lambda e: e.collected)),
        observations=tuple(
            sorted((*record.observations, *observations), key=lambda o: (o.taken, o.kind))
        ),
        documents=tuple(sorted((*record.documents, *documents), key=lambda d: d.written)),
    )
