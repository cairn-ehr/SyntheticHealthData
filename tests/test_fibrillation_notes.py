"""The notes and the echocardiogram of atrial fibrillation found by the GP, and that no document
shows it before the diagnosis (cohort/fibrillation_notes.py, issue 20)."""

from __future__ import annotations

import hashlib
import math
import re
import sqlite3
from collections import Counter
from dataclasses import replace
from datetime import date, datetime, timedelta
from pathlib import Path
from statistics import mean, stdev

import pytest

from synthetichealthdata.cohort import fibrillation
from synthetichealthdata.cohort.database import FORMAT
from synthetichealthdata.cohort.export import write_cohort
from synthetichealthdata.cohort.fibrillation import CONCEPT, score
from synthetichealthdata.cohort.fibrillation_decision import owed
from synthetichealthdata.cohort.fibrillation_notes import _with_unit, decision_line
from synthetichealthdata.cohort.hl7_codes import LOINC
from synthetichealthdata.cohort.kidney_notes import printed
from synthetichealthdata.cohort.model import ConditionEntry, Document, PatientRecord
from synthetichealthdata.cohort.panels import PANELS
from synthetichealthdata.cohort.repeats import kidney_disease, sorted_out
from synthetichealthdata.cohort.scans import NO_VALVE_DISEASE, conclusion
from synthetichealthdata.cohort.simulate import draw_patient
from tests import fibrillation_cohort
from tests.fibrillation_cohort import (
    CFG,
    SPEC,
    Drawn,
    anticoagulant_of,
    before_end,
    collection_on,
    end_of,
    forced,
    panel_of,
    read_on,
)

NAMED = {
    "haemoglobin": "haemoglobin",
    "creatinine": "creatinine",
    "tsh": "TSH",
    "alt": "ALT",
    "pt": "PT",
    "inr": "INR",
    "aptt": "APTT",
    "fibrinogen": "fibrinogen",
}
REASONS = {
    "score 0": "no anticoagulant is recommended at this score.",
    "bleeding": "the bleeding risk weighs against an anticoagulant at this score; not started.",
    "fall": "an anticoagulant is recommended on the score. The risk of bleeding with a fall was "
    "weighed with the patient; not started.",
    "score 1": "the benefit of an anticoagulant is less certain at this score. Risks and benefit "
    "discussed; not started.",
    "prefers": "an anticoagulant is recommended on the score. The patient prefers not to start "
    "one; not started.",
}
RATE = {"beta_blocker", "digoxin", "rate_ccb"}


@pytest.fixture(scope="module")
def drawn() -> Drawn:
    """Every adult of the cohort whose atrial fibrillation the GP finds, with the course."""
    return fibrillation_cohort.drawn()


@pytest.fixture(scope="module")
def many(drawn: Drawn) -> Drawn:
    """Those, and every adult with atrial fibrillation with the diagnosis forced to a day."""
    return drawn + fibrillation_cohort.forced_on_all()


def _own(r: PatientRecord) -> list[Document]:
    """The notes of the course, in the order of the record's documents."""
    return [d for d in r.documents if "-NOTE-AF" in d.id]


def _titled(r: PatientRecord, title: str) -> Document | None:
    return next((d for d in _own(r) if d.title == title), None)


def _echoes(r: PatientRecord) -> list[Document]:
    return [d for d in r.documents if d.facts.get("procedure") == "ECHO"]


# --- nothing before the diagnosis ------------------------------------------------------------


def test_no_document_before_the_diagnosis_shows_it(many: Drawn) -> None:
    before, others = 0, fibrillation_cohort.everyone()[3]
    for r, c in many:
        assert c.diagnosed is not None
        for d in r.documents:
            day = d.written.date()
            if day >= c.diagnosed:
                continue
            before += 1
            assert "irregularly irregular" not in d.text, d.id
            assert "atrial fibrillation" not in d.text.lower(), d.id
            # Nor a medicine of the course, but one of the name that was taken then.
            taken = {m.drug for m in r.medications if m.started <= day}
            assert not any(m.drug in d.text for m in c.started if m.drug not in taken), d.id
            assert not any("Atrial" in p for p in d.facts.get("problems", [])), d.id
            # Nor a fact that only a patient of the course has.
            assert {(d.kind, key) for key in d.facts} <= others, d.id
    assert before > 300


