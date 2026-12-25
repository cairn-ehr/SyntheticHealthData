"""The cause of known kidney disease (issue 120, part A1): the maintainer's rulings of
2026-12-19 (docs/superpowers/specs/2026-12-19-kidney-cause-design.md). A patient with kidney
failure, or with an eGFR below 30, may have a named cause, and the record agrees with it.
Part A2 (ruled 2026-12-20): lupus nephritis has its medicines on the medicine list, and the
cause follows the published ages (and the sex) of each disease."""

from __future__ import annotations

import random
from collections import Counter
from dataclasses import replace
from datetime import date, timedelta
from zoneinfo import ZoneInfo

import pytest

from synthetichealthdata.cohort import kidney_cause
from synthetichealthdata.cohort.kidney_failure import egfr_results
from synthetichealthdata.cohort.letters import _nephrology_letter
from synthetichealthdata.cohort.medicines import moiety_of
from synthetichealthdata.cohort.model import (
    ConditionEntry,
    Document,
    MedicationEntry,
    PatientRecord,
)
from synthetichealthdata.cohort.rendering import Context
from synthetichealthdata.cohort.scans import renal_ultrasound
from synthetichealthdata.cohort.simulate import draw_patient
from synthetichealthdata.cohort.spec import CohortSpec, parameters

SPEC = CohortSpec(seed=7, patients=6000, child_share=0.0)
START = SPEC.as_of - timedelta(days=round(SPEC.history_years * 365.25))
CFG = parameters()["kidney_cause"]
CONDITIONS = parameters()["conditions"]
DRAWS = 200_000


def _table(dialysis: bool, age: float, first_nations: bool = False) -> dict[str, float]:
    return kidney_cause.table_for(dialysis, first_nations, age, CFG)


def _shares(table: dict[str, float], diabetes: bool, age: float = 50) -> Counter[str | None]:
    rng = random.Random(1)
    return Counter(
        kidney_cause.cause_of(rng, table, diabetes, age, "female", CFG) for _ in range(DRAWS)
    )


def _glomerular(drawn: Counter[str | None]) -> int:
    return sum(drawn[c] for c in CFG["glomerular"])


def test_without_diabetes_a_named_cause_keeps_its_share_of_the_causes_not_diabetic() -> None:
    table = _table(dialysis=True, age=50)
    drawn = _shares(table, diabetes=False)
    rest = 1 - table["diabetic"]
    assert _glomerular(drawn) / DRAWS == pytest.approx(table["glomerular"] / rest, abs=0.005)
    for cause in ("polycystic_kidney_disease", "reflux_nephropathy"):
        assert drawn[cause] / DRAWS == pytest.approx(table[cause] / rest, abs=0.003)


def test_with_diabetes_most_causes_are_diabetic_and_not_named() -> None:
    table = _table(dialysis=True, age=50)
    drawn = _shares(table, diabetes=True)
    left = (1 - table["diabetic_given_diabetes"]) / (1 - table["diabetic"])
    assert _glomerular(drawn) / DRAWS == pytest.approx(table["glomerular"] * left, abs=0.004)
    assert drawn[None] / DRAWS > table["diabetic_given_diabetes"]


def test_first_nations_patients_on_dialysis_have_their_own_shares() -> None:
    ours, theirs = _table(True, 50, first_nations=True), _table(True, 50)
    assert ours["diabetic"] > theirs["diabetic"] and ours["glomerular"] < theirs["glomerular"]
    # The clinic's registry has no such column, and describes everyone not on dialysis.
    assert _table(False, 50, first_nations=True) == _table(False, 50)
    assert _table(False, 50)["reflux_nephropathy"] == 0.0


# The cause by age (ruled 2026-12-20): the levels are the registries', the shape across age
# that of the two sources with ages. These are their patients in each age band.
BANDS = {"failure": [9722, 27369, 37299, 4990], "clinic": [89, 76, 122, 180, 359, 341, 98]}


