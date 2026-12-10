"""A child the GP sent to hospital who is still there on the as-of date (#96).

The GP's visit and referral note happened before the as-of date, so the record holds them; the
department's or the ward's summary is written at departure, so the record does not hold it yet,
nor the course it starts, nor its filing note, nor a GP course stopped by it. Each test draws a
child twice, in full and with the as-of date on the day the stay ends, and compares the two.
"""

from __future__ import annotations

import copy
import re
from datetime import date, datetime, time

from synthetichealthdata.cohort.ed_summaries import ed_record
from synthetichealthdata.cohort.growth import draw_growth
from synthetichealthdata.cohort.model import Document, PatientRecord
from synthetichealthdata.cohort.spec import stream
from synthetichealthdata.cohort.ward_summaries import TAKEN_OVER
from tests.test_ed_summaries import (
    ACUTE,
    CHILD_START,
    CONDITIONS,
    ED,
    GROWTH_CFG,
    SPEC_ED,
    UNCODED,
    USUAL_GP,
    ZONE,
    Drawn,
)
from tests.test_ed_summaries import drawn as _drawn
from tests.test_ed_summaries import without as _without
from tests.test_ward_summaries import Admitted, _ward
from tests.test_ward_summaries import admitted as _admitted

# The other files' fixtures, by the names the tests take.
without = _without
drawn = _drawn
admitted = _admitted

ED_DOC = re.compile(r"-(ED|EDR|EDF)-")
ED_VISIT = re.compile(r"-E\d{3}$")
WARD_DOC = re.compile(r"-(WARD|WR|WF)-")
WARD_VISIT = re.compile(r"-W\d{3}$")

OVERNIGHT = copy.deepcopy(ED)
"""ed.toml with every stay 17 to 20 hours long: a referral, seen by the GP from 08:00, then
departs on the next day. Real stays are 2 to 6 hours, and a referral past midnight is about one
child in 100,000 (#82): too rare to find in a test cohort."""
for _p in OVERNIGHT["presentations"].values():
    _p["stay_hours"] = [17, 20]


def _midnight(day: date) -> datetime:
    return datetime.combine(day, time(), ZONE)


def _written_before(
    r: PatientRecord, kind: re.Pattern[str], as_of: date
) -> dict[str, tuple[str, dict[str, object], datetime]]:
    """The documents of `r` whose id matches `kind`, written before `as_of`: text, facts, time."""
    docs = [d for d in r.documents if kind.search(d.id) and d.written < _midnight(as_of)]
    return {d.id: (d.text, d.facts, d.written) for d in docs}


def _visits_before(r: PatientRecord, kind: re.Pattern[str], as_of: date) -> list[object]:
    """The encounters of `r` whose id matches `kind` before `as_of`, with what was measured."""
    visits = [e for e in r.encounters if kind.search(e.id) and e.when < _midnight(as_of)]
    ids = {e.id for e in visits}
    return [*visits, *(o for o in r.observations if o.encounter_id in ids)]


def _overnight_ed(x: Drawn, as_of: date = SPEC_ED.as_of) -> PatientRecord:
    """`ed_record` over the child's record before the department, with OVERNIGHT's stays."""
    r = x.before
    growth = draw_growth(stream(SPEC_ED.seed, "test", r.person.id, "growth"), GROWTH_CFG)
    return ed_record(
        stream(SPEC_ED.seed, "test", r.person.id, "ed"), r, growth, x.gps, ZONE,
        max(CHILD_START, r.person.birth_date), as_of, OVERNIGHT, ACUTE, CONDITIONS, GROWTH_CFG,
        USUAL_GP, UNCODED,
    )  # fmt: skip


def _referrals(r: PatientRecord, key: str, tag: str) -> list[tuple[Document, Document]]:
    """Each summary of `r` that answers a GP's referral note, with the note: `key` is the
    summary's table of facts ("emergency" or "ward"), `tag` the summary's ("-ED-", "-WARD-")."""
    docs = {d.id: d for d in r.documents}
    summaries = [d for d in r.documents if tag in d.id and d.facts[key]["answers"]]
    return [(docs[s.facts[key]["answers"]], s) for s in summaries]


def test_a_child_still_in_the_department_has_the_gp_s_visit_and_no_summary(
    drawn: list[Drawn],
) -> None:
    """With the as-of date on the day a referral departs, past midnight: the department's
    documents and the GP's visits are those of the full run before that date, word for word, the
    referral note among them; and no medicine has joined the list from the visit."""
    checked = 0
    for x in drawn:
        full = _overnight_ed(x)
        for note, summary in _referrals(full, "emergency", "-ED-"):
            as_of = summary.written.date()
            assert note.written.date() < as_of  # the stay ran past midnight
            early = _overnight_ed(x, as_of)
            docs = _written_before(early, ED_DOC, date.max)
            assert docs == _written_before(full, ED_DOC, as_of)
            assert note.id in docs and summary.id not in docs
            assert _visits_before(early, ED_VISIT, date.max) == _visits_before(
                full, ED_VISIT, as_of
            )
            new = set(early.medications) - set(x.before.medications)
            assert all(m.started < note.written.date() for m in new), note.id
            checked += 1
    assert checked > 5


def test_a_child_still_on_the_ward_has_the_gp_s_visit_and_no_summary(
    admitted: list[Admitted],
) -> None:
    """With the as-of date on the day a referred child is discharged, a day or more after the
    GP's visit: the ward's documents and the GP's visits are those of the full run before that
    date, word for word, the referral note among them; no medicine has joined the list from
    the visit, and no GP course is stopped by a stay whose summary has not come."""
    checked = 0
    for x in admitted:
        for note, summary in _referrals(x.after, "ward", "-WARD-"):
            as_of = summary.written.date()
            if note.written.date() == as_of:
                continue  # home the same day: no as-of date falls inside the stay
            early = _ward(x.before, x.gps, as_of)
            docs = _written_before(early, WARD_DOC, date.max)
            assert docs == _written_before(x.after, WARD_DOC, as_of)
            assert note.id in docs and summary.id not in docs
            assert _visits_before(early, WARD_VISIT, date.max) == _visits_before(
                x.after, WARD_VISIT, as_of
            )
            sent = note.written.date()
            new = set(early.medications) - set(x.before.medications)
            assert all(m.started < sent for m in new if m.reason_stopped != TAKEN_OVER), note.id
            taken_over = [m for m in early.medications if m.reason_stopped == TAKEN_OVER]
            assert all(m.stopped is not None and m.stopped < sent for m in taken_over), note.id
            checked += 1
    assert checked > 20
