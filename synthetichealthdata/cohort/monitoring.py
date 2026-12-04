"""The patient's pathology collections: when blood and urine are taken, and what is measured.

`_collection_times` plans every collection of the history ([monitoring] in cohort.toml: routine
intervals by condition and CKD plan, checks after a discharge or a new medicine, INR on warfarin)
and `_request` adds the tests a GP asks for now and then ([requests]). `_episodes` then measures
each collection from the patient's physiology (`physiology.measure`, and `extras.measure_extras`
for the tests a GP adds).

The tests' stream takes the same draws whatever is added to a collection, so adding a test or a
check never changes the results already there.
"""

from __future__ import annotations

import random
from collections.abc import Iterator
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort.analytes import PANELS, REQUESTED
from synthetichealthdata.cohort.extras import measure_extras
from synthetichealthdata.cohort.model import Episode, Panel, PatientRecord
from synthetichealthdata.cohort.physiology import Baseline, measure
from synthetichealthdata.cohort.spec import ZONES, _band, parameters, stream
from synthetichealthdata.cohort.workdays import working_day

CHECKED_AFTER_START = frozenset({"acei_arb", "mra", "loop_diuretic", "thiazide_diuretic"})
"""The classes whose start is followed by a check of electrolytes ([monitoring]
`after_start_days`)."""


def albuminuria(record: PatientRecord, baseline: Baseline, day: date) -> str:
    """A1, A2 or A3 from the patient's usual uACR on `day`, with the medicines then taken."""
    m = parameters()["monitoring"]
    c = baseline.chemistry
    if c is None:
        return "A1"
    classes = {x.drug_class for x in record.taking(day)}
    uacr = c.uacr * (0.65 if "acei_arb" in classes else 1.0)
    uacr *= 0.7 if "sglt2_inhibitor" in classes else 1.0
    sex = record.person.sex
    if uacr > m["albuminuria_a3"][sex]:
        return "A3"
    return "A2" if uacr >= m["albuminuria_a2"][sex] else "A1"


def ckd_plan(stage: str, category: str) -> str:
    """Kidney Health Australia's action plan colour for a CKD stage (G3a to G5) and A1-A3."""
    if category == "A3" or stage in ("G4", "G5"):
        return "red"
    if stage == "G3b" or category == "A2":
        return "orange"
    return "yellow"


def _interval(record: PatientRecord, stage: str | None, category: str = "A1") -> int:
    m = parameters()["monitoring"]
    candidates = [m["default"]]
    for concept in ("hypertension", "type_2_diabetes", "heart_failure"):
        if record.has(concept):
            candidates.append(m[concept])
    if stage == "G5":
        candidates.append(m["G5"])
    elif stage:
        candidates.append(m["ckd_plan"][ckd_plan(stage, category)])
    return int(min(candidates))


def _collection_times(
    rng: random.Random,
    record: PatientRecord,
    history_start: date,
    as_of: date,
    category: str = "A1",
    requests: random.Random | None = None,
) -> Iterator[tuple[date, tuple[str, ...], tuple[str, ...], bool]]:
    """(day, panels, reasons, own) of every collection, oldest first. `requests` is the
    stream the added tests are drawn from ([requests]); without it none is added. `own` marks
    the check after a medicine started on advice, which is measured from its own stream."""
    m = parameters()["monitoring"]
    planned: dict[date, tuple[set[str], set[str]]] = {}

    def plan(day: date, panel: str, reason: str) -> None:
        day = working_day(day)
        if history_start <= day < as_of:
            panels, reasons = planned.setdefault(day, (set(), set()))
            panels.add(panel)
            reasons.add(reason)

    interval = _interval(record, record.ckd_stage, category)
    day = history_start + timedelta(days=rng.randint(0, interval))
    diabetic = record.has("type_2_diabetes")
    on_statin = any(x.drug_class == "statin" for x in record.medications)
    lipids_due = record.has("dyslipidaemia") or diabetic or on_statin
    acr_due = diabetic or record.ckd_stage is not None
    fbc_every = m["fbc_every"] if not record.ckd_stage or record.ckd_stage in ("G3a", "G3b") else 90
    yearly = m["fbc_every"]
    last: dict[str, date] = {}

    def due(panel: str, every: int) -> bool:
        return panel not in last or (day - last[panel]).days >= every - 30

    while day < as_of:
        plan(day, "EUC", "routine monitoring")
        for panel, every, wanted in (
            ("FBC", fbc_every, True),
            ("LFT", yearly, True),
            ("LIPIDS", yearly, lipids_due),
            ("ACR", yearly, acr_due),
        ):
            if wanted and due(panel, every):
                plan(day, panel, "routine monitoring")
                last[panel] = day
        if diabetic:
            plan(day, "HBA1C", "diabetes review")
        day += timedelta(days=max(14, round(interval * rng.uniform(0.8, 1.2))))
    low, high = parameters()["admissions"]["discharge_euc_days"]
    for a in record.admissions:
        plan(
            a.discharged + timedelta(days=rng.randint(low, high)), "EUC", "after hospital discharge"
        )
    for med in record.medications:
        if med.drug_class in CHECKED_AFTER_START and med.check_after is None:
            after = rng.randint(*m["after_start_days"])
            plan(med.started + timedelta(days=after), "EUC", f"after starting {med.drug}")
        if med.drug == "warfarin":
            day = max(med.started, history_start) + timedelta(days=rng.randint(0, 27))
            while day < (med.stopped or as_of):
                plan(day, "INR", "warfarin monitoring")
                day += timedelta(days=max(7, round(m["warfarin_inr"] * rng.uniform(0.7, 1.3))))
    if requests is not None:
        _request(requests, record, history_start, as_of, planned)
    # The check after a medicine started on advice, planned last and always a collection of
    # its own (the next working day that has none): it takes no draw here, and _episodes
    # measures it from a stream of its own, so no other collection is changed by it.
    own: set[date] = set()
    for med in record.medications:
        if med.drug_class in CHECKED_AFTER_START and med.check_after is not None:
            day = working_day(med.started + timedelta(days=med.check_after))
            while day in planned:
                day = working_day(day + timedelta(days=1))
            if history_start <= day < as_of:
                plan(day, "EUC", f"after starting {med.drug}")
                own.add(day)
    for day in sorted(planned):
        panels, reasons = planned[day]
        yield day, tuple(sorted(panels)), tuple(sorted(reasons)), day in own


