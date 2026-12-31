"""The diabetes clinic's letters to a child's GP, the GP's note filing a thyroxine start, and
their place in the child's record (cohort/diabetes_letters.py)."""

from __future__ import annotations

import copy
import hashlib
import random
from dataclasses import replace
from datetime import date, timedelta
from functools import cache
from zoneinfo import ZoneInfo

import pytest

from synthetichealthdata.cohort import childdata
from synthetichealthdata.cohort.adhd_letters import FILED_EARLY
from synthetichealthdata.cohort.analytes import ANALYTES
from synthetichealthdata.cohort.child_monitoring import ngsp
from synthetichealthdata.cohort.child_results import years_old
from synthetichealthdata.cohort.children import draw_child
from synthetichealthdata.cohort.diabetes_course import DiabetesCourse, Screen, diabetes_course
from synthetichealthdata.cohort.diabetes_letters import diabetes_record
from synthetichealthdata.cohort.growth import Growth
from synthetichealthdata.cohort.model import (
    Clinician,
    Document,
    MedicationEntry,
    PatientRecord,
    Person,
)
from synthetichealthdata.cohort.narrate import SIGNED_BY
from synthetichealthdata.cohort.simulate import draw_cohort
from synthetichealthdata.cohort.spec import CohortSpec
from synthetichealthdata.cohort.workdays import is_working_day

CFG = childdata.diabetes()
CONDITIONS = childdata.conditions()
ZONE = ZoneInfo("Australia/Sydney")
STEADY = Growth(0.0, 0.0, 0.0, "steady", 0.0, 0.0)
START, FAR = date(2000, 1, 1), date(2060, 1, 1)
DIAGNOSED = date(2011, 1, 10)
GP = Clinician("Lee", "Anna", "2345678A", "8003610000000001", "Synthetic Family Practice")
OTHER = Clinician("Wong", "Sam", "3456789B", "8003610000000002", "Synthetic Family Practice")
SEEDS = range(300)


def _person(seed: int) -> Person:
    return Person(
        id=f"SHD{seed:06d}", family="Brown", given="Jack", sex=("female", "male")[seed % 2],
        birth_date=date(2007, 3, 2) + timedelta(days=seed % 1000), ihi=None, medicare=None,
        street="1 High Street", suburb="Newtown", state="NSW", postcode="2042",
    )  # fmt: skip


@cache
def _course(seed: int) -> DiabetesCourse:
    person = _person(seed)
    course = diabetes_course(
        random.Random(seed), person, STEADY, DIAGNOSED, FAR, seed % 3 != 0, "NSW", CFG,
        CONDITIONS["hba1c"], childdata.parameters()["growth"], ZONE,
    )  # fmt: skip
    # These records hold no insulin, so no change to a pump (tests/test_diabetes_pump.py).
    return replace(course, pump_visit=None, pump_filed=None)


def _record(seed: int, start: date = START, as_of: date = FAR) -> PatientRecord:
    base = PatientRecord(_person(seed), GP, "Synthetic Pathology NSW", (), (), None)
    return diabetes_record(
        random.Random(seed), base, _course(seed), start, as_of, ZONE, CFG, CONDITIONS, True,
        (GP, OTHER), 0.7,
    )  # fmt: skip


def _letters(record: PatientRecord) -> list[Document]:
    return [d for d in record.documents if "-DM-" in d.id]


def _printed(key: str, value: float) -> str:
    d = ANALYTES[key].decimals
    return f"{round(value, d):.{d}f}"


