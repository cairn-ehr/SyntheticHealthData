from __future__ import annotations

import random
import re
from dataclasses import replace

import pytest

from synthetichealthdata.cohort.findings import catalogue, parse, plant
from synthetichealthdata.cohort.hl7 import encode_imaging
from synthetichealthdata.cohort.narrate import NUMBER, missing_facts, narrate
from synthetichealthdata.cohort.simulate import CohortSpec, draw_cohort


@pytest.fixture(scope="module")
def cohort():  # type: ignore[no-untyped-def]
    return draw_cohort(CohortSpec(seed=2, patients=300))


def test_documents_follow_the_record(cohort) -> None:  # type: ignore[no-untyped-def]
    kinds = {(d.kind, d.specialty) for r in cohort for d in r.documents}
    assert ("progress_note", None) in kinds
    assert ("specialist_letter", "Nephrology") in kinds
    assert ("imaging_report", "Diagnostic Radiology") in kinds
    for r in cohort:
        for d in r.documents:
            if d.specialty == "Nephrology" and d.kind == "specialist_letter":
                assert r.ckd_stage is not None or r.has("ckd")
            if d.specialty == "Cardiology":
                assert r.has("heart_failure")
            if d.specialty == "Endocrinology":
                assert r.has("type_2_diabetes")
            assert d.written.date() < CohortSpec().as_of
            assert d.written.utcoffset() is not None


def test_a_note_quotes_the_results_and_medicines_of_its_day(cohort) -> None:  # type: ignore[no-untyped-def]
    for r in cohort:
        for d in r.documents:
            if d.kind != "progress_note":
                continue
            for m in r.taking(d.written.date()):
                assert m.drug in d.text
            for value in d.facts["results"].values():
                assert value in d.text
            if "hba1c_ngsp" in d.facts["results"]:
                pct, ifcc = d.facts["results"]["hba1c_ngsp"], d.facts["results"]["hba1c_ifcc"]
                assert f"HbA1c {pct}% ({ifcc} mmol/mol)" in d.text


def test_letters_never_list_medicines_not_yet_started(cohort) -> None:  # type: ignore[no-untyped-def]
    for r in cohort:
        for d in r.documents:
            if d.kind == "specialist_letter":
                later = [m.drug for m in r.medications if m.started > d.written.date()]
                listed = d.text.split("Current medications:")[1].split("Investigations:")[0]
                assert not any(re.search(rf"\b{re.escape(x)}\b", listed) for x in later)


def test_planted_findings_are_in_text_and_facts(cohort) -> None:  # type: ignore[no-untyped-def]
    imaging = [d for r in cohort for d in r.documents if d.kind == "imaging_report"]
    planted = [(d, f) for d in imaging for f in d.facts["findings"]]
    assert planted
    for d, f in planted:
        assert f["actionable"] != f["decoy"]
        body, conclusion = d.text.split("\nConclusion:\n")
        assert f["term"] in body.lower()
        if f["actionable"]:
            assert d.facts["incidental"] == f
        if f["key"] == "solid_renal_lesion":
            assert f"{f['size_cm']} cm solid" in body
            assert ("contrast-enhanced CT" in conclusion) == (f["placement"] == "conclusion")
    for d in imaging:
        if not any(f["actionable"] for f in d.facts["findings"]):
            assert d.facts["incidental"] is None


BASE = [("lv", "LV."), ("valves", "Valves."), ("lengths", "Lengths."), ("echogenicity", "Echo."),
        ("collecting_system", "No hydronephrosis."), ("bladder", "Bladder.")]  # fmt: skip
ROUTINE = [("lv", "Routine."), ("collecting_system", "No obstruction.")]


@pytest.mark.parametrize("study", ["renal_us", "echo"])
def test_planted_shares_follow_the_catalogue(study: str) -> None:
    cat, rng, n = catalogue(), random.Random(7), 4000
    planted = [f for _ in range(n) for f in plant(study, rng, BASE, ROUTINE, {"reduced"})[2]]
    actionable = [f for f in planted if f["actionable"]]
    buried = sum(1 for f in actionable if f["placement"] == "findings_only")
    assert abs(len(actionable) / n - cat.studies[study].actionable_share) < 0.02
    assert abs(sum(f["decoy"] for f in planted) / n - cat.studies[study].decoy_share) < 0.03
    assert abs(buried / len(actionable) - cat.buried_share) < 0.08


