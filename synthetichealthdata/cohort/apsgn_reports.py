"""The laboratory reports of a child with post-streptococcal glomerulonephritis: the clinic's
bloods and urine on the day (`first_reports`), the cultures, and the bloods before the review
(`review_reports`). The figures are data/apsgn.toml's (`cfg`); apsgn.py draws the illness."""

from __future__ import annotations

import random
from dataclasses import replace
from datetime import date, datetime, time, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort.child_results import (
    blood_count,
    from_quartiles,
    healthy,
    panel,
    result,
    years_old,
)
from synthetichealthdata.cohort.model import Clinician, Document, Episode, Panel, PatientRecord
from synthetichealthdata.cohort.rendering import _day, _moment, _person, _planted_facts
from synthetichealthdata.cohort.workdays import working_day

REASON = "post-streptococcal glomerulonephritis"
"""Why the blood was taken, as the Episode records it."""


def value(episode: Episode | None, analyte: str) -> float | None:
    """The result of `analyte` in `episode`, as reported; None where it has none."""
    panels = episode.panels if episode else ()
    return next((r.value for p in panels for r in p.results if r.analyte == analyte), None)


def _normal(rng: random.Random, mean: float, sd: float, least: float, most: float) -> float:
    return min(max(rng.gauss(mean, sd), least), most)


def _kidneys(rng: random.Random, sex: str, age: float, creatinine: float, more: float,
             potassium: float) -> Panel:  # fmt: skip
    """Electrolytes, urea and creatinine: a healthy child's sodium, and a urea `more` times a
    healthy child's, as the creatinine is."""
    values = {"sodium": healthy(rng, "sodium", sex, age), "potassium": potassium,
              "urea": healthy(rng, "urea", sex, age) * more, "creatinine": creatinine}  # fmt: skip
    return panel("EUC", tuple(result(k, v, sex, age) for k, v in values.items()))


def _urine(ratio: float, sex: str, age: float) -> Panel:
    return replace(panel("ACR", (result("uacr", ratio, sex, age),)), specimen="Urine")


def _pair(code: str, values: dict[str, float], sex: str, age: float) -> Panel:
    return panel(code, tuple(result(k, v, sex, age) for k, v in values.items()))


def first_reports(
    rng: random.Random,
    record: PatientRecord,
    collected: datetime,
    usual: float,
    mild: bool,
    gp: Clinician,
    cfg: dict[str, Any],
) -> tuple[Episode, Episode]:
    """What the clinic took at `collected` and `gp` asked for: the kidneys, the blood count and
    the urine's ratio, reported the next day, and the complement and the antibodies, some days
    later. `usual` is the child's own healthy creatinine, which a child kept in the community
    (`mild`) still has."""
    person, b = record.person, cfg["blood"]
    sex, age = person.sex, years_old(person.birth_date, collected.date())
    more = 1.0 if mild else max(1.0, from_quartiles(rng, *b["creatinine"]))
    count = blood_count(rng, sex, age)
    haemoglobin = result("haemoglobin", _normal(rng, *b["haemoglobin"]), sex, age)
    count = replace(count, results=(haemoglobin, *count.results[1:]))
    potassium = healthy(rng, "potassium", sex, age) if mild else _normal(rng, *b["potassium"])
    if mild:
        potassium = min(potassium, 5.0)
    kidneys = _kidneys(rng, sex, age, usual * more, more, potassium)
    # Always above the interval: a child with it has protein in the urine.
    kind = "uacr_mild" if mild else "uacr"
    ratio = min(max(10.0, from_quartiles(rng, *b[kind])), b[f"{kind}_most"])
    low_c4 = rng.random() < b["c4_low"]
    c3 = min(from_quartiles(rng, *b["c3"]), 0.75)
    c4 = min(from_quartiles(rng, *b["c4"]), 0.12) if low_c4 else healthy(rng, "c4", sex, age)
    antibodies = {k: from_quartiles(rng, *b[k]) for k in ("asot", "anti_dnase_b")}
    soon = (collected + timedelta(hours=rng.uniform(4, 30))).replace(second=0, microsecond=0)
    later = working_day(collected.date() + timedelta(days=rng.randint(*b["serology_days"])))
    # In the afternoon, after the first report whatever the day.
    at = datetime.combine(later, time(rng.randint(15, 17), rng.randrange(60)), collected.tzinfo)
    first = Episode(
        id=f"{person.id}-N001", collected=collected, issued=soon,
        panels=(kidneys, count, _urine(ratio, sex, age)), reasons=(REASON,), requested_by=gp,
    )  # fmt: skip
    pairs = (
        _pair("COMPLEMENT", {"c3": c3, "c4": c4}, sex, age),
        _pair("STREP", antibodies, sex, age),
    )
    return first, replace(first, id=f"{person.id}-N002", issued=at, panels=pairs)