def test_letter_states_its_visit() -> None:
    reported = 0
    for seed in SEEDS[:60]:
        course, record = _course(seed), _record(seed)
        letters = _letters(record)
        assert [d.facts["visit"] for d in letters] == [v.n for v in course.visits]
        episodes = {e.id: e for e in record.episodes}
        for letter, v in zip(letters, course.visits, strict=True):
            f = letter.facts
            assert letter.id == f"{record.person.id}-DM-{v.n}"
            assert letter.kind == "specialist_letter" and letter.title == "Diabetes clinic letter"
            assert letter.specialty == course.specialty and letter.recipient == GP
            assert (letter.kind, letter.specialty) in SIGNED_BY  # whom the narrator is told signs
            assert letter.author == course.team and letter.written.date() == v.day
            assert (letter.written.hour, letter.written.minute) == (v.hour, v.minute)
            assert f["route"] == course.route
            assert f["hba1c_ifcc"] == round(v.hba1c) and f["hba1c_ngsp"] == round(ngsp(v.hba1c), 1)
            pct = round(ngsp(v.hba1c), 1)
            assert f"HbA1c {round(v.hba1c)} mmol/mol ({pct:.1f}%)" in letter.text
            assert (f["weight_kg"], f["height_cm"]) == (v.weight, v.height)
            assert f["next_visit"] == (v.next_day.isoformat() if v.next_day else None)
            assert [s["test"] for s in f["screen"]] == [s.test for s in v.screen]
            for s in v.screen:
                for key, value in s.values.items():
                    assert _printed(key, value) in letter.text
            assert ("eyes" in [s.test for s in v.screen]) == (f["eyes"] is not None)
            assert "Blood pressure normal for age." in letter.text
            # Not "today": a laboratory's bloods were collected days before the visit.
            assert ("Screening:" in letter.text) == bool(v.screen)
            assert "Screening today" not in letter.text
            assert [set(s["flags"]) for s in f["screen"]] == [set(s.values) for s in v.screen]
            if v.collected is None:
                assert f["measured"] == "point of care"
                continue
            assert f["measured"] == f"{record.person.id}-H{v.n:03d}"
            # Each screen value's flag is the report's, at the age at collection.
            flags = {k: x for s in f["screen"] for k, x in s["flags"].items()}
            for r in (r for p in episodes[f["measured"]].panels for r in p.results):
                reported += 1
                assert f"{r.value:.{ANALYTES[r.analyte].decimals}f}" in letter.text
                assert flags.get(r.analyte, r.flag) == r.flag
    assert reported > 200


def test_first_letter_states_the_screen_at_diagnosis() -> None:
    stated = 0
    for seed in SEEDS[:80]:
        course = _course(seed)
        for letter in _letters(_record(seed)):
            first = letter.facts["visit"] == 1 and course.at_diagnosis
            assert ("At diagnosis in hospital" in letter.text) == bool(first)
            assert bool(letter.facts["at_diagnosis"]) == bool(first)
            if first:
                stated += 1
                assert [s["test"] for s in letter.facts["at_diagnosis"]] == ["tft", "coeliac"]
                for s in course.at_diagnosis:
                    for key, value in s.values.items():
                        assert _printed(key, value) in letter.text
        # Where the first letter is before the history's start, nothing states the screen.
        late = _record(seed, start=course.visits[1].day + timedelta(days=1))
        assert not any("At diagnosis in hospital" in d.text for d in late.documents)
    assert stated > 50


def test_screen_at_diagnosis_flagged_at_the_age_at_diagnosis() -> None:
    """A TSH of 6.3 taken the day before the 5th birthday is inside that age's interval
    (0.8 to 6.6), though above the interval at 5 (0.8 to 6.0), the age of the first letter."""
    born = DIAGNOSED.replace(year=DIAGNOSED.year - 5) + timedelta(days=1)
    person = replace(_person(1), birth_date=born)
    course = diabetes_course(
        random.Random(1), person, STEADY, DIAGNOSED, FAR, True, "NSW", CFG,
        CONDITIONS["hba1c"], childdata.parameters()["growth"], ZONE,
    )  # fmt: skip
    well = (
        Screen("tft", {"tsh": 6.3, "ft4": 15.0}, False, False),
        Screen("coeliac", {"ttg_iga": 1.0, "iga": 1.0}, False, False),
    )
    course = replace(course, at_diagnosis=well)
    base = PatientRecord(person, GP, "Synthetic Pathology NSW", (), (), None)
    record = diabetes_record(
        random.Random(1), base, course, START, FAR, ZONE, CFG, CONDITIONS, True, (GP, OTHER), 0.7
    )
    first = next(d for d in _letters(record) if d.facts["visit"] == 1)
    assert first.facts["at_diagnosis"][0]["flags"]["tsh"] == "N"


def _insulin(key: str) -> MedicationEntry:
    m = CONDITIONS["medicines"][key]
    return MedicationEntry(
        m["drug"], "insulin", (), DIAGNOSED, form=m["form"], directions=m["directions"]
    )


