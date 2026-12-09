"""The ward's discharge summary to the GP (children's admissions, 4d): the readers that
skip a summary without an admission, and the hospital the emergency department names."""

from __future__ import annotations

import random
import re
from collections import defaultdict
from dataclasses import dataclass, replace
from datetime import date, datetime, timedelta
from itertools import pairwise
from typing import Any
from zoneinfo import ZoneInfo

import pytest

from synthetichealthdata.cohort import acute_visits, childdata, children, ward_stays
from synthetichealthdata.cohort.acute import MONTH_DAYS
from synthetichealthdata.cohort.adhd_letters import FILED_EARLY
from synthetichealthdata.cohort.ed_visits import childrens_hospital
from synthetichealthdata.cohort.growth import draw_growth
from synthetichealthdata.cohort.model import (
    Clinician,
    Document,
    MedicationEntry,
    PatientRecord,
    _years_between,
)
from synthetichealthdata.cohort.narrate import missing_facts
from synthetichealthdata.cohort.nurse_visits import age_in_words
from synthetichealthdata.cohort.rendering import Context, _day, patient_named
from synthetichealthdata.cohort.reports import further_reports
from synthetichealthdata.cohort.spec import CohortSpec, parameters, stream
from synthetichealthdata.cohort.ward_stays import WardStay, draw_stays
from synthetichealthdata.cohort.ward_summaries import TAKEN_OVER, iv_text, ward_record
from synthetichealthdata.cohort.workdays import working_day
from tests.test_acute_tests import children_tested
from tests.test_ed_routes import SPEC, drawn  # noqa: F401
from tests.test_ed_summaries import HISTORY_START as ADULT_START
from tests.test_ed_summaries import SPEC as ADULTS
from tests.test_ed_summaries import (
    _with_emergency_summary,
)
from tests.test_ed_summaries import (
    test_hospital_observations_skip_an_emergency_summary as _obs_reader,
)
from tests.test_ed_summaries import (
    test_no_chest_xray_follows_an_emergency_summary as _xray_reader,
)
from tests.test_ward_routes import FIRST, GP, _reviewed

ED = childdata.ed()


def _ward_facts(monkeypatch) -> None:  # type: ignore[no-untyped-def]
    """Make the helper's summary carry `ward` facts instead of `emergency` ones."""
    real = _with_emergency_summary

    def ward():  # type: ignore[no-untyped-def]
        record, with_ed, summary = real()
        summary = replace(summary, facts={"ward": {"presentation": "pneumonia"}})
        docs = tuple(summary if d.id == summary.id else d for d in with_ed.documents)
        return record, replace(with_ed, documents=docs), summary

    monkeypatch.setattr("tests.test_ed_summaries._with_emergency_summary", ward)


def test_hospital_observations_skip_a_ward_summary(monkeypatch) -> None:  # type: ignore[no-untyped-def]
    _ward_facts(monkeypatch)
    _obs_reader()


def test_no_chest_xray_follows_a_ward_summary(monkeypatch) -> None:  # type: ignore[no-untyped-def]
    _ward_facts(monkeypatch)
    _xray_reader()


def test_childrens_hospital_is_the_first_draw_of_the_ed_stream(drawn) -> None:  # type: ignore[no-untyped-def]  # noqa: F811
    for s in range(50):
        first = stream(s, "child", 0, "ed").random() < ED["visit"]["childrens_hospital"]
        assert childrens_hospital(stream(s, "child", 0, "ed"), ED) is first
    seen = set()
    for r, visits in drawn:
        if not visits:
            continue
        said = childrens_hospital(stream(SPEC.seed, "test", r.person.id, "ed"), ED)
        assert all(("Children's" in v.hospital) == said for v in visits)
        seen.add(said)
    assert seen


# The ward's summaries, the GP's referral note, the course sent home and the GP's note filing it
# (cohort/ward_summaries.py; the design's "The stay" and "The summary"). Admissions are rare, so
# the stays are drawn at RATE times their rate over 4c's test cohort: every course turns up.

