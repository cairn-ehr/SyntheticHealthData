"""What the admission at the diagnosis of type 1 diabetes brings to a child's record
(cohort/diabetes_admission_summary.py, and its place in cohort/children.py): the GP's note
before it, the discharge summary, the note filing it, and the days it keeps free."""

from __future__ import annotations

import copy
import random
from collections.abc import Iterator
from dataclasses import replace
from datetime import date, datetime, time, timedelta

import pytest

from synthetichealthdata.cohort import childdata
from synthetichealthdata.cohort.adhd_letters import FILED_EARLY
from synthetichealthdata.cohort.children import draw_child
from synthetichealthdata.cohort.diabetes_admission import DiabetesAdmission
from synthetichealthdata.cohort.diabetes_admission_summary import (
    PRESENTATION,
    admission_record,
    gp_note,
)
from synthetichealthdata.cohort.model import Document, PatientRecord
from synthetichealthdata.cohort.narrate import SIGNED_BY
from synthetichealthdata.cohort.spec import CohortSpec
from synthetichealthdata.cohort.workdays import is_working_day, working_day
from tests.test_diabetes_admission import _draw
from tests.test_diabetes_course import STEADY, ZONE
from tests.test_diabetes_letters import GP, OTHER, _person

CFG = childdata.diabetes()
WORDS = CFG["admission"]["wording"]
SPEC = CohortSpec(seed=5, patients=1, child_share=1.0)
START = SPEC.as_of - timedelta(days=round(SPEC.history_years * 365.25))


@pytest.fixture(scope="module")
def children() -> Iterator[list[PatientRecord]]:
    """Children drawn with type 1 diabetes made 200 times as common, so that some are diagnosed
    in the history."""
    conditions = copy.deepcopy(childdata.conditions())
    onset = conditions["conditions"]["type_1_diabetes"]["onset"]
    conditions["conditions"]["type_1_diabetes"]["onset"] = [[a, p * 200] for a, p in onset]
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(childdata, "conditions", lambda: conditions)
        yield [draw_child(SPEC, index) for index in range(1, 200)]


def _one(r: PatientRecord, part: str) -> Document | None:
    found = [d for d in r.documents if part in d.id]
    assert len(found) <= 1, (r.person.id, part)
    return found[0] if found else None


def _summaries(children: list[PatientRecord]) -> list[tuple[PatientRecord, Document]]:
    return [(r, d) for r in children if (d := _one(r, "-DMA-"))]


def _stay(seed: int, **changes: object) -> DiabetesAdmission:
    return replace(_draw(seed), **changes)  # type: ignore[arg-type]


def _bare(seed: int) -> PatientRecord:
    return PatientRecord(_person(seed), GP, "Synthetic Pathology NSW", (), (), None)


def test_a_same_day_referral_gives_the_weight_and_the_fingerprick() -> None:
    seen = datetime.combine(date(2015, 6, 1), time(9, 30), ZONE)
    stay = _stay(1, route="same_day", gp_seen=seen, fingerprick=24.3)
    note, encounter, measured = gp_note(_bare(1), stay, OTHER, 21.4, 0, CFG)
    assert note.id.endswith("-DMR-1") and note.written == seen and note.author == OTHER
    assert "Weight 21.4 kg." in note.text and "Fingerprick glucose 24.3 mmol/L." in note.text
    assert WORDS["referred"]["assessment"] in note.text and WORDS["referred"]["plan"] in note.text
    assert note.facts["fingerprick"] == "24.3" and note.facts["weight_kg"] == 21.4
    assert note.facts["referred_to"] == "emergency department"
    assert encounter.when == seen and encounter.clinician == OTHER
    assert [(o.kind, o.value) for o in measured] == [("weight", 21.4)]
    # Over what a meter shows, the note says HI; with none recorded, nothing.
    high = gp_note(_bare(1), replace(stay, fingerprick=36.0), OTHER, 21.4, 0, CFG)[0]
    assert "Fingerprick glucose HI (above 33.3 mmol/L)." in high.text
    assert high.facts["fingerprick"] == "HI" and "36" not in high.text
    none = gp_note(_bare(1), replace(stay, fingerprick=None), OTHER, 21.4, 0, CFG)[0]
    assert "glucose" not in none.text.lower() and none.facts["fingerprick"] is None


