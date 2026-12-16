"""The course of a child with type 1 diabetes: who looks after it, the visits, the HbA1c at each,
and the complications screen with what it finds.

A child with type 1 diabetes is looked after on one of two routes: a hospital clinic (the state's
children's hospital's diabetes service, a paediatric endocrinologist; or the general hospital's
paediatric clinic, a general paediatrician) or a specialist's private rooms (an endocrinologist's or
a paediatrician's). One doctor of the team sees the child at every visit. The first visit is a few
weeks after the diagnosis, the others about 3.4 a year, each with an HbA1c from the [hba1c] model of
child_conditions.toml (the mean of the age, the child's own distance from it, and the visit's). On
the private route a community laboratory collects the blood a few days before every visit; on the
hospital route it does so for `to_gp` of the visits, the rest measured at the point of care. The
ISPAD 2022 screen falls due at the first visit on or after its day: thyroid function and coeliac
serology at the diagnosis (for most children) and then every 2 and every 2 to 5 years; lipids from
11; the albumin/creatinine ratio (ACR) and the eyes from 11 after 2 to 5 years of diabetes. A child
may become hypothyroid or coeliac, at the diagnosis or after it, and stays so: the first abnormal
thyroid result at a visit starts thyroxine (one at the diagnosis is confirmed at the first visit;
later results are on treatment), and after a positive coeliac serology the child is with
gastroenterology and no coeliac screen follows. A raised ACR or LDL is repeated at the next visit.

Pure: `diabetes_course` reads diabetes.toml and [hba1c], and draws from a stream of its own. The
draws are taken in a fixed order (the route, the team, the child's own HbA1c, the onsets,
whether the child was screened at the diagnosis and is IgA-deficient, the child's own screen
intervals, the screen at the diagnosis, then every visit to the 18th birthday) and only then are
the visits whose samples were taken on or after the as-of date dropped, so that moving the as-of
date changes how many visits there are and nothing else. The design is
docs/superpowers/specs/2026-12-09-diabetes-care-letters-design.md.
"""

from __future__ import annotations

import math
import random
from collections.abc import Callable
from dataclasses import dataclass, replace
from datetime import date, datetime, time, timedelta
from itertools import pairwise
from typing import Any
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort.acute import MONTH_DAYS
from synthetichealthdata.cohort.adhd_course import clinic_day_before
from synthetichealthdata.cohort.analytes import ANALYTES
from synthetichealthdata.cohort.child_letters import clinic_day
from synthetichealthdata.cohort.child_results import Z_95, healthy, years_old
from synthetichealthdata.cohort.diabetes_admission import DiabetesAdmission
from synthetichealthdata.cohort.growth import Growth, measure
from synthetichealthdata.cohort.model import Clinician, Person
from synthetichealthdata.cohort.rendering import _person
from synthetichealthdata.cohort.workdays import working_day

ENDOCRINOLOGY = "Paediatric Endocrinology"
PAEDIATRICS = "Paediatrics"
TESTS = ("tft", "coeliac", "lipids", "acr", "eyes")
"""The screen's tests, in the order a visit lists them."""
REPEATED = ("acr", "lipids")
"""The tests repeated at the next visit when raised."""
REDRAWS = 10_000
"""The most draws `_until` takes for one value. A value wanted is drawn within a few; only a
value the parameters have made impossible (diabetes.toml, or an interval of analytes.py) needs
this many (#91)."""


@dataclass(frozen=True)
class Screen:
    """One test of the complications screen, and what it found."""

    test: str
    """"tft", "coeliac", "lipids", "acr" or "eyes"."""
    values: dict[str, float]
    """Analyte key (analytes.py) to value, as drawn (not yet rounded); {} for the eyes, which
    are a statement in the letter only."""
    abnormal: bool
    """Hypothyroid and not yet treated; positive coeliac serology; an ACR printed at or over the
    threshold; an LDL over it. Never for the eyes."""
    repeat: bool
    """A repeat of the last visit's raised ACR or LDL."""


@dataclass(frozen=True)
class DiabetesVisit:
    """One visit to the diabetes team."""

    n: int
    """The visit's number, from 1, in order of day."""
    day: date
    """The day of the visit (a clinic day)."""
    hba1c: float
    """The HbA1c, IFCC, in mmol/mol (`child_monitoring.ngsp` gives the %)."""
    collected: datetime | None
    """When a laboratory collected the blood, a few days before the visit; None where the
    clinic measured the HbA1c at the point of care (and took the screen's bloods itself)."""
    screen: tuple[Screen, ...]
    """The tests done at this visit, in the order of `TESTS`."""
    weight: float
    """The child's weight at the visit, in kg."""
    height: float
    """The child's height at the visit, in cm."""
    next_day: date | None
    """The day of the next visit; None where it would fall on or after the 18th birthday."""
    starts_thyroxine: bool
    """True at the one visit whose thyroid function first shows the hypothyroidism."""
    hour: int
    """The hour the letter is written."""
    minute: int
    """The minute the letter is written."""


