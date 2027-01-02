"""What is written of an atrial fibrillation that a hospital finds (issue 20, step F2): the GP's
notes around it (cohort/fibrillation_after.py) and the hospital's summaries
(cohort/fibrillation_summaries.py). The wording follows the example documents of
docs/superpowers/specs/2027-01-01-atrial-fibrillation-hospital-design.md."""

from __future__ import annotations

import math
import random
from dataclasses import replace
from datetime import date, datetime, timedelta
from itertools import pairwise
from zoneinfo import ZoneInfo

import pytest

from synthetichealthdata.cohort.fibrillation import FOR_THE_RATE, Course
from synthetichealthdata.cohort.fibrillation_after import after_note
from synthetichealthdata.cohort.fibrillation_course import REPEAT
from synthetichealthdata.cohort.fibrillation_notes import ACTIONS, ECHO_REQUEST, decision_line
from synthetichealthdata.cohort.identity import HOSPITAL
from synthetichealthdata.cohort.kidney_notes import printed
from synthetichealthdata.cohort.model import Document, PatientRecord
from synthetichealthdata.cohort.rendering import Context
from synthetichealthdata.cohort.repeats import kidney_disease, sorted_out
from synthetichealthdata.cohort.scans import NO_ATRIAL_THROMBUS, echocardiogram
from synthetichealthdata.cohort.spec import parameters
from tests.fibrillation_cohort import (
    CFG,
    DUE,
    Drawn,
    before_end,
    collection_on,
    everyone,
    found_at,
    hospital_on_all,
    panel_of,
)

ZONE = ZoneInfo("Australia/Sydney")
DISCUSSED = "an anticoagulant is recommended. Discussed; to decide with the results."


@pytest.fixture(scope="module")
def many_hospital() -> Drawn:
    return hospital_on_all()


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
            if why != REPEAT and not moved:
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


# --- the emergency department's summary ---------------------------------------------------------


def summary(r: PatientRecord, c: Course) -> Document:
    (found,) = [d for d in r.documents if d.facts.get("new_condition")]
    assert found.kind == "discharge_summary" and found.written.date() == _left(c)
    return found


def _section(text: str, heading: str) -> str:
    """What an admission's summary says under `heading`."""
    return text.split(f"\n{heading}:\n")[1].split("\n\n")[0]


def _hospital(r: PatientRecord) -> str:
    return HOSPITAL.format(state=r.person.state)


TO_DISCUSS = "please discuss the options and the risks with the patient in more detail."


@pytest.mark.parametrize("sent_in", [True, False])
def test_the_emergency_summary_has_the_lines_of_the_example(
    monkeypatch: pytest.MonkeyPatch, sent_in: bool
) -> None:
    r, _, c = found_at(monkeypatch, "emergency", rate=128, rate_out=92, sent_in=sent_in)
    s, age = summary(r, c), r.person.age_on(DUE)
    assert s.id == f"{r.person.id}-ED-1" and s.author.practice == _hospital(r)
    lines = s.text.splitlines()
    assert lines[:3] == [f"Emergency Department, {_hospital(r)}",
                         "Emergency department discharge summary", _day(DUE)]  # fmt: skip
    assert lines[7].startswith("Re: ") and lines[7].endswith(f", age {age}")
    headings = [x.split(":")[0] for x in lines[8:] if ":" in x]
    wanted = ["Presenting problem", "Examination", "Investigations", "Treatment in the department",
              "Diagnosis", "Medicines", "Usual medicines", "Allergies", "Advice",
              "Follow-up"]  # fmt: skip
    assert [h for h in headings if h in wanted] == wanted
    emergency = s.facts["emergency"]
    arrived = datetime.fromisoformat(emergency["arrived"])
    departed = datetime.fromisoformat(emergency["departed"])
    assert timedelta(hours=4) <= departed - arrived <= timedelta(hours=8)
    assert s.written == departed and emergency["triage"] == 3
    assert ("Referred by Dr" in s.text) is sent_in
    if sent_in:
        assert notes(r)[0].written < arrived and emergency["answers"] == notes(r)[0].id
    assert "Pulse 128, irregularly irregular. Chest clear, no ankle oedema." in s.text
    assert "ECG: atrial fibrillation, ventricular rate 128, no acute ST changes." in s.text
    assert "Treatment in the department: Metoprolol 25 mg orally. Ventricular rate 92 at" in s.text
    assert "Diagnosis: New atrial fibrillation\n" in s.text
    assert "Follow-up: GP within 1 week. Please arrange thyroid function and an echo" in s.text


