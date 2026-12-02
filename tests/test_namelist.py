"""The bundled name lists: how they are built, and what a cohort reads from them."""

from __future__ import annotations

import random
import zipfile
from pathlib import Path

import pytest

from synthetichealthdata.cohort.namelist import (
    _baby_rows,
    checked,
    display,
    given_names,
    plausible,
    surnames,
)
from synthetichealthdata.cohort.people import draw_name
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
    # Each part of a double name is written so.
    assert display("MCDONALD-SMITH") == "McDonald-Smith"
    assert display("SMITH MCDONALD") == "Smith McDonald"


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
    # Exactly the knob is left out; just under it is kept.
    edge = [
        {"name": "HALF", "rank": "1", "pcthispanic": "50.0"},
        {"name": "UNDER", "rank": "2", "pcthispanic": "49.99"},
    ]
    assert surnames(edge, top=3, hispanic_below=50.0) == ["Under"]


def test_a_file_that_is_not_the_published_one_is_refused(tmp_path: Path) -> None:
    other = tmp_path / "names.zip"
    other.write_bytes(b"a partial download")
    with pytest.raises(ValueError, match="is not names"):
        checked(other, "names.zip")
    # A yearly file is of girls or of boys by its name; any other name is refused, not guessed.
    archive = tmp_path / "babies.zip"
    with zipfile.ZipFile(archive, "w") as zipped:
        zipped.writestr("Baby Names/female_cy1944_top.csv", "Given Name,Amount\nMARY,5\n")
        zipped.writestr("Baby Names/girls_cy1945.csv", "Given Name,Amount\nSUSAN,5\n")
    with pytest.raises(ValueError, match="girls_cy1945"):
        list(_baby_rows(archive))


def test_plausible_names() -> None:
    assert plausible("O'Brien") and plausible("St John") and plausible("Anne-Marie")
    assert not plausible("A K") and not plausible("smith") and not plausible("X Æ A-12")


def test_the_bundled_lists_hold_distinct_plausible_names() -> None:
    female, male, family = name_pool()
    assert len(female) > 500 and len(male) > 500 and len(family) == 5000
    for names in (female, male, family):
        assert list(names) == sorted(set(names))
        assert all(plausible(name) for name in names)
        # ASCII only: nothing pairs a given name with a surname of its script any more.
        assert all(name.isascii() for name in names)
    assert "Susan" in female and "David" in male
    assert {"Smith", "Nguyen", "McDonald", "O'Brien"} <= set(family)
    # The surnames most borne by people of Hispanic origin are left out (`HISPANIC_BELOW`).
    assert not {"Garcia", "Rodriguez", "Delacruz"} & set(family)


def test_a_given_name_is_drawn_from_the_list_of_the_patients_sex() -> None:
    female, male, family = name_pool()
    rng = random.Random(1)
    women = {draw_name(rng, "female") for _ in range(200)}
    men = {draw_name(rng, "male") for _ in range(200)}
    assert {given for _, given in women} <= set(female)
    assert {given for _, given in men} <= set(male)
    assert {surname for surname, _ in women | men} <= set(family)
    # The two lists share a few names (Kim), and no more: most drawn are of one sex only.
    assert len({given for _, given in women} - set(male)) > 150
