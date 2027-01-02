from __future__ import annotations

import itertools
import math
from datetime import date, timedelta

import pytest

from synthetichealthdata.cohort.equations import creatinine_for
from synthetichealthdata.cohort.model import CEASED, WITHHELD, Admission, Document, PatientRecord
from synthetichealthdata.cohort.narrate import missing_facts
from synthetichealthdata.cohort.physiology import Baseline, _after_kidney_injury
from synthetichealthdata.cohort.simulate import draw_cohort, draw_patient
from synthetichealthdata.cohort.spec import CohortSpec, parameters


@pytest.fixture(scope="module")
def cohort() -> list[PatientRecord]:
    return draw_cohort(CohortSpec(seed=1, patients=700, child_share=0.0))


def _summaries(cohort: list[PatientRecord]) -> list[tuple[PatientRecord, Document]]:
    """Those that discharge.py writes: not of an atrial fibrillation that brought the patient to
    hospital, nor with one found during the stay (test_fibrillation_summaries.py)."""
    return [
        (r, d)
        for r in cohort
        for d in r.documents
        if d.kind == "discharge_summary" and "new_condition" not in d.facts
    ]


def _stay(r: PatientRecord, d: Document) -> Admission:
    """The admission that the summary is of."""
    return next(
        a for a in r.admissions if a.admitted.isoformat() == d.facts["admission"]["admitted"]
    )


def _section(text: str, heading: str, until: str) -> str:
    return text.split(f"\n{heading}\n")[1].split(f"\n{until}")[0]


def test_every_admission_has_its_summary(cohort: list[PatientRecord]) -> None:
    summaries = _summaries(cohort)
    assert {d.facts["admission"]["reason"] for _, d in summaries} == set(
        ("heart_failure", "acute_kidney_injury", "pneumonia")
    )
    for r in cohort:
        kinds = [
            d for d in r.documents if d.kind == "discharge_summary" and "emergency" not in d.facts
        ]
        # One, and another at the most that an atrial fibrillation found in hospital brings.
        assert len(r.admissions) <= 1 + any("new_condition" in d.facts for d in kinds)
        assert len(kinds) == len(r.admissions)
        for a, d in zip(r.admissions, kinds, strict=True):
            assert d.written.date() == a.discharged
            assert d.facts["admission"]["admitted"] == a.admitted.isoformat()
            assert d.recipient == r.gp


def test_admissions_happen_to_the_eligible(cohort: list[PatientRecord]) -> None:
    cfg = parameters()["admissions"]
    for r in cohort:
        for a in r.admissions:
            age = r.person.age_on(a.admitted)
            if a.reason == "heart_failure":
                assert r.has("heart_failure")
            if a.reason == "acute_kidney_injury":
                assert not r.has("haemodialysis")
            if a.reason == "pneumonia":
                assert age >= cfg["pneumonia"]["min_age"] - 3  # eligible at the history's start


def test_the_summary_and_the_record_agree_on_medicines(cohort: list[PatientRecord]) -> None:
    for r, d in _summaries(cohort):
        a = _stay(r, d)
        discharge_list = _section(d.text, "Medications on discharge:", "Medication changes:")
        for m in r.medications:
            if m.drug_class in a.withheld and m.stopped == a.admitted:
                assert not m.active_on(a.discharged)
                assert m.drug not in discharge_list
                # An NSAID is stopped for good; the rest are to be recommenced.
                word = "CEASED" if m.drug_class == "nsaid" else "WITHHELD"
                assert f"{word}: {m.drug}" in d.text
                assert (m.reason_stopped == CEASED) == (m.drug_class == "nsaid")
            if m.drug_class in a.started and m.started == a.discharged:
                assert f"{m.drug}" in discharge_list and "[NEW]" in discharge_list
        for m in r.taking(a.discharged):
            assert m.drug in discharge_list
        changes = {(c["drug"], c["change"]) for c in d.facts["medication_changes"]}
        assert len(changes) == len(a.started) + len(a.withheld)


