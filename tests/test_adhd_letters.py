"""The paediatrician's ADHD letters in a child's record (cohort/adhd_letters.py and the ADHD
branch of condition_visits.py): the medicine list follows the letters, the GP files each change
with a note, and the letters join the record."""

from __future__ import annotations

import sqlite3
from dataclasses import replace
from datetime import date, timedelta
from pathlib import Path
from typing import Any

import pytest

from synthetichealthdata.cohort import childdata
from synthetichealthdata.cohort import condition_visits as visits
from synthetichealthdata.cohort.adhd_course import AdhdCourse, adhd_course, atomoxetine_step
from synthetichealthdata.cohort.adhd_letters import (
    CHANGED_ON_ADVICE,
    FILED_SAME_DAY,
    STOPPED_ON_ADVICE,
    filing_note,
)
from synthetichealthdata.cohort.child_conditions import Course, Treatment
from synthetichealthdata.cohort.export import write_cohort
from synthetichealthdata.cohort.model import Document, PatientRecord
from synthetichealthdata.cohort.rendering import _day
from synthetichealthdata.cohort.simulate import draw_cohort
from synthetichealthdata.cohort.workdays import is_working_day
from tests.test_child_mental_health import ADHD, SPEC
from tests.test_condition_visits import _at, _visits

CFG = childdata.conditions()
START = SPEC.as_of - timedelta(days=round(SPEC.history_years * 365.25))
# The most days from a visit to its filing: `filed_days`, then, for a stop, its visit stepped
# back over a weekend and two holidays (4) and its filing forward over a Sunday and two (3).
LATEST_FILING = childdata.letters()["paediatrician"]["filed_days"][1] + 7


COURSES: dict[str, AdhdCourse] = {}
"""The paediatrician's course of each child of the `children` cohort with ADHD, by patient."""


@pytest.fixture(scope="module")
def children() -> list[PatientRecord]:
    """test_child_mental_health.py's cohort: enough children with ADHD. Each child's course is
    kept in COURSES, for what the record alone does not hold (a hand-over before the start)."""

    def kept(*args, **kwargs) -> AdhdCourse:  # type: ignore[no-untyped-def]
        course = adhd_course(*args, **kwargs)
        COURSES[args[3].id] = course  # args[3] is the person
        return course

    with pytest.MonkeyPatch.context() as m:
        m.setattr(visits, "adhd_course", kept)
        return draw_cohort(SPEC)


def _letters(r: PatientRecord) -> list[Document]:
    return [d for d in r.documents if "-PAED-" in d.id]


def _filing(r: PatientRecord) -> list[Document]:
    return [d for d in r.documents if "-CON-" in d.id and d.facts.get("visit") == "correspondence"]


def _gp_reviews(r: PatientRecord) -> list[Document]:
    return [d for d in r.documents if "-CON-" in d.id and d.facts["visit"] == "review"]


def _adhd(r: PatientRecord) -> list[Any]:
    return sorted((m for m in r.medications if m.drug_class in ADHD), key=lambda m: m.started)


def test_every_change_filed_in_the_history_is_one_entry_stopped_and_one_started(children) -> None:  # type: ignore[no-untyped-def]
    notes = 0
    for r in children:
        for d in _filing(r):
            day = d.written.date()
            stopped = [m for m in _adhd(r) if m.stopped == day]
            started = [m for m in _adhd(r) if m.started == day]
            why = STOPPED_ON_ADVICE if d.facts["change"] == "stop" else CHANGED_ON_ADVICE
            assert [m.reason_stopped for m in stopped] == [why], d.id
            assert len(started) == (0 if d.facts["change"] == "stop" else 1), d.id
            notes += 1
    assert notes > 10


def test_no_change_is_filed_on_a_sunday_or_a_holiday(children) -> None:  # type: ignore[no-untyped-def]
    """A filing note, and the day an entry changes on the paediatrician's advice, fall on a
    working day, a stop's included."""
    days, stops = 0, 0
    for r in children:
        for d in _filing(r):
            assert is_working_day(d.written.date()), d.id
            days += 1
        for m in _adhd(r):
            if m.reason_stopped in (CHANGED_ON_ADVICE, STOPPED_ON_ADVICE):
                assert m.stopped is not None and is_working_day(m.stopped), r.person.id
                stops += m.reason_stopped == STOPPED_ON_ADVICE
    assert days > 10 and stops > 5


