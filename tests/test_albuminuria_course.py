"""Kidney disease found by a urine albumin/creatinine ratio (uACR) that stays raised, in every adult
who has one each year: those with diabetes, and a share of those with high blood pressure alone
(issue 134, step K1). The rulings of 2026-12-25 are in
docs/superpowers/specs/2026-12-24-albuminuria-design.md. The adults of a remote community who had
post-streptococcal glomerulonephritis as a child are in test_kidney_albuminuria.py."""

from __future__ import annotations

from collections import Counter
from datetime import date
from itertools import pairwise

import pytest

from synthetichealthdata.cohort import kidney_albuminuria, kidney_failure
from synthetichealthdata.cohort.equations import kdigo_g
from synthetichealthdata.cohort.kidney_diagnosis import Course, pressure_allows
from synthetichealthdata.cohort.model import Document, Episode, PatientRecord, Result
from synthetichealthdata.cohort.physiology import Baseline
from synthetichealthdata.cohort.rendering import Context, unsettled
from synthetichealthdata.cohort.simulate import draw_patient
from synthetichealthdata.cohort.spec import CohortSpec, parameters

CFG = parameters()["onset"]["albuminuria"]
A2 = parameters()["monitoring"]["albuminuria_a2"]
CITY = CohortSpec(seed=4, patients=3000, child_share=0.0)
MANY = CohortSpec(seed=4, patients=6000, child_share=0.0)
START = CITY.as_of.replace(year=CITY.as_of.year - 3)  # near enough for "before the history"
Drawn = list[tuple[PatientRecord, Baseline]]


def _of(e: Episode, analyte: str) -> Result | None:
    return next((r for p in e.panels for r in p.results if r.analyte == analyte), None)


def _ratios(record: PatientRecord) -> list[tuple[date, float]]:
    """(collected, value) of every uACR that counts, oldest first."""
    return [
        (e.collected.date(), r.value)
        for e in record.episodes
        if (r := _of(e, "uacr")) is not None and unsettled(record, e.collected.date()) is None
    ]


def _within(share: float, n: int) -> float:
    """2.5 standard errors of a share counted in `n`."""
    return float(2.5 * (share * (1 - share) / n) ** 0.5)


def _alone(record: PatientRecord) -> bool:
    """High blood pressure with neither diabetes nor kidney disease before the history."""
    before = {c.concept for c in record.conditions if c.onset < START}
    return "hypertension" in before and not before & {"type_2_diabetes", "ckd"}


@pytest.fixture(scope="module")
def city() -> Drawn:
    """Adults of an ordinary cohort, as the parameters have them."""
    return [draw_patient(CITY, i) for i in range(1, CITY.patients + 1)]


@pytest.fixture(scope="module")
def tested() -> Drawn:
    """Twice as many, every one with high blood pressure alone tested and none known at the
    start: enough courses to count their shares."""
    with pytest.MonkeyPatch.context() as patch:
        patch.setitem(CFG, "tested_with_hypertension", 1.0)
        patch.setitem(CFG, "known_at_start", 0.0)
        return [draw_patient(MANY, i) for i in range(1, MANY.patients + 1)]


def _followed(drawn: Drawn) -> Drawn:
    return [(r, b) for r, b in drawn if b.kidney is not None and b.kidney.ratio is not None]


def test_a_share_of_high_blood_pressure_alone_has_a_ratio_every_year(city: Drawn) -> None:
    alone = [(r, b) for r, b in city if _alone(r) and not r.has("ckd")]
    yearly = [(r, b) for r, b in alone if b.kidney is not None and b.kidney.yearly]
    share = CFG["tested_with_hypertension"]
    assert len(alone) > 400
    assert len(yearly) / len(alone) == pytest.approx(share, abs=_within(share, len(alone)))
    for r, _ in yearly:
        days = [d for d, _ in _ratios(r)]
        assert days or r.person.death_date, r.person.id
        gaps = [(b - a).days for a, b in pairwise(days)]
        # A repeat puts the next one off: it is due a year after the last.
        assert all(g < 800 for g in gaps), (r.person.id, gaps)
    # The others have none, but for the tests of a low eGFR.
    for r, b in alone:
        if b.kidney is None:
            assert not _ratios(r), r.person.id


