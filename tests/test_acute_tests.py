"""The tests a child's acute illness sends (cohort/acute_tests.py) and the notes that follow
them (cohort/acute_visits.py): what is sent and found, when a review states a result, and how a
result that needs action is answered, or missed."""

from __future__ import annotations

import copy
import random
from collections import Counter
from datetime import date, datetime, timedelta
from math import sqrt
from statistics import median
from typing import Any
from zoneinfo import ZoneInfo

import pytest

from synthetichealthdata.cohort import acute_tests, childdata
from synthetichealthdata.cohort.acute import Illness
from synthetichealthdata.cohort.acute_tests import (
    Sent,
    draw_finding,
    medicine_for,
    needs,
    says,
    weight_at,
)
from synthetichealthdata.cohort.acute_visits import RESISTANT
from synthetichealthdata.cohort.analytes import ADULT, ANALYTES
from synthetichealthdata.cohort.child_reports import chest_xray
from synthetichealthdata.cohort.child_results import years_old
from synthetichealthdata.cohort.children import draw_child
from synthetichealthdata.cohort.courses import COURSE_DONE
from synthetichealthdata.cohort.model import Document, Episode, PatientRecord
from synthetichealthdata.cohort.simulate import draw_cohort
from synthetichealthdata.cohort.spec import CohortSpec
from synthetichealthdata.cohort.workdays import is_working_day

CFG = childdata.acute()
TESTS, MEDICINES = CFG["tests"], CFG["medicines"]
ZONE = ZoneInfo("Australia/Sydney")
SPEC = CohortSpec(seed=13, patients=1500, child_share=1.0)
UTI = CFG["presentations"]["uti"]["treatments"]


def _row(kind: str, key: str) -> dict[str, Any]:
    return next(f for f in TESTS[kind]["findings"] if f["key"] == key)


@pytest.fixture(scope="module")
def child() -> PatientRecord:
    return draw_child(CohortSpec(seed=5, patients=1, child_share=1.0), 1)


# What is sent and what is found: acute.toml's shares.


def test_findings_are_drawn_by_their_weights_at_the_age() -> None:
    rng, n = random.Random(4), 4000
    for kind, age in (
        ("urine_culture", 1.0),
        ("urine_culture", 4.0),
        ("urine_culture", 9.0),
        ("chest_xray", 5.0),
        ("ankle_xray", 12.0),
        ("wrist_xray", 8.0),
        ("wrist_xray", 16.0),
    ):
        seen = Counter(draw_finding(rng, TESTS[kind], age)["key"] for _ in range(n))
        for f in TESTS[kind]["findings"]:
            w = weight_at(f, age)
            assert seen[f["key"]] / n == pytest.approx(w, abs=4 * sqrt(w * (1 - w) / n)), f["key"]
    mixed = _row("urine_culture", "mixed_growth")
    assert [weight_at(mixed, a) for a in (0.5, 2.99, 3, 4.99, 5, 17)] == [
        0.25, 0.25, 0.15, 0.15, 0.08, 0.08,
    ]  # fmt: skip


def _illnesses(child: PatientRecord, key: str, n: int) -> list[Illness]:
    birth = child.person.birth_date
    return [
        Illness(birth + timedelta(days=400 + k % 900), key, 2, False, None, None, False, True)
        for k in range(n)
    ]


def test_a_visit_sends_its_tests_as_often_as_acute_toml_says(child: PatientRecord) -> None:
    for key, n in (
        ("uti", 600),
        ("pneumonia", 3000),
        ("ankle_sprain", 600),
        ("wrist_injury", 600),
        ("viral_illness", 3000),
        ("aom", 50),
    ):
        sent = acute_tests.tests_for(
            random.Random(8), child, _illnesses(child, key, n), ZONE, date(2100, 1, 1), CFG
        )
        assert len(sent) == n
        counts = Counter(s.kind for group in sent for s in group)
        wanted = CFG["presentations"][key].get("tests", {})
        assert set(counts) <= set(wanted)
        for kind, share in wanted.items():
            assert counts[kind] / n == pytest.approx(share, abs=4 * sqrt(share * (1 - share) / n))
        # About 0.07 of the results are marked as missed.
        results = [s for group in sent for s in group]
        if len(results) > 500:
            missed = sum(not s.answered for s in results) / len(results)
            assert missed == pytest.approx(CFG["results"]["missed"], abs=0.04)