def test_every_note_from_the_diagnosis_on_shows_it(many: Drawn) -> None:
    notes = Counter[str]()
    for r, c in many:
        assert c.diagnosed is not None
        for d in r.documents:
            if d.kind == "progress_note" and d.written.date() >= c.diagnosed:
                assert "irregularly irregular" in d.text, d.id
                assert int(d.facts["pulse"]) == _rate(d), d.id
                notes[re.sub(r"\d", "", d.id.split("-NOTE-")[1])] += 1
    assert notes["AF"] > 500 and notes[""] > 200 and notes["CKD"] and notes["DM"]


def _rate(d: Document) -> int:
    found = re.search(r"HR (\d+) irregularly irregular\.", d.text)
    assert found is not None, d.id
    return int(found[1])


def test_a_heart_failure_echocardiogram_before_the_diagnosis_is_in_sinus_rhythm(
    many: Drawn,
) -> None:
    before = after = 0
    for r, c in many:
        for d in _echoes(r):
            assert c.diagnosed is not None
            if d.written.date() < c.diagnosed:
                before += 1
                assert "Rhythm during study: sinus rhythm." in d.text, d.id
                assert "Left atrium: moderately dilated." in d.text, d.id
                assert "grade II diastolic dysfunction" in d.text, d.id
            else:
                after += 1
                assert "Rhythm during study: atrial fibrillation." in d.text, d.id
                assert "Diastolic function: not assessable in atrial fibrillation." in d.text, d.id
    assert before > 10 and after > 200


def test_a_patient_who_had_it_before_the_history_reads_as_ever() -> None:
    """The pulse that was drawn, and the rhythm by the condition on record."""
    r, _ = draw_patient(SPEC, 1)
    entry = ConditionEntry(CONCEPT, "Atrial fibrillation", None, date(2015, 1, 1))
    having = replace(r, conditions=(entry,), irregular_from=None)
    assert fibrillation.pulse(having, before_end(9), 77) == (77, "irregularly irregular")
    without = replace(having, conditions=())
    assert fibrillation.pulse(without, before_end(9), 77) == (77, "regular")


# --- the pulse --------------------------------------------------------------------------------


def test_the_pulse_of_the_diagnosis_is_the_rate_of_the_ecg(many: Drawn) -> None:
    for r, c in many:
        note = _own(r)[0]
        assert note.written.date() == c.diagnosed and note.facts["pulse"] == c.onset.rate, note.id
        assert f"ventricular rate {c.onset.rate}, no acute ST changes." in note.text, note.id


def test_the_pulse_falls_once_a_medicine_for_the_rate_is_taken(many: Drawn) -> None:
    """By 15 on average, and no further: one patient's pulse varies from visit to visit by about 9
    beats (ruled 2027-01-02), so that now and then a treated one is over 110."""
    lower: list[int] = []
    same: list[int] = []
    for r, c in many:
        begun = [m.started for m in c.started if m.drug_class in RATE]
        for d in r.documents:
            day = d.written.date()
            if d.kind != "progress_note" or c.diagnosed is None or day <= c.diagnosed:
                continue
            if begun and (day - begun[0]).days >= CFG["pulse_fall_days"]:
                assert any(m.drug_class in RATE for m in r.taking(day)), d.id
                lower.append(d.facts["pulse"] - (c.onset.rate - 15))
            else:
                same.append(d.facts["pulse"] - c.onset.rate)
    for varied in (lower, same):
        assert len(varied) > 50
        assert abs(mean(varied)) < 4 * 9 / math.sqrt(len(varied))
        assert stdev(varied) == pytest.approx(9, abs=1.5)


