"""Who has a new glomerular disease, which and when, and the laboratory's tests for it (issue 120,
part D). Ruled 2026-12-27: the published rates, and a multiplier on the command line. See
docs/superpowers/specs/2026-12-27-glomerular-adult-design.md."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from synthetichealthdata.cohort import glomerular
from synthetichealthdata.cohort.analytes import ANALYTES
from synthetichealthdata.cohort.glomerular import ANCA, IGA, Onset, drawn, rate
from synthetichealthdata.cohort.hl7_codes import LOINC
from synthetichealthdata.cohort.panels import PANELS
from synthetichealthdata.cohort.spec import stream

START, END = date(2023, 11, 1), date(2026, 11, 1)
MEN = 200_000


def _cases(times: float) -> dict[int, Onset]:
    """Those of `MEN` men of 45 with a disease in three years, at `times` the published rate."""
    found = {}
    for i in range(MEN):
        onset = drawn(stream(1, "glomerular", i), times, 45, "male", START, END)
        if onset is not None:
            found[i] = onset
    return found


@pytest.fixture(scope="module")
def cases() -> dict[int, dict[int, Onset]]:
    return {times: _cases(times) for times in (1, 20, 1000)}


def test_rates_by_age_add_up_to_the_published_rate() -> None:
    p = glomerular.parameters()["population"]
    adults = sum(p["male"]) + sum(p["female"])
    for disease, published in ((IGA, 1.41), (ANCA, 1.18)):
        new = sum(
            rate(disease, age, sex) * people
            for sex in ("male", "female")
            for age, people in zip(p["from_age"], p[sex], strict=True)
        )
        assert new / adults * 100_000 == pytest.approx(published, rel=1e-6)


def test_iga_is_a_disease_of_men_in_middle_life_and_vasculitis_of_the_old() -> None:
    assert rate(IGA, 45, "male") * 100_000 == pytest.approx(3.21, abs=0.02)
    assert rate(IGA, 45, "female") * 100_000 == pytest.approx(1.29, abs=0.02)
    assert rate(ANCA, 75, "male") > 5 * rate(ANCA, 45, "male")


def test_a_higher_multiplier_keeps_everyone_on_the_same_day(
    cases: dict[int, dict[int, Onset]],
) -> None:
    assert cases[1] and len(cases[20]) > len(cases[1])
    assert all(cases[20][i] == onset for i, onset in cases[1].items())
    assert all(cases[1000][i] == onset for i, onset in cases[20].items())


def test_the_number_drawn_is_the_rate_times_the_multiplier(
    cases: dict[int, dict[int, Onset]],
) -> None:
    years = (END - START).days / 365.25
    for times in (20, 1000):
        expected = MEN * times * years * sum(rate(d, 45, "male") for d in (IGA, ANCA))
        # At 1,000 times the rate about one in eight has one, so the chance that falls short of
        # rate times years (nobody has it twice) shows: 1 - exp(-x) for x.
        expected = MEN * (1 - 2.718281828 ** (-expected / MEN))
        assert abs(len(cases[times]) - expected) < 4 * expected**0.5
    both = {o.disease for o in cases[1000].values()}
    assert both == {IGA, ANCA}


def test_none_at_zero() -> None:
    assert not any(
        drawn(stream(1, "glomerular", i), 0, 45, "male", START, END) for i in range(20_000)
    )


def test_none_before_the_18th_birthday() -> None:
    """The start is the birthday of one who turns 18 in the history, 60 days before its end."""
    birthday = END - timedelta(days=60)
    onsets = [
        drawn(stream(1, "glomerular", i), 1000, 18, "male", birthday, END) for i in range(20_000)
    ]
    days = {o.day for o in onsets if o is not None}
    assert days and min(days) >= birthday and max(days) < END


def test_none_where_no_day_is_left() -> None:
    assert drawn(stream(1, "glomerular", 1), 1000, 18, "male", END, END) is None


@pytest.mark.parametrize(
    ("key", "highest_normal", "unit", "loinc"),
    [
        ("anti_mpo", 3.5, "[IU]/mL", "6969-0"),
        ("anti_pr3", 2.0, "[IU]/mL", "6968-2"),
        ("anti_gbm", 7.0, "U/mL", "49774-3"),
    ],
)
def test_the_laboratory_reports_the_antibodies(
    key: str, highest_normal: float, unit: str, loinc: str
) -> None:
    """Normal just under the laboratory's limit and high just over it, for both sexes."""
    analyte = ANALYTES[key]
    assert (analyte.unit, analyte.decimals, LOINC[key]) == (unit, 1, loinc)
    for sex in ("female", "male"):
        assert analyte.flag(highest_normal - 0.1, sex, 45) == "N"
        assert analyte.flag(highest_normal + 0.1, sex, 45) == "H"


def test_the_panels_of_the_antibodies() -> None:
    assert PANELS["ANCA"][1:] == ("CH", ("anti_mpo", "anti_pr3"))
    assert PANELS["GBM"][1:] == ("CH", ("anti_gbm",))
