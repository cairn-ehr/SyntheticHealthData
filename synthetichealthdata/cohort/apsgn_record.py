"""What a child's post-streptococcal glomerulonephritis puts in the record (`apsgn_record`).

apsgn.py draws the illness; this module draws its days and measurements and writes, in time order:

1. the clinic's visit and note (`-GN-1`), with an injection of penicillin, and its tests: two
   collections (`-N001` the kidneys, blood count and urine, `-N002` the complement and the
   antibodies, some days later), the urine's culture (`-GNU-1`) and often a swab (`-GNS-1`);
2. for a child sent to hospital, the discharge summary (`-GNW-1`) and the GP's filing note
   (`-GNF-1`); for one who is not, checks on the first days;
3. the follow-up of the child's state: weekly checks (`-GNC-n`) and a review with bloods (`-N003`,
   `-GNR-1`). Many children stop coming before it: nothing then says so, and it is to be found;
4. the problem list's entry, resolved at a review that finds the child recovered.

Everything dated on or after the as-of date is left out, so a child still in hospital then has the
clinic's note alone. Each part has a stream of its own.
"""

from __future__ import annotations

import random
from collections.abc import Callable
from dataclasses import replace
from datetime import date, datetime, time, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort import apsgn, apsgn_notes, apsgn_reports
from synthetichealthdata.cohort.acute import MONTH_DAYS, _years
from synthetichealthdata.cohort.acute_visits import TEMPERATURE_UNIT, _temperature
from synthetichealthdata.cohort.child_results import healthy, years_old
from synthetichealthdata.cohort.courses import _course
from synthetichealthdata.cohort.ed_summaries import merged
from synthetichealthdata.cohort.growth import Growth, measure
from synthetichealthdata.cohort.model import (
    Clinician,
    ConditionEntry,
    Document,
    Encounter,
    Episode,
    Observation,
    PatientRecord,
)
from synthetichealthdata.cohort.rendering import _day
from synthetichealthdata.cohort.skin_sores import INJECTION, _free, with_medicines
from synthetichealthdata.cohort.visits import BP_UNIT
from synthetichealthdata.cohort.ward_stays import WardStay


def _seen_sores(record: PatientRecord) -> list[date]:
    """The days the clinic first saw the child with skin sores (skin_sores.py)."""
    first = f"{record.person.id}-SKIN-"
    return [d.written.date() for d in record.documents
            if d.id.startswith(first) and d.id.removeprefix(first).isdigit()]  # fmt: skip


def busy_days(record: PatientRecord, gps: tuple[Clinician, ...]) -> set[date]:
    """The days on which the clinic cannot see the child again: those of a visit, an immunisation,
    a note of one of the practice's `gps` or a blood collection, and those the child is away."""
    busy = {e.when.date() for e in record.encounters} | record.kept_free
    busy |= {i.given for i in record.immunisations}
    busy |= {d.written.date() for d in record.documents if d.author in gps}
    return busy | {e.collected.date() for e in record.episodes}


def _pressure(rng: random.Random, p95: float, over: int | None,
              cfg: dict[str, Any]) -> tuple[int, int]:  # fmt: skip
    """A reading: `over` mmHg above the 95th centile, or for None a normal one."""
    systolic = p95 + over if over is not None else p95 - rng.uniform(*cfg["pressure"]["below"])
    return round(systolic), round(systolic * cfg["pressure"]["diastolic"] + rng.uniform(-3, 3))