@dataclass(frozen=True)
class DiabetesCourse:
    """A child's course with the diabetes team."""

    route: str
    """"hospital" or "private"."""
    clinic: str
    """The letterhead's organisation, which is also the team doctor's `practice`."""
    team: Clinician
    """The doctor who sees the child, requests the tests and writes the letters."""
    specialty: str
    """"Paediatric Endocrinology" or "Paediatrics"."""
    diagnosed: date
    """The day of the diagnosis, the day of the hospital's screen at it."""
    at_diagnosis: tuple[Screen, ...]
    """The hospital's thyroid and coeliac screen at the diagnosis, or () where none was done."""
    hypothyroid_from: date | None
    """The day the child becomes hypothyroid; None if not before the 18th birthday."""
    coeliac_from: date | None
    """The day the coeliac serology turns positive; None if not before the 18th birthday."""
    visits: tuple[DiabetesVisit, ...]
    """The visits whose samples were taken before the as-of date (on the visit day where none
    was collected), oldest first. A visit on or after the as-of date may be among them: its
    blood was collected, and may have been reported, before it; its letter is not written."""
    pump_visit: int | None = None
    """The number of the visit at which a child on injections changes to a pump; None for a
    child who stays on them, and for one on a pump from the diagnosis (diagnosed under 2). It
    may be a visit not yet in `visits`."""
    pump_filed: date | None = None
    """The day the GP files that visit's letter, and the medicine list changes."""


def _after(day: date, years: float) -> date:
    """The day `years` (a fraction allowed) after `day`, a year being 365.25 days."""
    return day + timedelta(days=round(years * 365.25))


def _birthday(born: date, age: int) -> date:
    """The `age`th birthday of a child born on `born` (1 March for a 29 February birthday)."""
    try:
        return born.replace(year=born.year + age)
    except ValueError:
        return date(born.year + age, 3, 1)


def _flag(key: str, value: float, sex: str, age: float) -> str:
    """The laboratory's flag of `value` once rounded as it is printed."""
    analyte = ANALYTES[key]
    return analyte.flag(round(value, analyte.decimals), sex, age)


def _until(draw: Callable[[], float], key: str, flag: str, sex: str, age: float) -> float:
    """`draw()`, called again until the laboratory would flag its value `flag` ("N", "H").
    Raises ValueError after `REDRAWS` draws, so that an edit that leaves no draw able to carry
    the flag fails and does not hang."""
    for _ in range(REDRAWS):
        value = draw()
        if _flag(key, value, sex, age) == flag:
            return value
    raise ValueError(
        f"no {key} flagged {flag} at {age:.1f} years in {REDRAWS} draws (the last {value:g}): "
        "check diabetes.toml and the intervals of analytes.py"
    )


def _within(rng: random.Random, key: str, sex: str, age: float) -> float:
    """A value drawn as `child_results.healthy` draws it, and drawn again until it is inside the
    interval of the age: a well (or well-treated) child's value is never flagged."""
    return _until(lambda: healthy(rng, key, sex, age), key, "N", sex, age)


def _lognormal(rng: random.Random, median: float, gsd: float) -> float:
    return rng.lognormvariate(math.log(median), math.log(gsd))


def _thyroid_onset(rng: random.Random, diagnosed: date, cfg: dict[str, Any]) -> date:
    """The day the child becomes hypothyroid: the diagnosis for `at_diagnosis` of children,
    else after a wait drawn at the constant yearly rate `per_year` (maybe after 18)."""
    if rng.random() < cfg["at_diagnosis"]:
        return diagnosed
    return _after(diagnosed, rng.expovariate(cfg["per_year"]))


