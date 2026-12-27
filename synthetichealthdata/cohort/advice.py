"""A specialist's advice that the GP follows: the medicine started after a letter.

`_advised` reads one endocrinologist's or nephrologist's letter and decides whether the GP starts
a medicine it advises ([advice] in cohort.toml); `_started_on_advice` puts that medicine in the
record, with what a later acute kidney injury does to it. `followed` weighs the letters oldest
first and runs the history again after each medicine.
"""

from __future__ import annotations

import random
from collections.abc import Callable
from dataclasses import replace
from datetime import date, timedelta

from synthetichealthdata.cohort.medicines import _choose_drug, _dosed, _entry
from synthetichealthdata.cohort.model import (
    CEASED,
    WITHHELD,
    Document,
    MedicationEntry,
    PatientRecord,
)
from synthetichealthdata.cohort.monitoring import CHECKED_AFTER_START
from synthetichealthdata.cohort.physiology import Baseline
from synthetichealthdata.cohort.rendering import Context
from synthetichealthdata.cohort.spec import parameters
from synthetichealthdata.cohort.workdays import working_day


def _nephrologist_advises(record: PatientRecord, letter: Document) -> list[str]:
    """The classes a nephrologist's letter advises that a GP may start, in the order of
    [advice] `nephrology`.

    "Consider an ACE inhibitor or ARB if albuminuric and potassium allows" is advice with two
    conditions, and the GP reads them off the results the letter quotes: a uACR in category
    A2 or above ([monitoring] `albuminuria_a2`) and a potassium below
    [advice] `acei_arb_potassium_below`. An SGLT2 inhibitor is suggested outright.
    """
    cfg = parameters()["advice"]
    advice = " ".join(letter.facts["recommendations"])
    day = letter.written.date()
    # The latest result of each on that day: what the letter quotes.
    latest = Context(record, day).results()
    limit = parameters()["monitoring"]["albuminuria_a2"]
    albuminuric = "uacr" in latest and latest["uacr"][0].value >= limit
    allowed = (
        "potassium" in latest and latest["potassium"][0].value < cfg["acei_arb_potassium_below"]
    )
    advised = {
        "acei_arb": "Consider an ACE inhibitor or ARB" in advice and albuminuric and allowed,
        "sglt2_inhibitor": "Suggest an SGLT2 inhibitor" in advice,
    }
    return [c for c in cfg["nephrology"] if advised.get(c)]


ADVISING = ("Endocrinology", "Nephrology")
"""The specialties whose letters may advise a medicine a GP then starts ([advice])."""


def _advised(
    rng: random.Random,
    record: PatientRecord,
    letter: Document,
    conditions: frozenset[str],
    egfr_now: float,
    end: date,
) -> MedicationEntry | None:
    """The medicine a GP starts on the advice of one specialist's letter ([advice] in
    cohort.toml), or None: at most one for a letter.

    A medicine is started only if the patient does not take its class and never stopped one
    of it, it may be taken with what they take ([prescribing.not_together]) and the eGFR at
    the end of the history allows it. Five draws are taken for a letter that advises a
    medicine, whatever comes of them, and none for one that does not.

    A class whose start is followed by a check of electrolytes (an ACE inhibitor or ARB)
    brings the day of that check with it (`check_after`), drawn here: the tests' stream
    takes no draw for it, so every result before the medicine's first day stays what it was.
    """
    cfg = parameters()["advice"]
    wanted = (
        cfg["endocrinology"]
        if letter.specialty == "Endocrinology"
        else _nephrologist_advises(record, letter)
    )
    if not wanted:
        return None
    followed, after = rng.random(), rng.randint(*cfg["days"])
    choice, strength, coded = random.Random(rng.random()), rng.random(), rng.random()
    day = working_day(letter.written.date() + timedelta(days=after))
    if followed >= cfg["followed"][letter.specialty] or day >= end - timedelta(days=7):
        return None
    taking = {m.drug_class for m in record.medications if m.stopped is None}
    # A class the patient stopped is not tried again on advice.
    stopped = {m.drug_class for m in record.medications if m.stopped is not None}
    apart = [set(pair) for pair in parameters()["prescribing"].get("not_together", [])]
    for drug_class in wanted:
        if drug_class in taking | stopped:
            continue
        if any(drug_class in pair and pair & taking for pair in apart):
            continue
        if drug_class == "acei_arb":
            # The potassium must still allow it on the day: the GP looks at the latest
            # result, which may be later than the one the letter quotes.
            latest = Context(record, day - timedelta(days=1)).results().get("potassium")
            if latest is None or latest[0].value >= cfg["acei_arb_potassium_below"]:
                continue
        # A nephrologist's "ACE inhibitor or ARB" is one of those, never sacubitril with
        # valsartan, which the kind of heart failure would otherwise add to the choice.
        known = parameters()["conditions"]
        plain = frozenset(c for c in conditions if c in known)
        found = _choose_drug(
            choice, drug_class, plain if drug_class == "acei_arb" else conditions, egfr_now
        )
        if found is None:
            continue
        low = drug_class == "acei_arb"  # started low (ruled 2026-12-18)
        entry = _dosed(_entry(found[0], drug_class, day, found[1]), strength, lowest=low)
        if drug_class in CHECKED_AFTER_START:
            checked = parameters()["monitoring"]["after_start_days"]
            entry = replace(entry, check_after=choice.randint(*checked))
        if coded < parameters()["coding"]["uncoded_medicines"]:
            entry = replace(entry, drugref=None)
        return entry
    return None


