from __future__ import annotations

import random
from collections import Counter

import pytest

from synthetichealthdata.medical import (
    chapters,
    chapters_for,
    facilities,
    random_diagnosis,
    random_facility,
    random_speciality,
    rubrics,
    specialties,
    specialty_fits,
    writes_letters,
)


def draws(n: int = 2000, **kwargs: object) -> list[dict[str, object]]:
    rng = random.Random(7)
    return [random_diagnosis(rng=rng, **kwargs) for _ in range(n)]  # type: ignore[arg-type]


def test_rubrics_are_clean_and_exclude_process_codes() -> None:
    all_rubrics = rubrics()
    assert 600 < len(all_rubrics) < 700
    assert all('"' not in r.code + r.issue for r in all_rubrics)
    assert all(r.code[0].isalpha() and r.code[1:].isdigit() for r in all_rubrics)
    codes = {r.code for r in all_rubrics}
    assert {"T90", "K86", "P76"} <= codes
    assert not {"A96", "A97", "A98"} & codes


def test_every_mapped_specialty_is_on_the_medical_board_list() -> None:
    known = {sub or spec for spec, sub in specialties()}
    mapped = {s for c in chapters().values() for s in c.specialties}
    assert mapped - known == set()


def test_specialist_diagnoses_come_from_their_chapters() -> None:
    assert {d["chapter"] for d in draws(300, domain="Cardiology", sex="male", age=60)} <= {"K"}
    assert {d["chapter"] for d in draws(300, domain="Psychiatry", sex="female", age=30)} == {"P"}
    assert chapters_for("Paediatric Cardiology") == ({"K"}, True)
    assert chapters_for("Anaesthesia") == (set(chapters()), False)


def test_sex_and_age_limits_hold() -> None:
    man = Counter(d["chapter"] for d in draws(sex="male", age=50))
    assert man["W"] == man["X"] == 0 and man["Y"] > 0
    woman = Counter(d["chapter"] for d in draws(sex="female", age=70))
    assert woman["Y"] == 0 and woman["W"] == 0 and woman["X"] > 0
    adult_codes = {d["code"] for d in draws(5000, age=40)}
    assert not {"A16", "A93", "P22", "T04"} & adult_codes
    assert "P05" not in {d["code"] for d in draws(5000, age=8)}


def test_impossible_combinations_return_nothing() -> None:
    assert random_diagnosis(domain="Maternal-Fetal Medicine", sex="male", age=40) == {}


def test_legacy_flags_still_work() -> None:
    legacy = Counter(d["chapter"] for d in draws())
    assert legacy["W"] == legacy["X"] == legacy["Y"] == 0
    female = Counter(d["chapter"] for d in draws(include_female_only=True))
    assert female["X"] > 0 and female["Y"] == 0
    found = random_diagnosis(domain="Cardiology")
    assert found["domain"] == "Cardiology" and found["issue"]


def test_draws_are_reproducible() -> None:
    a = [random_diagnosis(rng=random.Random(1), sex="female", age=50) for _ in range(3)]
    b = [random_diagnosis(rng=random.Random(1), sex="female", age=50) for _ in range(3)]
    assert a == b


def test_specialities_and_facilities() -> None:
    assert random_speciality(1.0) == "General Practice"
    rng = random.Random(3)
    all_facilities = facilities()
    assert len(all_facilities) > 1300
    assert all(f["name"] != "NAME" for f in all_facilities)
    qld = random_facility(state="qld", rng=rng)
    assert qld["state"] == "QLD" and qld["provider_number"]
    assert random_facility(postcode="0000") == {}
    assert random_facility(sector="private", rng=rng)["sector"] == "private"


@pytest.mark.parametrize("name", ["General Practice", "Endocrinology", "Urology"])
def test_common_specialties_have_chapters(name: str) -> None:
    found, _ = chapters_for(name)
    assert found != set(chapters()) or name == "General Practice"


def test_age_bound_problems_and_specialties() -> None:
    child = {d["code"] for d in draws(5000, sex="female", age=7)}
    assert not {"F84", "P70", "K75", "T90", "P15", "X76"} & child
    assert specialty_fits("Paediatric Endocrinology", 8)
    assert not specialty_fits("Paediatric Endocrinology", 36)
    assert not specialty_fits("Geriatric Medicine", 40)
    assert specialty_fits("Cardiology", 40)


def test_letter_writers_and_social_problems_by_age() -> None:
    assert not writes_letters("Anaesthesia") and not writes_letters("Microbiology")
    assert writes_letters("Cardiology")
    known = {sub or spec for spec, sub in specialties()}
    from synthetichealthdata.medical import _map

    assert set(_map()["letters"]["exclude"]) <= known
    child = {d["code"] for d in draws(5000, age=9)}
    assert not {"Z15", "Z16", "Z06"} & child