def review_reports(
    rng: random.Random,
    record: PatientRecord,
    collected: datetime,
    usual: float,
    gp: Clinician,
    cfg: dict[str, Any],
) -> Episode:
    """The bloods and urine before the review: as a healthy child's, but for the few whose C3 is
    still low and those who still have protein in the urine ([follow_up.found])."""
    person, f = record.person, cfg["follow_up"]["found"]
    sex, age = person.sex, years_old(person.birth_date, collected.date())
    c3 = from_quartiles(rng, *f["c3"]) if rng.random() < f["c3_low"] else None
    c3 = min(c3, 0.77) if c3 else max(healthy(rng, "c3", sex, age), 0.84)
    protein = rng.random() < f["protein"]
    ratio = from_quartiles(rng, *(f["uacr"] if protein else f["uacr_clear"]))
    ratio = max(ratio, 4.0) if protein else min(ratio, 2.3)
    potassium = healthy(rng, "potassium", sex, age)
    panels = (
        _kidneys(rng, sex, age, usual * rng.uniform(0.95, 1.05), 1.0, potassium),
        _pair("COMPLEMENT", {"c3": c3, "c4": healthy(rng, "c4", sex, age)}, sex, age),
        _urine(ratio, sex, age),
    )
    issued = working_day(collected.date() + timedelta(days=rng.randint(1, 3)))
    at = datetime.combine(issued, time(rng.randint(12, 17), rng.randrange(60)), collected.tzinfo)
    return Episode(id=f"{person.id}-N003", collected=collected, issued=at, panels=panels,
                   reasons=(REASON,), requested_by=gp)  # fmt: skip


def culture(
    rng: random.Random,
    record: PatientRecord,
    zone: ZoneInfo,
    taken: date,
    gp: Clinician,
    swab: bool,
    midstream: bool,
    cfg: dict[str, Any],
) -> Document:
    """The urine's microscopy and culture (`-GNU-1`), or with `swab` that of the sores
    (`-GNS-1`), taken on `taken` and reported to `gp` two or three days later. `midstream` is
    whether the child can give a midstream urine."""
    by = _person(rng, record.laboratory)
    grew = swab and rng.random() < cfg["swabs"]["grew"]
    cells = rng.randint(2, 9) * 10
    if swab:
        title, specimen = "Wound swab microscopy and culture", "Swab of two skin sores"
        body = [
            "Microscopy: Polymorphs ++.",
            "Culture: Skin flora only. No beta-haemolytic streptococci isolated.",
        ]
        if grew:
            body = [
                "Microscopy: Polymorphs ++. Gram positive cocci in chains.",
                "Culture: Streptococcus pyogenes (group A) +++.",
                "Susceptible: penicillin, clindamycin.",
            ]
    else:
        title, specimen = (
            "Urine microscopy and culture",
            "Midstream urine" if midstream else "Clean catch urine",
        )
        body = [f"Microscopy: Erythrocytes >500 x10^6/L, dysmorphic. Leucocytes {cells} x10^6/L.",
                "Culture: No growth.",
                "Comment: Dysmorphic red cells suggest bleeding from the glomeruli."]  # fmt: skip
    finding = {
        "key": "group_a_streptococcus" if swab else "dysmorphic_red_cells",
        "finding": "Streptococcus pyogenes in a skin sore" if swab
        else "Dysmorphic red cells in the urine, above 500 x10^6/L",
        "term": "streptococcus pyogenes" if swab else "dysmorphic",
        "actionable": True, "decoy": False, "placement": "conclusion",
    }  # fmt: skip
    return Document(
        id=f"{record.person.id}-{'GNS' if swab else 'GNU'}-1",
        kind="pathology_report",
        written=_moment(rng, working_day(taken + timedelta(days=rng.randint(2, 3))), zone),
        author=by,
        recipient=gp,
        specialty="Microbiology",
        title=title,
        text="\n".join([
            title.upper(), f"Specimen: {specimen}. Collected {_day(taken)}.",
            "Clinical notes: Probable post-streptococcal glomerulonephritis.", *body,
            f"Reported by Dr {by.given} {by.family}, microbiologist.",
        ]),
        facts={
            "section": "MB",
            "procedure": "SWABMCS" if swab else "URINEMCS",
            "collected": taken.isoformat(),
            "outcome": finding["key"] if grew or not swab else "no_growth",
            "organism": "Streptococcus pyogenes" if grew else None,
            "susceptible": ["penicillin", "clindamycin"] if grew else [],
            "resistant": [],
            **_planted_facts([finding] if grew or not swab else []),
        },
    )  # fmt: skip
