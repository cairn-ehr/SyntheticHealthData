"""The messages against the ADRM 2021.1 points decided in issue 25 (docs/cohort.md)."""

from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path

import pytest

from synthetichealthdata.cohort import identifiers as ids
from synthetichealthdata.cohort.export import write_cohort
from synthetichealthdata.cohort.hl7 import (
    encode_episode,
    encode_feed,
    encode_imaging,
    entity,
    organisation,
)
from synthetichealthdata.cohort.hl7_codes import (
    COMMENT_LOINC,
    CONFORMANCE,
    DISPLAY_TEXT,
    REF_SNOMED,
    SYNTHETIC_NOTE,
)
from synthetichealthdata.cohort.hl7_letters import encode_letter, encode_letters
from synthetichealthdata.cohort.simulate import draw_cohort
from synthetichealthdata.cohort.spec import CohortSpec, name_pool
from synthetichealthdata.cohort.translit import to_ascii

SPEC = CohortSpec(seed=2, patients=300, child_share=0.0)


@pytest.fixture(scope="module")
def cohort():  # type: ignore[no-untyped-def]
    return draw_cohort(SPEC)


def _segments(message: str) -> list[list[str]]:
    return [s.split("|") for s in message.split("\r") if s]


def test_names_are_romanised_as_a_message_must_carry_them() -> None:
    assert to_ascii("Nguyễn Đức") == "Nguyen Duc"
    assert to_ascii("Łukasz Škoda Ørsted Çelik") == "Lukasz Skoda Orsted Celik"
    assert to_ascii("Ανδρέας Παπαδόπουλος") == "Andreas Papadopoulos"
    assert to_ascii("Василий Чехов Щукин") == "Vasiliy Chekhov Shchukin"
    assert to_ascii("eGFR ≥ 60 – stable") == "eGFR >= 60 - stable"
    # Every name in the bundled lists has an ASCII form, with nothing left unknown.
    for names in name_pool():
        for name in names:
            roman = to_ascii(name)
            assert roman.isascii() and "?" not in roman and roman.strip(), name


@pytest.mark.parametrize("strict", [False, True])
def test_every_message_is_ascii(cohort, strict: bool) -> None:  # type: ignore[no-untyped-def]
    """HL7au:00048.1: only ASCII 32 to 126, and CR only between segments."""
    text = encode_feed(cohort, strict) + encode_letters(cohort, strict)
    assert all(32 <= ord(ch) <= 126 or ch == "\r" for ch in text)
    # A name that is not ASCII is sent romanised. The bundled lists hold none, so one is given.
    r = next(r for r in cohort if r.episodes)
    r = replace(r, person=replace(r.person, family="Nguyễn", given="Đức", middle=None))
    pid = next(s for s in _segments(encode_episode(r, r.episodes[0])) if s[0] == "PID")
    assert pid[5] == "Nguyen^Duc"


def test_organisations_are_sent_by_hpio_and_identifiers_are_qualified(cohort) -> None:  # type: ignore[no-untyped-def]
    r = next(r for r in cohort if r.episodes)
    e = r.episodes[0]
    msh, _, pv1, orc, obr, *_ = _segments(encode_episode(r, e))
    hpio = ids.hpio_for(r.laboratory)
    assert hpio.startswith("800362") and ids.luhn_valid(hpio) and len(hpio) == 16
    assert ids.hpio_for(r.laboratory) == hpio != ids.hpio_for(r.gp.practice)
    assert msh[3] == f"{r.laboratory}^1.2.36.1.2001.1003.0.{hpio}^ISO" == organisation(r.laboratory)
    assert msh[5] == organisation(r.gp.practice)
    # MSH-21 names the standard; MSH-18 is empty, which means ASCII.
    assert msh[20] == CONFORMANCE and msh[17] == ""
    # The filler number has all four components of an EI (HL7au:000004.1).
    assert orc[3] == obr[3] == entity(f"{e.id}-{e.panels[0].code}", r.laboratory)
    assert len(obr[3].split("^")) == 4
    # An XCN has the assigning authority, the name type and the identifier type.
    for field in (pv1[9], orc[12], obr[16]):
        parts = field.split("^")
        assert parts[0] == r.gp.provider_number
        assert parts[8:13] == ["AUSHICPR", "L", "", "", "UPIN"]


def test_the_compatible_profile_keeps_the_shape_reporttriage_reads(cohort) -> None:  # type: ignore[no-untyped-def]
    r = next(r for r in cohort if r.episodes)
    segments = _segments(encode_episode(r, r.episodes[0]))
    assert sum(s[0] == "NTE" for s in segments) == len(r.episodes[0].panels)
    assert not any(s[0] == "OBX" and s[2] == "FT" for s in segments)
    r, d = next((r, d) for r in cohort for d in r.documents if d.kind == "imaging_report")
    segments = _segments(encode_imaging(r, d))
    assert all(s[2] == "FT" and s[3] == "" for s in segments if s[0] == "OBX")
    assert segments[-1][0] == "NTE"