def test_a_visit_days_before_did_not_make_the_diagnosis() -> None:
    seen = datetime.combine(date(2015, 5, 27), time(9, 30), ZONE)
    stay = _stay(1, route="delayed", gp_seen=seen, fingerprick=None)
    w = WORDS["delayed"]
    assert (
        len({len(w[k]) for k in ("history", "findings", "assessment", "plan", "from_years")}) == 1
    )
    assert w["from_years"][0] == 0  # one alternative fits every age
    for pick in range(len(w["history"])):  # the tests' child is 8: every alternative fits
        note, _, measured = gp_note(_bare(1), stay, GP, 21.4, pick, CFG)
        for key in ("history", "findings", "assessment", "plan"):
            assert w[key][pick] in note.text
        assert "diabetes" not in note.text.lower() and "glucose" not in note.text.lower()
        assert measured == [] and "Weight" not in note.text and note.facts["weight_kg"] is None
        assert note.facts["referred_to"] is None
    # A toddler is given only what fits a toddler, whatever is drawn.
    born = seen.date() - timedelta(days=3 * 365)
    small = replace(_bare(1), person=replace(_person(1), birth_date=born))
    fits = [k for k, least in enumerate(w["from_years"]) if least <= 3]
    for pick in range(6):
        note = gp_note(small, stay, GP, 14.0, pick, CFG)[0]
        assert any(w["history"][k] in note.text for k in fits)


def test_every_list_of_wording_is_drawn_evenly() -> None:
    """One draw of 60 picks among each list's alternatives: every length divides it."""
    lists = [*WORDS["history"].values(), *WORDS["referred"].values(), *WORDS["delayed"].values()]
    assert all(60 % len(x) == 0 for x in lists if isinstance(x, list))
    # A delayed visit's alternatives that fit an age: any number of them from 1 to 3 divides 60.
    assert len(WORDS["delayed"]["from_years"]) <= 3
    classes = {"none", "mild", "moderate", "severe"}
    assert all(set(WORDS[k]) == classes for k in ("diagnosis", "examined", "course"))


@pytest.mark.parametrize("route", ["direct", "same_day", "delayed"])
def test_each_document_is_written_on_its_own_day(route: str) -> None:
    """A document is in the record from its own day: a child still in hospital at the as-of
    date has the GP's note alone (#96), and one before the history is not written."""
    arrived = datetime.combine(date(2015, 6, 1), time(11, 0), ZONE)
    home = arrived + timedelta(days=4)
    seen = {"direct": None, "same_day": arrived - timedelta(hours=2),
            "delayed": arrived - timedelta(days=5)}[route]  # fmt: skip
    stay = _stay(2, route=route, gp_seen=seen, arrived=arrived, admitted=arrived, discharged=home)

    def ids(start: date, as_of: date) -> list[str]:
        record = admission_record(
            random.Random(1), _bare(2), stay, STEADY, (GP, OTHER), ZONE, start, as_of, True, CFG,
            childdata.ward(), childdata.parameters()["growth"], 0.7,
        )  # fmt: skip
        assert len(record.encounters) == sum("-DMR-" in d.id for d in record.documents)
        return [d.id.split("-", 1)[1] for d in record.documents]

    before = ["DMR-1"] if seen else []
    far = date(2000, 1, 1)
    assert ids(far, date(2015, 5, 20)) == []
    assert ids(far, home.date()) == before  # still in hospital
    assert ids(far, home.date() + timedelta(days=1)) == [*before, "DMA-1"]  # not yet filed
    assert ids(far, date(2016, 1, 1)) == [*before, "DMA-1", "DMAF-1"]
    assert ids(home.date(), date(2016, 1, 1)) == ["DMA-1", "DMAF-1"]
    assert ids(date(2015, 7, 1), date(2016, 1, 1)) == []


def test_one_summary_for_each_child_diagnosed_in_the_history(children) -> None:  # type: ignore[no-untyped-def]
    found = _summaries(children)
    assert len(found) >= 15
    for r in children:
        entry = next((c for c in r.conditions if c.concept == "type_1_diabetes"), None)
        summary = _one(r, "-DMA-")
        if summary is None:
            # No summary: no diabetes, or a diagnosis before the history (its admission ended
            # before it), and then no note filing one.
            assert _one(r, "-DMAF-") is None
            continue
        assert entry is not None
        ward = summary.facts["ward"]
        arrived = datetime.fromisoformat(ward["arrived"])
        assert entry.onset == arrived.date() and START <= summary.written.date() < SPEC.as_of