def test_a_report_due_on_or_after_the_as_of_date_is_not_in_the_record(child: PatientRecord) -> None:
    cfg = copy.deepcopy(CFG)
    cfg["presentations"]["wrist_injury"]["tests"] = {"wrist_xray": 1.0}
    ill = _illnesses(child, "wrist_injury", 40)
    as_of = ill[20].day
    sent = acute_tests.tests_for(random.Random(2), child, ill, ZONE, as_of, cfg)
    for (s,), i in zip(sent, ill, strict=True):
        assert s.issued.date() > i.day  # never reported before the visit that sent it
        assert (s.report is None) == (s.issued.date() >= as_of)
        if s.report is None:
            assert needs(s, None, cfg) is None
    assert 10 < sum(s.report is None for (s,) in sent) < 30


def test_a_urine_is_clean_catch_under_3_and_midstream_from_3(child: PatientRecord) -> None:
    birth = child.person.birth_date
    ill = _illnesses(child, "uti", 900)
    sent = acute_tests.tests_for(random.Random(3), child, ill, ZONE, date(2100, 1, 1), CFG)
    seen = set()
    for group, i in zip(sent, ill, strict=True):
        for s in group:
            assert isinstance(s.report, Document)
            midstream = years_old(birth, i.day) >= TESTS["urine_culture"]["midstream_from_years"]
            specimen = "Midstream urine" if midstream else "Clean catch urine"
            assert f"Specimen: {specimen}." in s.report.text
            seen.add(midstream)
    assert seen == {True, False}


def test_blood_results_follow_what_the_chest_film_would_show(child: PatientRecord) -> None:
    """Every pneumonia has a film state, whether or not a film is taken: with consolidation
    the CRP and the neutrophils run higher, as [tests.fbc_crp.values] gives them."""
    cfg = copy.deepcopy(CFG)
    cfg["presentations"]["pneumonia"]["tests"] = {"chest_xray": 1.0, "fbc_crp": 1.0}
    ill = _illnesses(child, "pneumonia", 1500)
    crp: dict[str, list[float]] = {}
    neutrophils: dict[str, list[float]] = {}
    for film, bloods in acute_tests.tests_for(
        random.Random(3), child, ill, ZONE, date(2100, 1, 1), cfg
    ):
        assert film.finding is not None and isinstance(bloods.report, Episode)
        values = {r.analyte: r.value for p in bloods.report.panels for r in p.results}
        crp.setdefault(film.finding["bloods"], []).append(values["crp"])
        neutrophils.setdefault(film.finding["bloods"], []).append(values["neutrophils"])
    for state, values in TESTS["fbc_crp"]["values"].items():
        if state in crp:
            assert median(crp[state]) == pytest.approx(values["crp"][0], rel=0.25), state
            assert median(neutrophils[state]) == pytest.approx(values["neutrophils"][0], rel=0.2)
    assert set(crp) == {"consolidation", "no_consolidation"}


# What a report calls for.


def test_what_a_report_calls_for(child: PatientRecord) -> None:
    now = datetime(2025, 5, 6, 10, 0, tzinfo=ZONE)
    doc = chest_xray(child, random.Random(1), ZONE, now.date(), 1, TESTS["chest_xray"],
                     _row("chest_xray", "normal"))  # fmt: skip

    def sent(kind: str, key: str, report: Document | None = doc) -> Sent:
        return Sent(kind, _row(kind, key), now, report, True)

    other = "trimethoprim + sulfamethoxazole"
    # A switch only when the organism resists the antibiotic given, to one it does not resist.
    resists_cefalexin = sent("urine_culture", "escherichia_coli_cefalexin")
    assert needs(resists_cefalexin, "cefalexin", CFG) == "switch"
    assert needs(resists_cefalexin, other, CFG) is None
    assert medicine_for(resists_cefalexin, "switch", UTI, CFG) == other
    resists_trimethoprim = sent("urine_culture", "escherichia_coli_trimethoprim")
    assert needs(resists_trimethoprim, other, CFG) == "switch"
    assert needs(resists_trimethoprim, "cefalexin", CFG) is None
    assert medicine_for(resists_trimethoprim, "switch", UTI, CFG) == "cefalexin"
    for key in ("escherichia_coli", "no_growth", "mixed_growth", "proteus_mirabilis"):
        assert needs(sent("urine_culture", key), "cefalexin", CFG) is None
        assert needs(sent("urine_culture", key), other, CFG) is None
    # An organism with no antibiotic named to test it against is an error, not a quiet result.
    with pytest.raises(KeyError):
        needs(resists_cefalexin, None, CFG)
    with pytest.raises(KeyError):
        needs(resists_cefalexin, "amoxicillin", CFG)
    # Consolidation calls for an antibiotic only where none was given.
    pneumonia = CFG["presentations"]["pneumonia"]["treatments"]
    consolidation = sent("chest_xray", "consolidation_left")
    assert needs(consolidation, None, CFG) == "treat"
    assert needs(consolidation, "amoxicillin", CFG) is None
    assert medicine_for(consolidation, "treat", pneumonia, CFG) == "amoxicillin"
    assert needs(sent("chest_xray", "viral_changes"), None, CFG) is None
    # A fracture always, and no medicine is written for it.
    assert needs(sent("wrist_xray", "buckle_fracture"), None, CFG) == "splint"
    assert needs(sent("ankle_xray", "distal_fibula_fracture"), None, CFG) == "refer"
    assert medicine_for(sent("wrist_xray", "buckle_fracture"), "splint", {}, CFG) is None
    assert needs(sent("ankle_xray", "no_fracture"), None, CFG) is None
    # A report not yet in the record calls for nothing.
    assert needs(sent("wrist_xray", "buckle_fracture", None), None, CFG) is None