def test_every_change_has_a_filing_note_naming_its_letter(children) -> None:  # type: ignore[no-untyped-def]
    named = 0
    for r in children:
        notes = {d.facts["letter"]: d for d in _filing(r)}
        for letter in _letters(r):
            note = notes.get(letter.id)
            change = letter.facts["change"]
            if change in (None, "start"):  # no change, or the diagnosis note's start
                assert note is None, letter.id
            elif letter.written.date() < SPEC.as_of - timedelta(days=LATEST_FILING):
                assert note is not None, letter.id
            if note is not None:
                assert note.facts["change"] == change and note.facts["condition"] == "adhd"
                # Written at its own time, after the letter, even on the letter's day.
                assert note.written > letter.written, note.id
                assert note.written.time() != letter.written.time(), note.id
                author = letter.author
                assert f"letter from Dr {author.given} {author.family}, paediatrician" in note.text
                assert _day(letter.written) in note.text
                named += 1
    assert named > 10


def _with_course(monkeypatch, change) -> None:  # type: ignore[no-untyped-def]
    """Make condition_visits draw a treated child's real course, changed by `change`."""

    def course(*args, **kwargs) -> AdhdCourse:  # type: ignore[no-untyped-def]
        return change(adhd_course(*args, **kwargs))

    monkeypatch.setattr(visits, "adhd_course", course)


def _child(records: list[PatientRecord]) -> PatientRecord:
    return next(c for c in records if 9 <= c.person.age_on(date(2025, 1, 1)) < 10)


@pytest.mark.parametrize("medicine", ["methylphenidate", "dexamfetamine", "atomoxetine"])
def test_an_undosed_start_is_filed_at_the_first_step(children, monkeypatch, medicine) -> None:  # type: ignore[no-untyped-def]
    """A letter naming no dose is filed at the lowest recommended starting dose, which the
    diagnosis note says."""
    r = _child(children)
    onset = _at(r, 7.5)
    monkeypatch.setattr(visits, "draw_treatment", lambda *a: Treatment(medicine, None, True))

    def undosed(course: AdhdCourse) -> AdhdCourse:
        first = replace(course.visits[0], dose_stated=False)
        return replace(course, visits=(first, *course.visits[1:]))

    _with_course(monkeypatch, undosed)
    record = _visits(r, [Course("adhd", onset, None)], onset - timedelta(days=60), _at(r, 9.5))
    first = _adhd(record)[0]
    steps = CFG["medicines"][medicine]["steps"]
    (letter,) = [d for d in _letters(record) if d.facts["visit"] == "assessment"]
    assert letter.facts["dose"] is None and letter.facts["change"] == "start"
    step = 0  # the lowest recommended start: the first step, or atomoxetine's 0.5 mg/kg
    if medicine == "atomoxetine":
        step = atomoxetine_step(letter.facts["weight_kg"], 0, CFG["medicines"][medicine])
    assert letter.facts["step"] == step  # the step the GP files, though the letter names none
    want = steps[step]
    assert (first.strength, first.directions) == (want["strength"], want["directions"])
    (note,) = [d for d in record.documents if d.facts.get("visit") == "diagnosis"]
    (line,) = note.facts["plan_medicines"]
    assert line.startswith(f"Start {first.line}") and "no dose" in line and line in note.text
    assert _day(letter.written) in line


