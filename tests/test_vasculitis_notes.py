"""The GP's notes and the urine report of ANCA-associated vasculitis found in an adult (issue 120,
step D2), after the draft notes of docs/superpowers/specs/2026-12-27-glomerular-adult-design.md,
ruled on 2026-12-27."""

from __future__ import annotations

import re
from datetime import date, timedelta

import pytest

from synthetichealthdata.cohort import glomerular, vasculitis
from synthetichealthdata.cohort.kidney_notes import PLANS, printed
from synthetichealthdata.cohort.model import Document, PatientRecord
from synthetichealthdata.cohort.monitoring import ckd_plan
from tests.glomerular_cohort import Anca, anca, document, end_of, near, results

NAMED = re.compile(r"ANCA-associated vasculitis|\bCKD\b|[Cc]hronic kidney disease")
NOTES = {
    "-NOTE-AAV1": "first",
    "-NOTE-AAV2": "admitted",
    "-NOTE-AAV3": "review",
    "-NOTE-AAV4": "kidney_review",
}
"""Each note of the course, with the day of the course it is written on."""


@pytest.fixture(scope="module")
def ill() -> Anca:
    return anca()


def _with(ill: Anca, ending: str) -> list[tuple[PatientRecord, vasculitis.Course, Document]]:
    """The patients who have the document, of whom there are enough to say something."""
    have = [(r, c, d) for r, _, c in ill.values() if (d := document(r, ending)) is not None]
    assert len(have) > 40
    return have


def _on(record: PatientRecord, day: date, analyte: str) -> str:
    """The result of the collection of `day`, as printed."""
    (found,) = [x for e, x in results(record, analyte) if e.collected.date() == day]
    return printed(found)


def test_each_document_is_there_on_its_day_and_none_after_the_end(ill: Anca) -> None:
    for r, _, c in ill.values():
        for ending, name in (*NOTES.items(), ("-AAVU-1", "urine")):
            day, d = getattr(c, name), document(r, ending)
            assert (d is not None) == (day < end_of(r)), (r.person.id, ending)
            assert d is None or d.written.date() == day
        assert all(d.written.date() < end_of(r) for d in r.documents)
        assert len({d.id for d in r.documents}) == len(r.documents)


def test_no_document_names_the_disease_early(ill: Anca) -> None:
    suspected = 0
    for r, _, c in ill.values():
        for d in r.documents:
            # From the first visit on: a review before it may speak of an eGFR of the patient's own.
            if c.first <= d.written.date() < c.discharged:
                assert not NAMED.search(d.text), (d.id, d.text)
            suspected += "?ANCA vasculitis" in d.text
            assert "?ANCA vasculitis" not in d.text or d.id.endswith("-NOTE-AAV2")
    assert suspected == len(_with(ill, "-NOTE-AAV2"))


def test_no_request_names_the_disease_early(ill: Anca) -> None:
    """Nor does the reason on a request form, which the laboratory prints on its report."""
    early = 0
    for r, _, c in ill.values():
        for e in r.episodes:
            if c.first <= e.collected.date() < c.discharged:
                early += 1
                assert not any(NAMED.search(reason) for reason in e.reasons), (e.id, e.reasons)
    assert early > 40


def test_the_notes_ask_for_the_tests_that_are_done(ill: Anca) -> None:
    for _, _, d in _with(ill, "-NOTE-AAV1"):
        assert "EUC, LFT, FBC, CRP and urine M/C/S requested." in d.facts["plan"]
    for _, c, d in _with(ill, "-NOTE-AAV2"):
        added = f"ANCA and anti-GBM added to the sample of {c.collected:%d/%m/%Y}."
        assert added in d.facts["plan"]
        assert "Urine dipstick: blood +++, protein ++." in d.text


def test_no_note_asks_for_ana(ill: Anca) -> None:
    for r, _, _ in ill.values():
        for d in r.documents:
            assert not re.search(r"\bANA\b|dsDNA", d.text), d.id


def test_every_result_quoted_is_in_the_record(ill: Anca) -> None:
    for r, c, d in _with(ill, "-NOTE-AAV2"):
        quoted = dict(d.facts["results"])
        before = quoted.pop("creatinine_before", None)
        analytes = ("creatinine", "egfr", "potassium", "crp", "haemoglobin")
        assert quoted == {k: _on(r, c.collected, k) for k in analytes}
        assert all(value in d.text for value in quoted.values())
        earlier = [x for e, x in results(r, "creatinine") if e.collected.date() < c.collected]
        assert before == (printed(earlier[-1]) if earlier else None)
        assert before is None or f"creatinine {before} umol/L on" in d.text
    for r, c, d in _with(ill, "-NOTE-AAV3"):
        (raised,) = [x for e, x in results(r, c.antibody) if e.id.endswith("-G001")]
        assert d.facts["results"] == {c.antibody: printed(raised)}
        name = {"anti_mpo": "Anti-MPO", "anti_pr3": "Anti-PR3"}[c.antibody]
        assert f"{name} {printed(raised)} IU/mL" in d.text
    for r, c, d in _with(ill, "-NOTE-AAV4"):
        for analyte, value in d.facts["results"].items():
            latest = [x for e, x in results(r, analyte) if e.collected.date() <= c.kidney_review]
            assert value == printed(latest[-1]) and value in d.text
        assert set(d.facts["results"]) == {"egfr", "uacr"}