# The notes of a whole cohort. Every test is sent here, and the illnesses that send one are
# made eight times as common, so that the rare paths are walked: acute.toml's own shares are
# checked above.


def children_tested(spec: CohortSpec = SPEC) -> list[PatientRecord]:
    """The cohort of `spec` with every test sent and the illnesses that send one made eight
    times as common: other test modules draw it too."""
    cfg = copy.deepcopy(CFG)
    for p in cfg["presentations"].values():
        if "tests" in p:
            p["tests"] = dict.fromkeys(p["tests"], 1.0)
            p["weights"] = {band: 8 * w for band, w in p["weights"].items()}
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(childdata, "acute", lambda: cfg)
        return draw_cohort(spec)


@pytest.fixture(scope="module")
def children() -> list[PatientRecord]:
    return children_tested()


def _notes(r: PatientRecord) -> dict[str, Document]:
    return {d.id: d for d in r.documents if "-ACU-" in d.id}


def _reports(r: PatientRecord) -> dict[str, Document | Episode]:
    narrative = {d.id: d for d in r.documents if d.kind in ("imaging_report", "pathology_report")}
    # A child with type 1 diabetes also has HbA1c collections, which no acute visit sends.
    return {**narrative, **{e.id: e for e in r.episodes if e.reasons == ("acute illness",)}}


def _issued(report: Document | Episode) -> datetime:
    return report.issued if isinstance(report, Episode) else report.written


def _sent(r: PatientRecord):  # type: ignore[no-untyped-def]
    """(first note, kind, the report's id, the report or None) of every test a child's visits
    sent: the n-th illness's reports are numbered n."""
    reports = _reports(r)
    for d in _notes(r).values():
        n = d.id.rsplit("-", 1)[1]
        if n.isdigit():
            for kind in d.facts["tests"]:
                tail = {"urine_culture": f"PATH-{n}", "fbc_crp": f"B{int(n):03d}"}.get(
                    kind, f"IMG-{n}"
                )
                rid = f"{r.person.id}-{tail}"
                yield d, kind, rid, reports.get(rid)


def _drug(line: str) -> str:
    return next(m for m in MEDICINES if line.startswith(m + " "))


def _calls_for_action(first: Document, kind: str, report: Document | Episode) -> bool:
    """Worked out from the record alone, not by acute_tests.needs."""
    if isinstance(report, Episode):
        return False
    if kind == "urine_culture":
        on = first.facts["medications"] or [first.facts.get("continued")]
        given = MEDICINES[_drug(on[0])]["susceptibility"]
        return given in report.facts["resistant"]
    if kind == "chest_xray":
        on = first.facts["medications"] or first.facts.get("continued")
        return report.facts["incidental"] is not None and not on
    return report.facts["incidental"] is not None


def _words(kind: str, report: Document | Episode) -> str:
    finding = None if isinstance(report, Episode) else _row(kind, report.facts["outcome"])
    return says(Sent(kind, finding, _issued(report), report, True), CFG)


