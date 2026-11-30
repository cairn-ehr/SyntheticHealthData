"""The practice nurse's immunisation visits, what is measured at them, and the note of each.

Every day on which practice doses of the history were given is one visit with a nurse of the
child's practice ([nurse_visits] in children.toml). The note is rendered from the record and is
never the source of it: each fact in its text is in the record and in its `facts`. The research is
in "research_notes/Children, November 2026/nurse_visits.md".
"""

from __future__ import annotations

import random
from collections.abc import Sequence
from dataclasses import replace
from datetime import date, datetime, time
from typing import Any
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort.growth import Growth, centile, measure, z_of
from synthetichealthdata.cohort.immunisation import due, next_due, outstanding
from synthetichealthdata.cohort.model import (
    Clinician,
    Document,
    Encounter,
    Immunisation,
    Observation,
    PatientRecord,
)

MONTH_DAYS = 30.4375
_KINDS = {"weight": "weight", "height": "height", "head": "head_circumference"}


def _plural(n: int, unit: str) -> str:
    return f"{n} {unit}{'' if n == 1 else 's'}"


def age_in_words(birth: date, day: date) -> str:
    """Under 3 months in weeks (under a week in days), then to 24 months in months, then in years
    and months."""
    days = (day - birth).days
    months = int(days / MONTH_DAYS)
    if months >= 24:
        years, rest = divmod(months, 12)
        return _plural(years, "year") + (f" {_plural(rest, 'month')}" if rest else "")
    if months >= 3:
        return _plural(months, "month")
    return _plural(days // 7, "week") if days >= 7 else _plural(days, "day")


def centile_in_words(c: float) -> str:
    """A centile as a whole ordinal ("48th"), or beyond the 1st or the 99th."""
    if c < 1:
        return "below the 1st"
    if c > 99:
        return "above the 99th"
    n = round(c)
    suffix = "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suffix}"


def _vaccine_line(i: Immunisation) -> str:
    return f"{i.label} ({i.brand}), dose {i.dose}, batch {i.batch}, {i.site or 'oral'}"


def _overdue(
    doses: Sequence[Immunisation],
    birth: date,
    indigenous: bool,
    state: str,
    rows: Sequence[dict[str, Any]],
) -> tuple[int, str]:
    """Days the visit's most overdue dose was given after it fell due, and its schedule point.
    Influenza has no due date: it is never overdue."""
    day = doses[0].given
    schedule = due(birth, indigenous, state, day, rows)
    fell = {(r["vaccine"], r["dose"], r["point"]): r["due"] for r in schedule}
    keys = [(i.vaccine, i.dose, i.point) for i in doses]
    late = [((day - fell[k]).days, k[2]) for k in keys if k in fell]
    return max(late, default=(0, doses[0].point))


def _outstanding_line(rows: Sequence[dict[str, Any]]) -> str:
    """The line "Outstanding: 4 months (Infanrix hexa dose 2, Prevenar 20 dose 2).": a row's brand
    where the schedule names one, its label where it names several."""
    points: dict[str, list[str]] = {}
    for r in rows:
        name = next(iter(r["brands"])) if len(r["brands"]) == 1 else r["label"]
        points.setdefault(r["point"], []).append(f"{name} dose {r['dose']}")
    return "Outstanding: " + "; ".join(f"{p} ({', '.join(v)})" for p, v in points.items()) + "."


def _next_line(following: tuple[date, str] | None, rows: Sequence[dict[str, Any]]) -> str:
    """When the next dose is due, or that none is: a school program's by its year, not its day."""
    if following is None:
        return "No further childhood immunisations due."
    day, point = following
    if any(r["point"] == point and r.get("setting") == "school" for r in rows):
        return f"Next immunisations due at school, {point} (about {day.year})."
    return f"Next immunisations due {day:%d/%m/%Y} ({point})."


def _measurements(
    sizes: dict[str, float], sex: str, months: float
) -> tuple[list[str], dict[str, float]]:
    """The measurements in words, each with its centile, and as facts."""
    length = "Length" if months < 24 else "Height"
    words: list[str] = []
    facts: dict[str, float] = {}
    for key, chart, name, unit in (
        ("weight", "weight", "Weight", "kg"),
        ("height", "height", length, "cm"),
        ("head", "head", "Head circumference", "cm"),
    ):
        if key in sizes:
            c = centile(z_of(chart, sex, months, sizes[key]))
            # As `measure` rounds it: a weight to 2 decimals under 24 months, the rest to 1.
            places = 2 if key == "weight" and months < 24 else 1
            text = f"{sizes[key]:.{places}f}"
            words.append(f"{name} {text} {unit} ({centile_in_words(c)} centile)")
            facts[f"{_KINDS[key]}_{'kg' if unit == 'kg' else 'cm'}"] = sizes[key]
            facts[f"{_KINDS[key]}_centile"] = round(c, 1)
    if months >= 24:
        bmi = round(sizes["weight"] / (sizes["height"] / 100) ** 2, 1)
        c = centile(z_of("bmi", sex, months, bmi))
        words.append(f"BMI {bmi:.1f} ({centile_in_words(c)} centile)")
        facts["bmi"], facts["bmi_centile"] = bmi, round(c, 1)
    return words, facts


def immunisation_visits(
    rng: random.Random,
    record: PatientRecord,
    growth: Growth,
    nurses: tuple[Clinician, ...],
    zone: ZoneInfo,
    history_start: date,
    end: date,
    cfg: dict[str, Any],
    rows: Sequence[dict[str, Any]],
) -> PatientRecord:
    """The record with a visit and a note for each day of practice doses given from
    `history_start` to `end`, and those doses given their nurse and visit. `cfg` is the whole of
    children.toml: [nurse_visits] and [growth]."""
    person = record.person
    indigenous = person.indigenous_status in ("1", "2", "3")
    days = sorted(
        {i.given for i in record.immunisations
         if i.setting == "practice" and history_start <= i.given <= end}
    )  # fmt: skip
    given: dict[tuple[date, str, int], tuple[Clinician, str]] = {}
    encounters, observations, documents = [], [], []
    for n, day in enumerate(days, 1):
        when = datetime.combine(day, time(rng.randint(9, 16), rng.choice((0, 15, 30, 45))), zone)
        nurse = nurses[rng.randrange(len(nurses))]
        months = (day - person.birth_date).days / MONTH_DAYS
        band = "infant" if months < 24 else "child"
        # Both draws are taken whether or not the child is measured.
        measured = rng.random() < cfg["nurse_visits"]["measured"][band]
        sizes = measure(growth, person.sex, months, rng, cfg["growth"])
        visit_id, note_id = f"{person.id}-V{n:03d}", f"{person.id}-IMM-{n}"
        doses = [i for i in record.immunisations if i.given == day and i.setting == "practice"]
        overdue, point = _overdue(doses, person.birth_date, indigenous, person.state, rows)
        before = [i for i in record.immunisations if i.given <= day]
        following = next_due(before, person.birth_date, indigenous, person.state, day, rows)
        missing = outstanding(before, person.birth_date, indigenous, person.state, day, rows)
        words, facts = _measurements(sizes, person.sex, months) if measured else ([], {})
        lines = [f"Immunisation, age {age_in_words(person.birth_date, day)}.", "Given:"]
        lines += [f" - {_vaccine_line(i)}" for i in doses]
        if words:
            lines.append(". ".join(words) + ".")
        lines.append("Observed for 15 minutes. No immediate reaction.")
        if overdue > 30:
            lines.append(f"Catch-up: {point} immunisations, {overdue // 7} weeks overdue.")
        if missing:
            lines.append(_outstanding_line(missing))
        lines.append(_next_line(following, rows))
        documents.append(
            Document(
                id=note_id,
                kind="progress_note",
                written=when,
                author=nurse,
                title="Immunisation",
                text="\n".join(lines),
                facts={
                    "age": age_in_words(person.birth_date, day),
                    "immunisations": [
                        {
                            "vaccine": i.vaccine,
                            "dose": i.dose,
                            "brand": i.brand,
                            "batch": i.batch,
                            "site": i.site,
                        }
                        for i in doses
                    ],
                    **facts,
                    "overdue_days": max(0, overdue),
                    "overdue_point": point if overdue > 30 else None,
                    "outstanding": [
                        {"vaccine": r["vaccine"], "dose": r["dose"], "point": r["point"]}
                        for r in missing
                    ],
                    "next_due": (
                        {"date": following[0].isoformat(), "point": following[1]}
                        if following
                        else None
                    ),
                },
            )
        )
        encounters.append(
            Encounter(visit_id, when, nurse, "in_person", "immunisation", document_id=note_id)
        )
        if measured:
            for key, value in sizes.items():
                observations.append(
                    Observation(when, _KINDS[key], value, "kg" if key == "weight" else "cm",
                                None, visit_id, note_id)
                )  # fmt: skip
        given.update({(i.given, i.vaccine, i.dose): (nurse, visit_id) for i in doses})
    immunisations = tuple(
        replace(i, given_by=given[k][0], encounter_id=given[k][1])
        if (k := (i.given, i.vaccine, i.dose)) in given
        else i
        for i in record.immunisations
    )
    return replace(
        record,
        immunisations=immunisations,
        encounters=tuple(encounters),
        observations=tuple(sorted(observations, key=lambda o: (o.taken, o.kind))),
        documents=tuple(documents),
    )