def test_a_dosed_start_names_the_letter_in_the_diagnosis_note(children, monkeypatch) -> None:  # type: ignore[no-untyped-def]
    r = _child(children)
    onset = _at(r, 7.5)
    monkeypatch.setattr(
        visits, "draw_treatment", lambda *a: Treatment("methylphenidate", None, True)
    )
    record = _visits(r, [Course("adhd", onset, None)], onset - timedelta(days=60), _at(r, 9.5))
    first = _adhd(record)[0]
    (letter,) = [d for d in _letters(record) if d.facts["visit"] == "assessment"]
    doctor = letter.author
    (note,) = [d for d in record.documents if d.facts.get("visit") == "diagnosis"]
    assert note.facts["plan_medicines"] == [
        f"Start {first.line}, as advised in Dr {doctor.given} {doctor.family}'s letter of "
        f"{_day(letter.written)}."
    ]
    assert letter.facts["dose"] == first.line and first.started == onset
    # The assessment's start is the diagnosis note's line: no filing note for it.
    assert all(d.facts["change"] != "start" for d in _filing(record))


def test_a_diagnosis_before_the_history_puts_no_letter_before_it(children, monkeypatch) -> None:  # type: ignore[no-untyped-def]
    """Review Focus 2: the changes before the history are silent, and the entry in place at its
    start carries that day's dose. A letter written before the start is in the record only where
    the GP filed it in the history."""
    for r in children:
        for d in _filing(r):
            assert START <= d.written.date() < SPEC.as_of, d.id
        for d in _letters(r):
            assert START - timedelta(days=LATEST_FILING) <= d.written.date() < SPEC.as_of, d.id
    r = _child(children)
    onset, start = _at(r, 6.5), _at(r, 8.0)
    # Methylphenidate: a light 6-year-old's lisdexamfetamine is held at its first step (1 mg/kg).
    monkeypatch.setattr(
        visits, "draw_treatment", lambda *a: Treatment("methylphenidate", None, True)
    )
    record = _visits(r, [Course("adhd", onset, None)], start, _at(r, 9.5))
    entries = _adhd(record)
    assert entries[0].started == onset and len(entries) > 1  # titrated before the start
    assert all(d.written.date() >= start for d in record.documents if "-PAED-" not in d.id)
    (at_start,) = [m for m in entries if m.active_on(start)]
    early = timedelta(days=LATEST_FILING)
    assert all(d.written.date() >= start - early for d in _letters(record))
    # The first letter after the start names the dose in place then, or raises it.
    letter = _letters(record)[0]
    if letter.facts["change"] is None:
        assert letter.facts["dose"] == at_start.line
    else:
        assert letter.facts["change"] == "increase" and letter.facts["dose"] != at_start.line


def test_a_letter_states_its_facts(children) -> None:  # type: ignore[no-untyped-def]
    checked = 0
    for r in children:
        for d in _letters(r):
            f = d.facts
            assert d.kind == "specialist_letter" and d.specialty == "Paediatrics"
            assert d.recipient == r.gp and d.title == "Paediatrician's letter"
            assert f"Weight {f['weight_kg']:g} kg, height {f['height_cm']:g} cm." in d.text
            if f["medicine"]:
                assert CFG["medicines"][f["medicine"]]["drug"] in d.text
            if f["dose"]:
                assert f["dose"] in d.text
            # The plan's first line says what `change` says: start, increase, stop or none.
            plan = d.text.split("Plan:\n - ", 1)[1].split("\n", 1)[0]
            verb = {"start": "Start ", "increase": "Increase to ", "stop": "Stop "}
            if f["medicine"] is None:
                assert f["change"] is None and plan.startswith("No medicine for now"), d.id
            else:
                assert plan.startswith(verb.get(f["change"], "Continue ")), d.id
            if f["change"] == "start" and f["dose"] is None:  # undosed: the drug, no strength
                assert plan == f"Start {CFG['medicines'][f['medicine']]['drug']}.", d.id
            if f["next_visit"]:
                assert _day(date.fromisoformat(f["next_visit"])) in d.text
            treated = f["medicine"] is not None
            assert ("Blood pressure and pulse normal for age." in d.text) == treated
            if f["scripts_by"] == "paediatrician":
                assert "I will continue the scripts" in d.text
            elif f["scripts_by"] == "gp":
                # "may now" on the letter handing the scripts over, "to" on every later one.
                course = COURSES[r.person.id]
                n = int(d.id.rsplit("-", 1)[1])
                handover = course.visits[n - 2].scripts_by == "paediatrician"
                said = f"Dr {r.gp.family} {'may now' if handover else 'to'} continue the scripts."
                assert said in d.text, d.id
            if f["change"] == "stop":
                assert "No further review planned." in d.text, d.id
            elif f["next_visit"] is None:
                assert "care passes to adult services at 18" in d.text, d.id
            checked += 1
    assert checked > 30


