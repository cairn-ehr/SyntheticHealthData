"""What a hospital that finds an atrial fibrillation writes (issue 20, step F2;
cohort/fibrillation_summaries.py), after the example documents 1, 4 and 6 of
docs/superpowers/specs/2027-01-01-atrial-fibrillation-hospital-design.md."""

from __future__ import annotations

import math
import re
from dataclasses import replace
from datetime import date, datetime, timedelta
from itertools import pairwise
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

from synthetichealthdata.cohort.export import write_cohort
from synthetichealthdata.cohort.fibrillation import Course, Route
from synthetichealthdata.cohort.identity import HOSPITAL
from synthetichealthdata.cohort.kidney_notes import printed
from synthetichealthdata.cohort.model import Document, PatientRecord
from synthetichealthdata.cohort.narrate import missing_facts
from synthetichealthdata.cohort.scans import NO_ATRIAL_THROMBUS
from synthetichealthdata.cohort.spec import parameters
from tests.fibrillation_cohort import (
    DUE,
    SPEC,
    Drawn,
    before_end,
    dialysed,
    drawn_by_hospital,
    found_at,
    hospital_on_all,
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


ROUTES: tuple[Route, ...] = ("emergency", "admission", "other admission")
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


# --- found during another admission --------------------------------------------------------------

FOUND = "New atrial fibrillation was found on day 2, ventricular rate 124; metoprolol was started."
NOTED = "Atrial fibrillation was noted on day 2, ventricular rate 124; metoprolol was started."
AGREED = "NEW: metoprolol tartrate, for the rate in atrial fibrillation."


def test_named_among_the_diagnoses_it_comes_with_requests(monkeypatch: pytest.MonkeyPatch) -> None:
    r, _, c = found_at(
        monkeypatch, "other admission", rate=124, rate_out=84, found=0.5, starts=0.99, named=True
    )
    s = summary(r, c)
    assert s.facts["admission"]["reason"] == "pneumonia"
    lines = s.text.splitlines()
    first = next(i for i, x in enumerate(lines) if x.startswith("Principal diagnosis: Comm"))
    assert lines[first + 1] == "Additional diagnosis: New atrial fibrillation"
    assert "fibrillation" not in _section(s.text, "Comorbidities")
    course = _section(s.text, "Clinical course")
    assert f"{FOUND} The patient remained in atrial fibrillation at discharge, rate 84." in course
    assert c.tests
    blood = {x.analyte: printed(x) for p in c.tests.panels for x in p.results}
    assert f" - Haemoglobin {blood['haemoglobin']} g/L, creatinine" in s.text
    follow_up = _section(s.text, "Follow-up").splitlines()
    assert follow_up[-1] == (
        " - New atrial fibrillation: please arrange thyroid function and an echocardiogram. No "
        f"anticoagulant was started: {TO_DISCUSS}"
    )
    asked = {x["key"]: x["placement"] for x in s.facts["gp_actions"]}
    asked.pop("repeat_chest_xray")
    assert asked == dict.fromkeys(
        ("thyroid_function", "echocardiogram", "discuss_anticoagulant"), "follow_up"
    )
    new = s.facts["new_condition"]
    assert (new["named"], new["asked_of_gp"]) == ("diagnosis", True)
    assert "metoprolol tartrate 50 mg half a tablet twice daily [NEW]" in s.text
    assert AGREED in s.text and "crp_mg_l" in s.facts["hospital_results"]
    assert s.facts["hospital_results"]["creatinine_umol_l"] == float(blood["creatinine"])


def test_not_named_it_is_in_the_clinical_course_alone(monkeypatch: pytest.MonkeyPatch) -> None:
    r, _, c = found_at(
        monkeypatch, "other admission", rate=124, rate_out=84, found=0.5, starts=0.0, named=False,
        takes_nsaid=True,
    )  # fmt: skip
    s = summary(r, c)
    assert NOTED in _section(s.text, "Clinical course")
    where = [x for x in s.text.splitlines() if "fibrillation" in x.lower()]
    assert len(where) == 3 and NOTED in where[0]
    assert where[1:] == [
        f" - {AGREED}",
        " - NEW: apixaban, to prevent stroke in atrial fibrillation.",
    ]
    assert "apixaban 5 mg twice daily [NEW]" in s.text and "CEASED: meloxicam" in s.text
    assert not any("meloxicam" in x for x in s.facts["medications"])
    assert [x["key"] for x in s.facts["gp_actions"]] == ["repeat_chest_xray"]
    new = s.facts["new_condition"]
    assert (new["named"], new["asked_of_gp"]) == ("course_only", False)
    assert not any("fibrillation" in x.lower() for x in s.facts["problems"])


@pytest.mark.parametrize("reason", ["acute_kidney_injury", "heart_failure"])
def test_while_the_kidneys_settle_no_anticoagulant_is_started(
    monkeypatch: pytest.MonkeyPatch, reason: str
) -> None:
    r, _, c = found_at(
        monkeypatch, "other admission", admission=reason, rate=124, found=0.0, named=True
    )
    s = summary(r, c)
    assert s.facts["admission"]["reason"] == reason and c.tests is None
    assert "Haemoglobin" not in s.text and "found on day 1" in s.text
    assert (
        "No anticoagulant was started while the kidney function settles: " + TO_DISCUSS
    ) in _section(s.text, "Follow-up")
    assert isinstance(s.facts["hospital_results"]["creatinine_umol_l"], list)
    assert "fibrillation" not in _section(s.text, "Comorbidities")


def test_every_other_admission_has_the_requests_its_facts_say(many_hospital: Drawn) -> None:
    others = [x for x in many_hospital if x not in _own(many_hospital)]
    named = [summary(r, c).facts["new_condition"]["named"] for r, c in others]
    assert {"diagnosis", "course_only"} == set(named)
    for r, c in others:
        s = summary(r, c)
        new = s.facts["new_condition"]
        for action in s.facts["gp_actions"]:
            assert s.text.count(action["action"]) == 1, s.id
        course_only = new["named"] == "course_only"
        assert ("Additional diagnosis:" in s.text) is not course_only
        assert new["asked_of_gp"] is not course_only
        assert all(m in " ".join(s.facts["medications"]) for m in new["started"])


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


def test_the_hospitals_kidney_results_are_observations_of_their_day(many_hospital: Drawn) -> None:
    """Issue 27: what a summary states of the creatinine and potassium is on the record too; that
    of the day on which the atrial fibrillation was found, which may be after the admission."""
    later = 0
    for r, c in many_hospital:
        if c.tests is None:  # the results of an acute kidney injury or heart failure
            continue
        s = summary(r, c)
        seen = {o.kind: o for o in r.observations if o.document_id == s.id}
        for kind, key in (("creatinine", "creatinine_umol_l"), ("potassium", "potassium_mmol_l")):
            o = seen[f"hospital_{kind}"]
            assert o.value == s.facts["hospital_results"][key]
            assert o.taken.date() == c.onset.due == c.tests.collected.date()
        later += "admission" in s.facts and s.facts["admission"]["admitted"] < str(c.onset.due)
    assert later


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


def test_a_summary_states_the_rate_of_its_facts(many_hospital: Drawn) -> None:
    for r, c in many_hospital:
        s = summary(r, c)
        rate = s.facts["new_condition"]["rate"]
        assert re.search(rf"[Vv]entricular rate (of |on arrival )?{rate}\b", s.text), s.id


def test_what_the_hospital_started_is_new_whatever_the_record_does_later(
    many_hospital: Drawn,
) -> None:
    """Also where the record changes it for another of its class months later: a summary knows
    nothing of that."""
    changed = 0
    for r, c in many_hospital:
        s, began = summary(r, c), [m for m in c.started if m.started == _left(c)]
        listed = s.facts["medications"]
        assert len(listed) == len(set(listed)), s.id
        kept = {(m.drug, m.started) for m in r.medications if m.stopped is None}
        changed += any((m.drug, m.started) not in kept for m in began)
        for m in began:
            if s.id.endswith("-ED-1"):
                assert m.line not in s.text.split("\nUsual medicines: ")[1].split("\n")[0], s.id
            else:
                assert f"{m.line} [NEW]" in listed, s.id
    assert changed > 2


def test_the_summary_of_a_pneumonia_has_one_white_cell_count(many_hospital: Drawn) -> None:
    """The hospital's tests are the patient's usual values of that day, which a pneumonia's white
    cells are not: those are in its summary already."""
    seen = 0
    for r, c in many_hospital:
        if c.onset.hospital and c.onset.hospital.route == "other admission" and c.tests:
            seen += 1
            names = {x.analyte for p in c.tests.panels for x in p.results}
            assert "haemoglobin" in names
            assert not names & {"white_cell_count", "neutrophils", "lymphocytes"}
            assert summary(r, c).text.count("white cell count") == 1
    assert seen > 10


def test_a_stay_for_heart_failure_on_dialysis_has_its_own_results_alone(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The creatinine is not moved there, as it means nothing; still the hospital starts nothing
    and adds no results, and no kidney function has to settle."""
    r, _, c = found_at(
        monkeypatch, "other admission", index=dialysed(), admission="heart_failure",
        moves_creatinine=False, rate=128, starts=0.0,
    )  # fmt: skip
    s = summary(r, c)
    assert c.tests is None and not (c.decision and c.decision.by_hospital)
    assert "(eGFR" not in s.text and "haemoglobin_g_l" not in s.facts["hospital_results"]
    assert "No anticoagulant was started: " in s.text and "settles" not in s.text


def test_a_rewrite_must_keep_the_new_condition(many_hospital: Drawn) -> None:
    """Narration (narrate.py) compares each rewrite with the facts."""
    for r, c in many_hospital:
        s = summary(r, c)
        assert missing_facts(s, s.text) == [], s.id
        without = s.text.replace("trial fibrillation", "n arrhythmia")
        assert "new condition dropped: atrial fibrillation" in missing_facts(s, without)


@pytest.mark.parametrize("profile", ["compatible", "strict"])
def test_the_letters_hold_the_summary_of_each_route(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, profile: str
) -> None:
    noisy = replace(SPEC, patients=1, identity_noise=1.0)
    for route in ROUTES:
        with monkeypatch.context() as patch:
            r, _, c = found_at(patch, route, identity_noise=1.0)
        s, out = summary(r, c), tmp_path / route
        write_cohort([r], noisy, out, letters_hl7=True, hl7_profile=profile)
        feed = (out / "letters.hl7").read_text("ascii")
        (message,) = [m for m in feed.split("MSH|") if s.id in m]
        assert s.registration is not None and r.registrations[s.registration].id in message
        assert "trial fibrillation" in message


def test_the_summaries_go_out_under_the_hospitals_registration(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    for route in ROUTES:
        with monkeypatch.context() as patch:
            r, _, c = found_at(patch, route, identity_noise=1.0)
        s = summary(r, c)
        assert s.registration is not None
        held = r.registrations[s.registration]
        assert (held.kind, held.holder) == ("hospital", _hospital(r))
