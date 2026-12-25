"""Adult smoking (docs/superpowers/specs/2026-12-25-adult-risk-factors-design.md, step S1): who
smokes, given their age, sex, conditions and community; what the practice has on record; and
what the review note says of it; and the advice and medicines to stop, which not every smoker
gets (the maintainer, 2026-12-25)."""

import json
import random
import sqlite3
from collections import Counter
from dataclasses import replace
from datetime import timedelta

import pytest

from synthetichealthdata.cohort import remote, risk_factors
from synthetichealthdata.cohort.export import context_of, parameter_provenance, write_cohort
from synthetichealthdata.cohort.model import MedicationEntry
from synthetichealthdata.cohort.narrate import missing_facts
from synthetichealthdata.cohort.people import _draw_self
from synthetichealthdata.cohort.simulate import draw_cohort, draw_patient
from synthetichealthdata.cohort.spec import CohortSpec, parameters, remote_parameters, stream

STATUSES = ("current", "former", "never")


def _drawn(spec: CohortSpec, count: int) -> list[tuple[int, str, dict[str, bool], bool, str]]:
    """(age, sex, conditions, has the rates of a remote community, smoking) of adults."""
    out = []
    for i in range(1, count + 1):
        _, age, sex, has, _ = _draw_self(spec, i)
        own = remote.rates(spec, i)
        rng = stream(spec.seed, "risk factors", i)
        out.append((age, sex, has, own is not None, risk_factors.smoking(rng, age, sex, has, own)))
    return out


@pytest.fixture(scope="module")
def population():  # type: ignore[no-untyped-def]
    """Adults as they come, not chosen for a chronic condition."""
    return _drawn(CohortSpec(seed=8, patients=24000, chronic_share=0.0), 24000)


@pytest.fixture(scope="module")
def cohort():  # type: ignore[no-untyped-def]
    spec = CohortSpec(seed=12, patients=500)
    return spec, draw_cohort(spec)


def _shares(statuses) -> dict[str, float]:  # type: ignore[no-untyped-def]
    n = Counter(statuses)
    return {s: n[s] / sum(n.values()) for s in STATUSES}


def test_smoking_follows_age_as_in_general_practice(population) -> None:  # type: ignore[no-untyped-def]
    cfg = parameters()["risk_factors"]["smoking"]
    for i, low in enumerate(cfg["ages"]):
        high = (*cfg["ages"], 200)[i + 1]
        found = _shares(s for age, _, _, _, s in population if low <= age < high)
        for status in STATUSES:
            assert found[status] == pytest.approx(cfg[status][i], abs=0.03), (low, status)


def test_men_smoke_and_have_smoked_more_often(population) -> None:  # type: ignore[no-untyped-def]
    men = _shares(s for _, sex, _, _, s in population if sex == "male")
    women = _shares(s for _, sex, _, _, s in population if sex == "female")
    cfg = parameters()["risk_factors"]["smoking"]["by_sex"]
    for status in STATUSES:
        published = cfg["male"][status] / cfg["female"][status]
        assert men[status] / women[status] == pytest.approx(published, rel=0.15), status


def test_most_people_with_copd_have_smoked(population) -> None:  # type: ignore[no-untyped-def]
    older = [(has, s) for age, _, has, _, s in population if age >= 45]
    with_it = _shares(s for has, s in older if has["copd"])
    without = _shares(s for has, s in older if not has["copd"])
    assert with_it["never"] < 0.25 < 0.5 < without["never"]
    assert with_it["current"] > 2 * without["current"]


def test_a_remote_community_has_its_own_smoking() -> None:
    people = _drawn(CohortSpec(seed=8, patients=6000, remote="Maningrida"), 6000)
    cfg = remote_parameters()["risk_factors"]["smoking"]
    for i, low in enumerate(cfg["ages"]):
        high = (*cfg["ages"], 200)[i + 1]
        found = _shares(s for age, _, _, own, s in people if own and low <= age < high)
        total = sum(cfg[s][i] for s in STATUSES)
        for status in STATUSES:
            assert found[status] == pytest.approx(cfg[status][i] / total, abs=0.05), (low, status)
    others = _shares(s for *_, own, s in people if not own)
    assert others["current"] < 0.25  # the national figures