def test_a_stopped_medicine_is_closed_on_the_stops_filing_day(children) -> None:  # type: ignore[no-untyped-def]
    """The stop's letter is the only thing that closes an ADHD medicine."""
    stopped = 0
    for r in children:
        course = COURSES.get(r.person.id)
        if course is None or course.visits[-1].kind != "stop":
            continue
        last = course.visits[-1]
        if not START <= last.filed < SPEC.as_of:
            continue
        final = _adhd(r)[-1]
        assert final.stopped == last.filed and final.reason_stopped == STOPPED_ON_ADVICE
        stopped += 1
    assert stopped > 5


def test_every_entry_of_a_course_is_coded_alike(children) -> None:  # type: ignore[no-untyped-def]
    """A dose change keeps the entry's coding: a chain is all coded or all uncoded."""
    for r in children:
        assert len({m.drugref is None for m in _adhd(r)}) <= 1, r.person.id


def test_a_filing_note_is_written_by_one_of_the_practices_gps(children) -> None:  # type: ignore[no-untyped-def]
    gps = {
        (d.author.given, d.author.family)
        for r in children
        for d in r.documents
        if "-CON-" in d.id and d.facts.get("visit") != "correspondence"
    }
    notes = [d for r in children for d in _filing(r)]
    assert notes and all((d.author.given, d.author.family) in gps for d in notes)


def test_a_filing_note_on_the_letters_own_day_comes_after_it(children) -> None:  # type: ignore[no-untyped-def]
    """`FILED_SAME_DAY`: a stop filed on its visit's day is noted after the letter; a letter
    that changes nothing has no note."""
    r = next(r for r in children if _filing(r))
    note = _filing(r)[0]
    letter = next(d for d in _letters(r) if d.id == note.facts["letter"])
    visit = COURSES[r.person.id].visits[int(letter.id.rsplit("-", 1)[1]) - 1]
    same = replace(visit, filed=visit.day, change="stop")
    (entry, *_) = _adhd(r)
    zone = letter.written.tzinfo
    assert zone is not None
    done = filing_note(letter, same, entry, None, r.gp, 1, zone)  # type: ignore[arg-type]
    assert done.written.time() == FILED_SAME_DAY and done.written > letter.written
    with pytest.raises(ValueError, match="changes nothing"):
        filing_note(letter, same, None, None, r.gp, 1, zone)  # type: ignore[arg-type]


def test_a_letter_raising_no_step_is_refused(children, monkeypatch) -> None:  # type: ignore[no-untyped-def]
    """A letter that raises the dose must name the step: it is not filed as a stop."""
    r = _child(children)
    onset = _at(r, 7.5)
    monkeypatch.setattr(
        visits, "draw_treatment", lambda *a: Treatment("methylphenidate", None, True)
    )

    def broken(course: AdhdCourse) -> AdhdCourse:
        a, b, *rest = course.visits
        return replace(course, visits=(a, replace(b, change="increase", step=None), *rest))

    _with_course(monkeypatch, broken)
    with pytest.raises(ValueError, match="increase"):
        _visits(r, [Course("adhd", onset, None)], onset - timedelta(days=60), _at(r, 9.5))


