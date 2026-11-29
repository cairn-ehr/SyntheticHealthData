"""What a GP does with a specialist's advice (issue 27), against [advice] in cohort.toml."""

from __future__ import annotations

import pytest

from synthetichealthdata.cohort import simulate
from synthetichealthdata.cohort.model import MedicationEntry, PatientRecord
from synthetichealthdata.cohort.simulate import CohortSpec, draw_patient, min_egfr, parameters

SPEC = CohortSpec(seed=6, patients=2500)
Pair = tuple[PatientRecord, PatientRecord, list[MedicationEntry]]


@pytest.fixture(scope="module")
def pairs() -> list[Pair]:
    """Each patient as drawn, the same patient with no advice followed, and the medicines
    that following it added."""
    followed = [draw_patient(SPEC, i)[0] for i in range(1, SPEC.patients + 1)]
    real = simulate._advised
    simulate._advised = lambda *args, **kwargs: ()  # type: ignore[assignment]
    try:
        plain = [draw_patient(SPEC, i)[0] for i in range(1, SPEC.patients + 1)]
    finally:
        simulate._advised = real
    return [
        (a, b, [m for m in a.medications if m not in b.medications])
        for a, b in zip(followed, plain, strict=True)
    ]


def _letters(record: PatientRecord, specialty: str):  # type: ignore[no-untyped-def]
    return [
        d for d in record.documents if d.kind == "specialist_letter" and d.specialty == specialty
    ]


def test_a_gp_starts_what_the_specialist_advised(pairs: list[Pair]) -> None:
    cfg = parameters()["advice"]
    low, high = cfg["days"]
    started = [(r, m) for r, _, new in pairs for m in new]
    assert len(started) > 25
    by_class = {m.drug_class for _, m in started}
    assert by_class <= set(cfg["endocrinology"]) | set(cfg["nephrology"])
    assert {"glp1_ra", "sglt2_inhibitor"} <= by_class
    for r, m in started:
        # It follows a letter that advised it, two to six weeks later, and is a medicine
        # like any other: a strength or directions, a PBS item, and one entry of its class.
        gaps = [
            (m.started - d.written.date()).days
            for d in r.documents
            if d.kind == "specialist_letter" and d.specialty in ("Endocrinology", "Nephrology")
        ]
        assert any(low <= gap <= high + 3 for gap in gaps), (r.person.id, m.drug, gaps)
        assert m.directions and m.pbs_code and m.stopped is None
        current = [x.drug_class for x in r.medications if x.stopped is None]
        assert current.count(m.drug_class) == 1
        # Never a class the patient had stopped.
        assert not any(x.drug_class == m.drug_class and x.stopped for x in r.medications)
        assert not {"dpp4_inhibitor", "glp1_ra"} <= set(current)
        assert m.started < (r.person.death_date or SPEC.as_of)
    # The nephrologist's suggestion is acted on only where the letter made it.
    for r, _, new in pairs:
        if any(m.drug_class == "sglt2_inhibitor" for m in new) and not _letters(r, "Endocrinology"):
            [letter] = _letters(r, "Nephrology")
            assert any("Suggest an SGLT2 inhibitor" in x for x in letter.facts["recommendations"])
    # Not every letter is acted on.
    endocrine = [r for r, _, _ in pairs if _letters(r, "Endocrinology")]
    acted = [r for r, _, new in pairs if new and _letters(r, "Endocrinology")]
    assert 0.25 < len(acted) / len(endocrine) < cfg["followed"]["Endocrinology"] + 0.1


def test_nothing_before_the_new_medicine_changes(pairs: list[Pair]) -> None:
    """The letter that advised a medicine, and the results it rests on, are the same as if
    the advice had not been followed: only what comes after its first day differs."""
    for with_advice, without, new in pairs:
        if not new:
            assert with_advice == without
            continue
        first = min(m.started for m in new)
        assert [d.id for d in with_advice.documents] == [d.id for d in without.documents]
        assert len(with_advice.episodes) == len(without.episodes)
        for a, b in zip(with_advice.episodes, without.episodes, strict=True):
            assert (a.id, a.collected, [p.code for p in a.panels]) == (
                b.id,
                b.collected,
                [p.code for p in b.panels],
            )
            if a.collected.date() < first:
                assert a == b
        for a, b in zip(with_advice.documents, without.documents, strict=True):
            if a.written.date() < first:
                assert a == b


def test_results_and_notes_follow_the_new_medicine(pairs: list[Pair]) -> None:
    lower = higher = listed = 0
    for with_advice, without, new in pairs:
        for m in new:
            if m.drug_class not in ("glp1_ra", "insulin"):
                continue
            for a, b in zip(with_advice.episodes, without.episodes, strict=True):
                if (a.collected.date() - m.started).days < 30:
                    continue
                for pa, pb in zip(a.panels, b.panels, strict=True):
                    for xa, xb in zip(pa.results, pb.results, strict=True):
                        if xa.analyte == "hba1c_ifcc":
                            lower += xa.value < xb.value
                            higher += xa.value > xb.value
        for d in with_advice.documents:
            if d.kind == "progress_note":
                for m in new:
                    if m.started <= d.written.date():
                        listed += 1
                        assert m.line in d.facts["medications"]
    # A GLP-1 receptor agonist or insulin lowers every later HbA1c, unless insulin had
    # nothing left to do.
    assert lower > 10 and higher == 0
    assert listed > 5


def test_no_advised_medicine_is_below_its_egfr_limit(pairs: list[Pair]) -> None:
    for i, (r, _, new) in enumerate(pairs, 1):
        if not new:
            continue
        _, baseline = draw_patient(SPEC, i)
        egfr = baseline.egfr - baseline.egfr_decline * SPEC.history_years
        for m in new:
            assert egfr >= min_egfr(m.drug, m.drug_class), (r.person.id, m.drug)