@pytest.mark.parametrize(
    ("keys", "regimen", "says"),
    [
        (("insulin_pump",), "pump", "uses an insulin pump."),
        (
            ("insulin_glargine", "insulin_aspart"),
            "injections",
            "is on insulin glargine, with insulin aspart at meals.",
        ),
    ],
)
def test_insulin_regimen_stated(keys: tuple[str, ...], regimen: str, says: str) -> None:
    medications = tuple(_insulin(k) for k in keys)
    base = PatientRecord(_person(4), GP, "Synthetic Pathology NSW", (), medications, None)
    record = diabetes_record(
        random.Random(4), base, _course(4), START, FAR, ZONE, CFG, CONDITIONS, True,
        (GP, OTHER), 0.7,
    )  # fmt: skip
    letters = _letters(record)
    assert letters
    for letter in letters:
        assert letter.facts["regimen"] == regimen and says in letter.text


def test_last_letter_hands_over_to_adult_services() -> None:
    """The last visit before 18 has no next review: a raised ACR or LDL is for the adult
    service, and care passes to it."""
    raised = 0
    for seed in SEEDS[:120]:
        last = _letters(_record(seed))[-1]
        v = _course(seed).visits[-1]
        assert v.next_day is None and last.facts["next_visit"] is None
        assert "care passes to adult services at 18" in last.text
        assert "Next review on" not in last.text and "at the next visit" not in last.text
        if any(s.abnormal and s.test in ("acr", "lipids") for s in v.screen):
            raised += 1
            assert "by the adult diabetes service" in last.text
    assert raised > 3


def test_the_letter_judges_by_ispad_and_the_flag_is_the_laboratorys() -> None:
    """The two may disagree on an ACR or an LDL, and that is intended (the maintainer,
    2026-12-16, #90): the clinic acts on ISPAD's cut-off, the report flags by age and sex."""
    unflagged = {"uacr": 0, "ldl": 0}
    for seed in SEEDS:
        for letter in _letters(_record(seed)):
            assert "raised ldl" not in letter.text.lower()
            for s in letter.facts["screen"]:
                if s["test"] == "acr":
                    assert s["abnormal"] == (s["values"]["uacr"] >= 3)
                for key in unflagged.keys() & s["values"].keys():
                    unflagged[key] += s["abnormal"] and s["flags"][key] == "N"
    assert all(unflagged.values()), unflagged


def test_abnormal_wording() -> None:
    seen = {"tft": 0, "coeliac": 0, "acr": 0, "ldl": 0, "iga": 0}
    for seed in SEEDS:
        course, record = _course(seed), _record(seed)
        assert [c for c in record.conditions] == []
        for letter, v in zip(_letters(record), course.visits, strict=True):
            text = letter.text.lower()
            for word in ("statin", "ace inhibitor", "ramipril", "enalapril", "perindopril"):
                assert word not in text
            screen = {s.test: s for s in v.screen}
            if v.n == 1:
                screen = {s.test: s for s in course.at_diagnosis} | screen
            if v.starts_thyroxine:
                seen["tft"] += 1
                assert letter.facts["thyroxine"] and "start levothyroxine" in text
            else:
                assert letter.facts["thyroxine"] is None and "start levothyroxine" not in text
            positive = "coeliac" in screen and screen["coeliac"].abnormal
            seen["coeliac"] += positive
            assert ("referred for gastroscopy" in text) == positive
            for test, key in (("acr", "uacr"), ("lipids", "ldl")):
                raised = test in screen and screen[test].abnormal
                seen["acr" if test == "acr" else "ldl"] += raised
                if raised:
                    assert "to be repeated" in text
                    # Never "over 2.6" or "above 3.0" beside a value printed at the threshold.
                    assert f"over {_printed(key, screen[test].values[key])}" not in text
            iga = screen.get("coeliac")
            if iga and ANALYTES["iga"].flag(round(iga.values["iga"], 2), "male") == "L":
                seen["iga"] += 1
                assert "does not exclude coeliac disease" in text
            else:
                assert "does not exclude coeliac disease" not in text
    assert all(seen[k] > 3 for k in ("tft", "coeliac", "acr", "ldl")), seen


