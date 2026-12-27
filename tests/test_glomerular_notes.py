"""The GP's notes, the urine report and the ultrasound of IgA nephropathy found in an adult (issue
120, step D1), after the draft notes of
docs/superpowers/specs/2026-12-27-glomerular-adult-design.md, accepted on 2026-12-27."""

from __future__ import annotations

import re
from dataclasses import replace
from datetime import date, timedelta

import pytest

from synthetichealthdata.cohort.glomerular import Course
from synthetichealthdata.cohort.glomerular_notes import _acei_line
from synthetichealthdata.cohort.kidney_notes import PLANS, printed
from synthetichealthdata.cohort.model import Document, PatientRecord
from synthetichealthdata.cohort.monitoring import ckd_plan
from synthetichealthdata.cohort.rendering import Context
from tests.glomerular_cohort import Found, document, end_of, found, near, results

NAMED = re.compile(r"\bIgA\b|\bCKD\b|[Cc]hronic kidney disease")


@pytest.fixture(scope="module")
def patients() -> Found:
    return found()


def _with(patients: Found, ending: str) -> list[tuple[PatientRecord, Course, Document]]:
    """The patients who have the document, of whom there are enough to say something."""
    have = [(r, c, d) for r, _, c in patients.values() if (d := document(r, ending)) is not None]
    assert len(have) > 40
    return have


def test_each_document_is_there_on_its_day_and_none_after_the_end(patients: Found) -> None:
    for r, _, c in patients.values():
        for ending, day in (
            ("-NOTE-GN1", c.first),
            ("-GNU-1", c.urine),
            ("-NOTE-GN2", c.results),
            ("-NOTE-GN3", c.diagnosis),
        ):
            d = document(r, ending)
            assert (d is not None) == (day < end_of(r)), (r.person.id, ending)
            assert d is None or d.written.date() == day
        scans = [d for d in r.documents if d.facts.get("procedure") == "USKIDNEY"]
        assert [d.written.date() for d in scans] == [c.ultrasound] * (c.ultrasound < end_of(r))


def test_no_document_names_the_disease_early(patients: Found) -> None:
    considered = 0
    for r, _, c in patients.values():
        for d in r.documents:
            if d.written.date() < c.letters[1]:
                text = d.text.replace("IgA nephropathy to be considered", "")
                considered += text != d.text
                assert not NAMED.search(text), (d.id, d.text)
    assert considered == len(_with(patients, "-NOTE-GN1"))


def test_every_result_quoted_is_in_the_record(patients: Found) -> None:
    for r, c, d in _with(patients, "-NOTE-GN2"):
        quoted = d.facts["results"]
        of_day = {
            x.analyte: printed(x)
            for analyte in ("uacr", "egfr", "creatinine")
            for e, x in results(r, analyte)
            if e.collected.date() == c.collected
        }
        assert quoted == of_day | {"red_cells": str(c.red_cells)}
        assert all(value in d.text for value in quoted.values())
    for r, c, d in _with(patients, "-NOTE-GN3"):
        for analyte, value in d.facts["results"].items():
            latest = [x for e, x in results(r, analyte) if e.collected.date() < c.diagnosis][-1]
            assert value == printed(latest) and value in d.text


def test_the_urine_report_has_the_course_s_cells_and_casts(patients: Found) -> None:
    casts = 0
    for _, c, d in _with(patients, "-GNU-1"):
        assert f"Erythrocytes {c.red_cells} x10^6/L, dysmorphic" in d.text
        asked = "Visible haematuria with sore throat" if c.visible else "Blood, protein on dipstick"
        assert f"Clinical notes: {asked}. ?glomerular" in d.text
        assert 50 <= c.red_cells <= 500
        assert ("Red cell casts seen." in d.text) == c.casts
        assert ("No casts seen." in d.text) != c.casts
        assert "No growth" in d.text
        assert d.facts["outcome"] == "dysmorphic_red_cells"
        assert d.facts["incidental"]["key"] == "dysmorphic_red_cells"
        casts += c.casts
    assert near(casts, len(_with(patients, "-GNU-1")), 0.3)


def test_the_ultrasound_is_asked_for_by_the_urine(patients: Found) -> None:
    seen = 0
    for r, _, _ in patients.values():
        for d in r.documents:
            if d.facts.get("procedure") == "USKIDNEY":
                seen += 1
                assert "Clinical history: Blood and protein in the urine." in d.text
                assert d.facts["stage"] is None
                assert "Normal kidneys." in d.text
    assert seen > 40


def test_one_in_four_comes_with_visible_blood(patients: Found) -> None:
    notes = _with(patients, "-NOTE-GN1")
    visible = [d for _, c, d in notes if c.visible]
    assert near(len(visible), len(notes), 0.25)
    for _, c, d in notes:
        assert d.title == ("Dark urine" if c.visible else "Blood and protein in the urine")
        assert ("cola" in d.text) == c.visible == ("throat" in d.text)
        assert d.facts["visit"] == "consultation"


def test_each_note_has_its_encounter_and_blood_pressure(patients: Found) -> None:
    for r, _, c in patients.values():
        for ending in ("-NOTE-GN1", "-NOTE-GN2", "-NOTE-GN3"):
            d = document(r, ending)
            if d is None:
                assert min(c.first, c.results) >= end_of(r) or ending != "-NOTE-GN1"
                continue
            (visit,) = [e for e in r.encounters if e.document_id == d.id]
            assert visit.when == d.written and visit.mode == "in_person"
            (bp,) = [
                o for o in r.observations if o.document_id == d.id and o.kind == "blood_pressure"
            ]
            assert d.facts["bp"] == f"{bp.value}/{bp.value2}" and f"BP {d.facts['bp']}" in d.text
            if ending == "-NOTE-GN3":
                assert c.pressure == (bp.value, bp.value2)


