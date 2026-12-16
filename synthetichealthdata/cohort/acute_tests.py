"""The tests a child's acute illness sends, what each finds, and its report.

A first visit may send a urine culture, an X-ray or a blood test ([presentations.<key>].tests in
acute.toml). What the test finds is drawn here, before any note is written, so that the notes
can follow it (acute_visits.py): the first note names the test, a review states the result or
says it is awaited, and a result that needs action is answered, or missed ([results]).

Pure functions over acute.toml (`cfg`, the whole file) and a stream of their own, so that the
tests move no other draw of the child. The research is in
"research_notes/Children, November 2026/paediatric_reports.md".
"""

from __future__ import annotations

import random
from collections.abc import Collection
from dataclasses import dataclass, replace
from datetime import date, datetime, time, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort import child_reports, reports
from synthetichealthdata.cohort.acute import Illness
from synthetichealthdata.cohort.child_results import (
    blood_count,
    from_quartiles,
    panel,
    result,
    years_old,
)
from synthetichealthdata.cohort.model import Clinician, Document, Episode, PatientRecord
from synthetichealthdata.cohort.workdays import working_day

BLOODS = "fbc_crp"
FILM = "chest_xray"
WITHOUT_FILM = "viral"
"""The row of [tests.fbc_crp.values] for an illness that has no chest film to follow."""
REASON = "acute illness"
"""Why a child's blood was taken, as the Episode records it."""


@dataclass(frozen=True)
class Sent:
    """One test a first visit sent."""

    kind: str
    """A key of [tests] in acute.toml."""
    finding: dict[str, Any] | None
    """The one of the test's findings that it found; None for blood, whose results are
    numbers."""
    issued: datetime
    """When the report was, or will be, issued."""
    report: Document | Episode | None
    """The report as the record holds it; None while it is not yet issued at the as-of date."""
    answered: bool
    """Whether a result that needs action is acted on: False for one that is missed
    ([results].missed). It means nothing for a result that needs no action."""


def weight_at(finding: dict[str, Any], age: float) -> float:
    """The weight of a finding for a child of `age` years: that of the last row of its `by_age`
    (from this age, weight) the child has reached, or its `weight`."""
    by_age = finding.get("by_age", [])
    return float(next((w for a, w in reversed(by_age) if age >= a), finding["weight"]))


def draw_finding(rng: random.Random, test: dict[str, Any], age: float) -> dict[str, Any]:
    """One of the findings of `test` (a table of [tests]), by their weights at `age`."""
    rows: list[dict[str, Any]] = test["findings"]
    return rng.choices(rows, weights=[weight_at(f, age) for f in rows])[0]


def _working_days_on(day: date, n: int, away: Collection[date]) -> date:
    """The `n`-th working day after `day`, not counting the days of `away`."""
    for _ in range(n):
        day = working_day(day + timedelta(days=1), away)
    return day


def _bloods(
    rng: random.Random,
    record: PatientRecord,
    zone: ZoneInfo,
    day: date,
    number: int,
    values: dict[str, list[float]],
) -> Episode:
    """A full blood count and CRP requested on `day`: collected the next working morning the
    record does not keep free, and issued 4 to 30 hours later, as an adult's collection is
    (monitoring.py). The neutrophils and the CRP are drawn from `values` (median and quartiles);
    the other counts are a healthy child's. Every result carries the interval and the flag of the
    child's age."""
    person = record.person
    morning = working_day(day + timedelta(days=1), record.kept_free)
    at = time(rng.randint(7, 11), rng.choice((0, 15, 30, 45)))
    collected = datetime.combine(morning, at, zone)
    issued = collected + timedelta(hours=rng.uniform(4, 30))
    age = years_old(person.birth_date, morning)
    neutrophils = from_quartiles(rng, *values["neutrophils"])
    crp = from_quartiles(rng, *values["crp"])
    return Episode(
        id=f"{person.id}-B{number:03d}",
        collected=collected,
        issued=issued.replace(second=0, microsecond=0),
        panels=(
            blood_count(rng, person.sex, age, neutrophils),
            panel("CRP", (result("crp", crp, person.sex, age),)),
        ),
        reasons=(REASON,),
    )