def test_the_strict_profile_has_no_nte_and_a_display_segment_in_every_group(cohort) -> None:  # type: ignore[no-untyped-def]
    """HL7au:000023 (no NTE) and HL7au:000008 (a display segment, last in its group)."""
    feed = encode_feed(cohort, strict=True)
    assert "\rNTE|" not in feed
    r = next(r for r in cohort if len(r.episodes[0].panels) > 1)
    e = r.episodes[0]
    segments = _segments(encode_episode(r, e, strict=True))
    groups: list[list[list[str]]] = []
    for s in segments:
        if s[0] == "OBR":
            groups.append([])
        elif s[0] == "OBX":
            groups[-1].append(s)
    assert len(groups) == len(e.panels)
    for panel, obx in zip(e.panels, groups, strict=True):
        assert len(obx) == len(panel.results) + 2
        comment, display = obx[-2], obx[-1]
        assert comment[3].startswith(COMMENT_LOINC + "^") and comment[2] == "FT"
        assert SYNTHETIC_NOTE in comment[5]
        assert display[3] == DISPLAY_TEXT and display[2] == "FT"
        lines = display[5].split("\\.br\\")
        assert lines[0] == SYNTHETIC_NOTE and max(map(len, lines)) <= 80
        # The display repeats every result (HL7au:000008.2: no conflict with the atomic data).
        for atomic in obx[:-2]:
            name = atomic[3].split("^")[1]
            value = atomic[5].replace("^", "")
            assert any(name in line and value in line for line in lines), name
        assert [int(s[1]) for s in obx] == list(range(1, len(obx) + 1))
    # An imaging report is its display segment alone.
    r, d = next((r, d) for r in cohort for d in r.documents if d.kind == "imaging_report")
    obx = [s for s in _segments(encode_imaging(r, d, strict=True)) if s[0] == "OBX"]
    assert len(obx) == 1 and obx[0][3] == DISPLAY_TEXT
    assert obx[0][5].startswith(SYNTHETIC_NOTE) and "Conclusion:" in obx[0][5]


def test_the_strict_profile_sends_snomed_document_types_in_letters(cohort) -> None:  # type: ignore[no-untyped-def]
    seen = set()
    for r in cohort:
        for d in r.documents:
            if d.kind in REF_SNOMED:
                obr = next(s for s in _segments(encode_letter(r, d, strict=True)) if s[0] == "OBR")
                code, _, system = obr[4].split("^")
                assert (code, system) == (REF_SNOMED[d.kind][0], "SCT")
                seen.add(d.kind)
    assert seen == set(REF_SNOMED)


def test_the_profile_is_recorded_and_strict_carries_its_notices(tmp_path: Path) -> None:
    records = draw_cohort(CohortSpec(seed=2, patients=40, child_share=0.0))
    spec = CohortSpec(seed=2, patients=40, child_share=0.0)
    plain = write_cohort(records, spec, tmp_path / "a", hl7_profile="compatible")
    # Strict is the default (the maintainer's decision of 2026-12-01, issue 25).
    strict = write_cohort(records, spec, tmp_path / "b")
    assert plain["hl7_profile"] == "compatible" and strict["hl7_profile"] == "strict"
    assert not any("SNOMED" in n for n in plain["notices"] + plain["cautions"])
    assert any("SNOMED CT" in n for n in strict["notices"])
    # Both sources of the name lists are credited, in either profile.
    for manifest in (plain, strict):
        assert any("Popular Baby Names" in n and "Census" in n for n in manifest["notices"])
    # The caution says on what condition the codes may be shared: the data is synthetic.
    caution = next(c for c in strict["cautions"] if "SNOMED CT-AU" in c)
    assert "synthetic" in caution and "not been decided" not in caution
    assert plain["content_digest"] != strict["content_digest"]
    assert json.loads((tmp_path / "b" / "manifest.json").read_text())["hl7_profile"] == "strict"
    assert (tmp_path / "b" / "feed.hl7").read_bytes().isascii()
    with pytest.raises(ValueError, match="hl7_profile"):
        write_cohort(
            records,
            CohortSpec(seed=2, patients=40, child_share=0.0),
            tmp_path / "c",
            hl7_profile="x",
        )


def test_the_command_line_writes_the_strict_profile_unless_told_otherwise(tmp_path: Path) -> None:
    from synthetichealthdata.cohort.__main__ import main

    assert main([str(tmp_path / "a"), "--patients", "5"]) == 0
    assert json.loads((tmp_path / "a" / "manifest.json").read_text())["hl7_profile"] == "strict"
    assert main([str(tmp_path / "b"), "--patients", "5", "--hl7-profile", "compatible"]) == 0
    assert json.loads((tmp_path / "b" / "manifest.json").read_text())["hl7_profile"] == "compatible"


@pytest.mark.parametrize("strict", [False, True])
def test_a_letter_names_its_recipient_when_another_gp_referred(cohort, strict: bool) -> None:  # type: ignore[no-untyped-def]
    """A clinic answers the doctor who referred, who may be another GP of the practice than
    the patient's own: the message is for that GP (PRD IR, OBR-16, PV1-9)."""
    record, letter = next(
        (r, d) for r in cohort for d in r.documents if d.kind == "specialist_letter"
    )
    other = replace(record.gp, given="Other", family="Doctor", provider_number="2222222A")
    segments = _segments(encode_letter(record, replace(letter, recipient=other), strict))
    prd = next(s for s in segments if s[0] == "PRD" and s[1].startswith("IR^"))
    obr = next(s for s in segments if s[0] == "OBR")
    pv1 = next(s for s in segments if s[0] == "PV1")
    for field in (prd[2] + prd[7], obr[16], pv1[9]):
        assert other.provider_number in field
        assert record.gp.provider_number not in field


def test_a_letter_to_a_gp_of_another_practice_is_refused(cohort) -> None:  # type: ignore[no-untyped-def]
    """The GP who referred is of the patient's practice: a letter addressed elsewhere is a bug of
    whoever wrote it, not a message to send."""
    record, letter = next(
        (r, d) for r in cohort for d in r.documents if d.kind == "specialist_letter"
    )
    other = replace(record.gp, practice="Another Practice", provider_number="2222222A")
    with pytest.raises(ValueError, match="practice"):
        encode_letter(record, replace(letter, recipient=other))
