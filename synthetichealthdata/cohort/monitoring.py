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
from collections.abc import Callable, Iterator
from datetime import date, datetime, time, timedelta
from typing import TYPE_CHECKING
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort import coagulation, glomerular
from synthetichealthdata.cohort.adult_onset import Course
from synthetichealthdata.cohort.extras import measure_extras
from synthetichealthdata.cohort.model import Episode, Panel, PatientRecord
from synthetichealthdata.cohort.panels import PANELS, REQUESTED
from synthetichealthdata.cohort.physiology import Baseline, measure, warfarin_since
from synthetichealthdata.cohort.rendering import albuminuria_category
from synthetichealthdata.cohort.spec import ZONES, _band, parameters, stream
from synthetichealthdata.cohort.workdays import working_day

if TYPE_CHECKING:
    from synthetichealthdata.cohort import fibrillation, kidney_diagnosis

CHECKED_AFTER_START = frozenset({"acei_arb", "mra", "loop_diuretic", "thiazide_diuretic"})
"""The classes whose start is followed by a check of electrolytes ([monitoring]
`after_start_days`)."""


def albuminuria(record: PatientRecord, baseline: Baseline, day: date) -> str:
    """A1, A2 or A3 from the patient's usual uACR on `day`, with the medicines then taken."""
    c = baseline.chemistry
    if c is None:
        return "A1"
    classes = {x.drug_class for x in record.taking(day)}
    uacr = c.uacr * (0.65 if "acei_arb" in classes else 1.0)
    uacr *= 0.7 if "sglt2_inhibitor" in classes else 1.0
    return albuminuria_category(uacr)


def ckd_plan(stage: str, category: str) -> str:
    """Kidney Health Australia's action plan colour for a CKD stage and A1-A3. G1 and G2 are
    kidney disease only with albuminuria, or another sign of it."""
    if category == "A3" or stage in ("G4", "G5"):
        return "red"
    if stage == "G3b" or (stage == "G3a" and category == "A2"):
        return "orange"
    return "yellow"


