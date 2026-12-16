"""The admission at diagnosis of a child's type 1 diabetes (cohort/diabetes_admission.py): how
the child reached hospital, ketoacidosis and its severity, the results on arrival, the days in
hospital. The shares are diabetes.toml's [admission]; nothing here states one of its own."""

from __future__ import annotations

import math
import random
from collections import Counter
from datetime import date, timedelta
from zoneinfo import ZoneInfo

import pytest

from synthetichealthdata.cohort import childdata
from synthetichealthdata.cohort.diabetes_admission import DiabetesAdmission, draw_admission
from synthetichealthdata.cohort.workdays import is_working_day

CFG = childdata.diabetes()
A, R = CFG["admission"], CFG["admission"]["results"]
ZONE = ZoneInfo("Australia/Brisbane")
ONSET = date(2024, 3, 13)
N = 4000


def _draw(seed: int, years: float = 8.0, busy: frozenset[date] = frozenset()) -> DiabetesAdmission:
    born = ONSET - timedelta(days=round(years * 365.25))
    return draw_admission(
        random.Random(seed), born, ONSET, busy, ZONE, CFG, childdata.ed(), childdata.ward()
    )


def _within(share: float, n: int = N) -> float:
    """Four standard errors of a share drawn `n` times: a tolerance from the sample's size."""
    return 4 * math.sqrt(share * (1 - share) / n)


@pytest.fixture(scope="module")
def stays() -> list[DiabetesAdmission]:
    return [_draw(seed) for seed in range(N)]


def test_the_same_stream_gives_the_same_stay() -> None:
    assert _draw(7) == _draw(7)


def test_the_routes_keep_their_shares(stays: list[DiabetesAdmission]) -> None:
    routes = Counter(s.route for s in stays)
    same_day = A["gp_first"] * A["same_day"]
    delayed = A["gp_first"] * (1 - A["same_day"])
    assert routes["direct"] / N == pytest.approx(1 - A["gp_first"], abs=_within(0.25))
    assert routes["same_day"] / N == pytest.approx(same_day, abs=_within(same_day))
    assert routes["delayed"] / N == pytest.approx(delayed, abs=_within(delayed))


@pytest.mark.parametrize("years", [1.0, 3.0, 7.0, 12.0, 17.0])
def test_ketoacidosis_follows_the_age(years: float) -> None:
    share = next(s for age, s in reversed(A["dka_by_age"]) if years >= age)
    dka = sum(_draw(seed, years).dka != "none" for seed in range(N)) / N
    assert dka == pytest.approx(share, abs=_within(share))


def test_the_severity_keeps_its_shares(stays: list[DiabetesAdmission]) -> None:
    dka = [s.dka for s in stays if s.dka != "none"]
    for severity, share in A["severity"].items():
        assert dka.count(severity) / len(dka) == pytest.approx(share, abs=_within(share, len(dka)))


def test_intensive_care_is_for_severe_ketoacidosis_and_any_under_2() -> None:
    for years in (1.0, 8.0):
        for s in (_draw(seed, years) for seed in range(600)):
            needs = s.dka == "severe" or (s.dka != "none" and years < A["intensive_care_under"])
            low, high = A["intensive_care_days"]
            assert (low <= s.intensive_care_days <= high) if needs else s.intensive_care_days == 0
            assert s.intensive_care_days < (s.home - s.arrived.date()).days or not needs


def test_the_days_in_hospital_keep_their_quartiles(stays: list[DiabetesAdmission]) -> None:
    for group, curve in A["stay_days"].items():
        days = sorted(
            (s.home - s.arrived.date()).days for s in stays if (s.dka != "none") == (group == "dka")
        )
        quartiles = [days[len(days) * k // 4] for k in (1, 2, 3)]
        wanted = [d for share, d in curve if share in (0.25, 0.5, 0.75)]
        assert all(abs(got - want) <= 1 for got, want in zip(quartiles, wanted, strict=True)), group
        assert curve[0][1] <= days[0] and days[-1] <= curve[-1][1]


def test_the_results_are_those_of_the_class(stays: list[DiabetesAdmission]) -> None:
    """A "moderate" ketoacidosis has a pH and a bicarbonate of that class, and ketones of 3 or
    more; a child not in ketoacidosis has neither acidosis nor such ketones."""
    for s in stays:
        low, high = R["ph"][s.dka]
        assert low <= s.ph <= high
        low, high = R["bicarbonate"][s.dka]
        assert low <= s.bicarbonate <= high
        low, high = R["ketones"]["none" if s.dka == "none" else "dka"]
        assert low <= s.ketones <= high
        assert R["glucose"]["low"] <= s.glucose <= R["glucose"]["high"]
        assert R["hba1c"]["low"] <= s.hba1c <= R["hba1c"]["high"]
        assert s.triage == A["triage"][s.dka]


def test_the_times_follow_each_other(stays: list[DiabetesAdmission]) -> None:
    low, high = A["gp_visit_days"]
    first, last = A["discharge_hours"]
    for s in stays:
        assert s.arrived < s.admitted < s.discharged
        assert s.arrived.date() >= ONSET
        assert first <= s.discharged.hour <= last
        assert low <= (s.gp_visit - s.home).days <= high
        assert s.away == {
            s.arrived.date() + timedelta(days=k)
            for k in range((s.home - s.arrived.date()).days + 1)
        }


def test_a_same_day_referral_is_seen_on_a_working_day_hours_before(
    stays: list[DiabetesAdmission],
) -> None:
    referred = [s for s in stays if s.route == "same_day"]
    for s in referred:
        assert s.gp_seen is not None and is_working_day(s.gp_seen.date())
        assert timedelta(0) < s.arrived - s.gp_seen <= timedelta(hours=3)
    with_glucose = sum(s.fingerprick is not None for s in referred) / len(referred)
    assert with_glucose == pytest.approx(A["fingerprick"], abs=_within(0.83, len(referred)))
    assert all(s.fingerprick is None or s.fingerprick >= 11.1 for s in referred)


def test_a_delayed_referral_was_seen_days_before(stays: list[DiabetesAdmission]) -> None:
    delayed = [s for s in stays if s.route == "delayed"]
    days = sorted((s.arrived.date() - s.gp_seen.date()).days for s in delayed if s.gp_seen)
    assert len(days) == len(delayed)
    assert all(s.fingerprick is None for s in delayed)
    assert all(s.gp_seen is not None and is_working_day(s.gp_seen.date()) for s in delayed)
    # Median 2 days and 0.27 over 5 (a visit moved off a Sunday is a day earlier).
    assert days[0] >= 1 and days[-1] <= 33 and days[len(days) // 2] in (2, 3)
    assert sum(d > 5 for d in days) / len(days) == pytest.approx(0.27, abs=0.06)


def test_a_child_who_came_straight_saw_no_gp(stays: list[DiabetesAdmission]) -> None:
    assert all(s.gp_seen is None and s.fingerprick is None for s in stays if s.route == "direct")


def test_the_stay_keeps_clear_of_the_days_already_taken() -> None:
    """The child is not at the practice while in hospital: the arrival moves on past a day
    taken, and a GP visit before it is on a free day."""
    busy = frozenset(ONSET + timedelta(days=k) for k in (-2, -1, 0, 3, 6))
    for seed in range(400):
        s = _draw(seed, busy=busy)
        assert not s.away & busy
        assert s.gp_seen is None or s.route == "same_day" or s.gp_seen.date() not in busy
        assert s.arrived.date() >= ONSET