def _request(
    rng: random.Random,
    record: PatientRecord,
    history_start: date,
    as_of: date,
    planned: dict[date, tuple[set[str], set[str]]],
) -> None:
    """Add the tests a GP requests now and then to routine collections ([requests]).

    In each year of the history each test is added, at its probability for the patient, to
    the year's first routine collection. Thyroid function is also added to the first routine
    collection six weeks or more after levothyroxine starts. No collection is created, and
    one draw is taken per test and year from a stream of its own, so the other tests of a
    collection are what they were.
    """
    cfg = parameters()["requests"]
    routine = sorted(d for d, (_, reasons) in planned.items() if "routine monitoring" in reasons)
    age = record.person.age_on(history_start)
    band, sex = _band(age), record.person.sex
    year = 0
    while history_start + timedelta(days=365 * year) < as_of:
        start = history_start + timedelta(days=365 * year)
        window = [d for d in routine if start <= d < start + timedelta(days=365)]
        taking = {m.drug_class for m in record.taking(window[0])} if window else set()
        held = {c.concept for c in record.conditions if window and c.active_on(window[0])}
        for panel in REQUESTED:
            rule = cfg[panel]
            p = float(rule[sex][band])
            for drug_class, share in rule.get("with_class", {}).items():
                p = max(p, share) if drug_class in taking else p
            for concept, share in rule.get("with_condition", {}).items():
                p = max(p, share) if concept in held else p
            if rng.random() < p and window:
                planned[window[0]][0].add(panel)
                planned[window[0]][1].add(rule["reason"])
        year += 1
    for med in record.medications:
        if med.drug_class == "levothyroxine" and med.started >= history_start:
            settled = med.started + timedelta(days=42)
            later = [
                d for d in routine if d >= settled and (med.stopped is None or d < med.stopped)
            ]
            if later:
                planned[later[0]][0].add("TFT")
                planned[later[0]][1].add(f"after starting {med.drug}")


def _episodes(
    seed: int, record: PatientRecord, baseline: Baseline, history_start: date, as_of: date
) -> tuple[Episode, ...]:
    rng = stream(seed, "tests", record.person.id)
    # The added tests have streams of their own, so that they change no other result.
    added = stream(seed, "added tests", record.person.id)
    zone = ZoneInfo(ZONES.get(record.person.state, "Australia/Sydney"))
    effects = parameters()["effects"]
    laboratory = parameters().get("laboratory")
    out = []
    for n, (day, panel_codes, reasons, own) in enumerate(
        _collection_times(
            rng,
            record,
            history_start,
            as_of,
            albuminuria(record, baseline, history_start),
            stream(seed, "requests", record.person.id),
        ),
        1,
    ):
        # The tests' stream, or for a check after a medicine started on advice a stream of
        # its own: that collection is not there when the advice is not followed, and must
        # not move the draws of the collections after it.
        source = stream(seed, "advised check", record.person.id, day.isoformat()) if own else rng
        collected = datetime.combine(
            day, time(source.randint(7, 11), source.choice((0, 15, 30, 45))), zone
        )
        issued = collected + timedelta(hours=source.uniform(4, 30))
        panels = []
        for code in panel_codes:
            title, section, analytes = PANELS[code]
            if code in REQUESTED:
                assert baseline.extras is not None
                results = measure_extras(
                    record, baseline.extras, history_start, day, analytes, effects, added
                )
                if not results:
                    continue  # PSA requested for a woman: never, but nothing to report
            else:
                results = measure(
                    record, baseline, history_start, day, analytes, effects, source, laboratory
                )
            specimen = "Urine" if code == "ACR" else "Blood"
            panels.append(
                Panel(code=code, title=title, section=section, results=results, specimen=specimen)
            )
        out.append(
            Episode(
                id=f"{record.person.id}-{n:03d}",
                collected=collected,
                issued=issued.replace(minute=issued.minute, second=0, microsecond=0),
                panels=tuple(panels),
                reasons=reasons,
            )
        )
    return tuple(out)