SPEC_W = CohortSpec(seed=13, patients=1500)
WARD = childdata.ward()
ACUTE = childdata.acute()
CONDITIONS = childdata.conditions()
GROWTH_CFG = childdata.parameters()["growth"]
ZONE = ZoneInfo("Australia/Sydney")
W_START = SPEC_W.as_of - timedelta(days=round(SPEC_W.history_years * 365.25))
USUAL_GP = parameters()["encounters"]["usual_gp"]
UNCODED = parameters()["coding"]["uncoded_medicines"]
RATE = 20
_RATE = ward_stays.admission_rate


def _boosted(*args):  # type: ignore[no-untyped-def]
    return RATE * _RATE(*args)


@dataclass(frozen=True)
class Admitted:
    """A child's record before the ward, its stays, and the record after."""

    before: PatientRecord
    gps: tuple[Clinician, ...]
    stays: tuple[WardStay, ...]
    after: PatientRecord


def _args(r: PatientRecord, gps: tuple[Clinician, ...], start: date, as_of: date) -> tuple:  # type: ignore[type-arg]
    """`ward_record`'s arguments after the record, as `draw_stays` takes the ones they share; a
    quarter of the children at the children's hospital."""
    growth = draw_growth(stream(SPEC_W.seed, "test", r.person.id, "growth"), GROWTH_CFG)
    childrens = int(r.person.id[3:]) % 4 == 0
    return (growth, gps, ZONE, start, as_of, childrens, ED, WARD, ACUTE, CONDITIONS, GROWTH_CFG,
            USUAL_GP, UNCODED)  # fmt: skip


def _ward(
    r: PatientRecord,
    gps: tuple[Clinician, ...],
    as_of: date = SPEC_W.as_of,
    start: date | None = None,
) -> PatientRecord:
    """`ward_record` over `r` at RATE times the rate, on the stream `_stays` draws from."""
    start = start or max(W_START, r.person.birth_date)
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(ward_stays, "admission_rate", _boosted)
        rng = stream(SPEC_W.seed, "test", r.person.id, "ward")
        return ward_record(rng, r, *_args(r, gps, start, as_of))


def _stays(r: PatientRecord, gps: tuple[Clinician, ...]) -> tuple[WardStay, ...]:
    _, gps, zone, start, as_of, childrens, *_ = _args(
        r, gps, max(W_START, r.person.birth_date), SPEC_W.as_of
    )
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(ward_stays, "admission_rate", _boosted)
        rng = stream(SPEC_W.seed, "test", r.person.id, "ward")
        return draw_stays(rng, r, gps, zone, start, as_of, childrens, ED, WARD, CONDITIONS,
                          USUAL_GP, ACUTE)  # fmt: skip


@pytest.fixture(scope="module")
def admitted() -> list[Admitted]:
    """Every child of 4c's test cohort (after the department, the ward left out) with a stay,
    before and after `ward_record`."""
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(children, "ward_record", lambda _rng, r, *_: r)
        cohort = children_tested(SPEC_W)
    by_practice: dict[str, set[Clinician]] = defaultdict(set)
    for r in cohort:
        by_practice[r.gp.practice].add(r.gp)
        by_practice[r.gp.practice].update(
            e.clinician for e in r.encounters if e.clinician.role == "doctor"
        )
    out = []
    for r in cohort:
        if _years_between(r.person.birth_date, SPEC_W.as_of) >= 18:
            continue
        gps = tuple(sorted(by_practice[r.gp.practice], key=repr))
        stays = _stays(r, gps)
        if stays:
            out.append(Admitted(r, gps, stays, _ward(r, gps)))
    return out


def _ward_summaries(r: PatientRecord) -> list[Document]:
    return sorted(
        (d for d in r.documents if "-WARD-" in d.id), key=lambda d: int(d.id.rsplit("-", 1)[1])
    )


