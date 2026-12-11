"""The ward's routes 3 and 4 (cohort/ward_stays.py): a child admitted on the GP's advice after an
acute illness, and an infant the GP's review sends in because the pneumonia is not settling. The
design is docs/superpowers/specs/2026-12-08-children-admissions-design.md, "The rate" and "Routes
and days". Both are rare in a cohort, so these tests build their records: one note copied many
times over, each copy a month after the last so that no stay can cross another's days.
"""

from __future__ import annotations

import random
from dataclasses import replace
from datetime import date, datetime, time, timedelta
from math import sqrt
from typing import Any
from zoneinfo import ZoneInfo

import pytest

from synthetichealthdata.cohort import childdata, ward_stays
from synthetichealthdata.cohort.model import (
    Clinician,
    Document,
    Encounter,
    PatientRecord,
    Person,
)
from synthetichealthdata.cohort.ward_stays import (
    WardStay,
    advised_stays,
    draw_stays,
    review_stays,
)

ED = childdata.ed()
WARD = childdata.ward()
ACUTE = childdata.acute()
CONDITIONS = childdata.conditions()
ZONE = ZoneInfo("Australia/Sydney")
AS_OF = date(9000, 1, 1)
HOSPITAL = "Sydney Children's Hospital"
GP = Clinician("Tran", "Linh", "2345678A", "8003610000000001", "Harbour Medical")
PERSON = Person(
    id="SHD000001",
    family="Nguyen",
    given="Mia",
    sex="female",
    birth_date=date(2015, 3, 2),
    ihi=None,
    medicare=None,
    street="1 High Street",
    suburb="Newtown",
    state="NSW",
    postcode="2042",
)
FIRST = datetime(2016, 1, 4, 10, 0, tzinfo=ZONE)


def _note(n: int, presentation: str, suffix: str = "", **facts: Any) -> Document:
    """The GP's note `-ACU-n` (with `suffix`, a later note of the illness), `n` months of 30
    days after FIRST, an hour later for a later note; its facts as an acute note's."""
    written = FIRST + timedelta(days=30 * n, hours=1 if suffix else 0)
    base = {"presentation": presentation, "safety_net": True, "review_due": None}
    return Document(
        id=f"{PERSON.id}-ACU-{n}{suffix}",
        kind="progress_note",
        written=written,
        author=GP,
        title="Acute illness",
        text="",
        facts={**base, **facts},
    )


def _record(notes: list[Document], *extra: Document) -> PatientRecord:
    """A record holding `notes` and `extra` (not seen at the practice, as 4c's summaries are
    not), each note with its encounter at the time it was written."""
    encounters = tuple(
        Encounter(f"{PERSON.id}-A{i:04d}", d.written, GP, "in_person", "consultation", d.id)
        for i, d in enumerate(notes)
    )
    return PatientRecord(
        person=PERSON,
        gp=GP,
        laboratory="Lab",
        conditions=(),
        medications=(),
        ckd_stage=None,
        documents=(*notes, *extra),
        encounters=encounters,
    )


def _summary(note: Document) -> Document:
    """4c's summary of a visit on the GP's advice the day after `note`, which it follows."""
    arrived = note.written + timedelta(days=1)
    return Document(
        id=f"{note.id}-ED",
        kind="discharge_summary",
        written=arrived + timedelta(hours=4),
        author=GP,
        title="Emergency department",
        text="",
        facts={
            "emergency": {
                "follows": note.id,
                "arrived": arrived.isoformat(),
                "departed": (arrived + timedelta(hours=3)).isoformat(),
            }
        },
    )


def _advised(rng: random.Random, record: PatientRecord) -> list[WardStay]:
    return advised_stays(rng, record, ZONE, AS_OF, ED, WARD, ACUTE, HOSPITAL, set())


def _share(gp_key: str) -> float:
    """The share of eligible notes the ward admits on the GP's advice ("The rate")."""
    home = ED["presentations"][{"asthma_flare": "asthma"}.get(gp_key, gp_key)]["home"]
    return float(ED["visit"]["after_advice"] * (1 - home) / home)