def test_the_pulse_rule_reads_what_is_taken_on_the_day(monkeypatch: pytest.MonkeyPatch) -> None:
    """Of this patient the course's beta blocker is changed for another one: the pulse stays low.
    Without any medicine for the rate it does not."""
    r, _, c = forced(monkeypatch, 3789, before_end(900), rate=100)
    assert c.diagnosed is not None and r.irregular_from == (
        c.diagnosed,
        100,
        c.diagnosed,
        100,
        (),
    )
    first, second = [m for m in r.medications if m.drug_class == "beta_blocker"]
    assert first.drug != second.drug and first.stopped == second.started
    days = [c.diagnosed + timedelta(days=n) for n in (0, 13, 14)] + [second.started]
    assert [fibrillation.pulse(r, day, 72)[0] for day in days] == [100, 100, 85, 85]
    none = replace(r, medications=())
    assert fibrillation.pulse(none, days[3], 72)[0] == 100
    assert fibrillation.pulse(r, days[0], 90)[0] == 100  # the ECG's own
    assert fibrillation.pulse(r, days[1], 90)[0] == 118
    assert fibrillation.pulse(r, days[3], 99)[0] == 112  # treated, and over 110 that day


@pytest.mark.parametrize(("ecg", "later"), [(36, 56), (50, 62), (74, 74), (75, 75), (89, 89)])
def test_a_slow_ecg_is_partly_chance(monkeypatch: pytest.MonkeyPatch, ecg: int, later: int) -> None:
    """One reading has the variation between visits in it already: the patient's usual rate lies
    halfway to the 75 of treated patients, and only on the slow side (ruled 2027-01-02)."""
    r, _, c = forced(monkeypatch, 3789, before_end(900), rate=ecg)
    assert c.diagnosed is not None
    assert fibrillation.pulse(r, c.diagnosed, 72)[0] == ecg
    assert fibrillation.pulse(r, c.diagnosed + timedelta(days=5), 72)[0] == later


def test_as_few_later_pulses_are_slow_as_published() -> None:
    """7.4% below 60 in ORBIT-AF, and 1.2% at 110 or more."""
    found = fibrillation_cohort.drawn() + fibrillation_cohort.drawn_by_hospital()
    pulses = [
        d.facts["pulse"]
        for r, c in found
        for d in r.documents
        if c.diagnosed and d.kind == "progress_note" and d.written.date() > c.diagnosed
    ]
    assert len(pulses) > 200
    assert sum(p < 60 for p in pulses) / len(pulses) == pytest.approx(0.074, abs=0.05)


# --- the notes --------------------------------------------------------------------------------


def test_the_notes_are_numbered_in_the_order_of_their_days_and_end_with_the_history(
    many: Drawn,
) -> None:
    kinds = Counter[int]()
    for r, c in many:
        notes = _own(r)
        assert [d.id for d in notes] == [
            f"{r.person.id}-NOTE-AF{n}" for n in range(1, len(notes) + 1)
        ]
        days = [d.written.date() for d in notes]
        assert days == sorted(set(days)) and days[-1] < end_of(r), r.person.id
        yearly = [d.written.date() for d in r.documents if d.id.endswith("-NOTE-1")]
        assert {v.day for v in c.visits} <= {*days, *yearly}, r.person.id  # one_consultation.py
        assert len({d.id for d in r.documents}) == len(r.documents), r.person.id
        kinds[len(notes)] += 1
    assert kinds[3] > 200 and set(kinds) <= {1, 2, 3, 4}


def test_the_diagnosis_says_what_the_patient_came_with_and_what_is_asked_for(many: Drawn) -> None:
    for r, c in many:
        note, visit = _own(r)[0], c.visits[0].day
        reason = c.onset.symptom or "blood pressure check"
        assert note.facts["visit"] == reason
        (encounter,) = [e for e in r.encounters if e.document_id == note.id]
        assert encounter.reason == reason
        if c.onset.symptom:
            assert f"S: Attends with {c.onset.symptom}. No chest pain, no faint." in note.text
        else:
            assert (
                "S: Attends for a blood pressure check. No palpitations, breathlessness, chest "
                "pain or dizziness." in note.text
            )
        assert "Chest clear, no ankle oedema.\nECG (in practice): atrial fibrillation" in note.text
        # What is asked for is what is collected, or would be were the history longer.
        panels = owed(r, visit, r.episodes)
        assert not c.collections or c.collections[0][1] == panels, r.person.id
        for panel in ("FBC", "EUC", "TFT", "LFT", "COAG"):
            name = "coagulation profile" if panel == "COAG" else panel
            assert (name in note.text.replace("Coag", "coag")) == (panel in panels), note.id
        for m in c.started:
            assert (f"Start {m.line} for the rate" in note.text) == (m.drug_class in RATE), note.id
        slowing = [m.drug for m in r.taking(visit) if m.drug_class in RATE]
        words = "no further rate control medication required" if slowing else "no rate control"
        none = not any(m.drug_class in RATE for m in c.started)
        assert (words in note.text) == none, note.id
        if none and c.onset.rate < CFG["rate_treated_from"]:
            assert not slowing or f"rate under 90 on {slowing[0]}" in note.text, note.id