def _ward_docs(r: PatientRecord) -> dict[str, Document]:
    return {d.id: d for d in r.documents}


def _shown(x: Admitted) -> list[tuple[WardStay, Document]]:
    return list(zip(x.stays, _ward_summaries(x.after), strict=True))


def _text_of(key: str) -> dict[str, Any]:
    """The presentation that holds the history, label and fever: ed.toml's, else ward.toml's."""
    return dict(ED["presentations"].get(key) or WARD["presentations"][key])


def _course_of(s: WardStay) -> dict[str, Any]:
    return dict(WARD["presentations"][s.presentation]["courses"][s.course])


def test_every_stay_has_a_summary_to_the_right_gp(admitted: list[Admitted]) -> None:
    routes: dict[str, int] = defaultdict(int)
    for x in admitted:
        assert len(_ward_summaries(x.after)) == len(x.stays)
        for n, (stay, s) in enumerate(_shown(x), 1):
            routes[stay.route] += 1
            assert s.id == f"{x.before.person.id}-WARD-{n}"
            assert (s.kind, s.title, s.specialty) == (
                "discharge_summary", "Discharge summary", "Paediatrics",
            )  # fmt: skip
            assert s.written == stay.discharged
            sent = stay.gp if stay.route in ("referred", "review") else x.before.gp
            assert s.recipient == sent
            assert s.author.practice == stay.hospital
            assert "admission" not in s.facts and "emergency" not in s.facts
            w = s.facts["ward"]
            assert (w["route"], w["presentation"], w["course"], w["hospital"]) == (
                stay.route, stay.presentation, stay.course, stay.hospital,
            )  # fmt: skip
            assert (w["arrived"], w["admitted"], w["discharged"], w["triage"]) == (
                stay.arrived.isoformat(), stay.admitted.isoformat(),
                stay.discharged.isoformat(), stay.triage,
            )  # fmt: skip
            assert f"triage category {stay.triage}" in s.text
    assert routes["direct"] and routes["referred"] and routes["advised"]


def test_a_summary_states_the_record(admitted: list[Admitted]) -> None:
    dosed: set[str] = set()
    for x in admitted:
        person = x.before.person
        for stay, s in _shown(x):
            course, w = _course_of(stay), s.facts["ward"]
            day = stay.arrived.date()
            heading, _ = patient_named(x.before, stay.hospital, day)
            assert f"Re: {heading}, age {age_in_words(person.birth_date, day)}" in s.text
            assert s.facts["allergies"] == Context(x.before, day).allergies()
            assert f"Allergies: {'; '.join(s.facts['allergies'])}." in s.text
            assert w["diagnosis"] in course["diagnosis"]
            assert f"Principal diagnosis: {w['diagnosis']}" in s.text
            kg = w["weight_kg"]
            assert f"Weight {kg:g} kg." in s.text
            assert any(c.format(iv=w["iv"]) in s.text for c in course["course"])
            if "iv" not in course:
                assert w["iv"] is None
                continue
            age = (stay.admitted.date() - person.birth_date).days
            doses = []
            for drug in course["iv"]:
                one = [0, *(drug.get(k) for k in ("mg_per_kg", "max_mg", "every_hours"))]
                rows = drug.get("by_age") or [one]
                _, per_kg, most, every = [r for r in rows if age >= r[0]][-1]
                mg = min(round(per_kg * kg, 1), most)
                doses.append(f"{drug['drug']} {mg:g} mg every {every} hours")
                dosed.add(drug["drug"])
            assert w["iv"] == " and ".join(doses)
            assert f"ntravenous {w['iv']}" in s.text  # "Intravenous" or "and intravenous"
    assert {"benzylpenicillin", "gentamicin", "cefazolin", "cefotaxime"} <= dosed


