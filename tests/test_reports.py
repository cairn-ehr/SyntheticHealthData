"""Plain films, CT, skin histology and urine cultures (issue 27)."""

from __future__ import annotations

from collections import Counter
from datetime import date, timedelta

import pytest

from synthetichealthdata.cohort.hl7 import encode_imaging
from synthetichealthdata.cohort.hl7_codes import IMAGING_SERVICES, NARRATIVE_KINDS
from synthetichealthdata.cohort.model import Document, PatientRecord
from synthetichealthdata.cohort.narrate import missing_facts
from synthetichealthdata.cohort.simulate import draw_cohort
from synthetichealthdata.cohort.spec import CohortSpec, parameters

SPEC = CohortSpec(seed=2, patients=3000, child_share=0.0)
SECTIONS = {
    "Chest X-ray": "RAD",
    "X-ray left knee": "RAD",
    "X-ray right knee": "RAD",
    "CT lumbar spine": "CT",
    "Histopathology: skin excision": "SP",
    "Urine microscopy and culture": "MB",
}


@pytest.fixture(scope="module")
def cohort() -> list[PatientRecord]:
    return draw_cohort(SPEC)


def _reports(cohort: list[PatientRecord]) -> list[tuple[PatientRecord, Document]]:
    return [(r, d) for r in cohort for d in r.documents if d.title in SECTIONS]


def test_every_new_report_is_in_the_cohort_and_follows_its_condition(cohort) -> None:  # type: ignore[no-untyped-def]
    seen = Counter(d.title for _, d in _reports(cohort))
    assert set(seen) == set(SECTIONS) and all(n > 15 for n in seen.values())
    ids = [d.id for r in cohort for d in r.documents]
    assert len(ids) == len(set(ids))
    for r, d in _reports(cohort):
        assert d.kind in NARRATIVE_KINDS and d.recipient == r.gp
        assert d.facts["section"] == SECTIONS[d.title]
        assert d.facts["procedure"] in IMAGING_SERVICES
        assert d.written.date() <= (r.person.death_date or SPEC.as_of)
        if d.title.startswith("X-ray"):
            assert r.has("osteoarthritis") and d.facts["side"] in d.title
        if d.title == "CT lumbar spine":
            assert r.has("chronic_back_pain")
        if d.title == "Chest X-ray" and d.facts["indication"] != "pneumonia follow-up":
            assert r.has("copd") and "hyperinflated" in d.text
        if d.kind == "pathology_report":
            # The laboratory the patient uses reports it, a few days after collection.
            assert d.author.practice == r.laboratory
            collected = date.fromisoformat(d.facts["collected"])
            assert timedelta(days=2) <= d.written.date() - collected <= timedelta(days=9)
    # Documents stay in the order they were written.
    for r in cohort:
        assert [d.written for d in r.documents] == sorted(d.written for d in r.documents)


def test_the_chest_xray_a_discharge_summary_asks_for_is_done(cohort) -> None:  # type: ignore[no-untyped-def]
    followed = admitted = 0
    for r in cohort:
        for a in r.admissions:
            if a.reason != "pneumonia" or a.discharged >= SPEC.as_of - timedelta(days=60):
                continue
            if r.person.death_date is not None:
                continue
            admitted += 1
            summary = next(d for d in r.documents if d.kind == "discharge_summary")
            assert "repeat chest X-ray in 6 weeks" in summary.text
            films = [
                d
                for d in r.documents
                if d.title == "Chest X-ray" and d.facts["indication"] == "pneumonia follow-up"
            ]
            for film in films:
                followed += 1
                gap = (film.written.date() - a.discharged).days
                assert 38 <= gap <= 56
                side = "left" if "left" in summary.facts["admission"]["diagnosis"] else "right"
                assert f"{side} lower" in film.text or "side of the recent pneumonia" in film.text
    assert admitted > 15
    share = parameters()["reports"]["chest_xray_after_pneumonia"]
    assert followed / admitted == pytest.approx(share, abs=0.25)


