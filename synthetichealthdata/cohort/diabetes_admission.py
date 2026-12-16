"""The hospital admission at which a child's type 1 diabetes is diagnosed.

A child with new type 1 diabetes is admitted (children's pull request 5a; the design is
docs/superpowers/specs/2026-12-15-diabetes-admission-design.md). `draw_admission` draws, from a
stream of its own, everything the documents of that stay tell: how the child reached hospital
(straight there, sent by a GP the same day, or after a GP visit some days before at which the
diagnosis was not made), whether in diabetic ketoacidosis and how severe, the results on arrival,
the days in hospital, and the day the GP first sees the child afterwards.

The parameters are [admission] of data/diabetes.toml, each sourced or marked a judgement; the
research is "research_notes/Children, November 2026/diabetes_admission.md".
cohort/diabetes_admission_summary.py writes the documents.
"""

from __future__ import annotations

import random
from collections.abc import Collection
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort.child_conditions import YEAR_DAYS, at
from synthetichealthdata.cohort.ed_visits import _five_minutes
from synthetichealthdata.cohort.workdays import is_working_day

QUARTERS = (0, 15, 30, 45)
"""The minutes a time is drawn on."""


@dataclass(frozen=True)
class DiabetesAdmission:
    """One child's admission at the diagnosis of type 1 diabetes."""

    route: str
    """"direct" (straight to the emergency department), "same_day" (sent by a GP that day) or
    "delayed" (seen by a GP some days before, who did not make the diagnosis)."""
    gp_seen: datetime | None
    """The GP visit before the admission; None for "direct"."""
    fingerprick: float | None
    """The glucose the GP's meter read, in mmol/L, where a same-day referral's note records
    one. It may be over what a meter can show ([admission].meter_high): the note then says HI."""
    dka: str
    """"none", or the severity of the ketoacidosis: "mild", "moderate" or "severe"."""
    intensive_care_days: int
    """Days in intensive care before the ward; 0 where the child went straight to the ward."""
    arrived: datetime
    """Arrival in the emergency department: the day of the diagnosis."""
    admitted: datetime
    """Arrival on the ward, or in intensive care."""
    discharged: datetime
    triage: int
    """The Australasian Triage Scale category, 1 (most urgent) to 5."""
    glucose: float
    """Blood glucose on arrival, mmol/L."""
    ph: float
    """Venous pH on arrival."""
    bicarbonate: int
    """Bicarbonate on arrival, mmol/L."""
    ketones: float
    """Blood ketones (beta-hydroxybutyrate) on arrival, mmol/L."""
    hba1c: float
    """HbA1c at diagnosis, IFCC, in mmol/mol."""
    gp_visit: date
    """The day planned for the GP's first visit after discharge (the caller moves it to a free
    working day)."""

    @property
    def home(self) -> date:
        """The day of discharge."""
        return self.discharged.date()

    @property
    def away(self) -> frozenset[date]:
        """Every day the child is in hospital, from the arrival to the discharge, both in."""
        first = self.arrived.date()
        return frozenset(first + timedelta(days=k) for k in range((self.home - first).days + 1))


def _clamped(rng: random.Random, mean: float, sd: float, low: float, high: float) -> float:
    """A value drawn about `mean`, held within `low` and `high`."""
    return min(high, max(low, rng.gauss(mean, sd)))