def test_buried_actionable_finding_is_not_in_the_conclusion() -> None:
    rng = random.Random(3)
    base = [("lengths", "Lengths."), ("echogenicity", "Echo."),
            ("collecting_system", "No hydronephrosis."), ("bladder", "Bladder.")]  # fmt: skip
    routine = [("kidneys", "Echogenic kidneys."), ("collecting_system", "No obstruction.")]
    buried = 0
    for _ in range(2000):
        _, end, planted = plant("renal_us", rng, base, routine, {"small"})
        actionable = [f for f in planted if f["actionable"]]
        if not actionable:
            continue
        f = actionable[0]
        if f["placement"] == "findings_only":
            buried += 1
            assert f["term"] not in " ".join(end).lower()
        else:
            assert f["term"] in " ".join(end).lower()
        if f["key"] == "hydronephrosis":
            assert "No obstruction." not in end
    assert buried


def test_the_catalogue_rejects_a_template_it_cannot_fill() -> None:
    raw = {
        "shares": {"buried": 0.4, "decoy_in_conclusion": 0.5},
        "x": {
            "actionable": 0.1,
            "decoy": 0.1,
            "decoys": [{"key": "k", "finding": "f", "term": "cyst", "weight": 1,
                        "text": "A {size} cm cyst."}],
        },
    }  # fmt: skip
    with pytest.raises(ValueError, match="placeholders"):
        parse(raw)
    raw["x"]["decoys"][0]["text"] = "A small lesion."  # type: ignore[index]
    with pytest.raises(ValueError, match="term"):
        parse(raw)


def test_imaging_is_sent_as_an_imaging_oru(cohort) -> None:  # type: ignore[no-untyped-def]
    r, d = next((r, d) for r in cohort for d in r.documents if d.kind == "imaging_report")
    segments = encode_imaging(r, d).split("\r")
    obr = next(s for s in segments if s.startswith("OBR|")).split("|")
    assert obr[24] in ("RUS", "CUS") and obr[25] == "F"
    text = [s.split("|") for s in segments if s.startswith("OBX|")]
    assert all(f[2] == "FT" and f[3] == "" for f in text)
    assert segments[0].split("|")[10] == "T"


def test_narration_keeps_a_faithful_rewrite(cohort) -> None:  # type: ignore[no-untyped-def]
    d = next(d for r in cohort for d in r.documents if d.kind == "progress_note")

    def faithful(prompt: str) -> str:
        return "Reviewed today. " + d.text

    out = narrate(d, faithful)
    assert out.text.startswith("Reviewed today.")
    assert out.facts["narration"] == "rewritten, facts checked"


def test_narration_rejects_a_rewrite_that_changes_a_fact(cohort) -> None:  # type: ignore[no-untyped-def]
    d = next(
        d
        for r in cohort
        for d in r.documents
        if d.kind == "progress_note" and NUMBER.search(d.text)
    )
    first = NUMBER.search(d.text)
    assert first is not None

    def careless(prompt: str) -> str:
        return d.text.replace(first.group(0), "999", 1)

    out = narrate(d, careless)
    assert out.text == d.text
    assert "rejected" in out.facts["narration"] and "999" in out.facts["narration"]


def test_missing_facts_notices_a_dropped_finding(cohort) -> None:  # type: ignore[no-untyped-def]
    for d in (d for r in cohort for d in r.documents if d.facts.get("findings")):
        for f in d.facts["findings"]:
            trimmed = "\n".join(x for x in d.text.splitlines() if f["term"] not in x.lower())
            kind = "incidental finding" if f["actionable"] else "decoy"
            assert f"{kind} dropped: {f['finding']}" in missing_facts(d, trimmed)
        assert missing_facts(replace(d), d.text) == []
