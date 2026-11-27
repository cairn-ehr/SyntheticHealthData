from __future__ import annotations

import re
from dataclasses import replace

import pytest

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


def test_incidental_findings_are_in_text_and_facts(cohort) -> None:  # type: ignore[no-untyped-def]
    found = [d for r in cohort for d in r.documents if d.facts.get("incidental")]
    assert found
    for d in found:
        size = d.facts["incidental"]["size_cm"]
        assert f"{size} cm solid" in d.text and "contrast-enhanced CT" in d.text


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


def test_missing_facts_notices_a_dropped_incidental(cohort) -> None:  # type: ignore[no-untyped-def]
    d = next(d for r in cohort for d in r.documents if d.facts.get("incidental"))
    trimmed = "\n".join(line for line in d.text.splitlines() if "lesion" not in line)
    assert any("incidental" in p or "dropped" in p for p in missing_facts(d, trimmed))
    assert missing_facts(replace(d), d.text) == []