def test_iga_deficiency_is_stated() -> None:
    """IgA deficiency is rare (0.5%): find the first child with it among more courses."""
    seed = next(
        s for s in range(5000)
        if any(c.test == "coeliac" and c.values["iga"] < 0.07 for c in _course(s).at_diagnosis)
    )  # fmt: skip
    (letter,) = [d for d in _letters(_record(seed)) if d.facts["visit"] == 1]
    assert "total IgA" in letter.text and "does not exclude coeliac disease" in letter.text
    assert "referred for gastroscopy" not in letter.text.lower()


def test_thyroxine_filed() -> None:
    found = 0
    for seed in SEEDS:
        course = _course(seed)
        starts = [v for v in course.visits if v.starts_thyroxine]
        record = _record(seed)
        thyroxine = [m for m in record.medications if m.drug == "levothyroxine"]
        notes = [d for d in record.documents if "-DMF-" in d.id]
        if not starts:
            assert thyroxine == [] and notes == []
            continue
        found += 1
        (visit,) = starts
        (entry,) = thyroxine
        (note,) = notes
        letter = next(d for d in _letters(record) if d.facts["visit"] == visit.n)
        filed = entry.started
        lo, hi = CFG["thyroxine"]["filed_days"]
        assert is_working_day(filed) and lo <= (filed - visit.day).days <= hi + 4
        age = years_old(record.person.birth_date, visit.day)
        young = age < CFG["thyroxine"]["from_age"]
        assert (entry.strength, entry.directions) == (
            ("25 microgram", "half a 50 microgram tablet in the morning") if young else
            ("50 microgram", "1 tablet in the morning")
        )  # fmt: skip
        assert entry.drugref is not None and entry.concepts
        assert letter.facts["thyroxine"] == entry.line and entry.stopped is None
        assert note.id == f"{record.person.id}-DMF-{visit.n}" and note.kind == "progress_note"
        assert note.facts["letter"] == letter.id and note.written.date() == filed
        assert note.written.time() == FILED_EARLY and note.author in (GP, OTHER)
        assert f"Started {entry.line}, as advised." in note.text
        # A start before the history's start: on the list, with no note and no letter.
        later = _record(seed, start=filed + timedelta(days=1))
        assert [m.started for m in later.medications if m.drug == "levothyroxine"] == [filed]
        assert not any("-DMF-" in d.id for d in later.documents)
        # Filed on or after the as-of date: the letter, but neither the entry nor the note.
        early = _record(seed, as_of=filed)
        assert any(d.facts.get("visit") == visit.n for d in _letters(early))
        assert not early.medications and not any("-DMF-" in d.id for d in early.documents)
    assert found > 3


def test_a_later_hospital_summary_lists_the_thyroxine(monkeypatch: pytest.MonkeyPatch) -> None:
    """The department's and the ward's summaries list the child's usual medicines on the day:
    one written after a thyroxine start was filed lists levothyroxine. Type 1 diabetes and
    hypothyroidism are raised so that such children are drawn."""
    conditions, cfg = copy.deepcopy(CONDITIONS), copy.deepcopy(CFG)
    onset = conditions["conditions"]["type_1_diabetes"]["onset"]
    conditions["conditions"]["type_1_diabetes"]["onset"] = [[a, p * 200] for a, p in onset]
    cfg["abnormal"]["thyroid"]["per_year"] = 0.5
    monkeypatch.setattr(childdata, "conditions", lambda: conditions)
    monkeypatch.setattr(childdata, "diabetes", lambda: cfg)
    found = 0
    for index in range(1, 60):
        record = draw_child(CohortSpec(seed=5, patients=1, child_share=1.0), index)
        # A filing note may file a change to a pump alone: its `medicine` is then None.
        filed = [d.written for d in record.documents if "-DMF-" in d.id and d.facts["medicine"]]
        for d in record.documents:
            if filed and d.kind == "discharge_summary" and d.written > filed[0]:
                found += 1
                assert "levothyroxine" in d.text, d.id
    assert found