def test_cultures_and_histology_carry_the_hard_cases(cohort) -> None:  # type: ignore[no-untyped-def]
    # Not the urine sent at a new diagnosis of kidney disease, which never grows anything
    # (kidney_notes.py).
    cultures = [
        d
        for _, d in _reports(cohort)
        if d.facts["procedure"] == "URINEMCS" and "New diagnosis of chronic kidney" not in d.text
    ]
    outcomes = Counter(d.facts["outcome"] for d in cultures)
    weights = {o["key"]: o["weight"] for o in parameters()["reports"]["urine_culture"]["results"]}
    assert set(outcomes) == set(weights)
    total = sum(weights.values())
    for key, weight in weights.items():
        assert outcomes[key] / len(cultures) == pytest.approx(weight / total, abs=0.05), key
    for d in cultures:
        organism = d.facts["organism"]
        assert (d.facts["incidental"] is not None) == bool(organism)
        if organism:
            assert f"Culture: {organism}" in d.text and "Leucocytes" in d.text
            assert d.facts["susceptible"] and not set(d.facts["susceptible"]) & set(
                d.facts["resistant"]
            )
            for drug in d.facts["resistant"]:
                assert drug in d.text.split("Resistant: ")[1]
        if d.facts["outcome"] == "no_growth":
            assert d.facts["findings"] == [] and "Culture: No growth." in d.text
        if d.facts["outcome"] == "mixed_growth":
            assert d.facts["findings"][0]["decoy"] and "contamination" in d.text
    # More cultures in women than in men.
    by_sex = Counter(
        r.person.sex for r, d in _reports(cohort) if d.facts["procedure"] == "URINEMCS"
    )
    assert by_sex["female"] > 2 * by_sex["male"]

    histology = [d for _, d in _reports(cohort) if d.facts["procedure"] == "HISTO"]
    keys = Counter(f["key"] for d in histology for f in d.facts["findings"])
    assert keys["invasive_melanoma"] and keys["incomplete_excision"]
    for d in histology:
        diagnosis = d.text.split("\nDiagnosis:\n")[1]
        planted = {f["key"]: f for f in d.facts["findings"]}
        if "invasive_melanoma" in planted:
            # Never buried, and stated before whether it is out.
            assert planted["invasive_melanoma"]["placement"] == "conclusion"
            assert "Invasive melanoma, Breslow thickness" in diagnosis
            assert diagnosis.index("Invasive melanoma") < diagnosis.index("Completely excised.")
        if "incomplete_excision" in planted:
            assert "carcinoma" in d.facts["clinical_diagnosis"]
            assert "Completely excised." not in diagnosis.split("\n")
            assert "is completely excised" not in d.text
        if "dysplastic_naevus" in planted:
            assert d.facts["clinical_diagnosis"] == "compound naevus"


def test_reports_are_sent_in_the_feed_with_their_section(cohort) -> None:  # type: ignore[no-untyped-def]
    seen = set()
    for r, d in _reports(cohort):
        if d.title in seen:
            continue
        seen.add(d.title)
        for strict in (False, True):
            segments = encode_imaging(r, d, strict).split("\r")
            obr = next(s for s in segments if s.startswith("OBR|")).split("|")
            assert obr[24] == SECTIONS[d.title] and obr[25] == "F"
            assert obr[4].split("^")[0] == d.facts["procedure"] and obr[4].endswith("^L")
            assert all(32 <= ord(ch) <= 126 for s in segments for ch in s)
        # A pathology report comes from the laboratory, by its HPI-O.
        if d.kind == "pathology_report":
            assert segments[0].split("|")[3].startswith(r.laboratory + "^1.2.36.1.2001.1003.0.")
    assert seen == set(SECTIONS)


def test_a_rewrite_that_drops_an_organism_is_rejected(cohort) -> None:  # type: ignore[no-untyped-def]
    d = next(d for _, d in _reports(cohort) if d.facts.get("outcome") == "esbl_escherichia_coli")
    assert missing_facts(d, d.text) == []
    trimmed = d.text.replace("(ESBL)", "").replace("extended-spectrum beta-lactamase", "enzyme")
    assert missing_facts(d, trimmed) == [
        "incidental finding dropped: ESBL-producing Escherichia coli"
    ]


def test_reports_fit_the_patient_they_are_about(cohort) -> None:  # type: ignore[no-untyped-def]
    """Found in review: a film said bone density was normal in osteoporosis, a CT found an
    aortic aneurysm at 29, and a GP's report was dated during a hospital stay."""
    osteopenic = young_ct = 0
    for r, d in _reports(cohort):
        day = d.written.date()
        if d.title.startswith("X-ray"):
            porotic = any(c.concept == "osteoporosis" and c.onset <= day for c in r.conditions)
            assert ("Bone density is normal" in d.text) != porotic or "fracture" in str(
                d.facts["findings"]
            )
            osteopenic += "The bones are osteopenic" in d.text
        if d.title == "CT lumbar spine" and r.person.age_on(day) < 55:
            young_ct += 1
            keys = {f["key"] for f in d.facts["findings"]}
            assert not keys & {"aortic_aneurysm_on_ct", "renal_mass_on_ct"}
        if d.facts["procedure"] == "URINEMCS":
            assert not r.has("haemodialysis")
        if d.facts["procedure"] == "HISTO":
            # The ellipse is wide enough for the lesion it bears.
            width, lesion = (
                int(d.text.split(" x ")[1]),
                int(d.text.split("bearing a ")[1].split(" mm")[0]),
            )
            assert width > lesion
        ordered = date.fromisoformat(d.facts["collected"]) if "collected" in d.facts else day
        follow_up = d.facts.get("indication") == "pneumonia follow-up"
        for a in r.admissions:
            if not follow_up:
                assert not a.admitted <= ordered <= a.discharged + timedelta(days=42), d.id
    assert osteopenic > 5 and young_ct > 5