def tests_for(
    rng: random.Random,
    record: PatientRecord,
    illnesses: list[Illness],
    zone: ZoneInfo,
    as_of: date,
    cfg: dict[str, Any],
) -> list[tuple[Sent, ...]]:
    """The tests each of `illnesses` sends at its first visit, in their order: one tuple for
    each illness, empty for most. A report issued on or after `as_of` is not yet in the record
    (`Sent.report` is None). Reports are numbered by their illness, which sends at most one of
    each kind: the n-th illness's are -IMG-n, -PATH-n and the collection -B00n. No blood is
    collected and no film taken (its message dates it by its report) on a day the record keeps
    free (`kept_free`): it waits for the next working day."""
    tests, person = cfg["tests"], record.person
    out = []
    for n, ill in enumerate(illnesses, 1):
        wanted = cfg["presentations"][ill.presentation].get("tests", {})
        age = years_old(person.birth_date, ill.day)
        # What a chest film would show is drawn for every illness that may have one, taken or
        # not: the blood results follow it.
        film = draw_finding(rng, tests[FILM], age) if FILM in wanted else None
        sent = []
        for kind, share in wanted.items():
            if rng.random() >= share:
                continue
            test, finding = tests[kind], None
            report: Document | Episode
            if kind == BLOODS:
                state = film["bloods"] if film else WITHOUT_FILM
                report = _bloods(rng, record, zone, ill.day, n, test["values"][state])
                issued = report.issued
            elif kind == "urine_culture":
                finding = draw_finding(rng, test, age)
                midstream = age >= test["midstream_from_years"]
                report = reports.urine_culture(
                    record,
                    rng,
                    zone,
                    ill.day,
                    n,
                    {"results": [finding]},
                    "Midstream urine" if midstream else "Clean catch urine",
                    test["notes"],
                )
                issued = report.written
            else:
                finding = film if kind == FILM else draw_finding(rng, test, age)
                assert finding is not None
                day = _working_days_on(
                    ill.day, rng.randint(*test["reported_days"]), record.kept_free
                )
                if kind == FILM:
                    report = child_reports.chest_xray(record, rng, zone, day, n, test, finding)
                else:
                    site = kind.removesuffix("_xray")
                    report = child_reports.limb_xray(record, rng, zone, day, n, site, test, finding)
                issued = report.written
            answered = rng.random() >= cfg["results"]["missed"]
            in_record = issued.date() < as_of
            sent.append(Sent(kind, finding, issued, report if in_record else None, answered))
        out.append(tuple(sent))
    return out


def requested_by(sent: Sent, gp: Clinician) -> Sent:
    """`sent` with its report addressed to `gp`, the GP who saw the child and sent the test:
    the tests are drawn before the visits, which is when the record learns who that was."""
    if isinstance(sent.report, Document):
        return replace(sent, report=replace(sent.report, recipient=gp))
    if isinstance(sent.report, Episode):
        return replace(sent, report=replace(sent.report, requested_by=gp))
    return sent


def needs(sent: Sent, drug: str | None, cfg: dict[str, Any]) -> str | None:
    """The action a report calls for (`switch`, `treat`, `splint` or `refer`, as [tests] in
    acute.toml explains them), or None: `drug` is the antibiotic written at the first visit,
    if one was. A report not yet issued calls for nothing."""
    finding = sent.finding
    if sent.report is None or finding is None or "action" not in finding:
        return None
    action: str = finding["action"]
    if action == "switch":
        # A KeyError for no drug, or one a culture does not report: test_acute.py rules both out.
        name = cfg["medicines"][drug]["susceptibility"]
        return action if name in finding["resistant"] else None
    if action == "treat":
        return action if drug is None else None
    return action


def medicine_for(
    sent: Sent, action: str, treatments: dict[str, Any], cfg: dict[str, Any]
) -> str | None:
    """The medicine an `action` writes, a key of the presentation's `treatments`: for a switch
    the first the organism is susceptible to, to treat the first; None for an action that
    writes none."""
    if action == "treat":
        return next(iter(treatments), None)
    if action != "switch" or sent.finding is None:
        return None
    susceptible = sent.finding["susceptible"]
    return next(
        (d for d in treatments if cfg["medicines"][d].get("susceptibility") in susceptible), None
    )


def says(sent: Sent, cfg: dict[str, Any]) -> str:
    """What a note states of a report that is in: the finding's words, or for blood the
    results themselves, by their analyte's key."""
    if isinstance(sent.report, Episode):
        values = {r.analyte: r.value for p in sent.report.panels for r in p.results}
        return str(cfg["tests"][sent.kind]["says"].format(**values))
    assert sent.finding is not None
    return str(sent.finding["says"])


def report_id(sent: Sent) -> str | None:
    return sent.report.id if sent.report else None