def test_an_iv_dose_is_by_weight_and_age() -> None:
    """mg/kg x weight to 0.1 mg, at most the maximum; by age, the last row the age has reached."""
    newborn = WARD["presentations"]["newborn_fever"]["courses"]["none"]["iv"]
    assert iv_text(newborn, 3.47, 6) == (
        "benzylpenicillin 208.2 mg every 12 hours and cefotaxime 173.5 mg every 12 hours"
    )
    assert iv_text(newborn, 3.47, 7).endswith("cefotaxime 173.5 mg every 6 hours")
    pneumonia = WARD["presentations"]["pneumonia"]["courses"]["intravenous"]["iv"]
    assert iv_text(pneumonia, 55, 4000) == "benzylpenicillin 2400 mg every 6 hours"


def test_the_recommendations_come_before_the_clinical_summary(admitted: list[Admitted]) -> None:
    hospital_team = 0
    for x in admitted:
        for stay, s in _shown(x):
            rows = s.facts["ward"]["recommendations"]
            assert rows in _course_of(stay)["recommendations"]
            top, clinical = s.text.index("Recommendations"), s.text.index("Clinical summary")
            assert s.text.index("Principal diagnosis") < top < clinical
            for who, what in rows:
                assert top < s.text.index(f" - {what} For action by: {who}.") < clinical
                hospital_team += who == "Hospital team"
    assert hospital_team > 0


def test_a_referral_note_precedes_its_summary_and_is_answered(admitted: list[Admitted]) -> None:
    referred = 0
    for x in admitted:
        docs, pid = _ward_docs(x.after), x.before.person.id
        encounters = {e.id: e for e in x.after.encounters}
        for n, (stay, s) in enumerate(_shown(x), 1):
            note_id, w = f"{pid}-WR-{n}", s.facts["ward"]
            if stay.route != "referred":
                assert note_id not in docs and w["answers"] is None
                continue
            referred += 1
            note = docs[note_id]
            assert stay.gp_seen is not None and stay.gp is not None
            assert note.written == stay.gp_seen < stay.arrived < s.written
            assert note.author == stay.gp and note.kind == "progress_note"
            assert w["answers"] == note_id
            assert " - Referred to the emergency department " in note.text
            assert note.facts["presentation"] == stay.presentation
            assert note.facts["weight_kg"] == w["weight_kg"]
            assert note.facts["temperature_c"] == w["temperature_c"]
            assert f"Referred by Dr {stay.gp.given} {stay.gp.family}" in s.text
            visit_id = f"{pid}-W{n:03d}"
            e = encounters[visit_id]
            assert (e.when, e.clinician, e.mode, e.reason, e.document_id) == (
                stay.gp_seen, stay.gp, "in_person", "acute illness", note_id,
            )  # fmt: skip
            seen = [o for o in x.after.observations if o.encounter_id == visit_id]
            assert {o.kind for o in seen} >= {"weight"}
            assert all(o.document_id == note_id and o.taken == stay.gp_seen for o in seen)
    assert referred > 0


def test_an_advised_summary_names_the_gp_visit(admitted: list[Admitted]) -> None:
    advised = 0
    for x in admitted:
        for stay, s in _shown(x):
            if stay.route != "advised":
                continue
            advised += 1
            assert stay.gp is not None and stay.gp_seen is not None
            assert f"Seen by Dr {stay.gp.given} {stay.gp.family}" in s.text
            assert _day(stay.gp_seen) in s.text
            assert s.facts["ward"]["follows"] == stay.follows
    assert advised > 0


# Route 4, built as test_ward_routes.py builds it: the GP's amoxicillin, a review, and the ward.

R4_AS_OF = date(2017, 1, 1)


def _amoxicillin(days: int) -> MedicationEntry:
    """The GP's amoxicillin of the first visit (`-ACU-0`, on FIRST), for `days`."""
    return MedicationEntry(
        drug="amoxicillin",
        drug_class="antibiotic",
        concepts=("antibiotic",),
        started=FIRST.date(),
        stopped=FIRST.date() + timedelta(days=days),
        form="Powder for oral liquid 250 mg per 5 mL",
        strength="250 mg/5 mL",
        directions="7 mL (350 mg) three times daily for 5 days",
        reason_stopped="course completed",
    )