def test_the_summary_states_the_stay_and_the_records_medicines(children) -> None:  # type: ignore[no-untyped-def]
    routes = set()
    for r, d in _summaries(children):
        ward = d.facts["ward"]
        routes.add(ward["route"])
        assert d.kind == "discharge_summary" and d.specialty == "Paediatrics"
        assert (d.kind, d.specialty) in SIGNED_BY and ward["presentation"] == PRESENTATION
        assert d.written == datetime.fromisoformat(ward["discharged"])
        assert ward["hospital"] in d.text and f"triage category {ward['triage']}" in d.text
        assert ward["diagnosis"] == WORDS["diagnosis"][ward["dka"]] + "."
        assert f"Principal diagnosis: {ward['diagnosis']}" in d.text
        assert WORDS["course"][ward["dka"]] in d.text and WORDS["examined"][ward["dka"]] in d.text
        assert f"glucose {ward['glucose_mmol_l']:.1f} mmol/L" in d.text
        assert f"venous pH {ward['ph']:.2f}" in d.text
        assert f"bicarbonate {ward['bicarbonate_mmol_l']} mmol/L" in d.text
        assert f"blood ketones {ward['ketones_mmol_l']:.1f} mmol/L" in d.text
        assert f"HbA1c {ward['hba1c_ifcc']:.0f} mmol/mol ({ward['hba1c_ngsp']:.1f}%)" in d.text
        assert ("intensive care" in d.text) == (ward["intensive_care_days"] > 0)
        assert f"Weight {ward['weight_kg']:g} kg." in d.text
        # The medicines are the record's on the day of discharge; the new ones started on arrival.
        home, day = d.written.date(), datetime.fromisoformat(ward["arrived"]).date()
        taking = [m for m in r.medications if m.active_on(home)]
        assert sorted(d.facts["medications"]) == sorted(m.line for m in taking)
        new = [m for m in taking if m.started == day and m.drug_class in ("insulin", "glucagon")]
        assert sorted(ward["started"]) == sorted(m.line for m in new)
        assert {m.drug_class for m in new} == {"insulin", "glucagon"}
        assert f"New: {'; '.join(ward['started'])}." in d.text
        pump = ward["regimen"] == "pump"
        assert pump == (not any(m.drug == "insulin glargine" for m in new))
        assert WORDS["regimen"][ward["regimen"]] in d.text
        # A referral names the GP's note, and goes to the GP who sent the child.
        note = _one(r, "-DMR-")
        if ward["route"] == "referred":
            assert note is not None and ward["answers"] == note.id
            assert d.recipient == note.author and "Referred by Dr" in d.text
            assert note.facts["weight_kg"] == ward["weight_kg"]
        else:
            assert ward["answers"] is None and d.recipient == r.gp
            assert "Referred by" not in d.text
    assert routes == {"direct", "referred"}


def test_the_summary_is_filed_and_the_gp_sees_the_child_after(children) -> None:  # type: ignore[no-untyped-def]
    filed = visits = 0
    for r, d in _summaries(children):
        home = d.written.date()
        note = _one(r, "-DMAF-")
        day = working_day(home + timedelta(days=1))
        assert (note is not None) == (day < SPEC.as_of)
        if note:
            filed += 1
            assert note.written == datetime.combine(day, FILED_EARLY, note.written.tzinfo)
            assert note.author == r.gp and note.facts["letter"] == d.id
            assert all(f"Started in hospital: {line}." in note.text
                       for line in d.facts["ward"]["started"])  # fmt: skip
        first = [x for x in r.documents if "-CON-" in x.id
                 and x.facts.get("condition") == "type_1_diabetes"]  # fmt: skip
        if first:
            visits += 1
            assert first[0].facts["visit"] == "diagnosis"
            # 2 to 7 days after the discharge, moved to a free working day.
            assert 2 <= (first[0].written.date() - home).days <= 7 + 5
            assert all("(started in hospital)." in x for x in first[0].facts["plan_medicines"])
            assert len(first[0].facts["plan_medicines"]) == len(d.facts["ward"]["started"])
    assert filed >= 15 and visits >= 15


def test_nothing_else_happens_during_the_stay(children) -> None:  # type: ignore[no-untyped-def]
    """No practice visit, department visit, other stay, clinic visit or collection from the
    arrival to the discharge; the GP's visit before it holds its own day alone."""
    for r, d in _summaries(children):
        ward = d.facts["ward"]
        arrived = datetime.fromisoformat(ward["arrived"]).date()
        days = {arrived + timedelta(days=k) for k in range((d.written.date() - arrived).days + 1)}
        mine = {x.id for x in r.documents if any(p in x.id for p in ("-DMR-", "-DMA-"))}
        assert [x.id for x in r.documents if x.written.date() in days and x.id not in mine] == []
        assert [e.id for e in r.encounters if e.when.date() in days and "-DA" not in e.id] == []
        assert [e.id for e in r.episodes if e.collected.date() in days] == []
        note = _one(r, "-DMR-")
        if note:
            assert is_working_day(note.written.date())
            same = [e for e in r.encounters if e.when.date() == note.written.date()]
            assert [e.document_id for e in same] == [note.id]