def test_a_review_on_a_filing_day_names_the_new_dose(children, monkeypatch) -> None:  # type: ignore[no-untyped-def]
    """Review Focus 3: a letter filed on the day of a GP's script review changes the list
    before the review, which continues the new dose, and its filing note comes first."""
    r = _child(children)
    onset = _at(r, 7.5)
    monkeypatch.setattr(
        visits, "draw_treatment", lambda *a: Treatment("methylphenidate", None, True)
    )
    args = (r, [Course("adhd", onset, None)], onset - timedelta(days=60), _at(r, 10.5))

    def handed_over(on: list[date]):  # type: ignore[no-untyped-def]
        """The GP writes the scripts from the diagnosis; a letter raises the dose on each of
        `on`."""

        def change(course: AdhdCourse) -> AdhdCourse:
            a = course.visits[0]
            rows = [a, *(replace(a, n=i + 2, day=d - timedelta(days=7), filed=d, kind="review",
                                 step=i + 1, change="increase", scripts_by="gp", next_day=None)
                         for i, d in enumerate(on))]  # fmt: skip
            return AdhdCourse(course.paediatrician, tuple(rows), a.filed)

        return change

    _with_course(monkeypatch, handed_over([]))
    record = _visits(*args)
    reviews = [d.written.date() for d in _gp_reviews(record)]
    assert len(reviews) > 1
    day = reviews[1]
    _with_course(monkeypatch, handed_over([day]))
    record = _visits(*args)
    (review,) = [d for d in _gp_reviews(record) if d.written.date() == day]
    (now,) = [m for m in _adhd(record) if m.started == day]
    assert now.strength == CFG["medicines"]["methylphenidate"]["steps"][1]["strength"]
    assert review.facts["plan_medicines"] == [f"Continue {now.line}."]
    (note,) = [d for d in _filing(record) if d.written.date() == day]
    assert now.line in note.text and note.written <= review.written


def test_every_letter_a_note_names_is_in_the_record(children, monkeypatch) -> None:  # type: ignore[no-untyped-def]
    """The diagnosis note's start and each filing note name a letter the GP has filed, even one
    written just before the history's start."""
    child = _child(children)
    onset = _at(child, 7.5)
    monkeypatch.setattr(
        visits, "draw_treatment", lambda *a: Treatment("methylphenidate", None, True)
    )
    # The history starts on the diagnosis day: the assessment came a few days before it.
    near = _visits(child, [Course("adhd", onset, None)], onset, _at(child, 9.5))
    named = 0
    for r in [*children, near]:
        letters = {d.id: d for d in _letters(r)}
        for d in _filing(r):
            assert d.facts["letter"] in letters, d.id
            named += 1
        for d in r.documents:
            if d.facts.get("condition") == "adhd" and d.facts.get("visit") == "diagnosis":
                for line in d.facts["plan_medicines"]:
                    assert any(
                        f"Dr {x.author.given} {x.author.family}'s letter of {_day(x.written)}"
                        in line
                        for x in letters.values()
                        if x.facts["visit"] == "assessment"
                    ), d.id
                    named += 1
    assert named > 10


def test_a_letter_not_yet_filed_is_in_the_record_unapplied(children, monkeypatch) -> None:  # type: ignore[no-untyped-def]
    """A letter written before the as-of date and filed after it is mail awaiting action: in
    the record, with its change not yet made."""
    r = _child(children)
    onset, as_of = _at(r, 7.5), _at(r, 8.5)
    monkeypatch.setattr(
        visits, "draw_treatment", lambda *a: Treatment("methylphenidate", None, True)
    )

    def unfiled(course: AdhdCourse) -> AdhdCourse:
        a = course.visits[0]
        day = as_of - timedelta(days=2)
        raised = replace(a, n=2, day=day, filed=as_of + timedelta(days=5), kind="titration",
                         step=1, change="increase", next_day=None)  # fmt: skip
        return AdhdCourse(course.paediatrician, (replace(a, next_day=day), raised), None)

    _with_course(monkeypatch, unfiled)
    record = _visits(r, [Course("adhd", onset, None)], onset - timedelta(days=60), as_of)
    (letter,) = [d for d in _letters(record) if d.id.endswith("-PAED-2")]
    assert letter.facts["change"] == "increase"
    (entry,) = _adhd(record)
    steps = CFG["medicines"]["methylphenidate"]["steps"]
    assert entry.stopped is None and entry.strength == steps[0]["strength"]
    assert _filing(record) == []