def test_everyone_with_a_ratio_every_year_is_followed(city: Drawn) -> None:
    for r, b in city:
        before = {c.concept for c in r.conditions if c.onset < START}
        followed = b.kidney is not None and b.kidney.ratio is not None
        if "ckd" in before:
            assert not followed, r.person.id
        elif "type_2_diabetes" in before:
            assert followed, r.person.id
        elif "hypertension" not in before and b.diabetes is None:
            assert not followed, r.person.id
    assert len(_followed(city)) > 200


def test_it_takes_two_raised_ratios_three_months_apart(tested: Drawn) -> None:
    found = [(r, b.kidney) for r, b in _followed(tested) if b.kidney and b.kidney.diagnosed]
    by_ratio = [(r, c) for r, c in found if c.visits[0].kind == kidney_albuminuria.ALBUMINURIA]
    assert len(by_ratio) > 100
    for r, c in by_ratio:
        assert c.confirmed is not None and c.diagnosed is not None
        stated = c.visits[0].tests
        results = dict(_ratios(r))
        assert len(stated) >= 2 and all(results[d] >= A2 for d in stated)
        first, confirming = stated[0], stated[-2] if c.overlooked else stated[-1]
        assert (confirming - first).days >= 90
        assert confirming == c.confirmed < c.diagnosed
        # None between the first and the confirming one that was not raised.
        between = [v for d, v in _ratios(r) if first <= d <= c.confirmed]
        assert all(v >= A2 for v in between)
        ckd = next(x for x in r.conditions if x.concept == "ckd")
        assert ckd.onset == c.diagnosed
    # And without the diagnosis there is no kidney disease on record.
    for r, b in _followed(tested):
        assert b.kidney is not None
        if not b.kidney.diagnosed:
            assert not r.has("ckd"), r.person.id


def test_a_first_raised_ratio_is_repeated_in_three_in_ten(tested: Drawn) -> None:
    answers: Counter[str] = Counter()
    for r, b in _followed(tested):
        assert b.kidney is not None
        on = {e.collected.date(): e for e in r.episodes}
        for first, answer in b.kidney.ratio_responses:
            answers[answer] += 1
            repeats = [
                d
                for d, e in on.items()
                if kidney_albuminuria.REPEAT in e.reasons and 0 < (d - first).days <= 115
            ]
            if answer == "none":
                assert not repeats
            for d in repeats:
                assert (d - first).days >= 90
                assert _of(on[d], "uacr") is not None
    n = sum(answers.values())
    share = CFG["repeated"]
    assert n > 300
    assert answers["repeat"] / n == pytest.approx(share, abs=_within(share, n))


def test_the_diagnosis_is_passed_over_in_one_in_ten(tested: Drawn) -> None:
    confirmed = [(r, b.kidney) for r, b in _followed(tested) if b.kidney and b.kidney.confirmed]
    by_ratio = [(r, c) for r, c in confirmed if c.crosses is None]
    share = CFG["overlooked"]
    assert len(by_ratio) > 150
    passed = [(r, c) for r, c in by_ratio if c.overlooked]
    assert len(passed) / len(by_ratio) == pytest.approx(share, abs=_within(share, len(by_ratio)))
    later = 0
    for r, c in passed:
        assert c.confirmed is not None
        if c.diagnosed is None:
            continue  # no raised routine ratio came after it
        later += 1
        stated = c.visits[0].tests
        results = dict(_ratios(r))
        on = {e.collected.date(): e for e in r.episodes}
        assert stated[-1] > c.confirmed and results[stated[-1]] >= A2
        assert "routine monitoring" in on[stated[-1]].reasons
        note = next(d for d in r.documents if d.id.endswith("-NOTE-CKD1"))
        assert "the delay explained" in note.text
    assert later


