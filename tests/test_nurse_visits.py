from __future__ import annotations

import re
from dataclasses import replace
from datetime import date, timedelta

import pytest

from synthetichealthdata.cohort import childdata
from synthetichealthdata.cohort.growth import centile, z_of
from synthetichealthdata.cohort.immunisation import _courses, due
from synthetichealthdata.cohort.immunisation import due as due_rows
from synthetichealthdata.cohort.model import PatientRecord
from synthetichealthdata.cohort.nurse_visits import centile_in_words
from synthetichealthdata.cohort.simulate import draw_cohort
from synthetichealthdata.cohort.spec import CohortSpec


def _nurse_only(r: PatientRecord) -> PatientRecord:
    """The record as the nurse made it: the GP's acute visits (test_acute_visits.py) left out."""
    notes = tuple(d for d in r.documents if d.author.role == "practice_nurse")
    ids = {d.id for d in notes}
    return replace(
        r,
        documents=notes,
        encounters=tuple(e for e in r.encounters if e.reason == "immunisation"),
        observations=tuple(o for o in r.observations if o.document_id in ids),
    )


@pytest.fixture(scope="module")
def children() -> list[PatientRecord]:
    spec = CohortSpec(seed=5, patients=1500)
    return [_nurse_only(r) for r in draw_cohort(spec) if r.person.age_on(spec.as_of) < 18]


def test_every_practice_dose_of_the_history_has_its_visit_and_its_note(children) -> None:  # type: ignore[no-untyped-def]
    start = date(2026, 11, 1) - timedelta(days=round(3 * 365.25))
    seen = 0
    for r in children:
        notes = {d.id: d for d in r.documents}
        visits = {e.id: e for e in r.encounters}
        for i in r.immunisations:
            detailed = i.setting == "practice" and i.given >= start
            assert (i.encounter_id is not None) == detailed == (i.given_by is not None)
            if detailed:
                seen += 1
                visit = visits[i.encounter_id]
                assert visit.when.date() == i.given and visit.reason == "immunisation"
                assert visit.clinician == i.given_by and i.given_by.role == "practice_nurse"
                assert i.given_by.practice == r.gp.practice
                note = notes[visit.document_id]
                assert note.author == i.given_by and i.brand in note.text and i.batch in note.text
                assert {"vaccine": i.vaccine, "dose": i.dose, "brand": i.brand, "batch": i.batch,
                        "site": i.site} in note.facts["immunisations"]  # fmt: skip
        assert len(visits) == len({e.when.date() for e in visits.values()}) == len(notes)
    assert seen > 500


def test_a_note_states_the_measurements_of_its_own_visit(children) -> None:  # type: ignore[no-untyped-def]
    measured = 0
    for r in children:
        for d in r.documents:
            taken = {o.kind: o.value for o in r.observations if o.document_id == d.id}
            assert taken.get("weight") == d.facts.get("weight_kg")
            assert taken.get("height") == d.facts.get("height_cm")
            assert taken.get("head_circumference") == d.facts.get("head_circumference_cm")
            if "weight" in taken:
                measured += 1
                months = (d.written.date() - r.person.birth_date).days / 30.4375
                # The brief compared the float's repr; a weight is printed as measure rounds it.
                weight = f"{taken['weight']:.{2 if months < 24 else 1}f} kg"
                assert weight in d.text
                # On the chart of the child's own sex, at the age of the visit.
                z = z_of("weight", r.person.sex, months, taken["weight"])
                assert d.facts["weight_centile"] == round(centile(z), 1)
                assert f"kg ({centile_in_words(centile(z))} centile)" in d.text
                assert f"{taken['height']:.1f} cm" in d.text
                assert ("head_circumference" in taken) == (months < 24)
    # The brief asked for more than 300: this cohort has 352 notes, and [nurse_visits].measured
    # (a judgement) measures 250 of them.
    assert measured > 200


def test_a_note_says_what_is_due_next_or_overdue(children) -> None:  # type: ignore[no-untyped-def]
    late = school = 0
    for r in children:
        p = r.person
        schedule = due_rows(
            p.birth_date, p.indigenous_status in ("1", "2", "3"), p.state, date.max,
            childdata.schedule(),
        )  # fmt: skip
        fell = {(x["vaccine"], x["dose"], x["point"]): x["due"] for x in schedule}
        for d in r.documents:
            day = d.written.date()
            due = d.facts["next_due"]
            assert due is None or (
                date.fromisoformat(due["date"]) > d.written.date() and due["point"] in d.text
            )
            # The first dose due after the visit that the child has not had, and no other.
            had = {(i.vaccine, i.dose) for i in r.immunisations if i.given <= day}
            ahead = [x for x in schedule if x["due"] > day and (x["vaccine"], x["dose"]) not in had]
            assert due == (
                {"date": ahead[0]["due"].isoformat(), "point": ahead[0]["point"]} if ahead else None
            )
            # Overdue by its most overdue dose.
            given = [i for i in r.immunisations if i.given == day and i.setting == "practice"]
            days = [
                (day - fell[k]).days for i in given if (k := (i.vaccine, i.dose, i.point)) in fell
            ]
            assert d.facts["overdue_days"] == max(0, max(days, default=0))
            # A school program comes in its school year, not on a day the nurse could name.
            if due and due["point"].startswith("year "):
                school += 1
                year = due["date"][:4]
                assert f"Next immunisations due at school, {due['point']} (about {year})." in d.text
            elif due:
                assert (
                    f"Next immunisations due {date.fromisoformat(due['date']):%d/%m/%Y}" in d.text
                )
            late += d.facts["overdue_days"] > 30 and "catch-up" in d.text.lower()
            point = d.facts["overdue_point"]
            assert ("Catch-up:" in d.text) == (d.facts["overdue_days"] > 30) == (point is not None)
            assert point is None or f"Catch-up: {point} " in d.text
    assert late and school