def test_the_symptoms_at_their_shares(ill: Anca) -> None:
    cfg, notes = glomerular.parameters()["anca"], _with(ill, "-NOTE-AAV1")
    for key, words in (
        ("nose", "crusts from the nose"),
        ("cough", "Dry cough"),
        ("rash", "Purpuric"),
    ):
        assert near(sum(getattr(c, key) for _, c, _ in notes), len(notes), cfg[key]), key
        for _, c, d in notes:
            assert (words in d.text) == getattr(c, key)
    for _, c, d in notes:
        assert d.title == f"Tired for {c.weeks} weeks" and f"about {c.weight_loss} kg" in d.text
        assert ("No cough." in d.text) != c.cough and ("No rash." in d.text) != c.rash
        assert d.facts["visit"] == "consultation"


def test_the_urine_report_has_the_course_s_cells_and_casts(ill: Anca) -> None:
    for _, c, d in _with(ill, "-AAVU-1"):
        assert f"Erythrocytes {c.red_cells} x10^6/L, dysmorphic. Red cell casts seen." in d.text
        assert "Clinical notes: Tired, weight loss. ?cause" in d.text
        assert f"Collected {c.collected:%d/%m/%Y}." in d.text and "No growth" in d.text
        assert d.facts["outcome"] == "dysmorphic_red_cells"


def test_each_note_has_its_encounter_and_blood_pressure(ill: Anca) -> None:
    for r, _, _ in ill.values():
        for ending in NOTES:
            d = document(r, ending)
            if d is None:
                continue
            (visit,) = [e for e in r.encounters if e.document_id == d.id]
            assert visit.when == d.written and visit.mode == "in_person"
            (bp,) = [
                o for o in r.observations if o.document_id == d.id and o.kind == "blood_pressure"
            ]
            assert d.facts["bp"] == f"{bp.value}/{bp.value2}" and f"BP {d.facts['bp']}" in d.text


def test_what_is_not_to_be_taken_is_what_stopped(ill: Anca) -> None:
    some = 0
    for _, c, d in _with(ill, "-NOTE-AAV2"):
        line = next((x for x in d.facts["plan"] if x.endswith("not to be taken.")), None)
        assert (line is not None) == bool(c.stopped)
        if line is not None:
            some += 1
            named = re.split(r", | and ", line.removesuffix(" not to be taken.").lower())
            assert sorted(named) == sorted(c.stopped)
    assert some > 10


def test_no_review_takes_the_illness_for_news(ill: Anca) -> None:
    """The yearly review of a routine collection before the kidney review is not written once the
    course's own visits have begun: its notes are about those results already."""
    reviews = 0
    for r, _, c in ill.values():
        review = document(r, "-NOTE-1")
        routine = [e.collected.date() for e in r.episodes if "routine monitoring" in e.reasons]
        if review is not None and review.written.date() >= c.first:
            reviews += 1
            assert routine[-1] >= c.kidney_review
    assert reviews > 5


def test_no_other_nephrologist_writes(ill: Anca) -> None:
    """A result of the illness brings no letter from a nephrologist who does not know of it (the
    one of an eGFR under 30, letters.py): the course's own are the only ones."""
    low = 0
    for r, _, _ in ill.values():
        low += any(x.value < 30 for _, x in results(r, "egfr"))
        for d in r.documents:
            if d.kind == "specialist_letter" and d.specialty == "Nephrology":
                assert d.facts.get("reason") == "ANCA-associated vasculitis", d.id
            assert "no rapid" not in d.text.lower(), d.id
    assert low > 40


def test_the_kidney_review_says_what_the_record_has(ill: Anca) -> None:
    lasting = recovered = 0
    for r, c, d in _with(ill, "-NOTE-AAV4"):
        assert r.has("ckd") == (c.stage is not None)
        if c.stage is None:
            recovered += 1
            assert "No chronic kidney disease." in d.text
            assert not any(line in d.text for line in PLANS.values())
        else:
            lasting += 1
            stage, category = c.stage
            assert f"Chronic kidney disease {stage} {category} by KDIGO" in d.text
            assert PLANS[ckd_plan(stage, category)] in d.facts["plan"]
            assert "Avoid NSAIDs." in d.facts["plan"]
    assert lasting > 20 and recovered > 5


def test_no_urine_culture_passes_the_illness_by(ill: Anca) -> None:
    days, others = glomerular.parameters()["anca"]["no_culture_days"], 0
    for r, _, c in ill.values():
        for d in r.documents:
            if d.facts.get("procedure") == "URINEMCS" and not d.id.endswith("-AAVU-1"):
                others += 1
                day = date.fromisoformat(d.facts["collected"])
                assert not c.first - timedelta(days=days) <= day <= c.admitted, d.id
    assert others > 5


def test_every_test_asked_for_has_a_result(ill: Anca) -> None:
    """What the first note asks for and the second adds, unless the history ended first."""
    for r, _, c in ill.values():
        end = end_of(r)
        if c.collected < end:
            (first,) = [
                e
                for e in r.episodes
                if e.collected.date() == c.collected and not e.id.endswith("-G001")
            ]
            assert {"EUC", "LFT", "FBC", "CRP"} <= {p.code for p in first.panels}
        added = [e for e in r.episodes if e.id.endswith("-G001")]
        assert len(added) == (c.serology < end)
        for e in added:
            assert {p.code for p in e.panels} == {"ANCA", "GBM"}
            assert e.collected.date() == c.collected and e.issued.date() == c.serology
