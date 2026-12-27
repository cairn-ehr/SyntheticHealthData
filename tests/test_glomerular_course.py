"""The course of IgA nephropathy found in an adult, up to the diagnosis, and `--glomerular-disease`
(issue 120, step D1). The rulings are of 2026-12-27; see
docs/superpowers/specs/2026-12-27-glomerular-adult-design.md."""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from pathlib import Path

import pytest

from synthetichealthdata.cohort import glomerular
from synthetichealthdata.cohort.__main__ import main
from synthetichealthdata.cohort.equations import kdigo_g
from synthetichealthdata.cohort.medicines import STRENGTH, _strengths
from synthetichealthdata.cohort.model import Episode, PatientRecord, Result
from synthetichealthdata.cohort.physiology import NON_CKD_FLOOR, Baseline
from synthetichealthdata.cohort.rendering import Context, albuminuria_category
from synthetichealthdata.cohort.simulate import draw_patient
from synthetichealthdata.cohort.spec import CohortSpec

SPEC = CohortSpec(seed=1, patients=2400, child_share=0.0, glomerular_disease=1000)
START = SPEC.as_of - timedelta(days=round(SPEC.history_years * 365.25))
Drawn = dict[int, tuple[PatientRecord, Baseline]]
Found = dict[int, tuple[PatientRecord, Baseline, glomerular.Course]]


@pytest.fixture(scope="module")
def everyone() -> Drawn:
    return {i: draw_patient(SPEC, i) for i in range(1, SPEC.patients + 1)}


@pytest.fixture(scope="module")
def found(everyone: Drawn) -> Found:
    return {i: (r, b, b.glomerular) for i, (r, b) in everyone.items() if b.glomerular is not None}


@pytest.fixture(scope="module")
def without(found: Found) -> Drawn:
    """The patients of `found` as they are where nobody has the disease."""
    return {i: draw_patient(replace(SPEC, glomerular_disease=0), i) for i in found}


def _end(record: PatientRecord) -> date:
    return record.person.death_date or SPEC.as_of


def _results(record: PatientRecord, analyte: str) -> list[tuple[Episode, Result]]:
    return [
        (e, r) for e in record.episodes for p in e.panels for r in p.results if r.analyte == analyte
    ]


def _near(count: int, of: int, share: float) -> bool:
    """Whether `count` of `of` is within four standard errors of `share`."""
    return abs(count / of - share) < 4 * (share * (1 - share) / of) ** 0.5


def test_nobody_else_moves(everyone: Drawn) -> None:
    nobody = replace(SPEC, glomerular_disease=0)
    others = [i for i in range(1, 601) if everyone[i][1].glomerular is None]
    assert len(others) > 500
    for i in others:
        assert draw_patient(nobody, i) == everyone[i]


def test_who_is_left_out(found: Found, without: Drawn) -> None:
    assert len(found) > 60
    for i, (r, b, course) in found.items():
        assert not r.admissions and b.diabetes is None
        assert not any(c.concept == "ckd" and c.onset < course.first for c in r.conditions)
        assert not without[i][0].has("ckd") or without[i][0].ckd_stage is None
    remote = replace(SPEC, remote="Aurukun")
    assert not any(draw_patient(remote, i)[1].glomerular for i in range(1, 301))


def test_the_days_follow_each_other(found: Found) -> None:
    for r, _, c in found.values():
        assert START <= c.first < _end(r)
        assert r.person.age_on(c.first) >= 18
        assert c.first <= c.collected < min(c.serology, c.urine, c.ultrasound)
        assert max(c.serology, c.urine, c.ultrasound) < c.results < c.repeat
        assert c.results < c.letters[0] < c.biopsy < c.letters[1] < c.diagnosis
        assert c.diagnosis + timedelta(days=90) <= c.before_third < c.letters[2]
        assert c.diagnosis not in {e.collected.date() for e in r.episodes}


def test_the_serology_is_normal(found: Found) -> None:
    seen = 0
    for r, _, c in found.values():
        reports = [e for e in r.episodes if e.id.endswith("-G001")]
        assert len(reports) == (c.serology < _end(r))
        for e in reports:
            seen += 1
            assert (e.collected.date(), e.issued.date()) == (c.collected, c.serology)
            assert 3 <= (c.serology - c.collected).days <= 7 + 2  # and on to a working day
            assert [p.code for p in e.panels] == ["COMPLEMENT", "ANCA", "GBM"]
            assert {x.flag for p in e.panels for x in p.results} == {"N"}
    assert seen > 50


