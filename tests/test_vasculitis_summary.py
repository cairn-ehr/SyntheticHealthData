"""The discharge summary and the nephrologist's two letters of ANCA-associated vasculitis found in
an adult (issue 120, step D2), after the draft of
docs/superpowers/specs/2026-12-27-glomerular-adult-design.md, ruled on 2026-12-27."""

from __future__ import annotations

import random
from dataclasses import replace
from datetime import timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

from synthetichealthdata.cohort import glomerular, vasculitis
from synthetichealthdata.cohort.discharge import _names
from synthetichealthdata.cohort.equations import kdigo_g
from synthetichealthdata.cohort.export import write_cohort
from synthetichealthdata.cohort.kidney_notes import printed
from synthetichealthdata.cohort.model import Document, PatientRecord
from synthetichealthdata.cohort.simulate import draw_cohort
from synthetichealthdata.cohort.vasculitis_course import MONITORING, REASON
from synthetichealthdata.cohort.vasculitis_summary import letters, summary
from synthetichealthdata.cohort.workdays import working_day
from tests.glomerular_cohort import SPEC, Anca, anca, end_of, results

Have = list[tuple[PatientRecord, vasculitis.Course, Document]]
CONTINUE = "Trimethoprim with sulfamethoxazole to continue."


@pytest.fixture(scope="module")
def ill() -> Anca:
    return anca()


def _summaries(ill: Anca) -> Have:
    """The patients whose stay ended in the history, with its summary."""
    have = []
    for r, _, c in ill.values():
        ours = [
            d
            for d in r.documents
            if d.kind == "discharge_summary"
            and d.facts.get("admission", {}).get("reason") == REASON
        ]
        assert len(ours) == (c.discharged < end_of(r)), r.person.id
        have += [(r, c, d) for d in ours]
    assert len(have) > 40
    return have


def _zone(d: Document) -> ZoneInfo:
    zone = d.written.tzinfo
    assert isinstance(zone, ZoneInfo)
    return zone


def _letters(r: PatientRecord) -> list[Document]:
    return [d for d in r.documents if d.kind == "specialist_letter" and d.specialty == "Nephrology"]


def test_the_summary_is_written_on_the_day_of_discharge(ill: Anca) -> None:
    for r, c, d in _summaries(ill):
        assert d.written.date() == c.discharged and d.specialty == "Nephrology"
        about = d.facts["admission"]
        assert about["admitted"] == c.admitted.isoformat()
        assert about["discharged"] == c.discharged.isoformat()
        assert about["length_of_stay_days"] == (c.discharged - c.admitted).days
        assert f"Length of stay: {about['length_of_stay_days']} days" in d.text
        assert f"crescents in {c.crescents} of {c.glomeruli} glomeruli" in d.text
        assert f"rituximab 1 g on {c.rituximab:%d/%m/%Y}" in d.text
        # The second dose is given as an outpatient: two weeks on, on a working day.
        second = working_day(c.rituximab + timedelta(days=14))
        assert f"Rituximab: second dose {second:%d/%m/%Y}, day unit" in d.text
        assert c.discharged < second and second.weekday() < 6
        assert f"{c.weeks} weeks" in d.text and f"about {c.weight_loss} kg" in d.text
        # Numbered by the admission's place among the record's, as the others' summaries are.
        assert d.id == f"{r.person.id}-DS-{[a.reason for a in r.admissions].index(REASON) + 1}"


def test_its_creatinines_agree_with_the_results(ill: Anca) -> None:
    for r, c, d in _summaries(ill):
        highest, out = d.facts["hospital_results"]["creatinine_umol_l"]
        (first,) = [x for e, x in results(r, "creatinine") if e.collected.date() == c.collected]
        assert highest >= round(first.value) and out < highest
        assert f"creatinine of {printed(first)} umol/L" in d.text
        assert f"Creatinine {highest} umol/L at its highest, {out} at discharge" in d.text
        assert out == round(c.leaves_with)
        measured = [o.value for o in r.observations if o.document_id == d.id]
        assert measured == [highest, out]
        later = [x for e, x in results(r, "creatinine") if e.collected.date() > c.discharged]
        assert not later or later[0].value < highest


def test_its_medicines_are_the_record_s(ill: Anca) -> None:
    cfg = glomerular.parameters()["anca"]
    for r, c, d in _summaries(ill):
        taken = r.taking(c.discharged)
        new = {m.drug for m in taken if m.started == c.discharged and m.drug in cfg["medicines"]}
        assert {"prednisolone", "rituximab", "calcium + colecalciferol"} <= new
        assert d.facts["medications"] == [m.line + " [NEW]" * (m.drug in new) for m in taken]
        assert all(f" - {line}" in d.text for line in d.facts["medications"])
        changes = {(x["drug"], x["change"]) for x in d.facts["medication_changes"]}
        stopped = {m.drug: m.drug_class for m in r.medications if m.stopped == c.admitted}
        assert {drug for drug, _ in changes} == new | set(c.stopped)
        for drug, change in changes:
            ceased = stopped.get(drug) in cfg["ceased"]
            assert change == ("started" if drug in new else "ceased" if ceased else "withheld")
            word = {"started": "NEW", "ceased": "CEASED", "withheld": "WITHHELD"}[change]
            assert f" - {word}: {drug}" in d.text
        assert not any(m.drug_class in (*cfg["withheld"], *cfg["ceased"]) for m in taken)


