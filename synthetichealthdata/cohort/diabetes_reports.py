"""The laboratory reports of a child's diabetes course, copied to the GP.

A visit whose blood a community laboratory collected (`DiabetesVisit.collected`: every visit on
the private route, a share of the hospital's) has one report: the HbA1c, in both units, and
with it a panel for each laboratory test of that visit's complications screen (thyroid
function, coeliac serology, lipids, the urine albumin/creatinine ratio). The eye examination
has no laboratory panel. The requester is the child's diabetes team, not the GP, so the
message copies the report to the GP (hl7.py). Pure: no draws, the course has made them all.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from zlib import crc32
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort.child_monitoring import REASON, ngsp
from synthetichealthdata.cohort.child_results import panel, result, years_old
from synthetichealthdata.cohort.diabetes_course import DiabetesCourse, DiabetesVisit
from synthetichealthdata.cohort.model import Episode, Panel, Person

PANEL_OF = {"tft": "TFT", "coeliac": "COELIAC", "lipids": "LIPIDS", "acr": "ACR"}
"""The panel (analytes.PANELS) of each screen test that has one."""
REPORT_MINUTES = 26 * 60
"""A report is issued 4 to 30 hours after the collection: 4 hours and up to this many minutes."""


def _panels(visit: DiabetesVisit, person: Person, age: float) -> tuple[Panel, ...]:
    """The HbA1c panel, then one panel for each laboratory test of the visit's screen."""
    values = {"hba1c_ngsp": ngsp(visit.hba1c), "hba1c_ifcc": visit.hba1c}
    hba1c = tuple(result(k, values[k], person.sex, age) for k in ("hba1c_ngsp", "hba1c_ifcc"))
    out = [panel("HBA1C", hba1c)]
    for s in visit.screen:
        if s.test == "eyes":
            continue  # an examination, not a laboratory's: a test without a panel is a KeyError
        results = tuple(result(k, v, person.sex, age) for k, v in s.values.items())
        code = PANEL_OF[s.test]
        p = panel(code, results)
        out.append(replace(p, specimen="Urine") if code == "ACR" else p)  # as the adults'
    return tuple(out)


def diabetes_episodes(
    course: DiabetesCourse, person: Person, start: date, as_of: date, zone: ZoneInfo
) -> tuple[Episode, ...]:
    """The reports of the visits whose blood a laboratory collected, on or after `start` and
    issued before `as_of`, oldest first. The delay to the report is a fixed function of the
    report's id (4 to 30 hours), so the same course always gives the same reports. `zone`
    belongs to the collection times, which the course has already drawn."""
    out: list[Episode] = []
    for visit in course.visits:
        collected = visit.collected
        if collected is None or collected.date() < start:
            continue
        id_ = f"{person.id}-H{visit.n:03d}"
        delay = timedelta(hours=4, minutes=crc32(id_.encode()) % REPORT_MINUTES)
        issued = (collected + delay).replace(second=0, microsecond=0)
        if issued.date() >= as_of:
            continue  # not yet reported
        age = years_old(person.birth_date, collected.date())
        out.append(
            Episode(
                id=id_,
                collected=collected,
                issued=issued,
                panels=_panels(visit, person, age),
                reasons=(REASON,),
                requested_by=course.team,
            )
        )
    return tuple(out)
