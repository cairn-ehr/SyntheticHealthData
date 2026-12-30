"""The coagulation profile: PT, INR, APTT and fibrinogen.

A GP asks for it when an adult is newly found in atrial fibrillation. The INR is the one
`physiology.measure` draws; the other three are added here. They are not drawn in `measure`,
which takes all its values from one stream whatever is asked for: a draw added there would move
every result of every patient.

The numbers of the model (the PT as 11 seconds per unit of INR, and the spreads of APTT and
fibrinogen) are a call of the build. Illustrative: no distribution was read.
"""

from __future__ import annotations

import random
from datetime import date
from typing import Any

from synthetichealthdata.cohort.analytes import ANALYTES
from synthetichealthdata.cohort.child_results import result
from synthetichealthdata.cohort.model import PatientRecord, Result
from synthetichealthdata.cohort.physiology import Baseline, measure

PT_SECONDS_PER_INR = 11
"""The PT in seconds of an INR of 1.0: the middle of its interval, 9 to 13."""
USUAL_SPREAD = 0.8
"""The standard deviation of patients' usual values, in quarters of the interval's width."""
DAY_SPREAD = 0.6
"""The standard deviation of one day about the patient's usual value, in the same quarters.
With USUAL_SPREAD the two add to one quarter, so about one result in twenty is outside."""
LOWEST_FIBRINOGEN = 1.0
"""No result is lower, in g/L: nobody in the cohort has a cause for one. Ruled 2026-12-30: "without
a cause, a GP would not expect such low fibrinogen", of a 0.6, and "below 1, withholding
anticoagulation would be considered"."""
DRAWN = ("aptt", "fibrinogen")
"""The analytes drawn here, in the order they take their draws."""


def measured(
    record: PatientRecord,
    usual: Baseline,
    history_start: date,
    day: date,
    analytes: tuple[str, ...],
    effects: dict[str, Any],
    rng: random.Random,
    laboratory: dict[str, Any] | None,
    own: random.Random,
) -> tuple[Result, ...]:
    """The results of a coagulation profile on `day`, in the order of `analytes`.

    `rng` is the collection's stream: it gives the INR and the variation of the day. `own` is
    the patient's stream, unread, so that the usual APTT and fibrinogen are the same at every
    collection.
    """
    sex, age = record.person.sex, record.person.recorded_age_on(day)
    (inr,) = measure(record, usual, history_start, day, ("inr",), effects, rng, laboratory)
    results = {"inr": inr, "pt": result("pt", inr.value * PT_SECONDS_PER_INR, sex, age)}
    for key in DRAWN:
        low, high = ANALYTES[key].interval(sex, age)
        assert low is not None and high is not None, f"{key} has no two-sided interval"
        quarter = (high - low) / 4
        value = (low + high) / 2 + quarter * (
            USUAL_SPREAD * own.gauss(0, 1) + DAY_SPREAD * rng.gauss(0, 1)
        )
        value = max(value, LOWEST_FIBRINOGEN) if key == "fibrinogen" else value
        results[key] = result(key, value, sex, age)
    return tuple(results[key] for key in analytes)