# Route 3: on the GP's advice.


def test_an_advised_stay_follows_an_eligible_note_with_no_department_visit() -> None:
    """Of every five notes one is eligible; the others are not: advice that does not name the
    department, no safety net, an attended review, or a 4c visit already following it."""
    advised = ("pneumonia", "bronchiolitis", "croup", "asthma_flare")
    notes, extra = [], []
    for n in range(600):
        kind = n % 5
        note = _note(n, "urti" if kind == 1 else advised[n // 5 % 4], safety_net=kind != 2)
        notes.append(note)
        if kind == 3:
            notes.append(_note(n, note.facts["presentation"], "R", not_settling=None))
        if kind == 4:
            extra.append(_summary(note))
    record = _record(notes, *extra)
    by_id = {d.id: d for d in notes}
    stays = _advised(random.Random(3), record)
    assert len(stays) > 10
    for s in stays:
        assert _n(s) % 5 == 0, s.follows
        note = by_id[f"{PERSON.id}-ACU-{_n(s)}"]
        assert s.route == "advised" and s.follows == note.id
        assert s.gp == GP and s.gp_seen == note.written
        assert 1 <= (s.arrived.date() - note.written.date()).days <= 3
        gp_key = note.facts["presentation"]
        assert s.presentation == {"asthma_flare": "asthma"}.get(gp_key, gp_key)
        assert s.triage in {c for c, _ in ED["presentations"][s.presentation]["triage"]}
        assert s.course in WARD["presentations"][s.presentation]["courses"]
        assert s.arrived < s.admitted < s.discharged and s.hospital == HOSPITAL


def test_advised_share_is_the_complement_share() -> None:
    """Every note eligible and nothing to cross: the share admitted is after_advice x (1 - home)
    / home, within 4 standard errors of a binomial share."""
    n = 10000  # enough to tell the share from after_advice's own 0.25
    record = _record([_note(k, "pneumonia") for k in range(n)])
    stays = _advised(random.Random(5), record)
    share = _share("pneumonia")
    assert len(stays) / n == pytest.approx(share, abs=4 * sqrt(share * (1 - share) / n))


def _stay_days(s: WardStay) -> set[date]:
    first, last = s.arrived.date(), s.discharged.date()
    return {first + timedelta(k) for k in range((last - first).days + 1)}


def _n(s: WardStay) -> int:
    """The illness's `n` of the note the stay follows."""
    assert s.follows is not None
    return int(s.follows.rsplit("-", 1)[1].rstrip("R"))


def test_an_advised_stay_keeps_off_the_practice_later_notes_and_the_review_due() -> None:
    """Notes of every kind of drop: a call of the illness the day after every other note (a stay
    on or before it is dropped: the call would know of it); another practice visit 4 days after
    every third; the review due 3 days after every fifth. Kept stays respect all three."""
    n = 1500
    notes = [
        _note(k, "pneumonia", review_due=(FIRST + timedelta(30 * k + 3)).date().isoformat())
        if k % 5 == 0
        else _note(k, "pneumonia")
        for k in range(n)
    ]
    calls = [
        replace(_note(k, "pneumonia", "T"), written=FIRST + timedelta(30 * k + 1))
        for k in range(0, n, 2)
    ]
    record = _record(notes, *calls)
    visits = tuple(
        Encounter(f"V{k}", FIRST + timedelta(30 * k + 4), GP, "in_person", "consultation", None)
        for k in range(0, n, 3)
    )
    record = replace(record, encounters=record.encounters + visits)
    seen = {e.when.date() for e in record.encounters}
    stays = _advised(random.Random(7), record)
    assert len(stays) > 100
    for s in stays:
        k, after = _n(s), (s.arrived.date() - FIRST.date()).days - 30 * _n(s)
        assert not _stay_days(s) & seen
        assert k % 2 == 1 or after >= 2
        assert k % 5 != 0 or after < 3
    assert any(_n(s) % 3 == 0 for s in stays)  # those the visit does not cross


# Route 4: from the GP's review.


def _reviewed(*extra: Document, encounter_at: datetime | None = None) -> PatientRecord:
    """An infant's pneumonia seen by the GP on day 0 and reviewed on day 2, not settling: sent
    to hospital. `extra` documents are added; `encounter_at` adds another practice visit."""
    first = _note(0, "pneumonia", review_due=(FIRST + timedelta(days=2)).date().isoformat())
    review = replace(
        first,
        id=f"{first.id}R",
        written=FIRST + timedelta(days=2, hours=1),
        facts={"presentation": "pneumonia", "not_settling": "hospital"},
    )
    record = _record([first, review], *extra)
    if encounter_at is None:
        return record
    other = Encounter("SHD000001-A9999", encounter_at, GP, "in_person", "consultation", None)
    return replace(record, encounters=(*record.encounters, other))


def _reviews(record: PatientRecord, seed: int) -> list[WardStay]:
    return review_stays(random.Random(seed), record, ZONE, AS_OF, ED, WARD, HOSPITAL, set())


def test_a_review_that_sends_to_hospital_is_admitted() -> None:
    """Drawn through draw_stays, its history starting the day before the as-of date so that
    routes 1 and 2 keep nothing: one stay, from the review, 1 to 3 hours after it."""
    record = _reviewed()
    review = record.documents[1]
    own = WARD["presentations"]["pneumonia_not_settling"]
    for seed in range(40):
        stays = draw_stays(
            random.Random(seed), record, (GP,), ZONE, AS_OF - timedelta(days=1), AS_OF, True,
            ED, WARD, CONDITIONS, 1.0, ACUTE,
        )  # fmt: skip
        (s,) = stays
        assert (s.route, s.presentation, s.course) == (
            "review",
            "pneumonia_not_settling",
            "intravenous",
        )
        assert s.gp == GP and s.gp_seen == review.written and s.follows == review.id
        hours = (s.arrived - review.written) / timedelta(hours=1)
        low, high = ED["visit"]["after_gp_hours"]
        assert low - 1 / 24 <= hours <= high + 1 / 24
        assert s.triage in {c for c, _ in own["triage"]}
        assert s.hospital == WARD["ward"]["childrens"].format(state="NSW")


def test_a_review_stay_crossing_an_encounter_is_dropped() -> None:
    """Another visit to the practice the day after the review, or a call of the same illness
    then, crosses every stay (at least 18 hours from a midday arrival); a visit the morning of
    the review, before it, does not."""
    day_after = FIRST + timedelta(days=3)
    call = replace(_note(0, "pneumonia", "T"), written=day_after)
    for seed in range(40):
        assert _reviews(_reviewed(encounter_at=day_after), seed) == []
        assert _reviews(_reviewed(call), seed) == []
        before = FIRST + timedelta(days=2, hours=-1)
        assert len(_reviews(_reviewed(encounter_at=before), seed)) == 1


def test_a_review_stay_discharged_after_as_of_is_dropped() -> None:
    record = _reviewed()
    as_of = (FIRST + timedelta(days=3)).date()
    for seed in range(20):
        rng = random.Random(seed)
        assert review_stays(rng, record, ZONE, as_of, ED, WARD, HOSPITAL, set()) == []


def test_a_review_stay_on_a_department_day_or_a_day_taken_is_dropped() -> None:
    """Route 4's other two drops (#86): a department visit the day after the review (4c's
    summary, whatever it follows), or that day taken by a stay already kept, crosses every stay
    (at least 18 hours from a midday arrival)."""
    plain = _reviewed()
    review = plain.documents[1]
    day_after = (FIRST + timedelta(days=3)).date()
    for seed in range(40):
        assert len(_reviews(plain, seed)) == 1
        assert _reviews(_reviewed(_summary(review)), seed) == []
        rng = random.Random(seed)
        assert review_stays(rng, plain, ZONE, AS_OF, ED, WARD, HOSPITAL, {day_after}) == []


def _letter(when: datetime) -> Document:
    """A letter a clinic wrote about the child at the visit `when`."""
    return Document(
        id=f"{PERSON.id}-FRX-1-1",
        kind="specialist_letter",
        written=when,
        author=GP,
        title="Fracture clinic letter",
        text="",
        facts={},
    )


def test_a_review_stay_crossing_a_clinic_visit_is_dropped() -> None:
    """A clinic visit the day after the review crosses every stay (#86); one the morning of the
    review, before it, does not."""
    for seed in range(40):
        assert _reviews(_reviewed(_letter(FIRST + timedelta(days=3))), seed) == []
        before = FIRST + timedelta(days=2, hours=-1)
        assert len(_reviews(_reviewed(_letter(before)), seed)) == 1


def test_a_discharge_at_midnight_of_the_as_of_date_is_not_before_it(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The record holds what happened before the as-of date (#86): a summary written at 00:00 of
    that date is not in it, and is in the next day's. The discharge is set, not drawn: one
    falls on midnight once in 288."""
    midnight = datetime.combine((FIRST + timedelta(days=4)).date(), time(), ZONE)
    monkeypatch.setattr(ward_stays, "_discharge", lambda *_: midnight)
    record = _reviewed()

    def stays(as_of: date) -> list[WardStay]:
        return review_stays(random.Random(1), record, ZONE, as_of, ED, WARD, HOSPITAL, set())

    assert stays(midnight.date()) == []
    (kept,) = stays(midnight.date() + timedelta(days=1))
    assert kept.discharged == midnight


def test_a_review_of_another_presentation_that_sends_in_is_refused() -> None:
    """Route 4 is pneumonia's, the only presentation acute.toml sends to hospital at a review
    (`hospital_under_months`). A review of another one whose facts say "hospital" (here a
    urinary tract infection) is an error that names it: its note would say the child was sent
    in, and ward.toml has no admission to follow (#86)."""
    record = _reviewed()
    review = record.documents[1]
    uti = replace(review, facts={**review.facts, "presentation": "uti"})
    record = replace(record, documents=(record.documents[0], uti))
    assert len(_reviews(_reviewed(), 1)) == 1
    with pytest.raises(ValueError, match=r"uti.*ward\.toml"):
        _reviews(record, 1)


def test_the_share_admitted_on_the_gp_s_advice_is_a_share() -> None:
    """Route 3 admits `after_advice` x (1 - home) / home of the eligible notes: for every
    presentation whose advice names the emergency department, ed.toml must leave that a share
    (#86). A `home` under `after_advice` / (1 + `after_advice`) would not."""
    advised = [
        k for k, p in ACUTE["presentations"].items() if "emergency department" in p["advice"]
    ]
    assert advised
    for key in advised:
        assert 0 <= _share(key) <= 1, key


def test_a_review_stay_inside_another_illness_the_gp_manages_is_kept() -> None:
    """The GP sent the infant in, so another illness the GP is managing (its first note three days
    before the first visit of the pneumonia, no visit or note on the stay's days) drops no stay:
    the spec drops route 4 only for a crossed encounter. A call of that other illness on the day
    after the review still crosses every stay."""
    other = replace(_note(5, "croup"), written=FIRST - timedelta(days=3))
    call = replace(_note(5, "croup", "T"), written=FIRST + timedelta(days=3))
    for seed in range(40):
        assert len(_reviews(_reviewed(other), seed)) == 1
        assert _reviews(_reviewed(other, call), seed) == []


def test_route_3_takes_its_draws_for_a_note_reviewed_or_already_followed() -> None:
    """#86: a note's attended review (`-ACU-nR`) and 4c's visit after it may each fall after
    the as-of date, so whether the record holds them moves with it. A note dropped for either
    still takes its draws: the stays after the other notes are the same with them or without.
    At this seed the child is admitted after note 0 when neither is in the record."""
    notes = [_note(n, "pneumonia") for n in range(100)]
    plain = _advised(random.Random(1), _record(notes))
    others = [s for s in plain if _n(s) != 0]
    assert others and len(others) < len(plain)
    reviewed = _record([*notes, _note(0, "pneumonia", "R", not_settling=None)])
    followed = _record(notes, _summary(notes[0]))
    for record in (reviewed, followed):
        assert _advised(random.Random(1), record) == others