def test_the_gp_checks_electrolytes_after_discharge(cohort: list[PatientRecord]) -> None:
    low, high = parameters()["admissions"]["discharge_euc_days"]
    checked = 0
    for r in cohort:
        for a in r.admissions:
            after = [e for e in r.episodes if "after hospital discharge" in e.reasons]
            if after:
                checked += 1
                gap = (after[0].collected.date() - a.discharged).days
                assert low <= gap <= high + 3  # moved on from a Sunday or holiday
                assert any(p.code == "EUC" for p in after[0].panels)
    assert checked


def test_buried_actions_are_only_in_the_clinical_course(large: list[PatientRecord]) -> None:
    placements = {"course_only": 0, "follow_up": 0}
    for _, d in _summaries(large):
        course = _section(d.text, "Clinical course:", "Investigations:")
        follow_up = d.text.split("\nFollow-up:\n")[1]
        for x in d.facts["gp_actions"]:
            placements[x["placement"]] += 1
            if x["placement"] == "course_only":
                assert x["action"] in course and x["action"] not in follow_up
            else:
                assert x["action"] in follow_up and x["action"] not in course
        assert "GP review within 1 week of discharge" in follow_up
    counted = sum(placements.values())
    share = placements["course_only"] / counted
    # Within three standard errors of the share drawn from. The large cohort is counted,
    # with some hundreds of actions: among a few dozen, three standard errors are 0.24.
    assert counted > 200
    buried = parameters()["admissions"]["buried_share"]
    assert abs(share - buried) < 3 * math.sqrt(buried * (1 - buried) / counted)


def test_withheld_medicines_are_to_be_recommenced(cohort: list[PatientRecord]) -> None:
    found = 0
    for r, d in _summaries(cohort):
        if set(_stay(r, d).withheld) - {"nsaid"}:
            found += 1
            keys = {x["key"] for x in d.facts["gp_actions"]}
            assert {"repeat_euc", "recommence_withheld"} <= keys
        if "nsaid" in _stay(r, d).withheld:
            assert "avoid_nsaids" in {x["key"] for x in d.facts["gp_actions"]}
            assert "NSAIDs should be avoided" in d.text
    assert found


def test_narration_check_notices_a_dropped_gp_action(cohort: list[PatientRecord]) -> None:
    _, d = _summaries(cohort)[0]
    assert missing_facts(d, d.text) == []
    for x in d.facts["gp_actions"]:
        trimmed = d.text.replace(x["action"], "")
        assert f"GP action dropped: {x['key']}" in missing_facts(d, trimmed)


def test_admissions_stay_inside_the_history(cohort: list[PatientRecord]) -> None:
    spec = CohortSpec(seed=1, patients=700, child_share=0.0)
    for r in cohort:
        for a in r.admissions:
            assert a.admitted < a.discharged < spec.as_of
            assert a.discharged >= date(2023, 1, 1)


def test_a_class_is_never_taken_twice_at_once() -> None:
    """An admission that starts a class the record would have started later brings that start
    forward instead of adding a second entry, and a replaced medicine stops the day its
    replacement starts."""
    for r in draw_cohort(CohortSpec(seed=2, patients=600, child_share=0.0)):
        by_class: dict[str, list] = {}  # type: ignore[type-arg]
        for m in r.medications:
            by_class.setdefault(m.drug_class, []).append(m)
        for entries in by_class.values():
            entries.sort(key=lambda m: m.started)
            for earlier, later in itertools.pairwise(entries):
                assert earlier.stopped is not None and earlier.stopped <= later.started, (
                    r.person.id,
                    earlier,
                    later,
                )


LARGE = CohortSpec(seed=4, patients=5000, child_share=0.0)


@pytest.fixture(scope="module")
def large() -> list[PatientRecord]:
    """A cohort large enough to hold a hundred acute kidney injuries."""
    return draw_cohort(LARGE)


@pytest.fixture(scope="module")
def injured(large: list[PatientRecord]) -> list[PatientRecord]:
    """Its patients with an acute kidney injury."""
    return [r for r in large if any(a.reason == "acute_kidney_injury" for a in r.admissions)]