def test_no_sulfamethoxazole_in_the_summary_without_it_on_the_list(ill: Anca) -> None:
    without = 0
    for r, c, d in _summaries(ill):
        listed = any("sulfamethoxazole" in m.drug for m in r.taking(c.discharged))
        without += not listed
        assert ("sulfamethoxazole" in d.text) == listed, d.id
    assert without >= 1
    # Few are without it (an allergy to sulfonamides, an eGFR under 15), so also by hand: the same
    # patient without it on the list has a summary that does not speak of it.
    r, c, d = next(x for x in _summaries(ill) if "sulfamethoxazole" in x[2].text)
    kept = tuple(m for m in r.medications if "sulfamethoxazole" not in m.drug)
    bare = summary(replace(r, medications=kept), c, random.Random(1), _zone(d))
    assert "sulfamethoxazole" not in bare.text
    assert len(bare.facts["medications"]) == len(d.facts["medications"]) - 1


def test_the_diagnosis_names_the_antibody_of_the_report(ill: Anca) -> None:
    names = {
        "anti_mpo": ("microscopic polyangiitis, anti-MPO positive", "Anti-MPO"),
        "anti_pr3": ("granulomatosis with polyangiitis, anti-PR3 positive", "Anti-PR3"),
    }
    for r, c, d in _summaries(ill):
        disease, antibody = names[c.antibody]
        diagnosis = f"ANCA-associated vasculitis ({disease}) with kidney involvement"
        assert d.facts["admission"]["diagnosis"] == diagnosis
        assert f"Principal diagnosis: {diagnosis}" in d.text
        (raised,) = [x for e, x in results(r, c.antibody) if e.id.endswith("-G001")]
        assert f"{antibody} {printed(raised)} IU/mL" in d.text and raised.flag == "H"
        assert "anti-GBM negative" in d.text
        crp, haemoglobin = (
            next(printed(x) for e, x in results(r, k) if e.collected.date() == c.collected)
            for k in ("crp", "haemoglobin")
        )
        on = f"on the GP's tests of {c.collected:%d/%m/%Y}"
        assert f"CRP {crp} mg/L and haemoglobin {haemoglobin} g/L {on}" in d.text


def test_the_actions_for_the_gp(ill: Anca) -> None:
    buried = total = 0
    for _, _, d in _summaries(ill):
        actions = d.facts["gp_actions"]
        assert [x["key"] for x in actions] == ["repeat_bloods", "no_live_vaccines", "avoid_nsaids"]
        assert actions[0]["within_days"] == 14
        course, follow_up = d.text.split("Follow-up:")[0], d.text.split("Follow-up:")[1]
        for x in actions:
            total += 1
            buried += x["placement"] == "course_only"
            assert (x["action"] in course) == (x["placement"] == "course_only")
            assert (x["action"] in follow_up) == (x["placement"] == "follow_up")
            assert x["term"].lower() in x["action"].lower()
        assert "Renal clinic in 6 weeks." in follow_up
    assert 0 < buried < total


def test_the_letters_are_from_one_nephrologist(ill: Anca) -> None:
    two = 0
    for r, _, c in ill.values():
        ours = _letters(r)
        assert [d.written.date() for d in ours] == [day for day in c.letters if day < end_of(r)]
        assert len({d.author for d in ours}) <= 1
        assert all(d.facts["reason"] == "ANCA-associated vasculitis" for d in ours)
        assert all("I reviewed" in d.text for d in ours)
        numbers = [
            int(d.id.rsplit("-", 1)[1]) for d in r.documents if d.kind == "specialist_letter"
        ]
        # After the others', whose numbers are given first; a letter left out leaves a gap.
        mine = [int(d.id.rsplit("-", 1)[1]) for d in ours]
        assert len(set(numbers)) == len(numbers)
        assert all(n > max(set(numbers) - set(mine), default=0) for n in mine)
        two += len(ours) == 2
    assert two > 40


def test_no_letter_gives_advice_that_advice_py_reads(ill: Anca) -> None:
    for r, _, _ in ill.values():
        for d in _letters(r):
            assert "Consider an ACE inhibitor or ARB" not in d.text
            assert "Suggest an SGLT2 inhibitor" not in d.text