def _interval(
    record: PatientRecord, stage: str | None, category: str = "A1", diabetic: bool = False
) -> int:
    """Days between routine collections. `diabetic`: whether diabetes is one of the reasons
    for them on the day."""
    m = parameters()["monitoring"]
    candidates = [m["default"]]
    for concept, held in (
        ("hypertension", record.has("hypertension")),
        ("type_2_diabetes", diabetic),
        ("heart_failure", record.has("heart_failure")),
    ):
        if held:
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
    course: Course | None = None,
    routine: random.Random | None = None,
    kidney: kidney_diagnosis.Course | None = None,
    fibrillation: fibrillation.Course | None = None,
) -> Iterator[tuple[date, tuple[str, ...], tuple[str, ...], bool]]:
    """(day, panels, reasons, own) of every collection, oldest first. `requests` is the
    stream the added tests are drawn from ([requests]); without it none is added. `own` marks
    the check after a medicine started on advice, which is measured from its own stream.

    `course` is that of a patient whose diabetes is found during the history: it plans the
    tests that find and follow it. `routine` is then the stream the routine collections are
    drawn from, so that those after the diagnosis take nothing from `rng`. `kidney` is the
    course of a patient whose kidney disease is found during the history, or whose
    albumin/creatinine ratio is followed for it (kidney_onset.py, kidney_albuminuria.py),
    with a `routine` stream likewise: it adds its repeats and the tests of the diagnosis, and
    from the diagnosis on the routine collections follow the action plan of that day.
    `fibrillation` is the course of atrial fibrillation found during the history
    (fibrillation_course.py), with a `routine` stream likewise: it adds its tests, and may ask for
    the kidneys to be watched more closely (`Course.kidney_every`)."""
    m = parameters()["monitoring"]
    planned: dict[date, tuple[set[str], set[str]]] = {}

    def plan(day: date, panel: str, reason: str) -> None:
        day = working_day(day)
        if history_start <= day < as_of:
            panels, reasons = planned.setdefault(day, (set(), set()))
            panels.add(panel)
            reasons.add(reason)

    def diabetic(day: date) -> bool:
        return any(c.concept == "type_2_diabetes" and c.active_on(day) for c in record.conditions)

    def reviewed(day: date) -> bool:
        """Whether diabetes is reviewed with the routine collections of `day`: not in the
        first year after it is found, whose 3-monthly tests are the course's own."""
        return diabetic(day) and (course is None or course.settled_on(day))

    def staged(day: date) -> tuple[str | None, str]:
        """The stage and albuminuria the routine collections of `day` go by: those of the
        start of the history, or of the diagnosis of kidney disease found during it."""
        found = kidney.staged(day) if kidney is not None else None
        return found or (record.ckd_stage, category)

    walk = routine or rng
    interval = _interval(record, *staged(history_start), reviewed(history_start))
    day = history_start + timedelta(days=walk.randint(0, interval))
    on_statin = any(x.drug_class == "statin" for x in record.medications)
    advanced = record.ckd_stage in ("G4", "G5")
    fbc_every = 90 if advanced else m["fbc_every"]
    yearly = m["fbc_every"]
    # One who has a ratio every year for high blood pressure alone, or as an adult of a remote
    # community who had glomerulonephritis as a child (kidney_albuminuria.followed).
    tested = kidney is not None and kidney.yearly
    # In a remote community that ratio comes in some years only: `asked` counts the routine
    # collections at which it was due, each of them one chance of it.
    some, asked = (kidney.years if kidney is not None else ()), 0
    last: dict[str, date] = {}

    def due(panel: str, every: int) -> bool:
        return panel not in last or (day - last[panel]).days >= every - 30

    if course is not None:
        _plan_course(course, plan)
    if kidney is not None:
        kidney.planned(plan)
    if fibrillation is not None:
        fibrillation.planned(plan)
    extra = [x for c in (kidney, fibrillation) if c is not None for x in c.collections]
    # (from this day, days between tests): never, without a closer watch on the kidneys.
    watched, watch_days = (fibrillation and fibrillation.kidney_every) or (date.max, 0)
    while day < as_of:
        for at, had, _ in extra:
            if day >= at:  # a test a course had collected is not due again so soon
                for panel in had:
                    last[panel] = max(last.get(panel, date.min), at)
        if course is not None and course.first_tests and day >= course.first_tests[0]:
            for panel in course.first_tests[1]:
                last[panel] = max(last.get(panel, date.min), course.first_tests[0])
        lipids_due = record.has("dyslipidaemia") or diabetic(day) or on_statin
        acr_due = tested or diabetic(day) or staged(day)[0] is not None
        # Not before diabetes yet to be found is, and every year once there is kidney disease.
        chance = bool(some) and due("ACR", yearly) and staged(day)[0] is None
        if chance and (course is None or diabetic(day)):
            acr_due, asked = some[min(asked, len(some) - 1)], asked + 1
            if diabetic(day) and not acr_due:
                # Reviews of diabetes come twice a year: the chance is one a year, not one each.
                last["ACR"] = day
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
        if reviewed(day):
            plan(day, "HBA1C", "diabetes review")
        elif course is not None and course.remission and day >= course.remission:
            last.setdefault("HBA1C", course.visits[-1].tests[-1])
            if due("HBA1C", yearly):
                plan(day, "HBA1C", "HbA1c after remission")
                last["HBA1C"] = day
        interval = _interval(record, *staged(day), reviewed(day))
        if day >= watched:
            interval = min(interval, watch_days)
        following = day + timedelta(days=max(14, round(interval * walk.uniform(0.8, 1.2))))
        if kidney is not None and kidney.diagnosed and day < kidney.diagnosed:
            # The first review after the diagnosis, at the interval of its action plan.
            plan_days = _interval(record, *staged(kidney.diagnosed), reviewed(day))
            following = min(following, kidney.diagnosed + timedelta(days=plan_days))
        if day < watched < as_of:
            # The first review of the closer watch, at its interval.
            following = min(following, watched + timedelta(days=watch_days))
        if course is not None and course.follow_ups and not course.settled_on(day):
            # The first routine review after the 3-monthly tests, at the interval of diabetes.
            review = course.follow_ups[-1] + timedelta(days=m["type_2_diabetes"])
            following = min(following, review)
        day = following
    low, high = parameters()["admissions"]["discharge_euc_days"]
    for a in record.admissions:
        if a.reason == "atrial_fibrillation":
            continue  # its course says what the GP still asks for (fibrillation_course.py)
        plan(
            a.discharged + timedelta(days=rng.randint(low, high)), "EUC", "after hospital discharge"
        )
    for med in record.medications:
        if med.drug_class in CHECKED_AFTER_START and med.check_after is None:
            after = rng.randint(*m["after_start_days"])
            plan(med.started + timedelta(days=after), "EUC", f"after starting {med.drug}")
        if med.drug == "warfarin":
            until = med.stopped or as_of
            if warfarin_since(record, med.started) == med.started >= history_start:
                # Begun in the history: the tests of its first weeks, then the monthly ones.
                for after in m["warfarin_start_days"]:
                    if (day := med.started + timedelta(days=after)) < until:
                        plan(day, "INR", "warfarin monitoring")
                day += timedelta(days=round(m["warfarin_inr"] * rng.uniform(0.7, 1.3)))
            else:
                day = max(med.started, history_start) + timedelta(days=rng.randint(0, 27))
            while day < until:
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
        if "COAG" in panels:
            panels.discard("INR")  # the profile has the INR: one collection reports it once
        yield day, tuple(sorted(panels)), tuple(sorted(reasons)), day in own