def draw_admission(
    rng: random.Random,
    born: date,
    onset: date,
    busy: Collection[date],
    zone: ZoneInfo,
    cfg: dict[str, Any],
    ed: dict[str, Any],
    ward: dict[str, Any],
) -> DiabetesAdmission:
    """The admission of a child born on `born` whose diabetes begins on `onset` (the day drawn
    from the onset curve). `busy` holds the days the child is already seen at the practice;
    `cfg` is diabetes.toml, `ed` ed.toml (the hours of arrival, and from a GP to the department)
    and `ward` ward.toml (the hours to the ward).

    Every draw is taken, in one order, whatever the route and the severity, so that one child's
    stay does not depend on what was not used. The child arrives on `onset`, or on the first day
    after it from which the whole stay is clear of `busy`, and which is a working day where a
    GP sends the child that day. A GP visit some days before is on the last free working day at
    least the drawn days before the arrival."""
    a, r = cfg["admission"], cfg["admission"]["results"]
    years = (onset - born).days / YEAR_DAYS

    # How the child came, and how ill.
    saw_gp, same_day = rng.random() < a["gp_first"], rng.random() < a["same_day"]
    route = ("same_day" if same_day else "delayed") if saw_gp else "direct"
    in_dka = rng.random() < next(share for age, share in reversed(a["dka_by_age"]) if years >= age)
    severity = rng.choices(list(a["severity"]), list(a["severity"].values()))[0]
    dka = severity if in_dka else "none"
    stay = round(at(a["stay_days"]["dka" if in_dka else "none"], rng.random()))
    intensive = rng.randint(*a["intensive_care_days"])
    if dka != "severe" and not (in_dka and years < a["intensive_care_under"]):
        intensive = 0
    intensive = min(intensive, stay - 1)  # a day on the ward before going home

    # The times: arrival (straight there, or the hours after the GP), the ward, the discharge.
    hours = [range(low, high) for low, high, _ in ed["visit"]["arrival"]]
    shares = [share for _, _, share in ed["visit"]["arrival"]]
    arrival = time(rng.choice(rng.choices(hours, shares)[0]), rng.choice(QUARTERS))
    seen = time(rng.randint(8, 17), rng.choice(QUARTERS))
    after_gp = _five_minutes(rng.uniform(*ed["visit"]["after_gp_hours"]))
    to_ward = _five_minutes(rng.uniform(*ward["ward"]["ward_after_hours"]))
    left = time(rng.randint(*a["discharge_hours"]), rng.choice(QUARTERS))
    delay = round(at(a["delay_days"], rng.random()))
    recorded = rng.random() < a["fingerprick"]
    meter = rng.gauss(0, 1.5)

    # The results: the class first, then values inside it. The pH and the bicarbonate lie at
    # about the same place in their class's range.
    place = rng.random()
    beside = min(1.0, max(0.0, place + rng.gauss(0, 0.15)))
    g = r["glucose"]
    glucose = round(_clamped(rng, g["dka" if in_dka else "none"], g["sd"], g["low"], g["high"]), 1)
    ph_low, ph_high = r["ph"][dka]
    bi_low, bi_high = r["bicarbonate"][dka]
    ketones = round(rng.uniform(*r["ketones"]["dka" if in_dka else "none"]), 1)
    h = r["hba1c"]
    hba1c = _clamped(rng, h["mean"], h["sd"], h["low"], h["high"])
    gp_after = rng.randint(*a["gp_visit_days"])

    # The day of arrival: the whole stay clear of the days already taken.
    day = onset
    while any(day + timedelta(days=k) in busy for k in range(stay + 1)) or (
        route == "same_day" and not is_working_day(day)
    ):
        day += timedelta(days=1)
    arrived = datetime.combine(day, arrival, zone)
    gp_seen = None
    if route == "same_day":
        gp_seen = datetime.combine(day, seen, zone)
        arrived = gp_seen + after_gp
    elif route == "delayed":
        before = day - timedelta(days=delay)
        while before in busy or not is_working_day(before):
            before -= timedelta(days=1)
        gp_seen = datetime.combine(before, seen, zone)
    discharged = datetime.combine(day + timedelta(days=stay), left, zone)
    return DiabetesAdmission(
        route=route,
        gp_seen=gp_seen,
        fingerprick=max(g["low"], round(glucose + meter, 1))
        if route == "same_day" and recorded
        else None,
        dka=dka,
        intensive_care_days=intensive,
        arrived=arrived,
        admitted=arrived + to_ward,
        discharged=discharged,
        triage=a["triage"][dka],
        glucose=glucose,
        ph=round(ph_low + (ph_high - ph_low) * place, 2),
        bicarbonate=round(bi_low + (bi_high - bi_low) * beside),
        ketones=ketones,
        hba1c=hba1c,
        gp_visit=discharged.date() + timedelta(days=gp_after),
    )