def test_a_quarter_have_it_on_record_at_the_start(city: Drawn) -> None:
    """Of those with a ratio every year whose usual one is raised on the first day."""
    known = [
        r for r, b in city if b.kidney is None and r.ckd_stage in ("G1", "G2") and r.has("ckd")
    ]
    assert len(known) > 8
    for r in known:
        ckd = next(c for c in r.conditions if c.concept == "ckd")
        assert ckd.onset < START
        assert _ratios(r), r.person.id  # followed by the action plan from the first day
    # Those still to be found, who would have been as likely to be known.
    raised_at_start = [
        r
        for r, b in _followed(city)
        if b.kidney is not None
        and b.kidney.crosses is None
        and (b.kidney.yearly or r.has("type_2_diabetes"))
        and b.diabetes is None
        and kidney_albuminuria.raised_at_start(r, b, START)
    ]
    n = len(known) + len(raised_at_start)
    share = CFG["known_at_start"]
    assert len(known) / n == pytest.approx(share, abs=_within(share, n))


def test_kidney_disease_known_at_the_start_moves_no_medicine(city: Drawn) -> None:
    known = [r for r, b in city if b.kidney is None and r.ckd_stage in ("G1", "G2")]
    assert known
    with pytest.MonkeyPatch.context() as patch:
        patch.setitem(CFG, "known_at_start", 0.0)
        for r in known[:10]:
            index = int(r.person.id.removeprefix("SHD"))
            without, _ = draw_patient(CITY, index)
            assert not any(c.concept == "ckd" and c.onset < START for c in without.conditions)
            started = [(m.drug, m.started) for m in without.medications if m.started < START]
            assert started == [(m.drug, m.started) for m in r.medications if m.started < START]


def test_the_stage_at_the_start_is_kdigos(city: Drawn) -> None:
    for r, b in city:
        if b.kidney is None and r.ckd_stage in ("G1", "G2"):
            assert r.ckd_stage == kdigo_g(b.egfr)


def _review(record: PatientRecord) -> str | None:
    """The text of the yearly review of results, if the record has one."""
    return next((d.text for d in record.documents if d.id.endswith("-NOTE-1")), None)


ASKED = "uACR raised: repeat uACR in 3 months, CKD if it stays raised."


def test_the_review_says_what_is_done_about_a_first_raised_ratio(tested: Drawn) -> None:
    said = silent = 0
    for r, b in _followed(tested):
        text = _review(r)
        ratios = _ratios(r)
        if text is None or not ratios or b.kidney is None:
            continue
        written = next(d.written.date() for d in r.documents if d.id.endswith("-NOTE-1"))
        latest = [d for d, _ in ratios if d <= written][-1:]
        answers = dict(b.kidney.ratio_responses)
        asked = bool(latest) and answers.get(latest[0]) == "repeat"
        on_record = any(c.concept == "ckd" and c.onset <= written for c in r.conditions)
        assert (ASKED in text) == (asked and not on_record), r.person.id
        said += ASKED in text
        silent += bool(latest) and answers.get(latest[0]) == "none"
    assert said > 10 and silent > 10


def test_no_document_names_kidney_disease_before_the_diagnosis(tested: Drawn) -> None:
    seen = 0
    for r, b in _followed(tested):
        if b.kidney is None or b.kidney.diagnosed is None or b.kidney.crosses is not None:
            continue
        for d in r.documents:
            if d.written.date() < b.kidney.diagnosed and d.kind == "progress_note":
                seen += 1
                problems = d.facts.get("problems", [])
                assert not any("kidney disease" in p.lower() for p in problems), d.id
                assert "CKD G" not in d.text and "CKD stage" not in d.text, d.id
    assert seen > 5