def test_a_score_of_the_diagnosis_says_what_it_recommends(many: Drawn) -> None:
    seen = Counter[int]()
    for r, c in many:
        note, (points, items) = _own(r)[0], score(r, c.visits[0].day)
        if c.decision is not None and c.decision.day == c.diagnosed:
            continue
        what = (
            "no anticoagulant is recommended at this score."
            if points == 0
            else "an anticoagulant may be considered; the benefit is less certain at this score. "
            "Discussed; to decide with the results."
            if points == 1
            else "an anticoagulant is recommended. Discussed; to decide with the results."
        )
        named = f"CHA2DS2-VA {points}" + (f" ({', '.join(items)})" if items else "")
        assert f" - {named}: {what}" in note.text, note.id
        seen[min(points, 2)] += 1
    assert set(seen) == {0, 1, 2}


def test_a_results_note_prints_what_was_reported_on_the_day_it_names(many: Drawn) -> None:
    lines = 0
    for r, c in many:
        for v in c.visits:
            if v.kind != "results":
                continue
            note = next(d for d in _own(r) if d.written.date() == v.day)
            shown = re.search(r"^Results: (.*)\.$", note.text, re.M)
            assert shown is not None, note.id
            stated = {}
            for group in shown[1].split("; "):
                values, on = group.rsplit(" on ", 1)
                e = collection_on(r, datetime.strptime(on, "%d/%m/%Y").date())
                assert e.issued.date() < v.day, note.id
                had = {x.analyte: x for p in e.panels for x in p.results}
                for words in values.split(", "):
                    label, value = words.split(" ")[:2]
                    (key,) = [k for k, name in NAMED.items() if name == label]
                    assert value == printed(had[key]), (note.id, words)
                    if key == "creatinine":
                        assert words.endswith(f"(eGFR {printed(had['egfr'])})"), note.id
                    stated[key] = value
                    lines += 1
            # And they are the latest the GP had, on which the visit decided.
            known = read_on(r, v.day)
            assert note.facts["results"].items() >= stated.items(), note.id
            assert all(x == printed(known[k]) for k, x in note.facts["results"].items()), note.id
            assert c.diagnosed is not None
            if score(r, c.diagnosed)[0] >= 1:
                assert set(stated) == set(NAMED), note.id
    assert lines > 1000


def test_every_result_outside_its_interval_is_named_with_what_is_done_about_it(many: Drawn) -> None:
    named = Counter[str]()
    for r, c in many:
        for v in c.visits[1:2]:
            note = next(d for d in _own(r) if d.written.date() == v.day)
            _, panels, _ = c.collections[0]
            e = collection_on(r, v.tests[0])
            asked = [p for p in e.panels if p.code in panels]  # the note's order
            outside = [x for p in asked for x in p.results if x.flag != "N"]
            line = next((x for x in note.facts["plan"] if x.startswith("Outside")), "")
            assert bool(line) == bool(outside), note.id
            ends = ("; to be repeated in six weeks.", "inor, not repeated", "nown kidney disease, ")
            places = sorted_out(outside, kidney_disease(r, v.tests[0]))
            for words, those in zip(ends, places, strict=True):
                assert (words in line) == bool(those), note.id
                named[words] += len(those)
            at = [
                line.index(f" {_with_unit(x)} ({'high' if x.flag.startswith('H') else 'low'})")
                for those in places
                for x in those
            ]
            assert at == sorted(at), note.id  # each among those of its kind
    assert len(named) == 3 and min(named.values()) > 20