def test_a_named_cause_is_commoner_in_the_young() -> None:
    for dialysis in (True, False):
        young, old = _table(dialysis, 30), _table(dialysis, 82)
        assert young["glomerular"] > 2 * old["glomerular"]
        assert _table(dialysis, 50)["polycystic_kidney_disease"] > old["polycystic_kidney_disease"]
    assert _table(True, 30)["glomerular"] == pytest.approx(0.19 * 1.90)
    assert _table(True, 85)["glomerular"] == pytest.approx(0.19 * 0.58)
    assert _table(False, 80)["glomerular"] == pytest.approx(0.122 * 0.36)
    # An age below or above the bands takes the first or the last.
    assert _table(True, 17) == _table(True, 25) and _table(False, 99) == _table(False, 85)


def test_the_factors_of_age_leave_each_registry_its_share() -> None:
    for group, patients in BANDS.items():
        by_age = CFG["by_age"][group]
        assert len(by_age["from_age"]) == len(patients)
        for cause, factors in by_age["factor"].items():
            mean = sum(f * n for f, n in zip(factors, patients, strict=True)) / sum(patients)
            assert mean == pytest.approx(1.0, abs=0.02), (group, cause)


def test_at_every_age_the_named_causes_fit_among_the_causes_not_diabetic() -> None:
    for dialysis, first_nations in ((True, False), (True, True), (False, False)):
        for age in range(18, 101):
            table = _table(dialysis, age, first_nations)
            named = sum(table[c] for c in ("glomerular", *kidney_cause.STRUCTURAL))
            assert 0 <= named <= 1 - table["diabetic"] < 1, (dialysis, first_nations, age)


def _types(age: float, sex: str) -> dict[str, float]:
    weights = kidney_cause.glomerular_weights(age, sex, CFG)
    return {cause: w / sum(weights.values()) for cause, w in weights.items()}


def test_which_glomerular_disease_follows_its_age_and_sex() -> None:
    assert set(CFG["glomerular"]) == set(CFG["glomerular_age"]) == set(CFG["glomerular_male"])
    assert sum(CFG["glomerular"].values()) == pytest.approx(1.0)
    # Lupus nephritis is a young woman's disease: median 39 at kidney failure, 18% men.
    assert _types(35, "female")["lupus_nephritis"] > 0.15
    assert _types(35, "male")["lupus_nephritis"] < 0.05
    assert _types(80, "female")["lupus_nephritis"] < 0.02
    # IgA nephropathy is commoner in the young and in men; vasculitis in the old.
    assert _types(35, "male")["iga_nephropathy"] > _types(80, "male")["iga_nephropathy"]
    assert _types(35, "male")["iga_nephropathy"] > _types(35, "female")["iga_nephropathy"]
    assert _types(80, "male")["anca_vasculitis"] > 3 * _types(35, "male")["anca_vasculitis"]
    # At each disease's median age and for the sex it favours, the draw agrees with the weights.
    rng = random.Random(5)
    table = _table(dialysis=False, age=39)
    drawn = Counter(
        kidney_cause.cause_of(rng, table, False, 39, "female", CFG) for _ in range(DRAWS)
    )
    total = _glomerular(drawn)
    for cause, share in _types(39, "female").items():
        assert drawn[cause] / total == pytest.approx(share, abs=0.01)


def test_every_named_cause_is_a_condition_with_an_entity() -> None:
    assert set(kidney_cause.CONCEPTS) == {
        *CFG["glomerular"],
        "polycystic_kidney_disease",
        "reflux_nephropathy",
    }
    for concept in kidney_cause.CONCEPTS:
        assert CONDITIONS[concept]["label"] and CONDITIONS[concept]["icd11_entity"].isdigit()
        assert concept in kidney_cause.PHRASES


# The cohort.


@pytest.fixture(scope="module")
def cohort() -> list[PatientRecord]:
    return [draw_patient(SPEC, i)[0] for i in range(1, SPEC.patients + 1)]


def _cause(r: PatientRecord) -> str | None:
    found = [c.concept for c in r.conditions if c.concept in kidney_cause.CONCEPTS]
    assert len(found) <= 1, r.person.id
    return found[0] if found else None


def _low(r: PatientRecord) -> bool:
    return any(value < CFG["seen_below"] for _, value in egfr_results(r))