def test_every_ratio_the_note_of_the_diagnosis_states_is_in_the_feed(tested: Drawn) -> None:
    seen = 0
    for r, b in _followed(tested):
        c = b.kidney
        if c is None or not c.diagnosed or c.visits[0].kind != kidney_albuminuria.ALBUMINURIA:
            continue
        note = next(d for d in r.documents if d.id.endswith("-NOTE-CKD1"))
        on = {e.collected.date(): e for e in r.episodes}
        for n, at in enumerate(c.visits[0].tests, 1):
            result = _of(on[at], "uacr")
            assert result is not None
            stated = note.facts["results"][f"uacr_{n}"]
            assert stated == f"{result.value:.1f} on {at:%d/%m/%Y}"
            assert stated in note.text
            seen += 1
    assert seen > 200


def test_red_cells_are_only_looked_for_in_the_urine_of_these_patients(tested: Drawn) -> None:
    """Found only after glomerulonephritis in childhood (test_kidney_albuminuria.py): no share
    for anyone else was found."""
    reports = 0
    for r, b in _followed(tested):
        if b.kidney is None or not b.kidney.diagnosed:
            continue
        for d in r.documents:
            if d.kind == "pathology_report" and "New diagnosis of chronic kidney disease" in d.text:
                reports += 1
                assert "Erythrocytes <10 x10^6/L" in d.text, d.id
    assert reports > 100


def test_one_course_reads_both_tests(tested: Drawn) -> None:
    """A patient drawn to cross an eGFR of 60 who has a ratio every year: the first rule met makes
    the diagnosis, and it is made once."""
    both = [
        (r, b.kidney)
        for r, b in tested
        if b.kidney is not None and b.kidney.crosses is not None and b.kidney.ratio is not None
    ]
    assert len(both) > 40
    kinds: Counter[str] = Counter()
    below = parameters()["onset"]["ckd"]["egfr_below"]
    for r, c in both:
        assert sum(x.concept == "ckd" for x in r.conditions) <= 1
        if c.confirmed is None:
            continue
        upto = [e for e in r.episodes if e.collected.date() <= c.confirmed]
        settled = [e for e in upto if unsettled(r, e.collected.date()) is None]
        ratios = [(e.collected, x.value >= A2) for e in settled if (x := _of(e, "uacr"))]
        egfrs = [(e.collected, x.value < below) for e in settled if (x := _of(e, "egfr"))]
        met = [kidney_failure.lasted(ratios, 90), kidney_failure.lasted(egfrs, 90)]
        # The rule was met on the day the course has, and by neither test before it.
        assert [m.date() for m in met if m is not None] in ([c.confirmed], [c.confirmed] * 2)
        if c.diagnosed:
            by_ratio = c.visits[0].kind == kidney_albuminuria.ALBUMINURIA
            assert met[0 if by_ratio else 1] is not None
            assert by_ratio == (met[1] is None)
            kinds["ratio" if by_ratio else "egfr"] += 1
    assert kinds["ratio"] > 5 and kinds["egfr"] > 5


def test_no_repeat_is_asked_for_once_the_ratio_has_stayed_raised(tested: Drawn) -> None:
    """The fault of issue 134: a patient followed by the eGFR alone was asked for a repeat ratio
    after two raised ones three months apart."""
    for r, b in _followed(tested):
        c = b.kidney
        text = _review(r)
        if c is None or text is None or c.confirmed is None or c.overlooked:
            continue
        written = next(d.written.date() for d in r.documents if d.id.endswith("-NOTE-1"))
        if written > c.confirmed:
            assert "CKD if it stays raised" not in text, r.person.id


# An ACE inhibitor or ARB at the diagnosis (ruled 2026-12-25, on the research of
# research_notes/Open issues, November 2026/acei_arb_normal_blood_pressure.md and
# acei_arb_use_in_diabetes.md): only where the blood pressure allows it, and then in a share.