def test_the_egfr_does_not_drop_on_the_first_day(found: Found, without: Drawn) -> None:
    for i, (r, b, c) in found.items():
        years = (c.first - START).days / 365.25
        usual = b.egfr - b.egfr_decline * years
        was = without[i][1]
        own = was.egfr - was.egfr_decline * years
        assert 30 <= usual <= own + 1e-9
        assert b.egfr - b.egfr_decline * (_end(r) - START).days / 365.25 >= 30 - 1e-9
        assert glomerular.usual(b, c.first).egfr == b.egfr  # one line, before the day and after it
        if any(e.collected.date() < c.first for e, _ in _results(r, "egfr")):
            assert usual >= min(own, NON_CKD_FLOOR) - 1e-9


def test_the_albumin_starts_with_the_disease(found: Found, without: Drawn) -> None:
    for i, (_, b, c) in found.items():
        before, after = (
            glomerular.usual(b, day).chemistry for day in (c.first - timedelta(days=1), c.first)
        )
        own = without[i][1].chemistry
        assert before is not None and after is not None and own is not None
        assert before.uacr == own.uacr
        assert after.uacr == c.uacr >= 30
    first = [
        x.value for r, _, c in found.values() for e, x in _results(r, "uacr")
        if e.collected.date() == c.collected
    ]  # fmt: skip
    assert len(first) > 60 and 60 < sorted(first)[len(first) // 2] < 150  # published: 95


def test_both_conditions_are_dated_at_the_visit(found: Found) -> None:
    told = 0
    for r, b, c in found.values():
        dated = {x.concept: x.onset for x in r.conditions if x.concept in (glomerular.IGA, "ckd")}
        if c.diagnosis >= _end(r):
            assert dated == {} and b.kidney is not None and b.kidney.diagnosed is None
            continue
        told += 1
        assert dated == {glomerular.IGA: c.diagnosis, "ckd": c.diagnosis}
        context = Context(r, c.diagnosis)
        egfr, uacr = context.settled("egfr"), context.settled("uacr")
        assert egfr is not None and uacr is not None and b.kidney is not None
        assert b.kidney.staged(c.diagnosis) == (
            kdigo_g(egfr.value),
            albuminuria_category(uacr.value),
        )
    assert told > 40


def test_acei_or_arb(found: Found) -> None:
    may = started = 0
    for r, _, c in found.values():
        entries = [m for m in r.medications if m.drug_class == "acei_arb"]
        if c.diagnosis >= _end(r):
            assert not any(m.started >= c.first for m in entries)
            continue
        potassium = Context(r, c.diagnosis).results()["potassium"][0].value
        assert c.pressure is not None
        begun = [m for m in entries if m.started == c.diagnosis]
        assert tuple(begun) == tuple(m for m in c.started if m.drug_class == "acei_arb")
        if len(entries) > len(begun) or potassium >= 5.0 or c.pressure[0] < 100:
            assert not begun
            continue
        may += 1
        started += len(begun)
        for m in begun:
            options = [o["form"] for o in _strengths()[m.drug]]
            lowest = min(float(STRENGTH.findall(form)[0][0]) for form in options)
            assert m.form is not None and float(STRENGTH.findall(m.form)[0][0]) == lowest
            assert m.check_after is not None
            if c.diagnosis + timedelta(days=m.check_after + 5) < _end(r):
                assert any(f"after starting {m.drug}" in e.reasons for e in r.episodes)
    assert may > 30 and _near(started, may, 0.86)


def test_an_nsaid_stops_at_the_results(found: Found, without: Drawn) -> None:
    stopped = 0
    for i, (r, _, c) in found.items():
        if c.results >= _end(r):
            assert r.medications == without[i][0].medications
            continue
        assert not any(m.drug_class == "nsaid" for m in r.taking(c.results))
        for m in r.medications:
            if m.drug_class == "nsaid" and m.stopped == c.results:
                stopped += 1
                assert m.reason_stopped == "stopped: suspected glomerular disease"
                assert c.stopped == m.drug
    assert stopped


def test_high_blood_pressure_in_two_thirds(found: Found, without: Drawn) -> None:
    high = 0
    for i, (r, _, _) in found.items():
        raised = r.untreated_bp != without[i][0].untreated_bp
        assert not (raised and r.has("hypertension"))
        high += raised or r.has("hypertension")
    assert _near(high, len(found), 0.65)


def test_the_option_is_checked(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    for refused in ("-1", "1001", "nan"):
        with pytest.raises(SystemExit):
            main([str(tmp_path / "x"), "--patients", "1", f"--glomerular-disease={refused}"])
        assert "from 0 to 1000" in capsys.readouterr().err
        with pytest.raises(ValueError, match="from 0 to 1000"):
            CohortSpec(glomerular_disease=float(refused))
    assert main([str(tmp_path / "y"), "--patients", "2", "--glomerular-disease", "20"]) == 0
    assert '"glomerular_disease": 20.0' in (tmp_path / "y" / "manifest.json").read_text("utf-8")