@pytest.mark.parametrize("starts", [0.0, 0.99])
def test_the_emergency_summary_gives_the_score_only_with_a_start(
    monkeypatch: pytest.MonkeyPatch, starts: float
) -> None:
    r, _, c = found_at(monkeypatch, "emergency", rate=128, takes_nsaid=True, starts=starts)
    s = summary(r, c)
    (line,) = [x for x in s.text.splitlines() if x.startswith("Medicines: ")]
    (usual,) = [x for x in s.text.splitlines() if x.startswith("Usual medicines: ")]
    if starts:
        assert "CHA2DS2-VA" not in s.text and "meloxicam" in usual
        assert line.startswith("Medicines: Started metoprolol tartrate") and ";" not in line
        assert f"No anticoagulant was started: {TO_DISCUSS}" in s.text
        assert next(x for x in s.text.splitlines() if x.startswith("Follow-")).endswith(TO_DISCUSS)
        assert s.facts["new_condition"]["stroke_score"] is None
    else:
        # The record has it still: the patient goes on with it until the GP's visit.
        assert [m for m in r.taking(DUE) if m.drug == "meloxicam"]
        assert "; apixaban 5 mg twice daily (CHA2DS2-VA 3: age 75 or over, hypertension)." in line
        assert line.endswith(" Meloxicam stopped.") and "meloxicam" not in usual
        assert "No anticoagulant" not in s.text and "bleeding" in s.text
        assert s.facts["new_condition"]["stopped"] == ["meloxicam"]
        assert s.facts["new_condition"]["stroke_score"] == 3


# --- the summary of an admission for it ---------------------------------------------------------


