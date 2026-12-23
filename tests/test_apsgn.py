"""Acute post-streptococcal glomerulonephritis in a child of a remote community (issue 120, R3)."""

from __future__ import annotations

import random
from collections import Counter
from collections.abc import Iterator
from dataclasses import replace
from datetime import date, timedelta
from zoneinfo import ZoneInfo

import pytest

from synthetichealthdata.cohort import apsgn, apsgn_record, childdata
from synthetichealthdata.cohort.analytes import ANALYTES
from synthetichealthdata.cohort.children import draw_child
from synthetichealthdata.cohort.growth import draw_growth
from synthetichealthdata.cohort.hl7_codes import LOINC
from synthetichealthdata.cohort.model import Document, PatientRecord
from synthetichealthdata.cohort.spec import CohortSpec, is_child
from synthetichealthdata.cohort.workdays import is_working_day

CFG = childdata.apsgn()
SPEC = CohortSpec(seed=4, patients=900, remote="Aurukun")
ZONE = ZoneInfo("Australia/Brisbane")
START, END = date(2023, 1, 1), date(2026, 1, 1)


def _case(base: PatientRecord, n: int, place: str = "Aurukun", state: str = "QLD",
          as_of: date = END) -> PatientRecord:  # fmt: skip
    """`base` with a case drawn on stream `n` at a rate so high that nearly every child has one."""
    certain = CFG | {"rate": CFG["rate"] | {"others": 200_000, "cape_york_torres_strait": 200_000}}
    growth_cfg = childdata.parameters()["growth"]
    person = replace(base.person, state=state)
    bare = replace(
        base, person=person, encounters=(), documents=(), medications=(), observations=(),
        episodes=(), conditions=(), immunisations=(), kept_free=frozenset(),
    )  # fmt: skip
    return apsgn_record.apsgn_record(
        lambda *step: random.Random(f"{n} {step}"), bare, draw_growth(random.Random(n), growth_cfg),
        (bare.gp,), ZONE, START, as_of, False, place, certain, childdata.skin_sores(),
        childdata.acute(), childdata.ward(), growth_cfg, 0.75, 0.0, 0.0,
    )  # fmt: skip


@pytest.fixture(scope="module")
def children() -> list[PatientRecord]:
    return [draw_child(SPEC, i) for i in range(1, SPEC.patients + 1) if is_child(SPEC, i)]


@pytest.fixture(scope="module")
def base(children: list[PatientRecord]) -> PatientRecord:
    return next(r for r in children if 7 <= r.person.age_on(END) <= 9)


@pytest.fixture(scope="module")
def cases(base: PatientRecord) -> list[PatientRecord]:
    found = [_case(base, n) for n in range(500)]
    return [r for r in found if _documents(r, "-GN-1")]


def _documents(record: PatientRecord, part: str) -> list[Document]:
    return [d for d in record.documents if part in d.id]


def _firsts(cases: list[PatientRecord]) -> Iterator[Document]:
    for r in cases:
        yield _documents(r, "-GN-1")[0]


def test_the_rate_is_the_regions_and_the_ages_are_the_territorys() -> None:
    cape, other = apsgn.per_year("Aurukun", CFG), apsgn.per_year("Maningrida", CFG)
    assert (cape, other) == (390 / 100_000, 155 / 100_000)
    # Over the ages 0 to 14, evenly peopled, the rate by age and sex comes back to the region's.
    ages = [k / 10 for k in range(150)]
    mean = sum(apsgn.times(a, s, CFG) for a in ages for s in ("male", "female")) / 300
    assert mean == pytest.approx(1, abs=0.02)
    assert apsgn.times(0.5, "male", CFG) == 0 == apsgn.times(15, "male", CFG)
    assert apsgn.times(6, "male", CFG) > apsgn.times(6, "female", CFG)


def test_cases_drawn_meet_the_rate(base: PatientRecord) -> None:
    n = 60_000
    rate = apsgn.per_year("Aurukun", CFG)
    drawn = sum(
        apsgn.first_day(random.Random(k), date(2016, 6, 1), "male", START, END, rate, CFG)
        is not None
        for k in range(n)
    )
    expected = 3 * rate * apsgn.times(7, "male", CFG)
    assert drawn / n == pytest.approx(expected, abs=4 * (expected / n) ** 0.5)


def test_the_blood_pressure_of_the_95th_centile_follows_age_and_sex() -> None:
    assert apsgn.p95("male", 6, CFG) == 111 and apsgn.p95("female", 14, CFG) == 125
    assert apsgn.p95("male", 7, CFG) == 112.5 and apsgn.p95("male", 1.5, CFG) == 106


def test_the_signs_have_the_shares_of_the_series(cases: list[PatientRecord]) -> None:
    facts = [d.facts for d in _firsts(cases)]
    n = len(facts)
    for sign, share in (("visible_haematuria", 0.95), ("hypertension", 0.86), ("face", 0.5)):
        assert sum(f[sign] for f in facts) / n == pytest.approx(share, abs=0.07), sign
    assert all(f["visible_haematuria"] or f["face"] for f in facts)
    admitted = sum(f["referred_to"] == "hospital" for f in facts) / n
    assert admitted == pytest.approx(CFG["admitted"]["QLD"], abs=0.07)
    # Those who stay are the mildest: no child with a very high pressure is kept at home.
    home = [f["over_p95"] for f in facts if f["referred_to"] is None]
    assert max(home) < 10