def _plan_course(course: Course, plan: Callable[[date, str, str], None]) -> None:
    """The collections that find type 2 diabetes during the history and follow it for its
    first year (adult_onset.py)."""
    reason = "symptoms of diabetes" if course.onset.symptoms else "diabetes screening"
    panels = ("HBA1C", "FBC", "IRON", *(("EUC",) if course.onset.symptoms else ()))
    for day in course.tests:
        for panel in panels:
            plan(day, panel, reason)
    if course.first_tests:
        for panel in course.first_tests[1]:
            plan(course.first_tests[0], panel, "new diagnosis of type 2 diabetes")
    for day in course.follow_ups:
        plan(day, "HBA1C", "diabetes review")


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


class _Exact(random.Random):
    """A stream without variation: every normal draw is its mean."""

    def gauss(self, mu: float = 0.0, sigma: float = 1.0) -> float:
        return mu


def _episodes(
    seed: int, record: PatientRecord, baseline: Baseline, history_start: date, as_of: date
) -> tuple[Episode, ...]:
    rng = stream(seed, "tests", record.person.id)
    # The added tests have streams of their own, so that they change no other result.
    added = stream(seed, "added tests", record.person.id)
    zone = ZoneInfo(ZONES.get(record.person.state, "Australia/Sydney"))
    effects = parameters()["effects"]
    laboratory = parameters().get("laboratory")
    course, kidney, fibrillation = baseline.diabetes, baseline.kidney, baseline.fibrillation
    # A patient with a course is measured step by step: see `alone`, below.
    stepped = course is not None or kidney is not None or fibrillation is not None
    walk = "fibrillation routine" if kidney is None else "kidney routine"
    walk = walk if course is None else "diabetes routine"
    out = []
    for n, (day, panel_codes, reasons, own) in enumerate(
        _collection_times(
            rng,
            record,
            history_start,
            as_of,
            albuminuria(record, baseline, history_start),
            stream(seed, "requests", record.person.id),
            course,
            stream(seed, walk, record.person.id) if stepped else None,
            kidney,
            fibrillation,
        ),
        1,
    ):
        # The tests' stream, or for a check after a medicine started on advice a stream of
        # its own: that collection is not there when the advice is not followed, and must
        # not move the draws of the collections after it. Likewise every collection of a
        # patient whose diabetes, kidney disease or atrial fibrillation is found during the
        # history, and there each panel: the course is played out step by step, and a step must
        # not move an earlier result.
        alone = ("advised check", record.person.id, day.isoformat())
        source = stream(seed, *alone) if own or stepped else rng
        usual = glomerular.usual(baseline, day)
        if course is not None:
            usual = course.usual(baseline, record, day, effects["hba1c"])
        collected = datetime.combine(
            day, time(source.randint(7, 11), source.choice((0, 15, 30, 45))), zone
        )
        issued = collected + timedelta(hours=source.uniform(4, 30))
        panels = []
        for code in panel_codes:
            title, section, analytes = PANELS[code]
            if stepped:
                source = added = stream(seed, *alone, code)
                if course is not None and code == "HBA1C" and day == course.tests[0]:
                    source = _Exact()  # the HbA1c that was drawn to find it
            if code in REQUESTED:
                assert usual.extras is not None
                results = measure_extras(
                    record, usual.extras, history_start, day, analytes, effects, added
                )
                if not results:
                    continue  # PSA requested for a woman: never, but nothing to report
            elif code == "COAG":
                results = coagulation.measured(
                    record,
                    usual,
                    history_start,
                    day,
                    analytes,
                    effects,
                    source,
                    laboratory,
                    stream(seed, "coagulation", record.person.id),
                )
            else:
                results = measure(
                    record, usual, history_start, day, analytes, effects, source, laboratory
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