def test_no_review_makes_news_of_the_raised_ratio(patients: Found) -> None:
    """The yearly review of a routine collection before the diagnosis is not written while the
    course's own visits follow it: the GP writes one note of the results, not two."""
    reviews = 0
    for r, _, c in patients.values():
        review = document(r, "-NOTE-1")
        routine = [e.collected.date() for e in r.episodes if "routine monitoring" in e.reasons]
        if review is not None and review.written.date() >= c.first:
            reviews += 1
            assert routine[-1] >= c.diagnosis
            assert "IgA nephropathy" in review.text
    assert reviews > 20


def test_the_plan_line_matches_the_medicine_list(patients: Found) -> None:
    said = set()
    for r, c, d in _with(patients, "-NOTE-GN3"):
        begun = [m for m in c.started if m.drug_class == "acei_arb" and m.started == c.diagnosis]
        assert ("Start " in d.text) == bool(begun)
        for m in begun:
            assert m in r.medications and f"Start {m.line}" in d.text
            fertile = r.person.sex == "female" and r.person.age_on(c.diagnosis) < 50
            assert ("contraception discussed" in d.text) == fertile
        taken = [m for m in r.taking(c.diagnosis) if m.drug_class == "acei_arb" and m not in begun]
        assert ("Already on" in d.text) == bool(taken)
        said |= {w for w in ("Start ", "Already on", "for now", "not started today") if w in d.text}
    assert {"Start ", "Already on"} <= said
    for _, c, d in _with(patients, "-NOTE-GN2"):
        assert (f"Stop {c.stopped}:" in d.text) == (c.stopped is not None)


def test_the_note_of_the_diagnosis_states_the_stage_and_the_plan(patients: Found) -> None:
    assert len(_with(patients, "-NOTE-GN3")) > 40
    for i, (r, b, c) in patients.items():
        d = document(r, "-NOTE-GN3")
        if d is None:
            continue
        assert b.kidney is not None and b.kidney.stage and b.kidney.category, i
        assert f"CKD {b.kidney.stage} {b.kidney.category} by KDIGO" in d.text
        assert PLANS[ckd_plan(b.kidney.stage, b.kidney.category)] in d.text
        assert "BP target 120/70." in d.text
        assert f"{c.biopsy:%d/%m/%Y}" in d.text


def test_an_nsaid_still_taken_is_said_at_the_first_visit(patients: Found) -> None:
    """The first note does not advise against a medicine the list shows without a word."""
    seen = 0
    for r, c, d in _with(patients, "-NOTE-GN1"):
        taken = [m.drug for m in r.taking(c.first) if m.drug_class == "nsaid"]
        seen += bool(taken)
        assert (f"On {taken[0]}" in d.text) if taken else ("Avoid NSAIDs" in d.text)
    assert seen


def test_nobody_is_given_paracetamol_twice(patients: Found) -> None:
    seen = 0
    for r, c, d in _with(patients, "-NOTE-GN1"):
        takes = any("paracetamol" in m.drug for m in r.taking(c.first))
        seen += takes and c.visible
        assert (" - Paracetamol for the throat" in d.text) == (c.visible and not takes)
    assert seen


def test_the_tests_are_collected_after_the_visit_that_asks_for_them(patients: Found) -> None:
    for r, c, d in _with(patients, "-NOTE-GN1"):
        asked = [e for e in r.episodes if "blood and protein in the urine" in e.reasons]
        assert all(d.written < e.collected for e in asked), (d.id, c.collected)


def test_other_urine_cultures_agree_with_the_disease(patients: Found) -> None:
    """None around the first visit, which would be the one that found it; and from then on red
    cells in every one, without a finding of its own: they are known."""
    seen = 0
    for r, _, c in patients.values():
        for d in r.documents:
            if d.facts.get("procedure") != "URINEMCS" or d.id.endswith("-GNU-1"):
                continue
            day = date.fromisoformat(d.facts["collected"])
            assert not c.first - timedelta(days=14) <= day <= c.results, d.id
            if day > c.results:
                seen += 1
                cells = re.search(r"Erythrocytes (\d+) x10", d.text)
                assert cells and 50 <= int(cells[1]) <= 500, d.text
                assert d.facts["red_cells"] == int(cells[1])
                assert (d.facts["incidental"] or {}).get("key") != "red_cells"
    assert seen


def test_no_biopsy_past_a_solid_lesion_or_an_obstruction(patients: Found) -> None:
    keys = set()
    for r, _, _ in patients.values():
        for d in r.documents:
            if d.facts.get("procedure") == "USKIDNEY":
                keys.add((d.facts["incidental"] or {}).get("key"))
    assert not keys & {"solid_renal_lesion", "hydronephrosis"}, keys


def test_a_medicine_that_starts_on_the_day_is_in_its_note(patients: Found) -> None:
    """Also one the record starts then for something else, and the course does not."""
    r, c, _ = next(x for x in _with(patients, "-NOTE-GN3") if x[1].started)
    acei = next(m for m in c.started if m.drug_class == "acei_arb")
    potassium = Context(r, c.diagnosis).results()["potassium"][0]
    line = _acei_line(r, replace(c, started=()), potassium)
    assert line.startswith(f"Start {acei.line}.")