def test_what_is_on_record_is_one_status_from_a_visit_in_person(cohort) -> None:  # type: ignore[no-untyped-def]
    spec, records = cohort
    adults = [r for r in records if r.person.age_on(spec.as_of) >= 18]
    recorded = [r for r in adults if r.risk_factors]
    # MedicineInsight: 86% to 92% by age of people who attend regularly.
    assert 0.84 < len(recorded) / len(adults) < 0.95
    for r in recorded:
        (entry,) = r.risk_factors
        assert entry.kind == "smoking" and entry.status in STATUSES
        visit = next(v for v in r.encounters if v.id == entry.encounter_id)
        assert visit.when == entry.recorded and visit.mode == "in_person"
        assert r.person.age_on(visit.when.date()) >= 18
    assert not any(r.risk_factors for r in records if r.person.age_on(spec.as_of) < 18)


def _course(record):  # type: ignore[no-untyped-def]
    """The patient's medicine to stop smoking, if any: at most one course in the history."""
    found = [m for m in record.medications if m.drug_class == "smoking_cessation"]
    assert len(found) <= 1
    return found[0] if found else None


def _review(record):  # type: ignore[no-untyped-def]
    return next((d for d in record.documents if d.id.endswith("-NOTE-1")), None)


def test_the_review_says_what_was_on_record_that_day(cohort) -> None:  # type: ignore[no-untyped-def]
    spec, records = cohort
    words = {"current": "current smoker", "former": "ex-smoker", "never": "never smoked"}
    seen: Counter[str] = Counter()
    for r in records:
        note = _review(r)
        if note is None or r.person.age_on(spec.as_of) < 18:
            continue
        lines = [x for x in note.text.splitlines() if "Smoking" in x]
        entry = next((x for x in r.risk_factors if x.recorded <= note.written), None)
        if entry is None:
            assert lines == ["Smoking: not recorded."]
            assert note.facts["smoking"] == "not recorded"
            seen["none"] += 1
            continue
        assert note.written - entry.recorded <= timedelta(days=731)
        stated = f"{words[entry.status]} (recorded {entry.recorded:%d/%m/%Y})"
        assert lines[0] == f"Smoking: {stated}." and note.facts["smoking"] == stated
        planned = [x for x in note.facts["plan"] if x.startswith("Smoking:")]
        assert lines[1:] == [f" - {x}" for x in planned] and len(planned) <= 1
        course = _course(r)
        if course and course.active_on(note.written.date()):
            what = "nicotine patches" if course.drug == "nicotine" else course.drug
            assert planned == [f"Smoking: on {what} to stop; continue."]
        elif planned:
            assert planned == ["Smoking: advised to stop, Quitline offered."]
            assert entry.status == "current"
        seen[entry.status] += 1
    assert min(seen[k] for k in ("none", *STATUSES)) > 5


@pytest.fixture(scope="module")
def smokers():  # type: ignore[no-untyped-def]
    """Smoker by smoker, the course each would be given: ordinary patients, then those of a
    remote community."""
    spec = CohortSpec(seed=4, patients=40)
    start, end = spec.as_of - timedelta(days=1096), spec.as_of
    one = next(r for r in draw_cohort(spec) if r.person.age_on(start) >= 30)
    bare = replace(one, medications=())

    def given(own, record=bare, egfr=80.0):  # type: ignore[no-untyped-def]
        return [
            _course(risk_factors.with_course(random.Random(n), record, "current", own, egfr,
                                             start, end))
            for n in range(4000)
        ]  # fmt: skip

    return start, end, bare, given