def apsgn_record(
    streams: Callable[..., random.Random],
    record: PatientRecord,
    growth: Growth,
    gps: tuple[Clinician, ...],
    zone: ZoneInfo,
    start: date,
    as_of: date,
    childrens: bool,
    place: str,
    cfg: dict[str, Any],
    sores: dict[str, Any],
    acute: dict[str, Any],
    ward: dict[str, Any],
    growth_cfg: dict[str, Any],
    usual_gp: float,
    uncoded_medicines: float,
    uncoded_conditions: float,
) -> PatientRecord:
    """The record of a child of the community `place` with the illness in the history from `start`
    to before `as_of`, for the few who have it. `record` holds every other visit but the
    hospital's; the days of the stay join its `kept_free`. `cfg` is apsgn.toml, `sores`
    skin_sores.toml (the injection), `ward` ward.toml (the hospitals' names), `childrens` whether
    the child's hospital is the children's; the rest is as in acute_visits.py."""
    person, pid = record.person, record.person.id
    busy = busy_days(record, gps)
    taken = busy.__contains__
    case = apsgn.draw_case(
        streams("case"), person.birth_date, person.sex, person.state, start, as_of,
        apsgn.per_year(place, cfg), _seen_sores(record), taken, cfg,
    )  # fmt: skip
    if case is None:
        return record
    encounters: list[Encounter] = []
    observations: list[Observation] = []
    documents: list[Document] = []

    def weight(rng: random.Random, day: date) -> float:
        months = (day - person.birth_date).days / MONTH_DAYS
        return measure(growth, person.sex, months, rng, growth_cfg)["weight"]

    def seen(rng: random.Random, day: date, latest: int, reason: str, note: str, kg: float,
             pressure: tuple[int, int]) -> datetime:  # fmt: skip
        """The visit on `day`, before the hour `latest`, whose note is `note`: its encounter, its
        weight and its blood pressure."""
        at = datetime.combine(day, time(rng.randint(8, latest), rng.choice((0, 15, 30, 45))), zone)
        visit = f"{pid}-G{len(encounters) + 1:03d}"
        busy.add(day)
        encounters.append(Encounter(visit, at, gp, "in_person", reason, note))
        observations.append(Observation(at, "weight", kg, "kg", None, visit, note))
        observations.append(
            Observation(at, "blood_pressure", pressure[0], BP_UNIT, pressure[1], visit, note)
        )
        return at

    # 1. The clinic's visit and its tests.
    rng = streams("clinic")
    others = [g for g in gps if g != record.gp]
    gp = record.gp
    if others and rng.random() >= usual_gp:
        gp = others[rng.randrange(len(others))]
    dry = weight(rng, case.day)
    fluid = rng.uniform(*cfg["signs"]["gain"]) if case.face or case.legs else 0.0
    kg = round(dry * (1 + fluid), 1)
    pressure = _pressure(rng, case.p95, case.over, cfg)
    at = seen(rng, case.day, 11, "acute illness", f"{pid}-GN-1", kg, pressure)
    temperature = _temperature(rng, False, acute)
    observations.append(
        Observation(at, "temperature", temperature, TEMPERATURE_UNIT, None, encounters[0].id,
                    f"{pid}-GN-1")
    )  # fmt: skip
    years = _years(person.birth_date, case.day)
    injection = _course(rng, INJECTION, sores["regimens"][INJECTION], kg, years, case.day, True,
                        with_medicines(acute, sores), uncoded_medicines)  # fmt: skip
    assert injection is not None  # it is given at every weight
    lab = streams("laboratory")
    age = years_old(person.birth_date, case.day)
    usual = healthy(lab, "creatinine", person.sex, age)
    drawn = at + timedelta(minutes=30)
    first, serology = apsgn_reports.first_reports(
        lab, record, drawn, usual, case.home is None, gp, cfg
    )
    ratio = apsgn_reports.value(first, "uacr")
    assert ratio is not None
    swab = lab.random() < cfg["swabs"]["taken"] and case.had_sores
    note = apsgn_notes.clinic_note(rng, record, case, at, gp, kg, temperature, pressure, ratio,
                                   injection.line, swab, cfg)  # fmt: skip
    documents.append(note)
    for skin in (False, True)[: 1 + swab]:
        midstream = age >= acute["tests"]["urine_culture"]["midstream_from_years"]
        documents.append(
            apsgn_reports.culture(lab, record, zone, case.day, gp, skin, midstream, cfg)
        )

    # 2. The hospital, and the day the diagnosis joins the problem list.
    listed = case.day
    if case.home is not None:
        rng = streams("ward")
        arrived = at + timedelta(hours=rng.randint(4, 8), minutes=rng.randrange(60))
        hospital = ward["ward"]["childrens" if childrens else "general"]
        home = datetime.combine(case.home, time(rng.randint(10, 15), rng.randrange(60)), zone)
        stay = WardStay(
            presentation=apsgn_notes.PRESENTATION,
            course="hypertensive" if case.over is not None else "normotensive",
            route="referred",
            arrived=arrived,
            admitted=arrived + timedelta(hours=rng.uniform(*ward["ward"]["ward_after_hours"])),
            discharged=home,
            triage=2 if (case.over or 0) >= 30 else 3,
            hospital=hospital.format(state=person.state),
            gp=gp,
            gp_seen=at,
            follows=None,
        )
        letter = apsgn_notes.summary(
            rng, record, case, stay, note, (first, serology), dry, usual, cfg
        )
        filed = apsgn_notes.filing_note(letter, record, cfg)
        documents += [letter, filed]
        listed = filed.written.date()
        away = {case.day + timedelta(days=k) for k in range(1, (case.home - case.day).days + 1)}
        busy |= away
        record = replace(record, kept_free=record.kept_free | away)

    # 3. The follow-up.
    rng = streams("follow-up")
    f, state = cfg["follow_up"], cfg["follow_up"]["states"][person.state]
    completes = rng.random() < f["completed"]
    weeks = rng.randint(state["weeks"][0] * 7, state["weeks"][1] * 7)
    review = _free(case.day + timedelta(days=weeks), taken, as_of)
    busy.add(review)
    checks: list[tuple[date, bool]] = []
    day = case.home or case.day
    if case.home is None:
        for n in range(len(f["fluid_left"])):
            earliest = day + timedelta(days=1)
            if n == len(f["fluid_left"]) - 1:  # the last of them reads the last report
                earliest = max(earliest, serology.issued.date() + timedelta(days=1))
            day = _free(earliest, taken, as_of)
            busy.add(day)
            checks.append((day, True))
    if state["weekly"]:
        due = [day + timedelta(days=7 * k) for k in range(1, 9)]
        due = [d for d in due if d < review - timedelta(days=4)]
        if completes:
            due = [d for d in due if rng.random() < f["attended"]]
        else:
            due = due[: rng.randint(0, f["checks_before_lost"])]
        for d in due:
            day = _free(d, taken, as_of)
            busy.add(day)
            checks.append((day, False))
    # Reports the hospital's summary quotes are not told again.
    unread = [e for e in (first, serology)
              if case.home is None or e.issued.date() > case.home]  # fmt: skip
    for n, (day, daily) in enumerate(checks, 1):
        if day >= as_of:
            break
        # The pressure of a child kept at home, never very high, is normal from the next day on.
        left = fluid * f["fluid_left"][n - 1] if daily else 0.0
        reading = _pressure(rng, case.p95, None, cfg)
        now = round(dry * (1 + left), 1) if daily else weight(rng, day)
        again = checks[n][0] if n < len(checks) and checks[n][1] else None
        more = (f"Blood pressure, weight and urine again on {_day(again)}." if again
                else "Blood pressure and urine again in a week." if state["weekly"]
                else "Review with C3 and C4 at 12 weeks.")  # fmt: skip
        id_ = f"{pid}-GNC-{n}"
        when = seen(rng, day, 16, "review", id_, now, reading)
        new = [e for e in unread if e.issued < when]
        unread = [e for e in unread if e not in new]
        documents.append(
            apsgn_notes.check_note(
                record, n, when, case.day, gp, daily, now, left > 0, reading, note, new, more
            )
        )
    episodes: list[Episode] = [first, serology]
    over = None
    if completes and review < as_of:
        rng, found = streams("review"), f["found"]
        bloods = _free(review - timedelta(days=rng.randint(*f["bloods_before"])), taken, review)
        taken_at = datetime.combine(
            bloods, time(rng.randint(8, 11), rng.choice((0, 15, 30, 45))), zone
        )
        results = apsgn_reports.review_reports(rng, record, taken_at, usual, gp, cfg)
        high, blood = rng.random() < found["hypertension"], rng.random() < found["haematuria"]
        reading = _pressure(rng, case.p95, rng.randint(2, 12) if high else None, cfg)
        now = weight(rng, review)
        if results.issued.date() < review:
            episodes.append(results)
            when = seen(rng, review, 16, "review", f"{pid}-GNR-1", now, reading)
            last = apsgn_notes.review_note(
                record, when, case.day, gp, now, reading, high, blood, results, cfg
            )
            documents.append(last)
            over = review if last.facts["recovered"] else None

    # 4. The problem list.
    conditions = list(record.conditions)
    coded = streams("coding").random() >= uncoded_conditions
    if listed < as_of:
        c = cfg["condition"]
        entity = c["icd11_entity"] if coded else None
        conditions.append(ConditionEntry("apsgn", c["label"], entity, case.day, over))
    record = replace(
        record,
        conditions=tuple(sorted(conditions, key=lambda c: c.onset)),
        episodes=tuple(sorted(
            (*record.episodes, *(e for e in episodes if e.issued.date() < as_of)),
            key=lambda e: e.collected,
        )),
    )  # fmt: skip
    documents = [d for d in documents if d.written.date() < as_of]
    return merged(record, [injection], encounters, observations, documents, as_of)