def _creatinine(record: PatientRecord) -> list[tuple[date, float]]:
    return [
        (e.collected.date(), x.value)
        for e in record.episodes
        for p in e.panels
        for x in p.results
        if x.analyte == "creatinine"
    ]


def _own_creatinine(record: PatientRecord, baseline: Baseline, day: date) -> float:
    """The creatinine the patient's own kidney function gives on `day`: the eGFR declining
    from its baseline (`physiology.measure`), with no injury, medicine or variation."""
    start = LARGE.as_of - timedelta(days=round(LARGE.history_years * 365.25))
    egfr = max(5.0, baseline.egfr - baseline.egfr_decline * (day - start).days / 365.25)
    return creatinine_for(egfr, record.person.age_on(day), record.person.sex)


def test_the_gp_sees_a_kidney_injury_recover(injured: list[PatientRecord]) -> None:
    """Issue 27: creatinine was back at baseline at the check a week after discharge. Now
    it starts from the level the summary gives at discharge and settles over weeks."""
    assert len(injured) > 40
    early, late = [], []
    for r in injured:
        [a] = r.admissions
        assert a.reason == "acute_kidney_injury" and a.creatinine_factors is not None
        peak, out = a.creatinine_factors
        cfg = parameters()["admissions"]["acute_kidney_injury"]
        assert cfg["peak_creatinine"][0] <= peak <= cfg["peak_creatinine"][1]
        assert cfg["discharge_creatinine"][0] <= out <= cfg["discharge_creatinine"][1]
        summary = next(d for d in r.documents if d.kind == "discharge_summary")
        stated_peak, stated_out = summary.facts["hospital_results"]["creatinine_umol_l"]
        baseline = summary.facts["hospital_results"]["baseline_creatinine_umol_l"]
        assert stated_peak == round(baseline * peak) and stated_out == round(baseline * out)
        before = [(day, v) for day, v in _creatinine(r) if day < a.admitted]
        if not before:
            continue
        usual = sum(v for _, v in before) / len(before)
        _, baseline = draw_patient(LARGE, int(r.person.id.removeprefix("SHD")))
        own = sum(_own_creatinine(r, baseline, day) for day, _ in before) / len(before)
        for day, value in _creatinine(r):
            since = (day - a.discharged).days
            if 0 <= since <= 10:
                early.append(value / usual)
            elif since > 90:
                # Against what the patient's own kidney function has come to by then: these
                # results are a year and a half after the earlier ones on average, and
                # kidney disease progresses (by 9% to 16% in creatinine, by seed).
                late.append(value / usual / (_own_creatinine(r, baseline, day) / own))
    assert len(early) > 20
    # A week on, about half of the excess at discharge (20-50%) is left.
    assert 1.10 < sum(early) / len(early) < 1.30
    # Months later nothing of the injury is left in the creatinine: not in what multiplies
    # it, and not in the results. Measured 0.99 to 1.00 on seeds 4 to 6 (2026-12-02), with a
    # standard error of 0.003; a tenth of the excess at discharge left for good would show.
    assert all(
        _after_kidney_injury(r, r.admissions[0].discharged + timedelta(days=90)) < 1.001
        for r in injured
    )
    assert len(late) > 200
    assert 0.97 < sum(late) / len(late) < 1.03