def test_the_results_are_those_of_the_disease(cases: list[PatientRecord]) -> None:
    flags: dict[str, Counter[str]] = {}
    raised = 0
    for r in cases:
        first = {x.analyte: x for e in r.episodes if e.id.endswith(("N001", "N002"))
                 for p in e.panels for x in p.results}  # fmt: skip
        for key, x in first.items():
            flags.setdefault(key, Counter())[x.flag] += 1
        if "c3" in first:
            assert first["c3"].flag == "L"
            raised += "H" in (first["asot"].flag, first["anti_dnase_b"].flag)
    n = flags["c3"].total()
    assert n > 300 and raised / n > 0.85
    assert flags["c4"]["L"] / n == pytest.approx(CFG["blood"]["c4_low"], abs=0.08)
    assert flags["creatinine"]["H"] / flags["creatinine"].total() > 0.35
    assert flags["uacr"]["H"] == flags["uacr"].total()
    ratios = [x.value for r in cases for e in r.episodes for p in e.panels for x in p.results
              if x.analyte == "uacr"]  # fmt: skip
    assert max(ratios) <= CFG["blood"]["uacr_most"]
    assert "egfr" not in flags


def test_every_new_analyte_has_a_loinc_code_and_an_interval() -> None:
    for key in ("c3", "c4", "asot", "anti_dnase_b"):
        assert key in LOINC
        assert ANALYTES[key].interval("male", 6)[1] is not None
    assert ANALYTES["asot"].interval("female", 3) == (None, 170)
    assert ANALYTES["anti_dnase_b"].interval("female", 40) == (None, 265)