def _review_ward(
    gp_days: int, seed: int, as_of: date = R4_AS_OF
) -> tuple[PatientRecord, PatientRecord]:
    """(before, after) the ward for the infant whose pneumonia is not settling at the review,
    the GP's amoxicillin running `gp_days`; nothing else drawn (history from the day before)."""
    record = replace(_reviewed(), medications=(_amoxicillin(gp_days),))
    growth = draw_growth(stream(seed, "test", "r4", "growth"), GROWTH_CFG)
    after = ward_record(
        random.Random(seed), record, growth, (GP,), ZONE, as_of - timedelta(days=1), as_of, True,
        ED, WARD, ACUTE, CONDITIONS, GROWTH_CFG, 1.0, UNCODED,
    )  # fmt: skip
    return record, after


def test_a_review_summary_names_the_review() -> None:
    for seed in range(10):
        before, after = _review_ward(5, seed)
        review = before.documents[1]
        (s,) = _ward_summaries(after)
        assert s.recipient == GP and s.facts["ward"]["route"] == "review"
        assert s.facts["ward"]["follows"] == review.id
        assert (
            f"Referred by Dr {GP.given} {GP.family}, {GP.practice}, from the review on "
            f"{_day(review.written)}." in s.text
        )


def _overlap(entries: list[MedicationEntry]) -> bool:
    spans = sorted((m.started, m.stopped or date.max) for m in entries)
    return any(b[0] < a[1] for a, b in pairwise(spans))


def test_a_course_taken_over_stops_on_admission_and_no_drug_overlaps() -> None:
    """The GP's 5 days of amoxicillin stop on admission and the ward's run 7 days in all from
    their start; 30 days of the GP's already run past the ward's: kept, and continued."""
    total = WARD["presentations"]["pneumonia_not_settling"]["courses"]["intravenous"]
    total = total["continues"]["total_days"]
    for seed in range(10):
        before, after = _review_ward(5, seed)
        (s,) = _ward_summaries(after)
        w = s.facts["ward"]
        admitted = datetime.fromisoformat(w["admitted"]).date()
        home = datetime.fromisoformat(w["discharged"]).date()
        gp = next(m for m in after.medications if m.started == FIRST.date())
        assert (gp.stopped, gp.reason_stopped) == (admitted, "changed in hospital")
        if (home - FIRST.date()).days >= total:  # the whole course given on the ward
            assert after.medications == (gp,) and "New: none." in s.text
            assert w["stopped"] == gp.line and w["continues"] is None
            continue
        (ward,) = [m for m in after.medications if m is not gp]
        assert ward.drug == "amoxicillin" and ward.started == home
        assert (ward.stopped - home).days == total - (home - FIRST.date()).days
        assert (w["stopped"], w["continues"]) == (gp.line, ward.line)
        assert f"Ceased: {gp.line}, stopped on admission." in s.text
        assert not _overlap(list(after.medications))
        note = _ward_docs(after)[s.id.replace("-WARD-", "-WF-")]
        assert note.text.splitlines()[1] == (
            f"Changed: {gp.line} stopped on admission; {ward.line} from discharge, as advised."
        )

        before, after = _review_ward(30, seed)
        (s,) = _ward_summaries(after)
        assert after.medications == before.medications
        line = before.medications[0].line
        assert f"Continue {line}, already started by the GP." in s.text
        assert (s.facts["ward"]["continues"], s.facts["ward"]["stopped"]) == (line, None)
        assert "No medicines ceased." in s.text
        assert s.id.replace("-WARD-", "-WF-") not in _ward_docs(after)


