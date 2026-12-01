"""The bundled name lists: how they are built, and what a cohort reads from them."""

from __future__ import annotations

from synthetichealthdata.cohort.namelist import display, given_names, plausible, surnames
from synthetichealthdata.cohort.spec import name_pool


def test_a_name_in_capitals_is_written_as_a_person_writes_it() -> None:
    assert display("SMITH") == "Smith"
    assert display("ANNE-MARIE") == "Anne-Marie"
    assert display("D'ARCY") == "D'Arcy"
    # The census table drops spaces and apostrophes; the commonest are put back.
    assert display("MCDONALD") == "McDonald"
    assert display("OBRIEN") == "O'Brien"
    assert display("STJOHN") == "St John"
    # "Mc" alone, and names that only begin like one, are left as they are.
    assert display("MC") == "Mc"
    assert display("MACDONALD") == "Macdonald"
    assert display("OLIVER") == "Oliver"


def test_given_names_are_totalled_over_the_years_and_the_rare_ones_dropped() -> None:
    rows = [
        ("female", "SUSAN", 60),
        ("female", "SUSAN", 50),  # another year
        ("female", "ZSUZSANNA", 1),
        ("male", "KIM", 100),
        ("female", "KIM", 99),
        ("male", "A", 500),  # an initial is not a name
    ]
    assert given_names(rows, minimum=100) == [("Kim", "male"), ("Susan", "female")]


def test_surnames_are_the_commonest_left_after_the_filter() -> None:
    table = [
        {"name": "SMITH", "rank": "1", "pcthispanic": "2.4"},
        {"name": "GARCIA", "rank": "2", "pcthispanic": "92.03"},
        {"name": "NGUYEN", "rank": "3", "pcthispanic": "0.6"},
        {"name": "RARE", "rank": "4", "pcthispanic": "(S)"},  # suppressed: too few to publish
        {"name": "JONES", "rank": "5", "pcthispanic": "2.3"},
        {"name": "ALL OTHER NAMES", "rank": "0", "pcthispanic": "13.67"},
    ]
    assert surnames(table, top=3, hispanic_below=50.0) == ["Nguyen", "Rare", "Smith"]


def test_plausible_names() -> None:
    assert plausible("O'Brien") and plausible("St John") and plausible("Anne-Marie")
    assert not plausible("A K") and not plausible("smith") and not plausible("X Æ A-12")


def test_the_bundled_lists_hold_distinct_plausible_names() -> None:
    female, male, family = name_pool()
    assert len(female) > 500 and len(male) > 500 and len(family) == 5000
    for names in (female, male, family):
        assert list(names) == sorted(set(names))
        assert all(plausible(name) for name in names)
    assert "Susan" in female and "David" in male
    assert {"Smith", "Nguyen", "McDonald", "O'Brien"} <= set(family)