@pytest.mark.parametrize(
    ("hypertensive", "pressure", "category", "allowed"),
    [
        (False, (128, 78), "A2", False),  # a normal pressure and A2: none
        (False, (130, 70), "A2", True),  # 130 systolic and over
        (False, (120, 80), "A2", True),  # or 80 diastolic and over
        (True, (118, 70), "A2", True),  # high blood pressure on record, treated to target
        (False, (118, 70), "A3", True),  # A3 at a normal pressure
        (False, (100, 60), "A3", True),
        (False, (99, 60), "A3", False),  # never with a systolic under 100
        (True, (99, 60), "A2", False),
    ],
)
def test_the_pressure_that_allows_an_ace_inhibitor(
    hypertensive: bool, pressure: tuple[int, int], category: str, allowed: bool
) -> None:
    cfg = parameters()["onset"]["ckd"]
    assert pressure_allows(hypertensive, pressure, category, cfg) is allowed


def _undecided(drawn: Drawn) -> list[tuple[PatientRecord, Course, bool]]:
    """(record, course, whether the pressure allows it) of everyone diagnosed with albuminuria
    whose potassium allows an ACE inhibitor or ARB and who never had one: the blood pressure of
    the visit decides whether one may start, and the GP whether it does."""
    limit = parameters()["advice"]["acei_arb_potassium_below"]
    found = []
    for r, b in drawn:
        c = b.kidney
        if c is None or c.diagnosed is None or c.category not in ("A2", "A3"):
            continue
        had = any(m.drug_class == "acei_arb" and m not in c.started for m in r.medications)
        if had or Context(r, c.diagnosed).results()["potassium"][0].value >= limit:
            continue
        assert c.pressure is not None
        high = any(x.concept == "hypertension" and x.active_on(c.diagnosed) for x in r.conditions)
        allowed = pressure_allows(high, c.pressure, c.category, parameters()["onset"]["ckd"])
        found.append((r, c, allowed))
    return found


def _diagnosis_note(record: PatientRecord) -> Document:
    return next(d for d in record.documents if d.id.endswith("-NOTE-CKD1"))


def test_an_ace_inhibitor_starts_only_at_a_pressure_that_allows_it(tested: Drawn) -> None:
    started = 0
    for r, b in tested:
        c = b.kidney
        if c is None or c.diagnosed is None:
            continue
        # The note states the reading the GP decided on: taken before any medicine started.
        assert c.pressure is not None
        assert _diagnosis_note(r).facts["bp"] == f"{c.pressure[0]}/{c.pressure[1]}", r.person.id
        if any(m.drug_class == "acei_arb" for m in c.started):
            started += 1
            on = c.diagnosed
            high = any(x.concept == "hypertension" and x.active_on(on) for x in r.conditions)
            assert c.category in ("A2", "A3"), r.person.id
            assert pressure_allows(high, c.pressure, c.category, c.cfg), r.person.id
    assert started > 10


def test_four_in_ten_of_those_who_may_start_an_ace_inhibitor_do(tested: Drawn) -> None:
    may = [c for _, c, allowed in _undecided(tested) if allowed]
    started = sum(any(m.drug_class == "acei_arb" for m in c.started) for c in may)
    share = parameters()["onset"]["ckd"]["acei_arb_started"]
    assert len(may) > 40
    assert started / len(may) == pytest.approx(share, abs=_within(share, len(may)))


def test_the_note_says_which_pressure_allows_no_ace_inhibitor(tested: Drawn) -> None:
    for r, c, allowed in _undecided(tested):
        assert c.barred == (not allowed), r.person.id
    said = 0
    for r, b in tested:
        c = b.kidney
        if c is None or c.diagnosed is None or c.pressure is None:
            continue
        line = f"BP {c.pressure[0]}/{c.pressure[1]}: no ACE inhibitor or ARB for now."
        assert (line in _diagnosis_note(r).text) == c.barred, r.person.id
        said += c.barred
    assert said > 20
