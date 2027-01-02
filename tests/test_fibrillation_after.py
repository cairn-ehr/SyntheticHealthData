"""The GP's notes around a hospital that finds an atrial fibrillation (issue 20, step F2;
cohort/fibrillation_after.py), after the example documents 2, 3, 5 and 7 of
docs/superpowers/specs/2027-01-01-atrial-fibrillation-hospital-design.md."""

from __future__ import annotations

import random
from dataclasses import replace
from datetime import date, timedelta
from zoneinfo import ZoneInfo

import pytest

from synthetichealthdata.cohort.fibrillation import FOR_THE_RATE, SLOW, Course
from synthetichealthdata.cohort.fibrillation_after import after_note
from synthetichealthdata.cohort.fibrillation_course import REPEAT
from synthetichealthdata.cohort.fibrillation_notes import ACTIONS, ECHO_REQUEST, decision_line
from synthetichealthdata.cohort.kidney_notes import printed
from synthetichealthdata.cohort.model import Document, PatientRecord
from synthetichealthdata.cohort.rendering import Context
from synthetichealthdata.cohort.repeats import kidney_disease, sorted_out
from synthetichealthdata.cohort.scans import echocardiogram
from tests.fibrillation_cohort import (
    CFG,
    DUE,
    Drawn,
    before_end,
    collection_on,
    drawn_by_hospital,
    everyone,
    found_at,
    hospital_on_all,
    panel_of,
)

ZONE = ZoneInfo("Australia/Sydney")
DISCUSSED = "an anticoagulant is recommended. Discussed; to decide with the results."


@pytest.fixture(scope="module")
def many_hospital() -> Drawn:
    """Those a hospital is made to find, and those it finds in the cohort as it is drawn."""
    return hospital_on_all() + drawn_by_hospital()


def _day(d: date) -> str:
    return f"{d:%d/%m/%Y}"


def _left(c: Course) -> date:
    assert c.onset.hospital and c.onset.hospital.left
    return c.onset.hospital.left


def notes(r: PatientRecord) -> list[Document]:
    return [d for d in r.documents if "-NOTE-AF" in d.id]


def after(r: PatientRecord) -> Document:
    (note,) = [d for d in notes(r) if d.facts.get("visit") == "after hospital"]
    return note


# --- sent in by the GP ------------------------------------------------------------------------


def test_the_note_that_sends_a_patient_in_starts_and_asks_for_nothing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    r, _, c = found_at(monkeypatch, "emergency", rate=134, sent_in=True)
    note = notes(r)[0]
    assert note.written.date() == DUE and note.title == "New diagnosis: atrial fibrillation"
    assert "S: Attends with palpitations. No chest pain, no faint." in note.text
    assert "HR 134 irregularly irregular. Chest clear, no ankle oedema." in note.text
    assert (
        "ECG (in practice): atrial fibrillation, ventricular rate 134, no acute ST changes."
        in note.text
    )
    assert note.text.endswith(
        "A/P:\n - New atrial fibrillation with a fast rate: to the emergency department today, "
        "with this note and the ECG."
    )
    assert note.facts["visit"] == "palpitations" and note.facts["results"] == {}
    assert not any(m.drug in note.text for m in c.started) and "requested" not in note.text


# --- after the emergency department -----------------------------------------------------------


@pytest.mark.parametrize("keeps", [True, False])
def test_after_the_department_the_gp_stops_the_nsaid_that_is_still_taken(
    monkeypatch: pytest.MonkeyPatch, keeps: bool
) -> None:
    r, _, c = found_at(
        monkeypatch, "emergency", rate=128, takes_nsaid=True, keeps_nsaid=keeps, starts=0.0
    )
    note, (rate, blood) = after(r), [m.drug for m in c.started[:2]]
    assert note.title == "Atrial fibrillation: after the emergency department"
    assert (
        f"S: Sent home from the emergency department on {_day(DUE)} with new atrial fibrillation. "
        f"Palpitations have settled. Tolerating {rate} and {blood}." in note.text
    )
    assert ("Still takes meloxicam, which the hospital stopped." in note.text) is keeps
    assert ("\n - Meloxicam stopped: not with an anticoagulant." in note.text) is keeps
    assert note.facts["still_takes"] == ("meloxicam" if keeps else None)
    assert "ain management review in 2 to 4 weeks" in note.text
    assert (
        f"\n - Atrial fibrillation, rate controlled. Continue {rate} and {blood}. Bleeding advice "
        "given.\n" in note.text
    )
    assert f"\n - TFT requested. {ECHO_REQUEST}" in note.text
    assert note.text.endswith(" - Review when the echocardiogram is back.")
    assert "CHA2DS2-VA" not in note.text and "ECG" not in note.text
    (review,) = [d for d in notes(r) if d.title == "Pain management review"]
    stopped = note.written.date() if keeps else DUE
    assert f"Meloxicam stopped on {_day(stopped)} " in review.text