def test_the_deciding_note_names_both_scores_and_what_was_decided(many: Drawn) -> None:
    seen = Counter[str]()
    for r, c in many:
        d = c.decision
        if d is None:
            continue
        (note,) = [x for x in _own(r) if x.written.date() == d.day]
        assert c.pressure is not None
        assert note.facts["bp"] == f"{c.pressure[0]}/{c.pressure[1]}", note.id
        for name, (points, items) in (("CHA2DS2-VA", d.stroke), ("HAS-BLED", d.bleeding)):
            assert f"{name} {points}" + (f" ({', '.join(items)})" if items else "") in note.text
        if d.started is None:
            assert d.reason is not None and REASONS[d.reason] in note.text, note.id
            assert "Bleeding advice" not in note.text and " stopped." not in note.text
            seen[d.reason] += 1
            continue
        (entry,) = [
            m for m in r.medications if m.drug_class == "anticoagulant" and m.started == d.day
        ]
        assert entry.drug == anticoagulant_of(c).drug
        higher = d.bleeding[0] > d.stroke[0]
        weighed = " The bleeding risk was weighed against the benefit." if higher else ""
        assert f"start {entry.line}.{weighed} Bleeding advice given." in note.text, note.id
        ceased = {
            m.drug
            for m in r.medications
            if m.stopped == d.day and m.reason_stopped == CFG["reason_stopped"]
        }
        line = next(x for x in note.facts["plan"] if "Bleeding advice given." in x)
        named = line.split("Bleeding advice given.")[1].split(" NSAIDs to be")[0].split(".")[:-1]
        assert {x.strip() for x in named} == {f"{m.capitalize()} stopped" for m in ceased}, note.id
        seen["started"] += 1
        seen["stopped"] += bool(ceased)
    assert set(seen) >= {"started", "stopped", "score 0", "fall", "score 1", "prefers"}


def test_the_words_of_each_reason(monkeypatch: pytest.MonkeyPatch) -> None:
    """The bleeding score is seldom the higher: written on a decision made by hand."""
    r, _, c = forced(monkeypatch, 1353, before_end(500), start=0.999)
    assert c.decision is not None
    decided = replace(
        c.decision, stroke=(1, ("age 65 to 74",)), bleeding=(2, ("age over 65", "dialysis"))
    )
    for reason, words in REASONS.items():
        line = decision_line(r, replace(c, decision=replace(decided, reason=reason)))
        assert line == (
            "Atrial fibrillation, CHA2DS2-VA 1 (age 65 to 74), HAS-BLED 2 (age over 65, "
            f"dialysis): {words}"
        )


# --- the echocardiogram and the review ---------------------------------------------------------


def test_the_review_quotes_an_echocardiogram_of_the_record(many: Drawn) -> None:
    quoted = 0
    for r, c in many:
        note = _titled(r, "Atrial fibrillation: review")
        if note is None:
            continue
        found = re.search(r"echocardiogram of (\S+): (.*LVEF (\d+)%.*)\nO: ", note.text)
        assert found is not None, note.id
        on = datetime.strptime(found[1], "%d/%m/%Y").date()
        (scan,) = [d for d in _echoes(r) if d.written.date() == on]
        assert on < note.written.date(), note.id
        said, atrium = conclusion(scan), note.facts["results"]["left_atrium"]
        shown = found[2].replace(f", {atrium} dilated", f". {atrium} dilated").lower()
        assert shown.startswith(said.lower()), note.id
        assert scan.facts["lvef"] == int(found[3]), note.id
        assert f"Left atrium: {atrium} dilated." in scan.text, note.id
        assert f"{atrium} dilated" in found[2], note.id
        both = [NO_VALVE_DISEASE in text for text in (found[2], scan.text)]
        assert both[0] == both[1], note.id
        assert "Alcohol and exercise discussed." in note.text
        rate = [m.drug for m in r.taking(note.written.date()) if m.drug_class in RATE]
        assert ("rate controlled" in note.text) == bool(rate), note.id
        assert all(drug in note.text for drug in rate), note.id
        slowed = c.onset.symptom and any(m.drug_class in RATE for m in c.started)
        assert (" settled." in note.text) == bool(slowed), note.id
        assert c.diagnosed is not None and on >= c.diagnosed, note.id
        assert (note.written.date() - on).days >= CFG["review_after_echo_days"][0], note.id
        quoted += 1
    assert quoted > 200


