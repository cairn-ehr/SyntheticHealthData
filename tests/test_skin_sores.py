"""Skin sores in the children of a remote community (cohort/skin_sores.py)."""

from __future__ import annotations

import random
from collections import Counter
from dataclasses import replace
from datetime import date, timedelta
from itertools import pairwise
from zoneinfo import ZoneInfo

import pytest

from synthetichealthdata.cohort import childdata, skin_sores
from synthetichealthdata.cohort.acute import prescription
from synthetichealthdata.cohort.children import draw_child
from synthetichealthdata.cohort.growth import draw_growth
from synthetichealthdata.cohort.hl7_codes import IMAGING_SERVICES
from synthetichealthdata.cohort.model import Document, PatientRecord
from synthetichealthdata.cohort.spec import CohortSpec, is_child
from synthetichealthdata.cohort.workdays import is_working_day

CFG = childdata.skin_sores()
MEDICINES = skin_sores.with_medicines(childdata.acute(), CFG)
SPEC = CohortSpec(seed=4, patients=2400, remote="Aurukun")
INJECTION, TABLETS = "benzathine benzylpenicillin", "trimethoprim + sulfamethoxazole"


@pytest.fixture(scope="module")
def children() -> list[PatientRecord]:
    return [draw_child(SPEC, i) for i in range(1, SPEC.patients + 1) if is_child(SPEC, i)]


def _sores(record: PatientRecord, suffix: str = "") -> list[Document]:
    """The first notes of a child's skin sores; with a suffix, the later notes it marks."""
    start = f"{record.person.id}-SKIN-"
    return [
        d
        for d in record.documents
        if d.id.startswith(start) and d.id.removeprefix(start).lstrip("0123456789") == suffix
    ]


def test_an_injection_is_dosed_by_weight() -> None:
    """The three bands of Queensland's Primary Clinical Care Manual, page 301."""
    regimen = CFG["regimens"][INJECTION]
    for kg, dose in ((9.9, "450,000"), (10, "600,000"), (19.9, "600,000"), (20, "1.2 million")):
        written = prescription(INJECTION, regimen, kg, 5, True, MEDICINES)
        assert written is not None
        assert written[1:] == (None, f"{dose} units IM, one dose", "2267H")


def test_the_oral_doses() -> None:
    def directions(drug: str, kg: float, years: int) -> str:
        written = prescription(drug, CFG["regimens"][drug], kg, years, True, MEDICINES)
        assert written is not None
        return written[2]

    assert directions(TABLETS, 28.0, 9) == "14 mL (112 mg) twice daily for 3 days"
    assert directions("flucloxacillin", 58.0, 15) == (
        "1 capsule (500 mg) four times daily for 7 days"
    )
    # Clindamycin has no liquid: a young child has the capsules too, opened into food.
    assert directions("clindamycin", 28.0, 9) == "2 capsules (300 mg) three times daily for 5 days"
    assert directions("clindamycin", 60.0, 16) == "3 capsules (450 mg) three times daily for 5 days"


def test_first_visits_are_apart_and_on_free_working_days() -> None:
    start, end = date(2022, 1, 1), date(2025, 1, 1)
    taken = {start + timedelta(days=k) for k in range(0, 1100, 3)}
    for seed in range(60):
        days = skin_sores.first_visits(
            random.Random(seed), date(2018, 5, 1), start, end, lambda d: d in taken, CFG
        )
        assert days == sorted(days)
        assert all(start <= d < end and is_working_day(d) and d not in taken for d in days)
        assert all((b - a).days >= CFG["visits"]["apart_days"] for a, b in pairwise(days))


def test_a_child_never_free_again_has_no_more_visits() -> None:
    """An antibiotic still running at the as-of date has no end in the record: the search for a
    free day stops there."""
    start, end = date(2024, 1, 1), date(2027, 1, 1)
    begun = date(2025, 6, 2)
    for seed in range(50):
        days = skin_sores.first_visits(
            random.Random(seed), date(2019, 3, 1), start, end, lambda d: d >= begun, CFG
        )
        assert all(d < begun for d in days)


def test_the_number_of_visits_meets_the_rate() -> None:
    n = 1500
    found = sum(
        len(
            skin_sores.first_visits(
                random.Random(seed), date(2017, 1, 1), date(2022, 1, 1), date(2025, 1, 1),
                lambda d: False, CFG,
            )
        )
        for seed in range(n)
    )  # fmt: skip
    expected = 3 * CFG["visits"]["per_year"]["5-9"]
    assert found / n == pytest.approx(expected, abs=4 * (expected / n) ** 0.5)


def test_the_first_treatment_follows_age(children: list[PatientRecord]) -> None:
    given: dict[bool, Counter[str]] = {True: Counter(), False: Counter()}
    for r in children:
        for d in _sores(r):
            course = next(
                m for m in r.medications if m.started == d.written.date() and m.line in d.text
            )
            given[r.person.age_on(d.written.date()) >= 12][course.drug] += 1
    young, old = given[False], given[True]
    assert set(young) == {INJECTION, TABLETS} and set(old) == {INJECTION, "flucloxacillin"}
    assert young[INJECTION] / young.total() == pytest.approx(0.9, abs=0.04)
    assert old["flucloxacillin"] / old.total() == pytest.approx(2 / 3, abs=0.08)