def test_the_summary_of_an_admission_for_it_follows_the_example(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    r, _, c = found_at(monkeypatch, "admission", rate=134, rate_out=88, starts=0.99, sent_in=True)
    s = summary(r, c)
    assert s.id == f"{r.person.id}-DS-1" and s.author.practice == _hospital(r)
    assert s.facts["admission"]["reason"] == "atrial_fibrillation" and s.specialty == "Cardiology"
    order = ["DISCHARGE SUMMARY", "Principal diagnosis: New atrial fibrillation with a rapid vent",
             "Comorbidities:", "Presenting complaint:", "Clinical course:", "Investigations:",
             "Allergies and adverse reactions:", "Medications on discharge:", "Medication changes:",
             "Follow-up:"]  # fmt: skip
    assert all(s.text.index(a) < s.text.index(b) for a, b in pairwise(order))
    assert "fibrillation" not in _section(s.text, "Comorbidities")
    assert "Referred by the GP the same day with a ventricular rate of 134 on the ECG." in s.text
    course = _section(s.text, "Clinical course")
    assert course.startswith(
        "Admitted for rate control. Metoprolol was started, and the ventricular rate was 88 at "
        "discharge. The patient remained in atrial fibrillation. An anticoagulant was discussed "
        "and not started in hospital."
    )
    shown = _section(s.text, "Investigations")
    assert "TSH " in shown and "Troponin not raised." in shown and NO_ATRIAL_THROMBUS in shown
    assert " - Echocardiogram: normal left ventricular size and systolic function (LVEF" in shown
    assert "[NEW]" in _section(s.text, "Medications on discharge")
    assert "NEW: metoprolol tartrate, for the rate in atrial fibrillation." in s.text


def test_a_slow_rate_is_admitted_for_monitoring(monkeypatch: pytest.MonkeyPatch) -> None:
    r, _, c = found_at(monkeypatch, "admission", rate=85, rate_out=80, takes_nsaid=True, starts=0.0)
    s = summary(r, c)
    assert "Principal diagnosis: New atrial fibrillation\n" in s.text
    course = _section(s.text, "Clinical course")
    assert course.startswith("Admitted for monitoring and investigation.")
    assert "Apixaban was started (CHA2DS2-VA 3: age 75 or over, hypertension)." in course
    assert "Meloxicam was stopped." in course and s.facts["gp_actions"] == []
    taken, changed = _section(s.text, "Medications on discharge").split("Medication changes:")
    assert "meloxicam" not in taken and "CEASED: meloxicam" in changed
    assert "CEASED: meloxicam, not taken beside an anticoagulant." in s.text


def test_a_summary_just_before_the_record_ends_has_its_echocardiogram(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Though the GP's visit after it is past the end."""
    r, _, c = found_at(monkeypatch, "admission", due=before_end(4), length=0.3)
    assert [v.kind for v in c.visits] == [] and c.echo == before_end(4)
    assert NO_ATRIAL_THROMBUS in summary(r, c).text


def test_a_stay_of_one_night_is_one_day(monkeypatch: pytest.MonkeyPatch) -> None:
    r, _, c = found_at(monkeypatch, "admission", length=0.0)
    assert "Length of stay: 1 day\n" in summary(r, c).text


# --- every summary of the course ----------------------------------------------------------------


def _own(many: Drawn) -> Drawn:
    """Those whose summary is the course's own: not the one of another admission."""
    return [(r, c) for r, c in many
            if c.onset.hospital and c.onset.hospital.route != "other admission"]  # fmt: skip


def test_every_request_is_where_the_facts_say(many_hospital: Drawn) -> None:
    placed = []
    for r, c in _own(many_hospital):
        s = summary(r, c)
        by = s.facts["new_condition"]
        for action in s.facts["gp_actions"]:
            assert s.text.count(action["action"]) == 1 and action["term"] in s.text, s.id
            if by["route"] == "emergency":
                (line,) = [x for x in s.text.splitlines() if x.startswith("Follow-up:")]
                assert action["action"] in line and action["placement"] == "follow_up"
                continue
            under = {"follow_up": "Follow-up", "course_only": "Clinical course"}
            assert action["action"] in _section(s.text, under[action["placement"]]), s.id
            placed.append(action["placement"] == "course_only")
        assert by["asked_of_gp"] == bool(s.facts["gp_actions"]) and by["named"] == "diagnosis"
    share = parameters()["admissions"]["buried_share"]
    error = math.sqrt(share * (1 - share) / len(placed))
    assert len(placed) > 20 and abs(sum(placed) / len(placed) - share) <= 3 * error


def test_every_result_of_the_hospital_is_in_its_summary(many_hospital: Drawn) -> None:
    """And every one outside its interval, as the GP's note after it names those."""
    for r, c in _own(many_hospital):
        s = summary(r, c)
        assert c.tests is not None
        measured = {x.analyte: x for p in c.tests.panels for x in p.results}
        results = s.facts["hospital_results"]
        assert {"creatinine_umol_l", "potassium_mmol_l", "haemoglobin_g_l"} <= set(results)
        assert results["creatinine_umol_l"] == measured["creatinine"].value
        for x in measured.values():
            if x.flag != "N":
                assert printed(x) in s.text, (s.id, x.analyte)
        for value in results.values():
            assert f"{value:g}" in s.text or f"{value:.1f}" in s.text or f"{value:.2f}" in s.text


def test_the_facts_of_the_new_condition_are_the_courses(many_hospital: Drawn) -> None:
    for r, c in _own(many_hospital):
        s, h = summary(r, c), c.onset.hospital
        facts = s.facts["new_condition"]
        assert h and facts["found"] == c.onset.due.isoformat() and facts["route"] == h.route
        assert (facts["rate"], facts["rate_out"]) == (c.onset.rate, h.rate_out)
        assert (facts["concept"], facts["term"]) == ("atrial_fibrillation", "atrial fibrillation")
        began = [m.drug for m in c.started if m.started == h.left and "paracetamol" not in m.drug]
        if c.decision and c.decision.by_hospital:
            assert facts["started"] == began
        for drug in (*facts["started"], *facts["stopped"]):
            assert drug in s.text.lower()
        changes = {(x["drug"], x["change"]) for x in s.facts["medication_changes"]}
        assert changes == {(d, "started") for d in facts["started"]} | {
            (d, "ceased") for d in facts["stopped"]
        }


def test_the_summaries_go_out_under_the_hospitals_registration(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    for route in ("emergency", "admission"):
        with monkeypatch.context() as patch:
            r, _, c = found_at(patch, route, identity_noise=1.0)
        s = summary(r, c)
        assert s.registration is not None
        held = r.registrations[s.registration]
        assert (held.kind, held.holder) == ("hospital", _hospital(r))