def _letters(r: PatientRecord) -> list[Document]:
    return [d for d in r.documents if d.specialty == "Nephrology"]


@pytest.fixture(scope="module")
def named(cohort: list[PatientRecord]) -> list[PatientRecord]:
    found = [r for r in cohort if _cause(r)]
    assert len(found) >= 25, len(found)
    return found


def test_a_named_cause_is_only_for_kidney_failure_or_an_egfr_below_30(
    cohort: list[PatientRecord], named: list[PatientRecord]
) -> None:
    for r in named:
        assert r.has("esrf") or _low(r), r.person.id
    eligible = [r for r in cohort if kidney_cause.eligible(r, START, CFG)]
    assert all(r.has("esrf") or _low(r) for r in eligible)
    # About one in eight of them has a named cause: most are old, where few causes are named.
    assert 0.06 < len(named) / len(eligible) < 0.25, (len(named), len(eligible))


def _age(r: PatientRecord) -> float:
    return (START - (r.person.true_birth_date or r.person.birth_date)).days / 365.25


def test_in_the_cohort_a_named_cause_is_commoner_in_the_young(
    cohort: list[PatientRecord], named: list[PatientRecord]
) -> None:
    eligible = [r for r in cohort if kidney_cause.eligible(r, START, CFG)]
    young = [r for r in eligible if _age(r) < 65]
    old = [r for r in eligible if _age(r) >= 75]
    assert len(young) >= 10 and len(old) >= 80, (len(young), len(old))
    share_young = sum(_cause(r) is not None for r in young) / len(young)
    share_old = sum(_cause(r) is not None for r in old) / len(old)
    assert share_young > 3 * share_old, (share_young, share_old)
    # So the patients with a named cause are younger than the others (they were as old).
    ages = sorted(_age(r) for r in named)
    others = sorted(_age(r) for r in eligible if _cause(r) is None)
    assert ages[len(ages) // 2] < others[len(others) // 2] - 5


def test_every_patient_a_nephrologist_writes_about_could_have_a_cause(
    cohort: list[PatientRecord],
) -> None:
    for r in cohort:
        if _letters(r) and any(c.concept == "ckd" and c.onset < START for c in r.conditions):
            assert kidney_cause.eligible(r, START, CFG), r.person.id


def test_the_cause_was_found_before_the_history_as_an_adult_and_not_after_the_kidney_disease(
    named: list[PatientRecord],
) -> None:
    for r in named:
        cause = next(c for c in r.conditions if c.concept in kidney_cause.CONCEPTS)
        ckd = next(c for c in r.conditions if c.concept == "ckd")
        born = r.person.true_birth_date or r.person.birth_date
        assert cause.onset < START and cause.onset <= ckd.onset, r.person.id
        # Kidney disease recorded before the 18th birthday brings its cause to the same day.
        adult = born.replace(year=born.year + 18, day=min(born.day, 28))
        assert cause.onset >= min(adult, ckd.onset), r.person.id
        # The same clinician recorded both: coded where the kidney disease is.
        assert (cause.icd11_entity is None) == (ckd.icd11_entity is None)
        assert cause.label == CONDITIONS[cause.concept]["label"]


def test_kidney_disease_found_during_the_history_has_no_cause_from_before_it(
    cohort: list[PatientRecord],
) -> None:
    for r in cohort:
        ckd = next((c for c in r.conditions if c.concept == "ckd"), None)
        if ckd is None or ckd.onset >= START:
            assert _cause(r) is None, r.person.id


def test_the_nephrologist_names_the_cause(named: list[PatientRecord]) -> None:
    written = 0
    for r in named:
        cause = next(c for c in r.conditions if c.concept in kidney_cause.CONCEPTS)
        phrase = kidney_cause.PHRASES[cause.concept].format(year=cause.onset.year)
        for letter in _letters(r):
            written += 1
            assert phrase in letter.text and phrase in letter.facts["impression"], letter.id
            assert "related to" not in letter.text and "uncertain cause" not in letter.text
    assert written >= 15


def test_other_letters_read_as_they_did(cohort: list[PatientRecord]) -> None:
    for r in cohort:
        if _cause(r) is None:
            for letter in _letters(r):
                if "by KDIGO" in letter.text:
                    continue  # kidney disease found by its albuminuria (kidney_referral.py)
                assert "related to" in letter.text or "uncertain cause" in letter.text, letter.id


def _scans(r: PatientRecord) -> list[Document]:
    return [d for d in r.documents if d.kind == "imaging_report" and "KIDNEYS" in d.text]


def test_the_ultrasound_shows_polycystic_kidneys(cohort: list[PatientRecord]) -> None:
    low, high = CFG["ultrasound"]["polycystic_cm"]
    seen = 0
    for r in cohort:
        for d in _scans(r):
            if _cause(r) == "polycystic_kidney_disease":
                seen += 1
                assert "cysts" in d.text and "polycystic kidney disease" in d.text, d.id
                assert "echogenic" not in d.text and "Bosniak" not in d.text, d.id
                right, left = d.facts["kidney_lengths_cm"]
                assert low <= left <= high and abs(right - left) <= 2.1, d.id
            elif _cause(r) == "reflux_nephropathy":
                assert "scarring" in d.text and "polycystic" not in d.text, d.id
            else:
                assert "polycystic" not in d.text and "scarring" not in d.text, d.id
    assert seen >= 3, seen


def test_the_ultrasound_shows_the_scars_of_reflux(named: list[PatientRecord]) -> None:
    # Reflux nephropathy is too rare to meet in this cohort: a patient with another cause
    # is given it, and the scan written again.
    zone = ZoneInfo("Australia/Sydney")
    low, high = CFG["ultrasound"]["scarred_cm"]
    for r in named[:10]:
        conditions = tuple(
            replace(c, concept="reflux_nephropathy") if c.concept in kidney_cause.CONCEPTS else c
            for c in r.conditions
        )
        ctx = Context(replace(r, conditions=conditions), SPEC.as_of - timedelta(days=30))
        d = renal_ultrasound(ctx, random.Random(r.person.id), zone, 1)
        assert "scarring" in d.text and "in keeping with reflux nephropathy" in d.text
        assert "chronic medical renal disease" not in d.text
        right, left = d.facts["kidney_lengths_cm"]
        assert low <= min(right, left) <= high and 0.9 <= abs(right - left) <= 2.1
        smaller = "right" if right < left else "left"
        assert f"The {smaller} kidney is the smaller." in d.text


# The medicines of a named cause (part A2).

LUPUS = ConditionEntry("lupus_nephritis", "Lupus nephritis", None, date(2009, 5, 4))
DOSES = {"hydroxychloroquine": ("200 mg", "1512N"), "prednisolone": ("5 mg", "1917X")}
OURS = tuple(DOSES)


def _taken(dialysis: bool, draws: int = 20_000) -> Counter[str]:
    rng = random.Random(2)
    taken: Counter[str] = Counter()
    for _ in range(draws):
        taken.update(m.drug for m in kidney_cause.medicines_for(rng, LUPUS, dialysis, CFG))
    return taken


def test_lupus_nephritis_off_dialysis_has_hydroxychloroquine_and_half_have_prednisolone() -> None:
    taken = _taken(dialysis=False)
    assert taken["hydroxychloroquine"] == 20_000
    assert taken["prednisolone"] / 20_000 == pytest.approx(0.5, abs=0.02)


def test_on_dialysis_a_quarter_have_hydroxychloroquine_and_two_fifths_prednisolone() -> None:
    taken = _taken(dialysis=True)
    assert taken["hydroxychloroquine"] / 20_000 == pytest.approx(0.25, abs=0.02)
    assert taken["prednisolone"] / 20_000 == pytest.approx(0.4, abs=0.02)


def test_the_medicines_are_at_the_ruled_doses_from_the_day_the_cause_was_found() -> None:
    rng = random.Random(3)
    seen: dict[str, set[str | None]] = {drug: set() for drug in OURS}
    for _ in range(400):
        for m in kidney_cause.medicines_for(rng, LUPUS, False, CFG):
            seen[m.drug].add(m.drugref)
            assert m.started == LUPUS.onset and m.stopped is None and m.directions == "daily"
            assert (m.strength, m.pbs_code) == DOSES[m.drug]
            assert m.form and m.strength in m.form
    # Coded with the drug's own moiety, but for the share of rows a clinician typed.
    for drug in OURS:
        assert seen[drug] == {moiety_of(drug), None}


def test_no_other_named_cause_has_a_medicine() -> None:
    rng = random.Random(4)
    for concept in kidney_cause.CONCEPTS:
        if concept != "lupus_nephritis":
            cause = replace(LUPUS, concept=concept)
            assert kidney_cause.medicines_for(rng, cause, False, CFG) == ()


def test_a_record_with_lupus_nephritis_lists_its_medicines(
    named: list[PatientRecord], monkeypatch: pytest.MonkeyPatch
) -> None:
    # Lupus nephritis is rare: patients with another cause are given it, drawn again.
    monkeypatch.setattr(kidney_cause, "cause_of", lambda *_: "lupus_nephritis")
    for r in named[:20]:
        bare = replace(
            r,
            conditions=tuple(c for c in r.conditions if c.concept not in kidney_cause.CONCEPTS),
            medications=tuple(m for m in r.medications if m.drug not in OURS),
        )
        out = kidney_cause.recorded(bare, SPEC.seed, START)
        cause = next(c for c in out.conditions if c.concept == "lupus_nephritis")
        added = [m for m in out.medications if m.drug in OURS]
        assert all(m.started == cause.onset for m in added)
        if not r.has("haemodialysis"):
            assert "hydroxychloroquine" in {m.drug for m in added}, r.person.id
        assert [m for m in out.medications if m.drug not in OURS] == list(bare.medications)
        assert list(out.medications) == sorted(out.medications, key=lambda m: (m.started, m.drug))


def test_in_the_cohort_only_lupus_nephritis_has_them(cohort: list[PatientRecord]) -> None:
    for r in cohort:
        taking = {m.drug for m in r.medications} & set(OURS)
        if _cause(r) != "lupus_nephritis":
            assert not taking, r.person.id
        elif not r.has("haemodialysis"):
            assert "hydroxychloroquine" in taking, r.person.id


def test_no_sglt2_inhibitor_is_suggested_where_the_pbs_excludes_the_cause(
    named: list[PatientRecord],
) -> None:
    excluded = set(CFG["no_sglt2_inhibitor"])
    assert excluded == {"polycystic_kidney_disease", "lupus_nephritis", "anca_vasculitis"}
    suggested = {True: 0, False: 0}
    for r in named:
        for letter in _letters(r):
            if "Suggest an SGLT2 inhibitor" in letter.text:
                suggested[_cause(r) in excluded] += 1
    assert suggested[True] == 0 and suggested[False] >= 3, suggested


def test_no_sglt2_inhibitor_is_continued_for_the_kidneys_where_the_pbs_excludes_the_cause(
    named: list[PatientRecord],
) -> None:
    # A patient who takes one already keeps it, but the letter gives the kidneys as the
    # reason only where the PBS does. One patient seen at an eGFR of 20 to 30 is given each cause.
    r = next(
        x
        for x in named
        if _letters(x)
        and not x.has("haemodialysis")
        and "kidney replacement" not in _letters(x)[0].text
    )
    day = _letters(r)[0].written.date()
    taken = MedicationEntry("dapagliflozin", "sglt2_inhibitor", (), date(2020, 1, 1))
    for concept in kidney_cause.CONCEPTS:
        conditions = tuple(
            replace(c, concept=concept) if c.concept in kidney_cause.CONCEPTS else c
            for c in r.conditions
        )
        given = replace(r, conditions=conditions, medications=(*r.medications, taken))
        zone = ZoneInfo("Australia/Sydney")
        d = _nephrology_letter(Context(given, day), random.Random(1), zone, lambda _: 1)
        assert "dapagliflozin" in d.text
        listed = concept not in CFG["no_sglt2_inhibitor"]
        assert ("SGLT2 inhibitor for kidney protection" in d.text) == listed, concept
