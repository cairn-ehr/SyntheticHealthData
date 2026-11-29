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
    assert {"glp1_ra", "sglt2_inhibitor", "acei_arb"} <= by_class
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
        for kept in ("episodes", "documents"):
            before = [
                [x for x in getattr(r, kept) if _day(x) < first] for r in (with_advice, without)
            ]
            assert before[0] == before[1], (with_advice.person.id, kept)
            assert before[0] or kept == "episodes"


def _day(item):  # type: ignore[no-untyped-def]
    """The day of a collection or of a document."""
    return (item.collected if hasattr(item, "collected") else item.written).date()


def test_only_the_check_of_electrolytes_is_added_to_the_collections(pairs: list[Pair]) -> None:
    """A medicine started on advice adds no collection, except an ACE inhibitor or ARB: its
    check of electrolytes, a collection of its own. Every other collection is on the day and
    at the time it would have been, with the same panels."""
    added = 0
    for with_advice, without, new in pairs:
        if len(new) != 1:
            continue  # With two, the second letter may itself differ.
        [m] = new
        times = {e.collected: [p.code for p in e.panels] for e in without.episodes}
        extra = [e for e in with_advice.episodes if e.collected not in times]
        if m.drug_class != "acei_arb":
            assert not extra, with_advice.person.id
        else:
            assert len(extra) <= 1
            for e in extra:
                added += 1
                assert e.reasons == (f"after starting {m.drug}",)
                assert [p.code for p in e.panels] == ["EUC"]
        assert len(with_advice.episodes) == len(without.episodes) + len(extra)
        for e in with_advice.episodes:
            if e not in extra:
                assert times[e.collected] == [p.code for p in e.panels]
    assert added >= 5


def test_results_and_notes_follow_the_new_medicine(pairs: list[Pair]) -> None:
    lower = higher = listed = 0
    for with_advice, without, new in pairs:
        plain = {e.collected: e for e in without.episodes}
        for m in new:
            if m.drug_class not in ("glp1_ra", "insulin") or len(new) != 1:
                continue
            for a in with_advice.episodes:
                if (a.collected.date() - m.started).days < 30:
                    continue
                b = plain[a.collected]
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


def _quoted(letter, name: str) -> float | None:  # type: ignore[no-untyped-def]
    """A result as the letter quotes it: "K 4.4 mmol/L" gives 4.4."""
    for line in letter.facts["investigations"]:
        if line.startswith(name + " "):
            return float(line.split()[1])
    return None


def test_an_ace_inhibitor_or_arb_is_started_where_the_letter_says_to_consider_one(
    pairs: list[Pair],
) -> None:
    """The nephrologist writes "consider an ACE inhibitor or ARB if albuminuric and potassium
    allows". The GP starts one only where the results the letter quotes say both, and checks
    electrolytes one to two weeks after, as after any start."""
    cfg = parameters()["advice"]
    limits = parameters()["monitoring"]["albuminuria_a2"]
    low, high = parameters()["monitoring"]["after_start_days"]
    started = [(r, m) for r, _, new in pairs for m in new if m.drug_class == "acei_arb"]
    assert len(started) >= 5
    for r, m in started:
        [letter] = _letters(r, "Nephrology")
        assert any("Consider an ACE inhibitor or ARB" in x for x in letter.facts["recommendations"])
        potassium, uacr = _quoted(letter, "K"), _quoted(letter, "uACR")
        assert potassium is not None and potassium < cfg["acei_arb_potassium_below"]
        assert uacr is not None and uacr >= limits[r.person.sex]
        # The check after starting it is in the feed, unless the history ends first.
        checks = [
            e
            for e in r.episodes
            if f"after starting {m.drug}" in e.reasons
            and low <= (e.collected.date() - m.started).days <= high + 3
        ]
        ended = (r.person.death_date or SPEC.as_of) - m.started
        assert checks or ended.days <= high + 3, (r.person.id, m.drug)
    # Where the letter says to consider one and the results do not allow it, none is started.
    for r, _, new in pairs:
        for letter in _letters(r, "Nephrology"):
            if not any("Consider an ACE" in x for x in letter.facts["recommendations"]):
                continue
            potassium, uacr = _quoted(letter, "K"), _quoted(letter, "uACR")
            allowed = (
                potassium is not None
                and potassium < cfg["acei_arb_potassium_below"]
                and uacr is not None
                and uacr >= limits[r.person.sex]
            )
            if not allowed:
                assert not any(m.drug_class == "acei_arb" for m in new), r.person.id