def test_a_course_running_to_the_wards_last_day_is_kept() -> None:
    """The GP's amoxicillin ending on the day the ward's would (both `total_days` from its start,
    `counting_home`) runs as long: kept and continued, the ward adding none. (A stay to that day
    or past it gives the whole course on the ward, and stops the GP's.)"""
    course = WARD["presentations"]["pneumonia_not_settling"]["courses"]["intravenous"]
    total = course["continues"]["total_days"]
    checked = 0
    for seed in range(20):
        before, after = _review_ward(total, seed)
        (s,) = _ward_summaries(after)
        home = datetime.fromisoformat(s.facts["ward"]["discharged"]).date()
        if (home - FIRST.date()).days >= total:
            continue
        checked += 1
        assert after.medications == before.medications
        assert f"Continue {before.medications[0].line}, already started by the GP." in s.text
    assert checked > 5


def test_no_course_of_the_wards_overlaps_another_of_its_drug(admitted: list[Admitted]) -> None:
    """A course the ward started or stopped (one it took over, its own earlier one among them)
    overlaps no other course of the same drug, open courses running to their drawn end."""
    checked = 0
    for x in admitted:
        meds = x.after.medications
        ward = [m for m in meds if m not in x.before.medications or m.reason_stopped == TAKEN_OVER]
        for m in ward:
            checked += 1
            for other in meds:
                if other is m or other.drug != m.drug:
                    continue
                ends = [e.stopped or e.planned_end or date.max for e in (m, other)]
                assert not (m.started < ends[1] and other.started < ends[0]), (m, other)
    assert checked > 50


def test_a_course_given_whole_on_the_ward_sends_none_home(admitted: list[Admitted]) -> None:
    """A stay whose course has a medicine to continue but gave all of it on the ward: nothing
    new, kept or ceased, no filing note, and the advice does not ask to finish it."""
    seen = 0
    for x in admitted:
        docs = _ward_docs(x.after)
        for stay, s in _shown(x):
            w = s.facts["ward"]
            if "continues" not in _course_of(stay) or "New: none." not in s.text:
                continue
            if w["stopped"] is not None or "already started by the GP" in s.text:
                continue
            seen += 1
            assert w["continues"] is None
            assert s.id.replace("-WARD-", "-WF-") not in docs
            assert "Finish the" not in s.text, s.text
    assert seen > 3


def _started(x: Admitted) -> list[tuple[WardStay, Document, MedicationEntry]]:
    """(stay, summary, the entry it started) of each summary that started a course."""
    new = [m for m in x.after.medications if m not in x.before.medications]
    out = []
    for stay, s in _shown(x):
        line = s.facts["ward"]["continues"]
        if line is not None and f"New: {line}." in s.text:
            entry = next(m for m in new if m.started == stay.discharged.date() and m.line == line)
            out.append((stay, s, entry))
    return out


def test_a_started_course_joins_the_list_with_a_filing_note(admitted: list[Admitted]) -> None:
    started: set[str] = set()
    young = 0
    for x in admitted:
        docs, birth = _ward_docs(x.after), x.before.person.birth_date
        for stay, s, entry in _started(x):
            regimen = _course_of(stay)["continues"]
            started.add(entry.drug)
            assert entry.drug == regimen["drug"]
            assert entry.line in s.facts["medications"]
            home = stay.discharged.date()
            if not regimen.get("counting_home") and s.facts["ward"]["stopped"] is None:
                days = regimen["total_days"] - (home - stay.admitted.date()).days
                assert entry.stopped == home + timedelta(days=days)
            if "young" in regimen and (home - birth).days / MONTH_DAYS < 12:
                assert "four times daily" in entry.directions  # type: ignore[operator]
                young += 1
            filed = working_day(home + timedelta(days=1))
            note_id = s.id.replace("-WARD-", "-WF-")
            if filed >= SPEC_W.as_of:
                assert note_id not in docs
                continue
            note = docs[note_id]
            assert note.written == datetime.combine(filed, FILED_EARLY, ZONE)
            assert note.author == x.before.gp and note.kind == "progress_note"
            assert note.facts == {"visit": "correspondence", "letter": s.id, "medicine": entry.drug}
            lines = note.text.splitlines()
            assert lines[0] == (
                f"Correspondence: discharge summary of {_day(s.written)}, {stay.hospital}."
            )
            assert lines[2] == "Medication list updated."
            if s.facts["ward"]["stopped"] is None:
                assert lines[1] == f"Started {entry.line}, as advised."
        assert len([d for d in x.after.documents if "-WF-" in d.id]) <= len(_shown(x))  # or ceased
    assert started == {"amoxicillin", "cefalexin", "prednisolone"}
    assert young > 0