def test_a_first_note_names_every_test_it_sent(children) -> None:  # type: ignore[no-untyped-def]
    sent: Counter[str] = Counter()
    for r in children:
        named = set()
        for d, kind, rid, _ in _sent(r):
            assert f" - {TESTS[kind]['plan']}" in d.text
            sent[kind] += 1
            named.add(rid)
        # And no report is in the record that no visit sent.
        assert set(_reports(r)) <= named
        assert [d.written for d in r.documents] == sorted(d.written for d in r.documents)
    assert set(sent) == set(TESTS) and all(n > 30 for n in sent.values())


def test_a_test_sent_just_before_the_as_of_date_has_no_report_yet(children) -> None:  # type: ignore[no-untyped-def]
    pending = 0
    for r in children:
        notes = _notes(r)
        for d, kind, rid, report in _sent(r):
            assert d.written < _issued(report) if report else True
            if report is not None:
                assert _issued(report).date() < SPEC.as_of
                continue
            pending += 1
            assert d.written.date() > SPEC.as_of - timedelta(days=8)
            # No note states or answers a result that is not in.
            for other in notes.values():
                assert rid not in other.facts.get("results", [])
                assert other.facts.get("result_of") != rid
            review = notes.get(d.id + "R")
            if review:
                assert kind in review.facts["awaited"]
    assert pending > 0


def test_a_review_states_a_result_that_is_in_and_says_one_is_awaited_that_is_not(children) -> None:  # type: ignore[no-untyped-def]
    stated = awaited = same_day = 0
    for r in children:
        notes = _notes(r)
        for d, kind, rid, report in _sent(r):
            review = notes.get(d.id + "R")
            if review is None:
                continue
            if report is None or _issued(report) >= review.written:
                awaited += 1
                assert kind in review.facts["awaited"] and rid not in review.facts["results"]
                assert TESTS[kind]["awaited"] in review.text
                continue
            same_day += _issued(report).date() == review.written.date()
            assert kind not in review.facts["awaited"]
            if rid in review.facts["results"]:
                stated += 1
                assert (
                    f"Results: {_words(kind, report)}"
                    in review.text.replace(TESTS["chest_xray"]["awaited"] + " ", "")
                    or _words(kind, report) in review.text
                )
            else:  # only a result that needed action and was missed goes unsaid
                assert _calls_for_action(d, kind, report)
                assert review.facts["action"] is None
    assert stated > 50 and awaited > 50 and same_day > 5


def test_results_that_need_action_are_answered_and_no_other_brings_a_visit(children) -> None:  # type: ignore[no-untyped-def]
    needing = answered = 0
    actions: Counter[str] = Counter()
    for r in children:
        notes = _notes(r)
        contacts = {d.facts["result_of"]: d for d in notes.values() if "result_of" in d.facts}
        assert len(contacts) == sum("result_of" in d.facts for d in notes.values())
        for d, kind, rid, report in _sent(r):
            if report is None:
                continue
            review = notes.get(d.id + "R")
            at_review = review is not None and review.facts["action"] is not None
            if not _calls_for_action(d, kind, report):
                assert rid not in contacts
                assert not at_review or len(d.facts["tests"]) > 1  # the film's, not the blood's
                continue
            note = contacts.get(rid) or (review if at_review else None)
            if note is not None:
                row = _row(kind, report.facts["outcome"])  # type: ignore[union-attr]
                assert note.facts["action"] == row["action"]
                assert f" - {row['act']}" in note.text and row["says"] in note.text
                assert note.written > _issued(report) and note.author == d.author
                actions[row["action"]] += 1
            # A report of the last days may not have been answered yet.
            if _issued(report).date() < SPEC.as_of - timedelta(days=10):
                needing += 1
                answered += note is not None
    assert needing > 100 and all(actions[a] for a in ("switch", "treat", "splint", "refer"))
    missed = CFG["results"]["missed"]
    tolerance = 4 * sqrt(missed * (1 - missed) / needing)
    assert answered / needing == pytest.approx(1 - missed, abs=tolerance)
    assert answered < needing  # some are missed, and stay in the record unanswered


def test_a_visit_for_a_result_is_on_a_working_day_of_its_own(children) -> None:  # type: ignore[no-untyped-def]
    visits = 0
    for r in children:
        days = Counter(e.when.date() for e in r.encounters)
        for e in r.encounters:
            if e.reason == "results review" and e.mode == "in_person":
                visits += 1
                assert days[e.when.date()] == 1 and e.when.date() < SPEC.as_of
                assert is_working_day(e.when.date())
                assert "result_of" in _notes(r)[e.document_id or ""].facts
    assert visits > 50