def test_some_smokers_take_a_medicine_to_stop(smokers) -> None:  # type: ignore[no-untyped-def]
    start, end, _, given = smokers
    for own, cfg in ((None, parameters()), ({}, remote_parameters())):
        found = given(own)
        courses = [m for m in found if m]
        quitting = cfg["risk_factors"]["quitting"]
        expected = 1 - (1 - quitting["a_year"]) ** 3
        assert len(courses) / len(found) == pytest.approx(expected, abs=0.025)
        drugs = Counter(m.drug for m in courses)
        for drug, share in quitting["shares"].items():
            assert drugs[drug] / len(courses) == pytest.approx(share, abs=0.05), drug
        for m in courses:
            assert start <= m.started < end and m.pbs_code and m.directions
            if m.stopped is None:
                assert (end - m.started).days < 90
            else:
                assert m.stopped <= end and m.reason_stopped in (
                    "course completed", "course not completed")  # fmt: skip
    # Most people who start varenicline do not go past the starter pack (Gobarani et al. 2022).
    ended = [m for m in given(None) if m and m.drug == "varenicline" and m.stopped]
    early = sum(m.reason_stopped == "course not completed" for m in ended) / len(ended)
    assert early == pytest.approx(0.60, abs=0.08)


def test_nobody_else_takes_one(smokers) -> None:  # type: ignore[no-untyped-def]
    start, end, bare, _ = smokers
    for status in ("former", "never"):
        for n in range(50):
            rng = random.Random(n)
            assert risk_factors.with_course(rng, bare, status, None, 80.0, start, end) == bare


def test_a_medicine_that_does_not_suit_gives_way_to_patches(smokers) -> None:  # type: ignore[no-untyped-def]
    _, end, bare, given = smokers
    # Both tablets below an eGFR of 30, bupropion beside another antidepressant.
    assert {m.drug for m in given(None, egfr=22.0) if m} == {"nicotine"}
    sertraline = MedicationEntry("sertraline", "antidepressant", ("antidepressant",), end)
    beside = replace(bare, medications=(sertraline,))
    assert {m.drug for m in given(None, beside) if m} == {"nicotine", "varenicline"}


def test_insulin_started_on_advice_rules_out_bupropion_too() -> None:
    """The course is drawn before a specialist's advice is played: SHD001214 was given
    bupropion in 2026, on insulin since an endocrinologist's letter of 2024."""
    spec = CohortSpec(seed=102, patients=2500, child_share=0.0, remote="Maningrida")
    record, _ = draw_patient(spec, 1214)
    course = _course(record)
    assert course is not None and course.drug == "nicotine"
    insulin = next(m for m in record.medications if m.drug_class == "insulin")
    assert insulin.active_on(course.started)
    assert [m.line for m in record.medications if m.drug_class == "smoking_cessation"] == [
        course.line
    ]


def test_a_medicine_started_on_advice_changes_no_course_from_before_it(smokers) -> None:  # type: ignore[no-untyped-def]
    """An earlier course of bupropion stands, one running that day stops, a later one is drawn
    again; and a medicine that bupropion may be taken beside changes nothing."""
    start, _, bare, _ = smokers
    first = start + timedelta(days=100)
    bupropion = MedicationEntry(
        "bupropion", "smoking_cessation", ("smoking_cessation",), first,
        stopped=first + timedelta(days=63), reason_stopped="course completed",
    )  # fmt: skip

    def after(days: int, drug_class: str = "insulin"):  # type: ignore[no-untyped-def]
        new = MedicationEntry("a new one", drug_class, (drug_class,), first + timedelta(days=days))
        record = replace(bare, medications=(bupropion, new))
        return new, risk_factors.beside_advised(record, new, lambda r: r)

    assert _course(after(63)[1]) == bupropion
    new, running = after(20)
    assert _course(running) == replace(
        bupropion, stopped=new.started, reason_stopped="course not completed"
    )
    assert _course(after(0)[1]) is None  # taken out, for `redrawn` to draw again
    assert _course(after(-50)[1]) is None
    assert _course(after(20, "statin")[1]) == bupropion