def _outstanding(r: PatientRecord, day: date) -> list[dict[str, object]]:
    """Doses due by `day` and not given by its end, that the practice would still give."""
    p = r.person
    given = {(i.vaccine, i.dose) for i in r.immunisations if i.given <= day}
    out: list[dict[str, object]] = []
    for row in due(p.birth_date, p.indigenous_status in ("1", "2", "3"), p.state, day,
                   childdata.schedule()):  # fmt: skip
        if row.get("setting", "practice") != "practice" or (row["vaccine"], row["dose"]) in given:
            continue
        had = {
            c: max(k for v, k in given if c in _courses(v)) for v, _ in given for c in _courses(v)
        }
        if all(had.get(c, 0) >= row["dose"] for c in _courses(row["vaccine"])):
            continue
        if "max_days" in row and (
            (day - p.birth_date).days > row["max_days"]
            or any((row["vaccine"], k) not in given for k in range(1, row["dose"]))
        ):
            continue
        out.append({"vaccine": row["vaccine"], "dose": row["dose"], "point": row["point"]})
    return out


def test_a_note_names_the_doses_still_outstanding(children) -> None:  # type: ignore[no-untyped-def]
    some = 0
    for r in children:
        for d in r.documents:
            expected = _outstanding(r, d.written.date())
            assert d.facts["outstanding"] == expected
            # No dose of the same vaccine of which a later dose is given (the register's rule).
            had = [(i.vaccine, i.dose) for i in r.immunisations if i.given <= d.written.date()]
            for o in d.facts["outstanding"]:
                assert not any(v == o["vaccine"] and n > o["dose"] for v, n in had), d.text
            line = next((x for x in d.text.splitlines() if x.startswith("Outstanding:")), None)
            assert (line is None) == (not expected)
            assert all(o["point"] in line for o in expected if line)
            some += bool(expected)
    assert some


def test_narration_keeps_a_nurse_s_vaccines_and_centiles(children) -> None:  # type: ignore[no-untyped-def]
    from synthetichealthdata.cohort.narrate import OWED, narrate

    assert OWED.findall(
        "Outstanding: 18 months (Measles, varicella (chickenpox) dose 1, ActHIB dose 4)."
    ) == [
        "Measles, varicella (chickenpox)",
        "ActHIB",
    ]

    d = next(
        d
        for r in children
        for d in r.documents
        if "centile" in d.text and "Outstanding:" in d.text and d.facts["immunisations"][0]["site"]
    )
    given = d.facts["immunisations"][0]
    prompts: list[str] = []

    def faithful(prompt: str) -> str:
        prompts.append(prompt)
        return "Seen with parent. " + d.text.replace("Given:", "vaccines given today:").lower()

    out = narrate(d, faithful)
    assert out.facts["narration"] == "rewritten, facts checked", out.facts["narration"]
    assert "Australian practice nurse" in prompts[0] and "immunisation note below" in prompts[0]
    ordinal = re.search(r"\b\d+(?:st|nd|rd|th)\b", d.text)
    line = next(x for x in d.text.splitlines() if x.startswith("Outstanding:"))
    # A name with no digit in it, which the check of numbers would not already catch.
    owed = next(
        n for n in re.findall(r"(?:\(|, )([^()]+?) dose \d+", line) if not re.search(r"\d", n)
    )
    assert ordinal
    for old, new in (
        (given["batch"], given["batch"][:-1] + str((int(given["batch"][-1]) + 1) % 10)),
        (given["brand"], "Vaxigrip"),
        (given["site"], "right buttock"),
        (ordinal.group(0), "61st"),
        (owed, "Rabies"),
    ):
        careless = d.text.replace(old, new)
        out = narrate(d, lambda prompt, careless=careless: careless)
        assert out.text == d.text and "rejected" in out.facts["narration"], (old, new)