def test_an_admission_is_told_from_the_note_to_the_filing(cases: list[PatientRecord]) -> None:
    lengths = []
    for r in cases:
        note = _documents(r, "-GN-1")[0]
        day = note.written.date()
        for letter in _documents(r, "-GNW-1"):
            ward = letter.facts["ward"]
            assert note.facts["referred_to"] == "hospital" and ward["answers"] == note.id
            home = letter.written.date()
            lengths.append((home - day).days)
            away = {day + timedelta(days=k) for k in range(1, lengths[-1] + 1)}
            assert away <= r.kept_free
            assert not away & {e.when.date() for e in r.encounters}
            assert ward["creatinine_peak"] >= ward["creatinine_home"]
            assert f"{ward['creatinine_peak']} umol/L" in letter.text
            assert "{" not in letter.text
            filed = _documents(r, "-GNF-1")
            assert all(f.facts["letter"] == letter.id and f.written.date() > home for f in filed)
    lengths.sort()
    assert lengths[len(lengths) // 2] in (5, 6, 7)


def test_the_summary_quotes_the_clinics_results(cases: list[PatientRecord]) -> None:
    quoted = 0
    for r in cases:
        c3 = {x.value for e in r.episodes if e.id.endswith("N002") for p in e.panels
              for x in p.results if x.analyte == "c3"}  # fmt: skip
        for letter in _documents(r, "-GNW-1"):
            if letter.facts["ward"]["c3"] is not None:
                quoted += 1
                assert letter.facts["ward"]["c3"] in c3
                assert f"C3 {letter.facts['ward']['c3']:.2f} g/L" in letter.text
    assert quoted > 100


def test_the_follow_up_is_the_states_and_many_do_not_finish_it(base: PatientRecord) -> None:
    for place, state, weeks in (("Aurukun", "QLD", (6, 8)), ("Maningrida", "NT", (12, 12))):
        reviewed = known = weekly = 0
        for n in range(300):
            r = _case(base, n, place, state)
            notes = _documents(r, "-GN-1")
            if not notes or notes[0].written.date() > END - timedelta(days=120):
                continue
            known += 1
            weekly += len([d for d in _documents(r, "-GNC-") if d.facts["check"] == "weekly"])
            for d in _documents(r, "-GNR-1"):
                reviewed += 1
                after = (d.written.date() - notes[0].written.date()).days
                assert weeks[0] * 7 <= after <= weeks[1] * 7 + 8
                assert d.facts["result_of"] in {e.id for e in r.episodes}
        assert reviewed / known == pytest.approx(CFG["follow_up"]["completed"], abs=0.1)
        assert (weekly == 0) == (state == "NT")


def test_a_child_kept_in_the_community_is_only_mildly_ill(cases: list[PatientRecord]) -> None:
    """Such a child's kidneys work as before, the swelling goes over days and not overnight, and
    a check reads each result to the family."""
    seen = high = 0
    for r in cases:
        note = _documents(r, "-GN-1")[0]
        daily = [d for d in _documents(r, "-GNC-") if d.facts["check"] == "daily"]
        if note.facts["referred_to"] or len(daily) < 3:
            continue
        seen += 1
        first = {x.analyte: x for e in r.episodes if e.id.endswith("N001") for p in e.panels
                 for x in p.results}  # fmt: skip
        assert first["potassium"].value <= 5.0
        high += first["creatinine"].flag == "H"  # as one healthy child in 40
        assert first["uacr"].value <= 150
        weights = [note.facts["weight_kg"], *(d.facts["weight_kg"] for d in daily)]
        if note.facts["face"]:
            assert weights[1] > 0.95 * weights[0]
            assert "No oedema" not in daily[0].text
        text = " ".join(d.text for d in daily)
        assert "creatinine" in text and "C3" in text
    assert seen > 40 and high / seen < 0.1


def test_no_visit_just_before_missed_it(cases: list[PatientRecord], base: PatientRecord) -> None:
    """The face has been puffy for some days: no other visit of those days is in the record."""
    day = _documents(cases[0], "-GN-1")[0].written.date()
    for n in range(200):
        case = apsgn.draw_case(
            random.Random(n), base.person.birth_date, "male", "QLD", START, END, 2.0, [],
            lambda d: d == day, CFG,
        )  # fmt: skip
        if case is not None:
            assert not 0 <= (case.day - day).days <= 4


def test_the_problem_list_has_it_until_a_review_finds_it_over(cases: list[PatientRecord]) -> None:
    ends = Counter[bool]()
    for r in cases:
        entries = [c for c in r.conditions if c.concept == "apsgn"]
        reviews = _documents(r, "-GNR-1")
        assert len(entries) <= 1
        for c in entries:
            ends[c.resolved is not None] += 1
            over = bool(reviews) and reviews[0].facts["recovered"]
            assert (c.resolved is not None) == over
    assert ends[True] and ends[False]


def test_days_words_and_doses_agree(cases: list[PatientRecord]) -> None:
    for r in cases:
        days = [e.when.date() for e in r.encounters]
        assert len(days) == len(set(days)) and all(is_working_day(d) for d in days)
        assert len({d.id for d in r.documents}) == len(r.documents)
        assert all(d.written.date() < END and "{" not in d.text for d in r.documents)
        assert all(e.issued.date() < END for e in r.episodes)
        injection = [m for m in r.medications if m.drug == "benzathine benzylpenicillin"]
        assert len(injection) == 1 and injection[0].line in _documents(r, "-GN-1")[0].text


def test_a_child_still_in_hospital_has_the_clinics_note_alone(base: PatientRecord) -> None:
    alone = 0
    for n in range(120):
        whole = _case(base, n)
        first = _documents(whole, "-GN-1")
        if not first or not _documents(whole, "-GNW-1"):
            continue
        cut = first[0].written.date() + timedelta(days=1)
        if whole.person.birth_date.year == cut.year:
            continue
        r = _case(base, n, as_of=cut)
        if _documents(r, "-GN-1") and _documents(r, "-GN-1")[0].written == first[0].written:
            alone += 1
            assert not _documents(r, "-GNW-1") and not _documents(r, "-GNF-1")
            assert not [c for c in r.conditions if c.concept == "apsgn"]
    assert alone > 20


def test_a_case_follows_the_skin_sores_the_clinic_saw(children: list[PatientRecord]) -> None:
    sores = next(
        r for r in children if any(d.id.endswith("-SKIN-1") for d in r.documents)
        and 5 <= r.person.age_on(END) <= 10
    )  # fmt: skip
    seen = [d.written.date() for d in sores.documents if "-SKIN-" in d.id and d.id[-1].isdigit()]
    after = 0
    for n in range(200):
        day, visit = apsgn.after_sores(random.Random(n), seen[0] + timedelta(days=60), seen, CFG)
        assert visit in seen
        gap = (day - visit).days
        assert 21 <= gap <= 42
        after += 1
    assert after == 200
    far = seen[0] - timedelta(days=4000)
    assert apsgn.after_sores(random.Random(1), far, seen, CFG) == (far, None)


def test_an_ordinary_cohort_has_none_and_a_remote_child_at_most_one(
    children: list[PatientRecord],
) -> None:
    ordinary = CohortSpec(seed=4, patients=120)
    for i in range(1, 121):
        if is_child(ordinary, i):
            assert not _documents(draw_child(ordinary, i), "-GN")
    assert all(len(_documents(r, "-GN-1")) <= 1 for r in children)


def test_only_where_it_is_notifiable_is_the_unit_notified_and_the_household_called(
    base: PatientRecord,
) -> None:
    """Ruled on 2026-12-19: where the illness is not notifiable, no contact is traced."""
    for state, notifiable in (("QLD", True), ("NT", True), ("WA", True), ("NSW", False)):
        notes = [d for n in range(12) for d in _documents(_case(base, n, state=state), "-GN-1")]
        assert notes, state
        for note in notes:
            assert note.facts["notified"] == notifiable
            assert ("Public Health Unit notified" in note.text) == notifiable
            assert ("Household to come in" in note.text) == notifiable