def test_nothing_before_start_or_after_as_of() -> None:
    for seed in SEEDS[:60]:
        days = [v.day for v in _course(seed).visits]
        start, as_of = days[len(days) // 4], days[len(days) // 2]
        record = _record(seed, start, as_of)
        assert record.documents
        # A letter before the start is in the record only where it starts thyroxine and the GP
        # files it on or after the start (4b's rule).
        filed = {d.facts["letter"] for d in record.documents if "-DMF-" in d.id}
        for d in record.documents:
            assert start <= d.written.date() or d.id in filed
            assert d.written.date() < as_of
        for e in record.episodes:
            assert start <= e.collected.date() and e.issued.date() < as_of
        for m in record.medications:
            assert m.started < as_of
        # A letter's laboratory report is in the record unless it was collected before the start.
        ids = {e.id for e in record.episodes}
        visits = _course(seed).visits
        for letter, v in ((d, visits[d.facts["visit"] - 1]) for d in _letters(record)):
            if v.collected is None:
                assert letter.facts["measured"] == "point of care"
            else:
                assert (letter.facts["measured"] in ids) == (v.collected.date() >= start)
        # The same course with a later as-of date keeps every earlier document as it was.
        whole = _record(seed, start)
        texts = {(d.id, d.text) for d in whole.documents}
        assert {(d.id, d.text) for d in record.documents} <= texts


def test_letters_straddling_the_start() -> None:
    """Blood collected before the history's start, the visit (and any filing) on or after it:
    the letter and the filing note are in the record, the report from before the start is not."""
    plain = thyroxine = 0
    for seed in SEEDS:
        for v in _course(seed).visits:
            if v.collected is None or (plain >= 20 and not v.starts_thyroxine):
                continue
            start = v.collected.date() + timedelta(days=1)
            record = _record(seed, start=start)
            (letter,) = [d for d in _letters(record) if d.facts["visit"] == v.n]
            assert letter.facts["measured"] == f"{record.person.id}-H{v.n:03d}"
            assert letter.facts["measured"] not in {e.id for e in record.episodes}
            if v.starts_thyroxine:
                thyroxine += 1
                (note,) = [d for d in record.documents if "-DMF-" in d.id]
                (entry,) = [m for m in record.medications if m.drug == "levothyroxine"]
                assert note.facts["letter"] == letter.id and entry.started == note.written.date()
            else:
                plain += 1
    assert plain == 20 and thyroxine > 0


# repr(draw_child(CohortSpec(seed=5, patients=1, child_share=1.0), 1)), a child without type 1
# diabetes, before the diabetes clinic's letters were added (2026-12-09), and so before the
# record's `kept_free` (2026-12-16), `risk_factors` (2026-12-25, empty for a child) and
# `irregular_from` (2026-12-30, None for a child), which the test leaves out of the repr.
FROZEN = "1ddd31de718914f0976bb7741cf7221b5ba89b717f8c591bce28513b8d5347cd"


def test_child_without_diabetes_unchanged() -> None:
    record = draw_child(CohortSpec(seed=5, patients=1, child_share=1.0), 1)
    assert not any(c.concept == "type_1_diabetes" for c in record.conditions)
    assert record.kept_free == frozenset()
    text = repr(record)
    for later in (", kept_free=frozenset()", ", risk_factors=()", ", irregular_from=None"):
        text = text.replace(later, "")
    assert hashlib.sha256(text.encode()).hexdigest() == FROZEN


def test_only_a_child_with_type_1_diabetes_has_its_documents() -> None:
    """Moved from test_child_monitoring.py: an HbA1c, a clinic letter and a thyroxine note
    belong only to a child with type 1 diabetes, from its diagnosis."""
    spec = CohortSpec(seed=21, patients=3000, child_share=1.0)
    letters = reports = 0
    for r in draw_cohort(spec):
        hba1c = [e for e in r.episodes if e.panels[0].code == "HBA1C"]
        mine = [d for d in r.documents if "-DM-" in d.id or "-DMF-" in d.id]
        diabetes = [c for c in r.conditions if c.concept == "type_1_diabetes"]
        assert not (hba1c or mine) or diabetes
        for e in hba1c:
            reports += 1
            assert diabetes[0].onset <= e.collected.date() < spec.as_of
            assert e.id.startswith(f"{r.person.id}-H")
        letters += len(mine)
        assert len({e.id for e in r.episodes}) == len(r.episodes)
        assert len({d.id for d in r.documents}) == len(r.documents)
    assert reports > 3 and letters > 3