def test_the_gp_sees_the_creatinine_of_a_decompensation_settle(large: list[PatientRecord]) -> None:
    """Issue 27: a decompensation of heart failure left no trace in the GP's results. The
    summary gives a creatinine a little above the patient's usual on admission and at
    discharge, after diuresis; the GP's results now start from the second and settle."""
    cfg = parameters()["admissions"]["heart_failure"]
    early, late, seen = [], [], 0
    for r in large:
        for a in r.admissions:
            if a.reason != "heart_failure" or r.has("haemodialysis"):
                continue
            seen += 1
            assert a.creatinine_factors is not None
            arrived, left = a.creatinine_factors
            assert cfg["admission_creatinine"][0] <= arrived <= cfg["admission_creatinine"][1]
            assert cfg["discharge_creatinine"][0] <= left <= cfg["discharge_creatinine"][1]
            summary = next(d for d in r.documents if d.kind == "discharge_summary")
            stated = summary.facts["hospital_results"]["creatinine_umol_l"]
            before = [v for day, v in _creatinine(r) if day < a.admitted]
            if not before:
                continue
            # The summary's figures are those multiples of the GP's last result before it.
            assert stated == [round(round(before[-1]) * arrived), round(round(before[-1]) * left)]
            for day, value in _creatinine(r):
                since = (day - a.discharged).days
                if 0 <= since <= 10:
                    # What is left of the excess at discharge on that day, and no more.
                    early.append((value / before[-1], 1 + (left - 1) * 2.718 ** (-since / 10)))
                elif since > 90:
                    late.append(value / before[-1])
    assert seen > 15 and len(early) > 10
    found = sum(v for v, _ in early) / len(early)
    expected = sum(e for _, e in early) / len(early)
    assert expected > 1.03
    # Within the variation of a creatinine, and of the medicine started at discharge. The
    # bound is half of the effect itself: with no effect the two differ by about 0.05, and
    # a bound of 0.05 was found in review to pass without it.
    assert abs(found - expected) < 0.025
    assert 0.95 < sum(late) / len(late) < 1.12


def test_a_creatinine_after_a_decompensation_does_not_stage_kidney_disease() -> None:
    """A result of the weeks after diuresis is not the patient's usual kidney function: it
    is left out of staging and of the referral to a nephrologist, as after a kidney injury,
    but the review does not call it an acute kidney injury."""
    from datetime import timedelta

    from synthetichealthdata.cohort.model import Admission
    from synthetichealthdata.cohort.rendering import recovering, unsettled

    spec = CohortSpec(seed=4, patients=40, child_share=0.0)
    record = draw_cohort(spec)[0]
    day = date(2025, 3, 3)
    for reason, injury in (("heart_failure", False), ("acute_kidney_injury", True)):
        stay = Admission(reason, day, day + timedelta(days=5), creatinine_factors=(1.2, 1.1))
        r = record.__class__(**{**record.__dict__, "admissions": (stay,)})
        for after, inside in ((-1, False), (0, True), (5 + 60, True), (5 + 61, False)):
            on = day + timedelta(days=after)
            assert (unsettled(r, on) is not None) == inside, (reason, after)
            assert (recovering(r, on) is not None) == (inside and injury), (reason, after)
    plain = Admission("pneumonia", day, day + timedelta(days=5))
    r = record.__class__(**{**record.__dict__, "admissions": (plain,)})
    assert unsettled(r, day) is None


def test_withheld_medicines_are_restarted_for_most(injured: list[PatientRecord]) -> None:
    cfg = parameters()["admissions"]["acute_kidney_injury"]
    withheld = [r for r in injured if set(r.admissions[0].withheld) - {"nsaid"}]
    # Leave out those discharged too late in the history, or who died, to be restarted.
    spec_end = CohortSpec(seed=4, child_share=0.0).as_of
    could = [
        r
        for r in withheld
        if r.person.death_date is None
        and (spec_end - r.admissions[0].discharged).days > cfg["restart_days"][1] + 14
    ]
    restarted = [r for r in could if r.admissions[0].restarted is not None]
    assert len(could) > 25
    assert len(restarted) / len(could) == pytest.approx(cfg["restart_share"], abs=0.2)
    for r in withheld:
        [a] = r.admissions
        stopped = [m for m in r.medications if m.stopped == a.admitted]
        assert stopped and all(m.reason_stopped in (WITHHELD, CEASED) for m in stopped)
        # An NSAID is never restarted, nor a medicine the record replaced after the admission.
        stopped = [
            m
            for m in stopped
            if m.reason_stopped == WITHHELD
            and not any(
                x.drug_class == m.drug_class and x.started > a.admitted and x.drug != m.drug
                for x in r.medications
            )
        ]
        again = [m for m in r.medications if m.started == a.restarted and m.stopped is None]
        if a.restarted is None:
            assert not any(
                m.started > a.discharged and m.drug in {x.drug for x in stopped}
                for m in r.medications
            )
            continue
        low, high = cfg["restart_days"]
        assert low <= (a.restarted - a.discharged).days <= high + 3
        # The same medicines, with the strength, directions and coding they had.
        key = lambda m: (m.drug, m.strength, m.directions, m.form, m.drugref, m.pbs_code)  # noqa: E731
        assert sorted(map(key, again)) == sorted(map(key, stopped))
        # Electrolytes are checked after an ACE inhibitor, ARB, MRA or diuretic restarts.
        if any(m.drug_class in ("acei_arb", "mra", "loop_diuretic") for m in again):
            assert (
                any(
                    reason.startswith("after starting")
                    and 7 <= (e.collected.date() - a.restarted).days <= 16
                    for e in r.episodes
                    for reason in e.reasons
                )
                or (spec_end - a.restarted).days < 16
            )
        # The summary still asks for it, and a later note lists the medicines again.
        note = next((d for d in r.documents if d.id.endswith("-NOTE-1")), None)
        if note and note.written.date() > a.restarted:
            assert all(m.line in note.facts["medications"] for m in again)