def _started_on_advice(record: PatientRecord, entry: MedicationEntry) -> PatientRecord:
    """The record with a medicine started on a specialist's advice, and with what a later
    acute kidney injury does to it.

    The admission was drawn before the advice was followed, and withheld what the patient
    took then. A medicine started since is withheld on the same day if its class is one a
    hospital withholds ([admissions.acute_kidney_injury] `withhold`), and restarted by the
    GP on the day the admission planned, like the rest. Nothing is drawn, and nothing before
    the medicine's first day changes.
    """
    cfg = parameters()["admissions"]["acute_kidney_injury"]
    entries = [entry]
    admissions = list(record.admissions)
    for i, a in enumerate(admissions):
        struck = a.reason == "acute_kidney_injury" and entry.drug_class in cfg["withhold"]
        if not struck or not entry.active_on(a.admitted):
            continue
        ceased = entry.drug_class in cfg["cease"]
        entries = [
            replace(entry, stopped=a.admitted, reason_stopped=CEASED if ceased else WITHHELD)
        ]
        day = a.restarted or a.restart_planned
        if day is not None and not ceased:
            # The same medicine again, with its own check of electrolytes after it.
            entries.append(replace(entry, started=day))
            admissions[i] = replace(a, restarted=day)
        admissions[i] = replace(admissions[i], withheld=(*a.withheld, entry.drug_class))
    both = sorted((*record.medications, *entries), key=lambda m: (m.started, m.drug))
    return replace(record, medications=tuple(both), admissions=tuple(admissions))


def _started_on_metformin(
    rng: random.Random, record: PatientRecord, day: date, egfr_now: float
) -> PatientRecord:
    """The record with metformin started by the GP on `day`, for diabetes found during the
    history (adult_onset.py). Unchanged where the kidney function at the end of the history
    does not allow it. It starts at 500 mg, the usual first dose, and stays there: an adult's
    doses do not change yet.
    """
    found = _choose_drug(rng, "metformin", frozenset(), egfr_now)
    if found is None:
        return record
    entry = _entry(found[0], "metformin", day, found[1])
    while not (dosed := _dosed(entry, rng.random())).strength or "500 mg" not in str(
        dosed.strength
    ):
        pass
    if rng.random() < parameters()["coding"]["uncoded_medicines"]:
        dosed = replace(dosed, drugref=None)
    return _started_on_advice(record, dosed)


def followed(
    rng: random.Random,
    record: PatientRecord,
    course: Callable[[PatientRecord], tuple[PatientRecord, Baseline]],
    beside: Callable[[PatientRecord, MedicationEntry], PatientRecord],
    held: frozenset[str],
    egfr_now: float,
    end: date,
) -> tuple[PatientRecord, Baseline]:
    """What a specialist advised and the GP then started: the last history, and its usual values.

    `course` runs the history of a record (its tests and documents), `beside` changes what a
    medicine started on advice makes unnecessary, and `held` are the conditions the choice of a
    medicine depends on. Letters are weighed oldest first, and after each medicine the history is
    run again, so that a later letter is the one the record has with that medicine in it (an
    SGLT2 inhibitor lowers the HbA1c that an endocrinologist's letter would have followed). A
    medicine changes nothing before its first day: its class adds no draw to the tests' stream
    (see monitoring._collection_times), so the letter that advised it, and the results it rests
    on, are what they were.
    """
    first, usual = course(record)
    weighed = 0
    while True:
        letters = [
            d for d in first.documents if d.kind == "specialist_letter" and d.specialty in ADVISING
        ]
        if weighed >= len(letters):
            return first, usual
        entry = _advised(rng, first, letters[weighed], held, egfr_now, end)
        weighed += 1
        if entry:
            record = beside(_started_on_advice(record, entry), entry)
            first, usual = course(record)