def test_the_gp_reviews_adhd_only_after_the_hand_over(children) -> None:  # type: ignore[no-untyped-def]
    """The GP's ADHD reviews come after the letter handing the scripts to the GP is filed
    (so after it is written), even where that letter is before the history; a child the GP
    never takes the scripts of has none."""
    reviewed = handed_over_before_start = 0
    for r in children:
        reviews = [d.written.date() for d in _gp_reviews(r) if d.facts["condition"] == "adhd"]
        course = COURSES.get(r.person.id)
        handover = course.handover if course else None
        if handover is None:
            assert reviews == [], r.person.id
            continue
        assert course is not None
        visit = next(v for v in course.visits if v.scripts_by == "gp")
        assert visit.filed == handover and visit.day <= handover
        assert all(day > handover for day in reviews), r.person.id
        reviewed += bool(reviews)
        handed_over_before_start += bool(reviews) and handover < START
    assert reviewed > 10 and handed_over_before_start > 0


@pytest.mark.parametrize("weeks", [6, 150])
def test_no_gp_review_comes_before_the_hand_over(children, monkeypatch, weeks) -> None:  # type: ignore[no-untyped-def]
    """Over many children diagnosed in the history (the cohort holds too few to catch it), a GP
    review comes only after the hand-over; where the as-of date comes `weeks` after the
    diagnosis, before any hand-over, there is none."""
    r = _child(children)
    onset = _at(r, 7.5)
    monkeypatch.setattr(
        visits, "draw_treatment", lambda *a: Treatment("methylphenidate", None, True)
    )
    drawn: list[AdhdCourse] = []
    _with_course(monkeypatch, lambda course: drawn.append(course) or course)
    reviews = 0
    for seed in range(40):
        record = _visits(r, [Course("adhd", onset, None)], onset - timedelta(days=60),
                         onset + timedelta(weeks=weeks), seed=seed)  # fmt: skip
        days = [d.written.date() for d in _gp_reviews(record)]
        handover = drawn[-1].handover
        assert handover is not None or days == [], seed
        assert all(handover is not None and day > handover for day in days), seed
        reviews += len(days)
    assert (reviews > 20) if weeks > 100 else (reviews == 0)


def test_the_letters_are_in_the_feed_and_the_database(children, tmp_path: Path) -> None:  # type: ignore[no-untyped-def]
    """The letters reach letters.hl7 and cohort.sqlite as the fracture clinic's do, and the
    filing notes cohort.sqlite and documents/, with nothing told about the new kind of letter."""
    some = [r for r in children if _filing(r)][:5]
    assert some
    parents = {r.person.relative_of for r in some}  # a child's record names its parent's
    write_cohort([r for r in children if r in some or r.person.id in parents], SPEC, tmp_path, True)
    letters = (tmp_path / "letters.hl7").read_bytes().decode("ascii")
    with sqlite3.connect(tmp_path / "cohort.sqlite") as db:
        sent = {i for (i,) in db.execute("SELECT document_id FROM letter_message")}
        stored = dict(db.execute("SELECT id, kind || '|' || coalesce(specialty, '') FROM document"))
    for r in some:
        for d in _letters(r):
            assert d.id in sent and d.id in letters
            assert stored[d.id] == "specialist_letter|Paediatrics"
            message = next(m for m in letters.split("MSH|")[1:] if d.id in m)
            prd = next(s for s in message.split("\r") if s.startswith("PRD|IR^"))
            assert r.gp.provider_number in prd
        for d in _filing(r):
            assert stored[d.id] == "progress_note|" and d.id not in sent
            assert (tmp_path / "documents" / f"{d.id}.txt").read_text().endswith(d.text + "\n")


def test_a_wording_for_no_medicine_names_no_drug() -> None:
    """The assessment and an untreated review may have no medicine: their wording has no
    `{drug}`, which would read "on ." for such a child."""
    wording = childdata.letters()["paediatrician"]["wording"]
    for kind in ("assessment", "untreated"):
        assert all("{drug}" not in text for text in wording[kind]), kind


def test_a_wording_names_the_child_once() -> None:
    """A variant that says the child's name twice in a row reads badly ("Jack was seen today.
    Jack has been ...")."""
    for kind, variants in childdata.letters()["paediatrician"]["wording"].items():
        for text in variants:
            assert text.count("{called}") == 1, (kind, text)