def test_a_resolving_injury_is_not_staged_or_referred(injured: list[PatientRecord]) -> None:
    said = 0
    for r in injured:
        [a] = r.admissions
        letters = [d for d in r.documents if d.specialty == "Nephrology"]
        # Nobody is referred for progressive kidney disease on a result of the injury.
        if letters:
            assert r.has("ckd")
        for d in r.documents:
            if not d.id.endswith("-NOTE-1"):
                continue
            since = (d.written.date() - a.discharged).days
            recovering = 0 <= since <= 60
            assert ("kidney function recovering" in d.text) == recovering, r.person.id
            if recovering:
                said += 1
                assert f"discharged {a.discharged:%d/%m/%Y}" in d.text
                still = [
                    m.drug
                    for m in r.medications
                    if m.stopped == a.admitted
                    and (a.restarted is None or d.written.date() < a.restarted)
                ]
                assert all(drug in d.text.split("recovering")[1] for drug in still)
    assert said >= 2


def test_hospital_results_are_observations_of_the_record(cohort: list[PatientRecord]) -> None:
    """Issue 27: NT-proBNP, the hospital's creatinine and CRP were in the summary only."""
    kinds = set()
    for r, d in _summaries(cohort):
        seen = [o for o in r.observations if o.document_id == d.id]
        results = d.facts["hospital_results"]
        admitted = date.fromisoformat(d.facts["admission"]["admitted"])
        by_kind: dict[str, list[float]] = {}
        for o in seen:
            assert o.encounter_id is None and o.taken.date() in (admitted, d.written.date())
            by_kind.setdefault(o.kind, []).append(o.value)
            kinds.add(o.kind)
        if d.facts["admission"]["reason"] != "pneumonia":
            # On admission, then at discharge.
            assert by_kind["hospital_creatinine"] == results["creatinine_umol_l"]
        if d.facts["admission"]["reason"] == "heart_failure":
            assert by_kind["nt_probnp"] == [results["nt_probnp_ng_l"]]
            assert by_kind["weight"] == results["weight_kg"]
            first = min(seen, key=lambda o: o.taken)
            assert first.taken.date() == admitted
        if d.facts["admission"]["reason"] == "pneumonia":
            assert by_kind["hospital_crp"] == [results["crp_mg_l"]]
            assert by_kind["curb65"] == [results["curb65"]]
        # The baseline creatinine is the GP's own result, not the hospital's.
        assert len(seen) == sum(
            len(v) if isinstance(v, list) else 1
            for k, v in results.items()
            if k != "baseline_creatinine_umol_l"
        )
    assert {"hospital_creatinine", "hospital_potassium", "nt_probnp", "weight"} <= kinds
    assert {"hospital_crp", "hospital_white_cell_count", "curb65"} <= kinds