def test_the_first_letter_says_what_came_back(ill: Anca) -> None:
    back = stay_off = 0
    for r, _, c in ill.values():
        ours = _letters(r)
        if not ours:
            continue
        d, cfg = ours[0], glomerular.parameters()["anca"]
        advice = d.facts["recommendations"]
        restarted = next((x for x in advice if x.startswith("Restarted today: ")), None)
        refused = next((x for x in advice if x.startswith("Not restarted: ")), None)
        assert (restarted is not None) == bool(c.back)
        for drug in c.back:
            assert restarted is not None and drug in restarted
            assert any(m.drug == drug and m.started == c.letters[0] for m in r.medications)
        held = {
            m.drug
            for m in r.medications
            if m.stopped == c.admitted and m.drug_class in cfg["withheld"]
        }
        assert (refused is not None) == bool(held - set(c.back))
        for drug in held - set(c.back):
            assert refused is not None and drug in refused
        back += bool(c.back)
        stay_off += refused is not None
        (egfr, taken) = [
            (x, e) for e, x in results(r, "egfr") if e.collected.date() <= c.letters[0]
        ][-1]
        assert f"eGFR {printed(egfr)} on {taken.collected:%d/%m/%Y}" in d.facts["impression"]
        creatinine = [x for e, x in results(r, "creatinine") if e.collected.date() <= c.letters[0]]
        assert f"Creatinine {printed(creatinine[-1])} umol/L, eGFR" in d.facts["impression"]
    assert back > 10 and stay_off >= 1
    # Few stay off, so also by hand: the same letter for a course in which nothing came back.
    r, c = next((r, c) for r, _, c in ill.values() if c.back and _letters(r))
    d = _letters(r)[0]
    (again, *_) = letters(r, replace(c, back=()), 0.5, _zone(d), end_of(r), 1)
    assert f"Not restarted: {_names(list(c.back))}, stopped." in again.facts["recommendations"]
    assert not any(x.startswith("Restarted") for x in again.facts["recommendations"])


def test_the_second_letter_states_the_stage_on_record(ill: Anca) -> None:
    staged = clear = 0
    for r, _, c in ill.values():
        ours = _letters(r)
        if len(ours) < 2:
            continue
        impression = ours[1].facts["impression"]
        egfr, taken = [(x, e) for e, x in results(r, "egfr") if e.collected.date() <= c.letters[1]][
            -1
        ]
        assert f"eGFR {printed(egfr)} on {taken.collected:%d/%m/%Y}" in impression
        assert ("CKD" in impression) == r.has("ckd") == (c.stage is not None)
        if c.stage is not None:
            staged += 1
            assert f"CKD {kdigo_g(egfr.value)} A" in impression
        else:
            clear += 1
        last = next(
            m.stopped or m.planned_end
            for m in r.medications
            if m.drug == "prednisolone" and m.started == c.discharged
        )
        assert last is not None
        assert f"Prednisolone 5 mg daily until {last:%d/%m/%Y}." in ours[1].facts["recommendations"]
        covered = any("sulfamethoxazole" in m.drug for m in r.taking(c.letters[1]))
        assert (CONTINUE in ours[1].facts["recommendations"]) == covered
    assert staged > 20 and clear > 5
    # Few are without the prophylaxis, so also by hand: the same letter with it off the list.
    r, c = next((r, c) for r, _, c in ill.values() if len(_letters(r)) == 2)
    kept = tuple(m for m in r.medications if "sulfamethoxazole" not in m.drug)
    zone = _zone(_letters(r)[1])
    (_, bare) = letters(replace(r, medications=kept), c, 0.5, zone, end_of(r), 1)
    assert CONTINUE not in bare.facts["recommendations"]


def test_a_letter_quotes_only_results_that_are_out(ill: Anca) -> None:
    """Each of the course's own tests collected by the day of a letter was issued before the
    letter was written: a laboratory takes up to 30 hours."""
    quoted = 0
    for r, _, _ in ill.values():
        for d in _letters(r):
            ours = [
                e for e in r.episodes
                if MONITORING in e.reasons and e.collected.date() <= d.written.date()
            ]  # fmt: skip
            assert all(e.issued < d.written for e in ours), d.id
            quoted += bool(ours)
    assert quoted > 80


def test_the_feed_is_written_in_both_profiles_with_noise(tmp_path: Path) -> None:
    """With every identity error there is, in both profiles: the antibodies are in the feed, and
    the summary and the letters are written."""
    spec = replace(SPEC, patients=300, identity_noise=1.0)
    records = draw_cohort(spec)
    for profile in ("strict", "compatible"):
        out = tmp_path / profile
        write_cohort(records, spec, out, letters_hl7=True, hl7_profile=profile)
        feed = (out / "feed.hl7").read_text()
        assert "6969-0" in feed and "49774-3" in feed
        assert "ANCA-associated vasculitis" in (out / "letters.hl7").read_text()