def test_an_antibiotic_is_changed_or_started_as_the_result_asks(children) -> None:  # type: ignore[no-untyped-def]
    switched = started = ceased = 0
    for r in children:
        notes, reports = _notes(r), _reports(r)
        for d in notes.values():
            action = d.facts.get("action")
            if action not in ("switch", "treat"):
                if action:
                    assert d.facts["medications"] == []  # a fracture brings no medicine
                continue
            first = notes[d.facts.get("first_visit") or d.facts["review_of"]]
            day = d.written.date()
            new = _drug(d.facts["medications"][0])
            assert any(m.drug == new and m.started == day for m in r.medications)
            assert d.facts["weight_kg"] and f"Weight {d.facts['weight_kg']:g} kg." in d.text
            if action == "treat":
                started += 1
                assert first.facts["medications"] == [] and new == "amoxicillin"
                # The antibiotic is written once: not again at a review that finds it unsettled.
                mine = [n for n in notes.values() if n.id.startswith(first.id)]
                assert sum(len(n.facts["medications"]) for n in mine) == 1
                continue
            switched += 1
            culture = reports[first.id.replace("-ACU-", "-PATH-")]
            assert isinstance(culture, Document)
            old = _drug(first.facts["medications"][0])
            assert MEDICINES[old]["susceptibility"] in culture.facts["resistant"]
            assert MEDICINES[new]["susceptibility"] in culture.facts["susceptible"]
            (course,) = [
                m for m in r.medications if m.drug == old and m.started == first.written.date()
            ]
            if course.reason_stopped == RESISTANT:
                ceased += 1
                assert course.stopped == day and f" - {old} ceased." in d.text
            else:  # it had run its days before the result was answered
                assert course.reason_stopped == COURSE_DONE and course.stopped <= day
                assert "ceased" not in d.text
    assert switched > 5 and started and ceased


def test_a_childs_blood_results_carry_the_interval_and_the_flag_of_the_age(children) -> None:  # type: ignore[no-untyped-def]
    episodes = differing = flagged = 0
    for r in children:
        person = r.person
        for e in r.episodes:
            episodes += 1
            if e.reasons != ("acute illness",):  # the HbA1c of type 1 diabetes
                assert [p.code for p in e.panels] == ["HBA1C"]
            else:
                assert [p.code for p in e.panels] == ["FBC", "CRP"]
            assert e.collected < e.issued and e.registration is None
            age = years_old(person.birth_date, e.collected.date())
            for result in (x for p in e.panels for x in p.results):
                analyte = ANALYTES[result.analyte]
                interval = (result.reference_low, result.reference_high)
                assert interval == analyte.interval(person.sex, age)
                assert result.flag == analyte.flag(result.value, person.sex, age)
                differing += interval != analyte.interval(person.sex, ADULT)
                flagged += result.flag != "N"
    assert episodes > 200 and differing > episodes and flagged > 50


def test_the_tests_draw_on_a_stream_of_their_own(monkeypatch: pytest.MonkeyPatch) -> None:
    """What `tests_for` draws moves no other draw of the child (#75): it is handed the child's
    "tests" stream, fresh, and nothing drawn after it reads the same generator. Here a stand-in
    that sends no test: one that takes a draw from its stream leaves the same record as one
    that takes none. What follows a test that is sent has a stream of its own too (#94:
    test_acute_visits.py)."""
    from synthetichealthdata.cohort import children
    from synthetichealthdata.cohort.spec import stream

    spec = CohortSpec(seed=5, patients=1, child_share=1.0)

    def stand_in(draws: int) -> Any:
        def sends_nothing(rng: random.Random, _record: Any, illnesses: list[Illness], *_: Any):  # type: ignore[no-untyped-def]
            assert rng.getstate() == stream(spec.seed, "child", 1, "tests").getstate()
            for _ in range(draws):
                rng.random()
            return [() for _ in illnesses]

        return sends_nothing

    monkeypatch.setattr(children, "tests_for", stand_in(0))
    quiet = draw_child(spec, 1)
    monkeypatch.setattr(children, "tests_for", stand_in(1))
    assert draw_child(spec, 1) == quiet
    assert any("-ACU-" in d.id for d in quiet.documents)  # the child has an acute visit to move