def _coeliac_onset(
    rng: random.Random, person: Person, diagnosed: date, cfg: dict[str, Any]
) -> date | None:
    """The day the coeliac serology turns positive, or None. `cfg` is [abnormal.coeliac].

    Positive at the diagnosis for `at_diagnosis` (times the sex's factor) of children. Otherwise the
    yearly rate (by the age at diagnosis, times the sex's factor) is taken as the mean over the
    first 10 years, which hold `cumulative_by_years["10"]` of the new cases, so a child becomes a
    new case with 10 x rate / that share. When is drawn from the cumulative shares, straight between
    the given years and reaching all cases at `all_found_by_years`."""
    factor = cfg["sex_factor"][person.sex]
    if rng.random() < cfg["at_diagnosis"] * factor:
        return diagnosed
    young = person.age_on(diagnosed) < 5
    rate = cfg["per_year_under_5" if young else "per_year_from_5"] * factor
    points = [(0.0, 0.0), *sorted((float(y), s) for y, s in cfg["cumulative_by_years"].items())]
    points.append((float(cfg["all_found_by_years"]), 1.0))
    chance = rate * 10 / dict(points)[10.0]
    u = rng.random()
    if u >= chance:
        return None
    share = u / chance
    for (y0, s0), (y1, s1) in pairwise(points):
        if share < s1:
            return _after(diagnosed, y0 + (y1 - y0) * (share - s0) / (s1 - s0))
    raise AssertionError("the cumulative shares end at 1")  # pragma: no cover


def _tft(
    rng: random.Random, kind: str, sex: str, age: float, cfg: dict[str, Any]
) -> dict[str, float]:
    """TSH and free T4. `kind`: "well" (both inside the age's interval, as on treatment),
    "subclinical" (TSH log-normal about `subclinical_tsh`'s median, its limits the 2.5th and
    97.5th centiles, drawn again until over the age's interval; free T4 inside its interval)
    or "overt" (TSH and free T4 evenly between `overt_tsh`'s and `overt_ft4`'s limits).
    `cfg` is [abnormal.thyroid]."""
    if kind == "overt":
        tsh, ft4 = cfg["overt_tsh"], cfg["overt_ft4"]
        return {
            "tsh": rng.uniform(tsh["low"], tsh["high"]),
            "ft4": rng.uniform(ft4["low"], ft4["high"]),
        }
    if kind == "subclinical":
        s = cfg["subclinical_tsh"]

        def raised() -> float:
            z = rng.gauss(0, 1)
            limit = s["high"] if z > 0 else s["low"]  # the curve is steeper below the median
            return float(s["median"] * (limit / s["median"]) ** (abs(z) / Z_95))

        tsh = _until(raised, "tsh", "H", sex, age)
    else:
        tsh = _within(rng, "tsh", sex, age)
    return {"tsh": tsh, "ft4": _within(rng, "ft4", sex, age)}


def _coeliac(
    rng: random.Random, positive: bool, deficient: bool, sex: str, age: float, cfg: dict[str, Any]
) -> dict[str, float]:
    """tTG-IgA and total IgA. `cfg` is [values] of diabetes.toml. A positive tTG-IgA is
    log-normal about `median_times_cutoff` times the cut-off, drawn again until over it; a
    negative one is drawn evenly in `negative`. Total IgA: evenly in `deficient` for an
    IgA-deficient child, else inside the (adult) interval."""
    t = cfg["ttg_iga"]
    if positive:
        median, gsd = t["positive"]["median_times_cutoff"] * t["cutoff"], t["positive"]["gsd"]
        ttg = _until(lambda: _lognormal(rng, median, gsd), "ttg_iga", "H", sex, age)
    else:
        ttg = rng.uniform(*t["negative"])
    iga = rng.uniform(*cfg["iga"]["deficient"]) if deficient else _within(rng, "iga", sex, age)
    return {"ttg_iga": ttg, "iga": iga}


def _lipids(rng: random.Random, cfg: dict[str, Any]) -> dict[str, float]:
    """Total cholesterol, triglycerides, HDL and LDL of [values] of diabetes.toml: LDL and HDL
    normal, triglycerides log-normal, the total by Friedewald's sum; LDL and triglycerides above
    their floors (HDL has none)."""
    ldl = max(cfg["ldl"]["floor"], rng.gauss(cfg["ldl"]["mean"], cfg["ldl"]["sd"]))
    hdl = rng.gauss(cfg["hdl"]["mean"], cfg["hdl"]["sd"])
    tg = cfg["triglycerides"]
    triglycerides = max(tg["floor"], _lognormal(rng, tg["median"], tg["gsd"]))
    c = cfg["cholesterol"]
    cholesterol = max(c["floor"], ldl + hdl + triglycerides / c["friedewald_divisor"])
    return {"cholesterol": cholesterol, "triglycerides": triglycerides, "hdl": hdl, "ldl": ldl}