def test_where_the_hospital_left_it_to_the_gp_the_results_decide(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The results visit also has what the hospital measured, as the decision went by it."""
    r, _, c = found_at(monkeypatch, "emergency", rate=128, starts=0.99)
    note = after(r)
    assert DISCUSSED in note.text and "Review with results in one week." in note.text
    (results,) = [d for d in notes(r) if d.title == "Atrial fibrillation: results"]
    assert c.tests and decision_line(r, c) in results.text
    blood = {x.analyte: printed(x) for p in c.tests.panels for x in p.results}
    assert (
        f"haemoglobin {blood['haemoglobin']} g/L, creatinine {blood['creatinine']} umol/L "
        f"(eGFR {blood['egfr']}) on {_day(DUE)} (hospital)" in results.text
    )


# --- after an admission for it ----------------------------------------------------------------


def test_after_an_admission_for_it_the_first_visit_decides(monkeypatch: pytest.MonkeyPatch) -> None:
    r, _, c = found_at(monkeypatch, "admission", rate=134, starts=0.99)
    note = after(r)
    assert note.title == "Atrial fibrillation: after discharge"
    assert f"S: In hospital from {_day(DUE)} to {_day(_left(c))} with new atrial fib" in note.text
    assert "Results (hospital): haemoglobin " in note.text
    assert " Echocardiogram: normal left ventricular size and systolic function (LVEF " in note.text
    decided = decision_line(r, c).removeprefix("Atrial fibrillation, ")
    assert decided.startswith("CHA2DS2-VA") and f"\n - {decided}" in note.text
    assert "requested" not in note.text
    # It is the review too, and the scan is the hospital's own: no report of it reaches the GP.
    assert [d.title for d in notes(r)] == [note.title]
    assert not any(d.kind == "imaging_report" and d.written.date() == DUE for d in r.documents)


def test_a_finding_of_the_hospitals_echocardiogram_is_acted_on(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    r, _, c = found_at(monkeypatch, "admission", starts=0.99)
    scan = echocardiogram(Context(r, DUE), random.Random(1), ZONE, 1, False, True)
    (visit,) = [v for v in c.visits if v.kind == "after hospital"]
    for placement in ("conclusion", "findings_only"):
        planted = {"key": "severe_aortic_stenosis", "placement": placement}
        with_it = replace(scan, facts={**scan.facts, "incidental": planted})
        note = after_note(r, c, visit, 1, with_it, random.Random(1), ZONE)
        action = f"\n - {ACTIONS['severe_aortic_stenosis']}"
        assert (action in note.text) == (placement == "conclusion")


def test_with_heart_failure_the_hospitals_echocardiogram_is_the_one(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """No routine one within 24 months after it, and the cardiologist's letter quotes it."""
    quoted = 0
    for index in everyone()[2]:
        if quoted == 2:
            break
        with monkeypatch.context() as patch:
            r, _, c = found_at(patch, "admission", due=before_end(1000), index=index)
        if not r.has("heart_failure") or r.person.age_on(before_end(1000)) < 65 or not c.diagnosed:
            continue
        scans = [d.written.date() for d in r.documents if d.facts.get("procedure") == "ECHO"]
        late = timedelta(days=CFG["echo_recent_days"])
        assert not [d for d in scans if c.diagnosed <= d <= c.diagnosed + late]
        for letter in r.documents:
            cardiologists = letter.specialty == "Cardiology" and letter.kind == "specialist_letter"
            if cardiologists and c.diagnosed < letter.written.date() <= c.diagnosed + late:
                assert f"echocardiogram of {_day(c.diagnosed)}" in letter.text
                quoted += 1
    assert quoted == 2


# --- found during another admission -----------------------------------------------------------


def test_after_another_admission_the_gp_records_an_ecg_of_their_own(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    r, _, _ = found_at(monkeypatch, "other admission", rate=124, starts=0.99, found=0.5)
    note, (stay,) = after(r), r.admissions
    assert (
        f"S: In hospital from {_day(stay.admitted)} to {_day(stay.discharged)} with pneumonia. The "
        "discharge summary reports new atrial fibrillation on day 2. No palpitations, "
        "breathlessness, chest pain or dizziness. Tolerating metoprolol tartrate." in note.text
    )
    pulse = note.facts["pulse"]
    assert f"HR {pulse} irregularly irregular. Chest clear, no ankle oedema.\n" in note.text
    assert (
        f"\nECG (in practice): atrial fibrillation, ventricular rate {pulse}, no acute ST changes."
        in note.text
    )
    assert (
        "\n - New atrial fibrillation, still present after the pneumonia. Rate controlled. "
        "Continue metoprolol tartrate.\n" in note.text
    )
    assert DISCUSSED in note.text and ECHO_REQUEST in note.text
    assert note.text.endswith(
        " - Review with results in one week; to attend at once with chest pain, breathlessness or "
        "a faint."
    )


def test_after_a_stay_that_moves_the_creatinine_the_kidneys_settle_first(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    for reason, named in (
        ("acute_kidney_injury", "an acute kidney injury"), ("heart_failure", "heart failure"),
    ):  # fmt: skip
        with monkeypatch.context() as patch:
            r, _, _ = found_at(patch, "other admission", admission=reason)
        note = after(r)
        assert f" with {named}. The discharge summary reports" in note.text
        assert (
            "\n - Kidney function to settle first: tests four weeks after the discharge, then "
            "review." in note.text
        )
        assert "EUC" in note.text and "in one week" not in note.text
        assert ("No palpitations, breathlessness" in note.text) == (reason != "heart_failure")


# --- what is asked for, and what becomes of it ------------------------------------------------


def test_each_note_asks_for_what_is_then_collected(many_hospital: Drawn) -> None:
    """But where a stay that began after the note made it wait and added the kidney test."""
    asked = 0
    for r, c in many_hospital:
        if not any(v.kind == "after hospital" for v in c.visits):
            continue
        note, stays = after(r), [a for a in r.admissions if a.creatinine_factors]
        moved = any(a.admitted > note.written.date() for a in stays)
        for _, panels, why in c.collections:
            if why not in (REPEAT, SLOW) and not moved:
                names = {"coagulation profile" if p == "COAG" else p for p in panels}
                line = next(x for x in note.facts["plan"] if "requested" in x)
                assert all(name.lower() in line.lower() for name in names), r.person.id
                asked += 1
        assert ("Echocardiogram requested" in note.text) == (
            c.onset.hospital is not None and c.onset.hospital.route != "admission"
        )
    assert asked > 50


def test_a_clear_abnormality_of_the_hospitals_is_in_the_plan(many_hospital: Drawn) -> None:
    named = 0
    for r, c in many_hospital:
        if c.tests is None or not any(v.kind == "after hospital" for v in c.visits):
            continue
        note = after(r)
        results = [x for p in c.tests.panels for x in p.results]
        repeat, minor, known = sorted_out(results, kidney_disease(r, note.written.date()))
        said = [x for x in note.facts["plan"] if "utside the interval in hospital" in x]
        assert bool(said) == bool(repeat or minor or known), r.person.id
        assert ("to be repeated in six weeks" in note.text) == bool(repeat)
        named += bool(repeat)
    assert named > 10


def test_the_review_quotes_the_tests_that_no_visit_read(many_hospital: Drawn) -> None:
    """After a hospital start there is no results visit: the review with the echocardiogram reads
    the thyroid test, and names it where it is abnormal."""
    read = abnormal = 0
    for r, c in many_hospital:
        if c.decision is None or not c.decision.by_hospital or not c.collections:
            continue
        reviews = [d for d in notes(r) if d.title == "Atrial fibrillation: review"]
        collected, panels, why = c.collections[0]
        if why == REPEAT or not reviews:
            continue
        (review,), tsh = reviews, panel_of(collection_on(r, collected), "TFT")["tsh"]
        assert review.written.date() > after(r).written.date()
        if "TFT" in panels:
            assert f"TSH {printed(tsh)} mIU/L on {_day(collected)}" in review.text, r.person.id
            assert review.facts["results"]["tsh"] == printed(tsh)
            outside = tsh.flag != "N"
            assert ("utside the interval on" in review.text) >= outside
            read, abnormal = read + 1, abnormal + outside
    assert read > 20 and abnormal


def test_no_review_follows_an_admission_for_it(many_hospital: Drawn) -> None:
    for r, c in many_hospital:
        if c.onset.hospital and c.onset.hospital.route == "admission":
            assert "Atrial fibrillation: review" not in {d.title for d in notes(r)}


def test_the_notes_are_numbered_in_the_order_of_their_days(many_hospital: Drawn) -> None:
    for r, c in many_hospital:
        mine = notes(r)
        assert [d.id.split("-AF")[1] for d in mine] == [str(n) for n in range(1, len(mine) + 1)]
        # On the day of the yearly review its note is that one (one_consultation.py).
        written = {d.written.date() for d in r.documents if d.kind == "progress_note"}
        assert {v.day for v in c.visits} <= written


def test_a_note_names_as_tolerated_only_what_was_taken_before_it(many_hospital: Drawn) -> None:
    for r, c in many_hospital:
        for d in notes(r):
            if d.facts.get("visit") != "after hospital":
                continue
            on = d.written.date()
            for m in c.started:
                tolerated = f"Tolerating {m.drug}" in d.text or f" and {m.drug}." in d.text
                if m.started >= on and m.drug_class not in FOR_THE_RATE:
                    assert not tolerated or "Tolerating" not in d.text.split(m.drug)[0], d.id