def test_the_report_of_atrial_fibrillation_without_heart_failure(many: Drawn) -> None:
    seen = Counter[str]()
    for r, c in many:
        failing = any(x.concept == "heart_failure" for x in r.conditions)
        for d in _echoes(r):
            if d.written.date() != c.echo:
                continue
            if failing:
                assert "Indication: New atrial fibrillation with heart failure." in d.text, d.id
                assert d.facts["lvef"] == r.lvef and d.facts["left_atrium"] == "severely"
                continue
            assert (
                "Indication: New atrial fibrillation. Assess left ventricular function and left "
                "atrial size, and look for atrial thrombus." in d.text
            )
            assert 55 <= d.facts["lvef"] <= 65 and d.facts["reduced"] is False
            assert d.facts["left_atrium"] in ("mildly", "moderately")
            assert "Heart failure" not in d.text and "No significant valve disease." in d.text
            assert d.facts["findings"] == [] and d.facts["incidental"] is None
            seen[d.facts["left_atrium"]] += 1
            assert [(o.value, o.document_id) for o in r.observations if o.document_id == d.id] == [
                (d.facts["lvef"], d.id)
            ]
    assert set(seen) == {"mildly", "moderately"}


# --- the files -------------------------------------------------------------------------------


@pytest.mark.parametrize("profile", ["compatible", "strict"])
def test_the_feed_holds_the_profile_and_the_echocardiogram(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, profile: str
) -> None:
    noisy = replace(SPEC, patients=300, identity_noise=1.0)
    monkeypatch.setattr(fibrillation_cohort, "SPEC", noisy)
    index = 15  # without heart failure, and at a score of 1 or more
    r, _, c = forced(monkeypatch, index, before_end(500))
    monkeypatch.undo()
    records = [draw_patient(noisy, i)[0] if i != index else r for i in range(1, 301)]
    write_cohort(records, noisy, tmp_path, hl7_profile=profile)
    feed = (tmp_path / "feed.hl7").read_text("ascii")
    messages = [m for m in feed.split("MSH|") if r.person.id in m]
    (day, panels, _), *_ = c.collections
    assert "COAG" in panels and c.echo is not None
    (report,) = [m for m in messages if collection_on(r, day).id in m]
    profiled = panel_of(collection_on(r, day), "COAG")
    assert set(profiled) == set(PANELS["COAG"][2])
    for key, result in profiled.items():
        line = next(x for x in report.splitlines() if f"|{LOINC[key]}^" in x)
        assert f"|{printed(result)}|" in line, key
    (scan,) = [d for d in _echoes(r) if d.written.date() == c.echo]
    assert any(scan.id in m and "No significant valve disease." in m for m in messages)
    # How the record was drawn is written nowhere.
    for name in ("context.jsonl", "documents.jsonl", "manifest.json"):
        assert "irregular_from" not in (tmp_path / name).read_text("utf-8")
    db = sqlite3.connect(tmp_path / "cohort.sqlite")
    tables = [row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type = 'table'")]
    columns = [
        (table, [row[1] for row in db.execute(f"PRAGMA table_info({table})")])
        for table in sorted(tables)
    ]
    # The tables and columns of `main` on 2026-12-30.
    assert FORMAT == 11
    assert hashlib.sha256(repr(columns).encode()).hexdigest() == (
        "80895114e25287bf0bd3121023fae3673829c54db2c95088f8febc1928851402"
    )


def test_the_same_seed_gives_the_same_notes(drawn: Drawn) -> None:
    for r, _ in drawn[:5]:
        assert draw_patient(SPEC, int(r.person.id[3:]))[0].documents == r.documents