def diabetes_course(
    rng: random.Random,
    person: Person,
    growth: Growth,
    diagnosed: date,
    as_of: date,
    childrens: bool,
    state: str,
    cfg: dict[str, Any],
    hba1c: dict[str, Any],
    growth_cfg: dict[str, Any],
    zone: ZoneInfo,
    admission: DiabetesAdmission | None = None,
) -> DiabetesCourse:
    """The course of `person`, diagnosed with type 1 diabetes on `diagnosed`, with the visits whose
    samples were taken before `as_of` (`DiabetesCourse.visits`). `childrens` is whether the child's
    hospital is the state's children's hospital (`ed_visits.childrens_hospital`, drawn elsewhere);
    `state` names the hospital and rooms. `cfg` is diabetes.toml, `hba1c` [hba1c] of
    child_conditions.toml, `growth_cfg` [growth] of children.toml; `zone` is the collection times'
    time zone.

    `admission` is the stay at which the diabetes was diagnosed. The first visit counts from its
    discharge, and each HbA1c of the first [visits].hba1c_fall_days lies between the value at
    diagnosis and the child's own, nearer the child's own as the days pass (a value at diagnosis
    under the child's own changes nothing). Without one (a test's course) the first visit counts
    from `diagnosed` and no HbA1c is raised.

    The change to a pump ([pump]) is drawn after every visit, so that it moves no other draw."""
    # The route and the team.
    hospital = rng.random() < cfg["routes"]["hospital"]
    if hospital:
        key, specialty = ("hospital", ENDOCRINOLOGY) if childrens else ("general", PAEDIATRICS)
    elif rng.random() < cfg["private"]["endocrinologist"]:
        key, specialty = "private", ENDOCRINOLOGY
    else:
        key, specialty = "private_paediatrician", PAEDIATRICS
    clinic = cfg["letters"][key].format(state=state)
    team = _person(rng, clinic)
    own = rng.gauss(0, hba1c["between_sd"])

    # The onsets, and the child's own schedule.
    adult = _birthday(person.born, 18)
    thyroid, coeliac_cfg = cfg["abnormal"]["thyroid"], cfg["abnormal"]["coeliac"]
    hypothyroid_from: date | None = _thyroid_onset(rng, diagnosed, thyroid)
    found = "overt" if rng.random() < thyroid["overt"] else "subclinical"
    coeliac_from = _coeliac_onset(rng, person, diagnosed, coeliac_cfg)
    deficient = rng.random() < coeliac_cfg["iga_deficient"]
    if hypothyroid_from is not None and hypothyroid_from >= adult:
        hypothyroid_from = None
    if coeliac_from is not None and coeliac_from >= adult:
        coeliac_from = None
    s = cfg["screen"]
    screened = rng.random() < s["share_at_diagnosis"]
    every = {
        "tft": s["thyroid_years"],
        "coeliac": rng.uniform(*s["coeliac_years"]),
        "lipids": s["lipids_years"],
        "acr": s["acr_years"],
        "eyes": s["eyes_years"],
    }
    acr_start = max(
        _birthday(person.born, s["acr_from"]), _after(diagnosed, rng.uniform(*s["acr_after_years"]))
    )

    def hypothyroid(day: date) -> bool:
        return hypothyroid_from is not None and day >= hypothyroid_from

    def coeliac(day: date) -> bool:
        """Positive serology: an IgA-deficient child's tTG-IgA cannot show it."""
        return coeliac_from is not None and day >= coeliac_from and not deficient

    # The hospital's screen at the diagnosis.
    due: dict[str, date | None] = {
        "tft": diagnosed,
        "coeliac": diagnosed,
        "lipids": _birthday(person.born, s["lipids_from"]),
        "acr": acr_start,
        "eyes": acr_start,
    }
    at_diagnosis: tuple[Screen, ...] = ()
    if screened:
        age = years_old(person.birth_date, diagnosed)
        hypo, positive = hypothyroid(diagnosed), coeliac(diagnosed)
        at_diagnosis = (
            Screen(
                "tft", _tft(rng, found if hypo else "well", person.sex, age, thyroid), hypo, False
            ),
            Screen(
                "coeliac",
                _coeliac(rng, positive, deficient, person.sex, age, cfg["values"]),
                positive,
                False,
            ),
        )
        # A hypothyroid result is confirmed at the first visit, which starts thyroxine.
        due["tft"] = diagnosed if hypo else _after(diagnosed, every["tft"])
        due["coeliac"] = None if positive else _after(diagnosed, every["coeliac"])

    # Every visit to the 18th birthday.
    v, a = cfg["visits"], cfg["abnormal"]
    home = admission.home if admission else diagnosed
    planned = home + timedelta(days=rng.randint(*v["first_visit_days"]))
    treated = False
    repeat: set[str] = set()
    drawn: list[DiabetesVisit] = []
    while True:
        # Planned days follow each other by the drawn gaps, so that the clinic day's shift
        # does not lengthen the mean gap; a visit always follows the one before.
        day = clinic_day(planned)
        if drawn and day <= drawn[-1].day:
            day = clinic_day(drawn[-1].day + timedelta(days=1))
        if day >= adult:
            break
        lab = not hospital or rng.random() < hba1c["to_gp"]
        before = rng.randint(*v["collected_days_before"])
        at = time(rng.randint(7, 11), rng.choice((0, 15, 30, 45)))
        collected = (
            datetime.combine(clinic_day_before(day - timedelta(days=before)), at, zone)
            if lab
            else None
        )
        sampled = collected.date() if collected else day
        age = years_old(person.birth_date, sampled)
        mean = next(m for y, m in reversed(hba1c["mean_by_age"]) if age >= y)
        ifcc = max(hba1c["floor"], mean + own + rng.gauss(0, hba1c["within_sd"]))
        if admission:  # still falling from the value at diagnosis
            left = max(0.0, 1 - (sampled - diagnosed).days / v["hba1c_fall_days"])
            ifcc += max(0.0, admission.hba1c - ifcc) * left
        size = measure(growth, person.sex, (day - person.born).days / MONTH_DAYS, rng, growth_cfg)
        hour, minute = rng.randint(9, 16), rng.choice((0, 15, 30, 45))

        screen: list[Screen] = []
        starts = False
        for test in TESTS:
            again = test in repeat
            when = due[test]
            if not again and (when is None or day < when):
                continue
            values: dict[str, float] = {}
            abnormal = False
            if test == "tft":
                abnormal = hypothyroid(day) and not treated
                # Treated, the values are a well child's.
                values = _tft(rng, found if abnormal else "well", person.sex, age, thyroid)
                starts, treated = abnormal, treated or abnormal
            elif test == "coeliac":
                abnormal = coeliac(day)
                values = _coeliac(rng, abnormal, deficient, person.sex, age, cfg["values"])
            elif test == "lipids":
                values = _lipids(rng, cfg["values"])
                abnormal = values["ldl"] > a["ldl"]["threshold"]
            elif test == "acr":
                u = cfg["values"]["uacr"]
                late = (sampled - diagnosed).days / 365.25 >= a["acr"]["late_from_years"]
                values = {"uacr": _lognormal(rng, **u["late" if late else "early"])}
                # As the letter prints it, so that "3.0" is never left without "raised".
                printed = round(values["uacr"], ANALYTES["uacr"].decimals)
                abnormal = printed >= a["acr"]["threshold"]
            screen.append(Screen(test, values, abnormal, again))
            due[test] = None if test == "coeliac" and abnormal else _after(day, every[test])
        repeat = {x.test for x in screen if x.abnormal and x.test in REPEATED}

        drawn.append(
            DiabetesVisit(
                n=len(drawn) + 1,
                day=day,
                hba1c=ifcc,
                collected=collected,
                screen=tuple(screen),
                weight=size["weight"],
                height=size["height"],
                next_day=None,
                starts_thyroxine=starts,
                hour=hour,
                minute=minute,
            )
        )
        planned += timedelta(days=round(rng.gauss(365.25 / v["per_year"], v["spread"])))

    linked = [replace(x, next_day=y.day) for x, y in pairwise(drawn)] + drawn[-1:]
    # The change to a pump, at the first visit late enough after the diagnosis. A child
    # diagnosed under the first age of [pump].share_by_age has a pump from the diagnosis.
    p = cfg["pump"]
    years = (diagnosed - person.born).days / 365.25
    share = next((s for age, s in reversed(p["share_by_age"]) if years >= age), 0.0)
    wanted, after = rng.random() < share, rng.randint(*p["after_days"])
    filed = rng.randint(*p["filed_days"])
    pump = next((x for x in linked if wanted and (x.day - diagnosed).days >= after), None)
    return DiabetesCourse(
        route="hospital" if hospital else "private",
        clinic=clinic,
        team=team,
        specialty=specialty,
        diagnosed=diagnosed,
        at_diagnosis=at_diagnosis,
        hypothyroid_from=hypothyroid_from,
        coeliac_from=coeliac_from,
        visits=tuple(x for x in linked if (x.collected.date() if x.collected else x.day) < as_of),
        pump_visit=pump.n if pump else None,
        pump_filed=working_day(pump.day + timedelta(days=filed)) if pump else None,
    )