def test_whoever_takes_one_is_on_record_as_a_smoker(cohort) -> None:  # type: ignore[no-untyped-def]
    _, records = cohort
    taking = [r for r in records if _course(r)]
    assert len(taking) >= 5
    for r in taking:
        assert [x.status for x in r.risk_factors] == ["current"]
        note = _review(r)
        assert note is None or "current smoker" in note.facts["smoking"]


def test_not_every_review_records_advice_to_stop() -> None:
    """Drawn, as about half of Australian smokers say they are usually told."""
    for own, cfg in ((None, parameters()), ({}, remote_parameters())):
        told = sum(risk_factors.advised(random.Random(n), own) for n in range(4000)) / 4000
        assert told == pytest.approx(cfg["risk_factors"]["quitting"]["advised"], abs=0.03)


def test_a_course_is_in_the_note_s_medicines(cohort) -> None:  # type: ignore[no-untyped-def]
    """It is added before the documents are written, so every list of the time has it."""
    _, records = cohort
    checked = 0
    for r in records:
        course = _course(r)
        for d in r.documents if course else ():
            if d.id.endswith("-NOTE-1") or d.kind == "specialist_letter":
                assert (course.line in d.text) == course.active_on(d.written.date()), d.id
                checked += 1
    assert checked


def test_a_status_the_practice_lacks_is_in_no_file(cohort, tmp_path) -> None:  # type: ignore[no-untyped-def]
    spec, records = cohort
    write_cohort(records, spec, tmp_path)
    db = sqlite3.connect(tmp_path / "cohort.sqlite")
    rows = db.execute(
        "SELECT patient_id, n, recorded, kind, status, encounter_id FROM risk_factor"
    ).fetchall()
    assert sorted(rows) == sorted(
        (r.person.id, n, x.recorded.isoformat(), x.kind, x.status, x.encounter_id)
        for r in records
        for n, x in enumerate(r.risk_factors, 1)
    )
    contexts = [json.loads(x) for x in (tmp_path / "context.jsonl").read_text().splitlines()]
    assert sum(len(c["risk_factors"]) for c in contexts) == len(rows) > 300
    unknown = next(r for r in records if not r.risk_factors)
    assert "smoking" not in json.dumps(context_of(unknown))


def test_the_database_refuses_a_status_of_the_other_kind(cohort, tmp_path) -> None:  # type: ignore[no-untyped-def]
    spec, records = cohort
    write_cohort(records[:20], spec, tmp_path)
    db = sqlite3.connect(tmp_path / "cohort.sqlite")
    one = db.execute("SELECT id, patient_id, occurred FROM encounter LIMIT 1").fetchone()
    insert = "INSERT INTO risk_factor VALUES (?, 9, ?, ?, ?, ?)"
    with pytest.raises(sqlite3.IntegrityError):
        db.execute(insert, (one[1], one[2], "smoking", "above_guideline", one[0]))
    # Alcohol has a place in the table before it is drawn (step S3).
    db.execute(insert, (one[1], one[2], "alcohol", "above_guideline", one[0]))
    db.close()


def test_the_manifest_says_where_smoking_comes_from() -> None:
    assert "MedicineInsight" in parameter_provenance()["smoking"]
    assert "Health Performance Framework" in parameter_provenance("Maningrida")["smoking"]


def test_a_rewrite_may_not_drop_or_change_the_smoking_status(cohort) -> None:  # type: ignore[no-untyped-def]
    _, records = cohort
    note = next(
        n for r in records if (n := _review(r)) and "ex-smoker" in n.facts.get("smoking", "")
    )
    assert missing_facts(note, note.text) == []
    changed = note.text.replace("ex-smoker", "smoker")
    assert "smoking status dropped: ex-smoker" in missing_facts(note, changed)


def test_the_draws_do_not_depend_on_what_is_found() -> None:
    """One draw for the status, whoever the patient is, so a later step can add its own."""
    for has in ({}, {"copd": True}):
        rng = random.Random(3)
        risk_factors.smoking(rng, 60, "male", has, None)
        other = random.Random(3)
        other.random()
        assert rng.random() == other.random()