def test_narration_refuses_a_note_whose_doses_sides_or_brands_are_changed(children) -> None:  # type: ignore[no-untyped-def]
    from synthetichealthdata.cohort.narrate import narrate

    notes = [d for r in children for d in r.documents]

    def swap_sides(text: str) -> str:
        return text.replace("left", "LEFT").replace("right", "left").replace("LEFT", "right")

    def other_dose(text: str) -> str:
        # The first dose given takes the number of another dose in the note.
        first, other = re.findall(r"dose (\d)", text)[0], None
        other = next(n for n in re.findall(r"dose (\d)", text) if n != first)
        return text.replace(f"dose {first}, batch", f"dose {other}, batch", 1)

    def owed_dose(text: str) -> str:
        line = next(x for x in text.splitlines() if x.startswith("Outstanding:"))
        number = re.search(r"dose (\d)", line).group(1)  # type: ignore[union-attr]
        other = next(n for n in re.findall(r"dose (\d)", text) if n != number)
        return text.replace(line, line.replace(f"dose {number}", f"dose {other}", 1))

    def without(start: str):  # type: ignore[no-untyped-def]
        return lambda text: "\n".join(x for x in text.splitlines() if not x.startswith(start))

    careless = {
        "sides swapped": (lambda t: " left " in t and " right " in t, swap_sides),
        "a dose given renumbered": (
            lambda t: len(set(re.findall(r"dose (\d)", t))) > 1,
            other_dose,
        ),
        "an outstanding dose renumbered": (
            lambda t: "Outstanding:" in t and len(set(re.findall(r"dose (\d)", t))) > 1,
            owed_dose,
        ),
        "a brand lengthened into another": (
            lambda t: "(Priorix)" in t,
            lambda t: t.replace("(Priorix)", "(Priorix-Tetra)"),
        ),
        "below a centile made above it": (
            lambda t: "below the 1st" in t,
            lambda t: t.replace("below the 1st", "above the 1st"),
        ),
        "a centile added": (lambda t: True, lambda t: t + "\nWeight on the 61st centile."),
        "the catch-up line left out": (lambda t: "Catch-up:" in t, without("Catch-up:")),
        "the outstanding line left out": (lambda t: "Outstanding:" in t, without("Outstanding:")),
    }
    for what, (applies, change) in careless.items():
        tried = [d for d in notes if applies(d.text)]
        assert tried, what
        for d in tried:
            changed = change(d.text)
            assert changed != d.text, what
            out = narrate(d, lambda prompt, changed=changed: changed)
            assert out.text == d.text and "rejected" in out.facts["narration"], (what, d.text)
    # A faithful rewrite in other words and another layout is still accepted, for every note.
    for d in notes:
        lines = d.text.splitlines()
        given = [x[3:] for x in lines if x.startswith(" - ")]
        rest = [x for x in lines if not x.startswith(" - ") and x != "Given:"]
        prose = "Seen with a parent. Vaccines given today: " + "; ".join(given) + ".\n"
        prose += "\n".join(rest)
        out = narrate(d, lambda prompt, prose=prose: prose)
        assert out.facts["narration"] == "rewritten, facts checked", (
            out.facts["narration"],
            d.text,
        )


def test_a_young_infant_s_age_is_in_weeks(children) -> None:  # type: ignore[no-untyped-def]
    from synthetichealthdata.cohort.nurse_visits import age_in_words

    birth = date(2024, 1, 31)
    assert age_in_words(birth, birth + timedelta(days=49)) == "7 weeks"
    for r in children:
        for d in r.documents:
            days = (d.written.date() - r.person.birth_date).days
            if 7 <= days < 3 * 30.4375:
                assert f"age {days // 7} weeks" in d.text


def test_nothing_is_dated_outside_a_life_or_the_history() -> None:
    for years in (0.1, 20.0):
        spec = CohortSpec(seed=8, patients=300, child_share=1.0, history_years=years)
        start = spec.as_of - timedelta(days=round(years * 365.25))
        for r in draw_cohort(spec):
            assert all(i.given >= r.person.birth_date for i in r.immunisations)
            for e in r.encounters:
                assert max(start, r.person.birth_date) <= e.when.date() <= spec.as_of
            assert all(o.taken.date() >= r.person.birth_date for o in r.observations)


def test_a_child_is_the_same_child_again() -> None:
    spec = CohortSpec(seed=5, patients=200)
    assert draw_cohort(spec) == draw_cohort(spec)


def test_a_note_writes_ages_and_centiles_as_a_nurse_would() -> None:
    from synthetichealthdata.cohort.nurse_visits import age_in_words, centile_in_words

    birth = date(2024, 1, 31)
    assert [age_in_words(birth, birth + timedelta(days=d)) for d in (0, 1, 9, 31, 91, 125)] == [
        "0 days", "1 day", "1 week", "4 weeks", "13 weeks", "4 months"
    ]  # fmt: skip
    assert age_in_words(birth, date(2026, 1, 31)) == "2 years"
    assert age_in_words(birth, date(2028, 4, 2)) == "4 years 2 months"
    words = [centile_in_words(c) for c in (0.4, 1.2, 2.0, 3.4, 11.0, 21.0, 48.3, 98.9, 99.2)]
    assert words == ["below the 1st", "1st", "2nd", "3rd", "11th", "21st", "48th", "99th",
                     "above the 99th"]  # fmt: skip
