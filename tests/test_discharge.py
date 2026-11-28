from __future__ import annotations

import itertools
from datetime import date

import pytest

from synthetichealthdata.cohort.model import Document, PatientRecord
from synthetichealthdata.cohort.narrate import missing_facts
from synthetichealthdata.cohort.simulate import CohortSpec, draw_cohort, parameters


@pytest.fixture(scope="module")
def cohort() -> list[PatientRecord]:
    return draw_cohort(CohortSpec(seed=1, patients=700))


def _summaries(cohort: list[PatientRecord]) -> list[tuple[PatientRecord, Document]]:
    return [(r, d) for r in cohort for d in r.documents if d.kind == "discharge_summary"]


def _section(text: str, heading: str, until: str) -> str:
    return text.split(f"\n{heading}\n")[1].split(f"\n{until}")[0]


def test_every_admission_has_its_summary(cohort: list[PatientRecord]) -> None:
    summaries = _summaries(cohort)
    assert {d.facts["admission"]["reason"] for _, d in summaries} == set(
        ("heart_failure", "acute_kidney_injury", "pneumonia")
    )
    for r in cohort:
        assert len(r.admissions) <= 1
        kinds = [d for d in r.documents if d.kind == "discharge_summary"]
        assert len(kinds) == len(r.admissions)
        for a, d in zip(r.admissions, kinds, strict=True):
            assert d.written.date() == a.discharged
            assert d.facts["admission"]["admitted"] == a.admitted.isoformat()
            assert d.recipient == r.gp


def test_admissions_happen_to_the_eligible(cohort: list[PatientRecord]) -> None:
    cfg = parameters()["admissions"]
    for r in cohort:
        for a in r.admissions:
            age = r.person.age_on(a.admitted)
            if a.reason == "heart_failure":
                assert r.has("heart_failure")
            if a.reason == "acute_kidney_injury":
                assert not r.has("haemodialysis")
            if a.reason == "pneumonia":
                assert age >= cfg["pneumonia"]["min_age"] - 3  # eligible at the history's start


def test_the_summary_and_the_record_agree_on_medicines(cohort: list[PatientRecord]) -> None:
    for r, d in _summaries(cohort):
        a = r.admissions[0]
        discharge_list = _section(d.text, "Medications on discharge:", "Medication changes:")
        for m in r.medications:
            if m.drug_class in a.withheld and m.stopped == a.admitted:
                assert not m.active_on(a.discharged)
                assert m.drug not in discharge_list
                assert f"WITHHELD: {m.drug}" in d.text
            if m.drug_class in a.started and m.started == a.discharged:
                assert f"{m.drug}" in discharge_list and "[NEW]" in discharge_list
        for m in r.taking(a.discharged):
            assert m.drug in discharge_list
        changes = {(c["drug"], c["change"]) for c in d.facts["medication_changes"]}
        assert len(changes) == len(a.started) + len(a.withheld)


def test_the_gp_checks_electrolytes_after_discharge(cohort: list[PatientRecord]) -> None:
    low, high = parameters()["admissions"]["discharge_euc_days"]
    checked = 0
    for r in cohort:
        for a in r.admissions:
            after = [e for e in r.episodes if "after hospital discharge" in e.reasons]
            if after:
                checked += 1
                gap = (after[0].collected.date() - a.discharged).days
                assert low <= gap <= high + 3  # moved on from a Sunday or holiday
                assert any(p.code == "EUC" for p in after[0].panels)
    assert checked


def test_buried_actions_are_only_in_the_clinical_course(cohort: list[PatientRecord]) -> None:
    placements = {"course_only": 0, "follow_up": 0}
    for _, d in _summaries(cohort):
        course = _section(d.text, "Clinical course:", "Investigations:")
        follow_up = d.text.split("\nFollow-up:\n")[1]
        for x in d.facts["gp_actions"]:
            placements[x["placement"]] += 1
            if x["placement"] == "course_only":
                assert x["action"] in course and x["action"] not in follow_up
            else:
                assert x["action"] in follow_up and x["action"] not in course
        assert "GP review within 1 week of discharge" in follow_up
    share = placements["course_only"] / sum(placements.values())
    assert abs(share - parameters()["admissions"]["buried_share"]) < 0.12


def test_withheld_medicines_are_to_be_recommenced(cohort: list[PatientRecord]) -> None:
    found = 0
    for r, d in _summaries(cohort):
        if r.admissions[0].withheld:
            found += 1
            keys = {x["key"] for x in d.facts["gp_actions"]}
            assert {"repeat_euc", "recommence_withheld"} <= keys
    assert found


def test_narration_check_notices_a_dropped_gp_action(cohort: list[PatientRecord]) -> None:
    _, d = _summaries(cohort)[0]
    assert missing_facts(d, d.text) == []
    for x in d.facts["gp_actions"]:
        trimmed = d.text.replace(x["action"], "")
        assert f"GP action dropped: {x['key']}" in missing_facts(d, trimmed)


def test_admissions_stay_inside_the_history(cohort: list[PatientRecord]) -> None:
    spec = CohortSpec(seed=1, patients=700)
    for r in cohort:
        for a in r.admissions:
            assert a.admitted < a.discharged < spec.as_of
            assert a.discharged >= date(2023, 1, 1)


def test_a_class_is_never_taken_twice_at_once() -> None:
    """An admission that starts a class the record would have started later brings that start
    forward instead of adding a second entry, and a replaced medicine stops the day its
    replacement starts."""
    for r in draw_cohort(CohortSpec(seed=2, patients=600)):
        by_class: dict[str, list] = {}  # type: ignore[type-arg]
        for m in r.medications:
            by_class.setdefault(m.drug_class, []).append(m)
        for entries in by_class.values():
            entries.sort(key=lambda m: m.started)
            for earlier, later in itertools.pairwise(entries):
                assert earlier.stopped is not None and earlier.stopped <= later.started, (
                    r.person.id,
                    earlier,
                    later,
                )