def test_sores_that_do_not_heal_are_swabbed_and_the_result_answered(
    children: list[PatientRecord],
) -> None:
    firsts = returns = answered = unanswered = 0
    second: Counter[str] = Counter()
    for r in children:
        firsts += len(_sores(r))
        swabs = {d.id: d for d in r.documents if d.facts.get("procedure") == "SWABMCS"}
        answers = {d.facts["result_of"]: d for d in _sores(r, "C")}
        returns += len(_sores(r, "R"))
        assert len(swabs) <= len(_sores(r, "R")) and set(answers) <= set(swabs)
        for key, swab in swabs.items():
            assert swab.facts["organism"] == "Staphylococcus aureus"
            assert "flucloxacillin" in swab.facts["resistant"] and "Resistant: " in swab.text
            if key not in answers:
                unanswered += 1
                continue
            answered += 1
            note = answers[key]
            assert note.written > swab.written
            course = next(m for m in r.medications if m.line in note.facts["medications"])
            second[course.drug] += 1
            name = {TABLETS: "trimethoprim with sulfamethoxazole"}.get(course.drug, course.drug)
            assert name in swab.facts["susceptible"]
    assert firsts > 900
    assert returns / firsts == pytest.approx(CFG["unhealed"]["share"], abs=0.03)
    assert set(second) == {TABLETS, "clindamycin"} and second[TABLETS] > second["clindamycin"]
    assert 0 < unanswered < 0.3 * answered


def test_the_record_holds_what_each_note_says(children: list[PatientRecord]) -> None:
    for r in children:
        notes = [d for d in r.documents if "-SKIN-" in d.id]
        seen = {e.document_id for e in r.encounters}
        assert len({d.id for d in r.documents}) == len(r.documents)
        assert len({e.id for e in r.encounters}) == len(r.encounters)
        for d in notes:
            day = d.written.date()
            assert d.id in seen and is_working_day(day) and day < SPEC.as_of
            for line in d.facts["medications"]:
                assert line in d.text and any(m.line == line for m in r.medications)
            weight = d.facts["weight_kg"]
            assert weight is None or f"Weight {weight:g} kg" in d.text
            assert "{" not in d.text
        # One visit a day, and no antibiotic begun while another runs.
        days = [e.when.date() for e in r.encounters if e.document_id in {d.id for d in notes}]
        others = {e.when.date() for e in r.encounters if e.when.date() not in days}
        assert len(days) == len(set(days)) and not set(days) & others
        courses = [m for m in r.medications if m.drug_class == "antibiotic"]
        for d in _sores(r):
            begun = d.written.date()
            assert not [m for m in courses if m.started < begun and m.active_on(begun)], d.id


def test_only_a_remote_community_has_them_and_impetigo_goes(children: list[PatientRecord]) -> None:
    ordinary = CohortSpec(seed=4, patients=200)
    for i in range(1, 201):
        if is_child(ordinary, i):
            assert not [d for d in draw_child(ordinary, i).documents if "-SKIN-" in d.id]
    impetigo = {True: 0, False: 0}
    for r in children:
        own = r.person.indigenous_status != "4"
        assert own or not _sores(r)
        impetigo[own] += sum(d.facts.get("presentation") == "impetigo" for d in r.documents)
    assert impetigo[True] == 0


def test_nothing_is_dated_after_the_as_of_date(children: list[PatientRecord]) -> None:
    """Where every sore fails to heal, a cut leaves returns without a report, reports without an
    answer and answers without a review, and never a document or an active day after the cut."""
    failing = CFG | {"unhealed": CFG["unhealed"] | {"share": 1.0}}
    child = next(r for r in children if 5 <= r.person.age_on(SPEC.as_of) <= 9)
    bare = replace(child, encounters=(), documents=(), medications=(), observations=())
    growth_cfg = childdata.parameters()["growth"]
    growth = draw_growth(random.Random(1), growth_cfg)
    start, kinds = date(2024, 1, 1), Counter[str]()
    for n in range(200):
        end = start + timedelta(days=60 + n)
        record = skin_sores.sores_record(
            lambda *step, n=n: random.Random(f"{n} {step}"), bare, growth, (bare.gp,),
            ZoneInfo("Australia/Brisbane"), start, end, failing, childdata.acute(), growth_cfg,
            0.7, 0.0,
        )  # fmt: skip
        assert all(d.written.date() < end for d in record.documents)
        assert all(m.started < end for m in record.medications)
        reported = {d.id for d in record.documents if d.kind == "pathology_report"}
        assert {
            d.facts["result_of"] for d in record.documents if "result_of" in d.facts
        } <= reported
        kinds["no report"] += len(_sores(record, "R")) > len(reported)
        kinds["no answer"] += len(reported) > len(_sores(record, "C"))
    assert kinds["no report"] and kinds["no answer"]


def test_the_swab_is_a_service_the_feed_can_name() -> None:
    assert "SWABMCS" in IMAGING_SERVICES