def test_no_course_no_filing_note(
    admitted: list[Admitted], monkeypatch: pytest.MonkeyPatch
) -> None:
    """A medicine not given at the child's weight: the summary starts none, and no note files it."""
    monkeypatch.setattr(acute_visits, "prescription", lambda *args: None)
    with_course = [x for x in admitted if _started(x)][:20]
    assert with_course
    for x in with_course:
        after = _ward(x.before, x.gps)
        assert not [d for d in after.documents if "-WF-" in d.id]
        assert after.medications == x.before.medications
        for s in _ward_summaries(after):
            assert "New: none." in s.text and s.facts["ward"]["continues"] is None


def test_a_filing_day_at_or_after_as_of_is_not_written_and_a_running_course_is_open(
    admitted: list[Admitted],
) -> None:
    checked = 0
    for x in admitted:
        for stay, s, entry in _started(x):
            filed = working_day(stay.discharged.date() + timedelta(days=1))
            if entry.stopped is None or entry.stopped <= filed:
                continue  # a course that ends by the filing day is not running then
            after = _ward(x.before, x.gps, as_of=filed)
            docs = _ward_docs(after)
            assert docs[s.id] == s  # the same draws: moving as_of only drops what is later
            assert s.id.replace("-WARD-", "-WF-") not in docs
            kept = next(
                m
                for m in after.medications
                if m.started == entry.started
                and m.drug == entry.drug
                and m not in x.before.medications
            )
            assert kept.stopped is None and kept.reason_stopped is None
            checked += 1
            break
        if checked >= 10:
            break
    assert checked > 0


def test_the_summary_passes_the_readers(admitted: list[Admitted]) -> None:
    """The adult readers skip a discharge summary whose facts carry `ward`: the ward's
    summaries added to an adult's record change nothing they draw."""
    from synthetichealthdata.cohort.visits import visits

    x = next(x for x in admitted if len(_ward_summaries(x.after)) >= 2)
    plain, _, _ = _with_emergency_summary()
    with_ward = replace(plain, documents=(*plain.documents, *_ward_summaries(x.after)))

    def seen(record: PatientRecord) -> PatientRecord:
        return visits(
            stream(ADULTS.seed, "visits", record.person.id), record, (), 50, ZONE,
            ADULT_START, ADULTS.as_of, parameters()["encounters"], parameters()["blood_pressure"],
        )  # fmt: skip

    def films(record: PatientRecord) -> tuple[Document, ...]:
        return further_reports(
            record, stream(ADULTS.seed, "reports", record.person.id), ZONE, ADULT_START,
            ADULTS.as_of, 3, parameters()["reports"],
        )  # fmt: skip

    assert seen(with_ward).observations == seen(plain).observations
    assert films(with_ward) == films(plain)


def test_every_ward_document_states_its_facts(admitted: list[Admitted]) -> None:
    """Each summary, referral note and filing note states every medicine and allergy of its
    facts, so that a rewrite (narrate.py) is checked against facts its own text holds."""
    kinds: dict[str, int] = defaultdict(int)
    for x in admitted:
        for d in x.after.documents:
            if kind := re.search(r"-(WARD|WR|WF)-", d.id):
                assert missing_facts(d, d.text) == [], d.id
                kinds[kind[1]] += 1
    assert kinds["WARD"] and kinds["WR"] and kinds["WF"]
