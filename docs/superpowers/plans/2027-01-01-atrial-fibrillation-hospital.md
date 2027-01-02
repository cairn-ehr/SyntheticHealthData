# Atrial fibrillation found by a hospital (step F2) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or
superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A new atrial fibrillation (AF) is found by the GP, by an emergency department, by an admission for it or
during another admission, at the shares ruled for city practices and the others, each with its summary and the GP's
visit after it.

**Architecture:** `fibrillation_course.begins` says by whom as well as when. `fibrillation_stay.py` (new) puts the
hospital's visit or stay on the record before any course is played and says what the hospital did; F1's `played` then
goes on from the GP's visit after it. `fibrillation_summaries.py` (new) writes what the hospital sends and
`fibrillation_after.py` (new) the GP's notes. The routes are built and tested on forced patients first; the cohort
changes only when `begins` is switched over (Task 7).

**Tech Stack:** Python 3.11+, tomllib, pytest, uv.

**Spec:** `docs/superpowers/specs/2027-01-01-atrial-fibrillation-hospital-design.md` ("the design", approved
2027-01-01). Its example documents 1 to 7 are the wording to follow; its table "The visit or stay" has the values. F1's
design and plan are `2026-12-28-adult-onset-atrial-fibrillation-design.md` and
`2026-12-29-adult-onset-atrial-fibrillation-f1.md`.

## Global Constraints

- Gates before every commit: `uv run ruff check && uv run ruff format --check && uv run mypy && uv run pytest -q`, with
  `set -o pipefail` and the exit code read. Before this plan: 1,615 passed.
- uv only; tests never touch the network; code files under 500 lines; an inline explanation a junior can follow.
- Every figure in `cohort.toml` cites its source or is marked a judgement (the design and the research note have them),
  and none is changed to pass a test.
- Everything is synthetic; every fact of a document comes from the record or its course; no priority band.
- The same seed gives the same cohort. **A patient without AF is byte-identical to `main`.** Until Task 7 so is every
  other, but for the pulses of Task 0.
- Nothing shows the AF before the hospital's day: no irregular pulse, no medicine of the course, no problem-list line.
- Patients under 65 on the day have no hospital route; their onset stays before the history.
- Not here: cardioversion, a TOE, a cardiologist's letter, paroxysmal AF, amiodarone, digoxin loading; heart attack,
  stroke, operation or sepsis as the other admission.
- `cohort.sqlite` keeps format 11: no column changes.
- **Nothing merges before the remoteness column exists** (Task 8; the ABS site is offline until 9 am AEDT on
  4 January 2027). Branch `atrial-fibrillation-f2` from `main`, its PR a draft until then. Stage files by name.

## Review Focus

- **The record ends, or the patient dies, during the stay or soon after it:** a stay that is not over leaves no trace
  and no AF; one that is over has its whole summary with results, also when it is found on the last Sunday of a
  history. Tasks 2 and 3.
- **An own admission that is in the way:** before the 65th birthday, overlapping, or 60 days before: no two stays
  overlap or crowd, and nobody is found under 65. Task 2.
- **An acute kidney injury between the hospital's find and the GP's decision:** the decision waits for a kidney test 28
  days after that discharge. Task 3.
- **Dialysis, or an eGFR that allows no direct anticoagulant, in hospital:** warfarin starts and its INR collections
  follow from the discharge. Task 3.
- **Identity noise and both message profiles:** an emergency visit makes the patient known to the hospital from that
  day, nobody is admitted for AF unidentified, and the feed is written with the new summaries. Tasks 2 and 6.

## Calls of this plan (to correct)

The design leaves these to the builder. They go to the design's "As built: F2" in Task 9.

1. **The hospital's tests are what the patient's laboratory would have measured that day.** They are kept with the
   course, and only the summary and the GP's note state them.
2. **For another admission the day drawn is the day of admission**, and the AF is found 0 to 2 days later.
3. **A stay that is not over when the record ends is left out**, and the AF is not known yet.
4. **A GP sends a patient in on a working day:** a drawn Sunday or public holiday moves to the next one (Saturdays
   count as working days here, `workdays.py`).
5. **A beta blocker that a stay for heart failure starts is the medicine for the rate:** no digoxin is added beside it.
6. **An admission the record already has counts only if the patient was 65 by then**; otherwise the course brings a
   pneumonia.
7. **Nobody arrives unidentified for an admission for AF:** they come with a symptom they describe.
8. Turned down by the maintainer (2027-01-02): no note over 110. "A pulse can definitely exceed 110 in treated and rate
   controlled AF - just less probable than when not treated." Task 0 is in its place.
9. **The 28 days also hold where the kidney injury comes after the hospital's find** and before the GP's decision.
10. **At an acute kidney injury or heart failure the hospital adds no blood results:** that summary has its own.
11. **Requests that come with an AF named among the diagnoses are always under "Follow-up"**; `buried_share` applies to
    the request of an admission for AF, as the design has it.
12. **The NSAID that the GP stops** has a reason of its own on the record: "not taken beside an anticoagulant".
13. **How long the symptom has lasted** is one of "a few days", "a week" and "two weeks", at equal chances.

## Files

| File | What it holds |
|---|---|
| `cohort/fibrillation_decision.py` (new) | what is asked for and decided: moved out of `fibrillation_course.py` (408 lines) |
| `cohort/fibrillation_stay.py` (new) | the draws of a hospital route, the stay on the record, what the hospital did, the day of the GP's visit |
| `cohort/fibrillation_summaries.py` (new) | the emergency summary, the summary of an admission for AF, what is added to another's |
| `cohort/fibrillation_after.py` (new) | the GP's note that sends a patient in, and of the visit after the hospital |
| `cohort/remoteness.py` (new) | postcode to remoteness area, from the ABS file (Task 8) |
| `cohort/fibrillation.py`, `fibrillation_course.py`, `fibrillation_notes.py` | dataclasses; `begins` and `played`; which documents |
| `cohort/record_past.py`, `sending.py`, `documents.py`, `discharge.py`, `simulate.py`, `practice.py`, `remote.py`, `narrate.py` | the joints, a few lines each |
| `tests/test_fibrillation_stay.py`, `test_fibrillation_hospital.py`, `test_fibrillation_summaries.py`, `test_remoteness.py` (new) | stays; course; documents; the column |

---

### Task 0: A pulse that varies as it does in practice (added 2027-01-02)

**Files:** Modify `fibrillation.py` (`pulse`). Test: `tests/test_fibrillation_notes.py`, `tests/test_fibrillation_rare.py`.

- [ ] A later pulse varies by the whole of the usual draw (standard deviation 9), not a third of it: within one patient
  it was 9.7 between visits in ORBIT-AF (<https://doi.org/10.1161/JAHA.115.002031>). So a treated pulse is at 110 or
  over now and then. Only the pulses of patients whose AF the GP found in the history change.

### Task 1: The decision in a module of its own

**Files:** Create `cohort/fibrillation_decision.py`. Modify `fibrillation_course.py:65-71, 280-357`,
`fibrillation_notes.py:27`. Test: `tests/test_fibrillation_rare.py:216`, `tests/test_fibrillation_notes.py:20`.

**Interfaces:**
- Produces, in `fibrillation_decision.py`: `TESTS`, `BEFORE_AN_ANTICOAGULANT`, `STOPS`, `owed` as it is,
  `prescribed` (today `_prescribed`, same parameters), and

```python
def read(record: PatientRecord, episodes: tuple[Episode, ...], day: date) -> dict[str, Result]: ...
def decided(
    record: PatientRecord, course: Course, results: Mapping[str, Result], day: date,
    for_pressure: random.Random, strength: float, coded: float,
) -> Course: ...
```

  `read` gives the latest result of each analyte reported before `day` (the first two lines of today's `_decided`);
  `decided` is `_decided` from there on.

- [ ] **Step 1: Note the cohort as it is.** With `main` checked out in the scratchpad, write the `repr` of every
  patient of `CohortSpec(seed=4, patients=3000)` and `CohortSpec(seed=7, patients=3000)` to a file each, one line a
  patient, with `has_af` beside it (`record.has("atrial_fibrillation")`). Run it with `PYTHONPATH` naming that copy.
  Every later task compares against these.
- [ ] **Step 2: Move** the functions verbatim, then split `read` off. The two tests name the new module in their imports
  and in `monkeypatch.setattr(fibrillation_decision, "bleeding_score", spy)`; no test is added or lost.
- [ ] **Step 3: Run the gates and compare:** 1,615 passed; both files of step 1 are equal to what this branch writes.
- [ ] **Step 4: Commit** "Atrial fibrillation: the decision in a module of its own (#20)".

### Task 2: The hospital's visit or stay on the record

**Files:** Create `cohort/fibrillation_stay.py`, `tests/test_fibrillation_stay.py`. Modify `fibrillation.py`
(dataclasses), `record_past.py:34-90`, `sending.py:36-50, 113-135`, `documents.py:61-70, 176-182`,
`simulate.py:257, 386`, `data/cohort.toml`, `tests/fibrillation_cohort.py`.

**Interfaces:**
- Produces, in `fibrillation.py`:

```python
Route = Literal["emergency", "admission", "other admission"]

@dataclass(frozen=True)
class Hospital:
    """The hospital that finds an atrial fibrillation: its draws, and its days once `settled`."""
    route: Route
    sent_in: bool                # by the GP, the same day
    rate_out: int                # the ventricular rate on leaving
    length: float                # uniform: the hours, or the nights
    found: float                 # uniform: the day of another stay on which it is found
    starts: float                # uniform, against the route's share of hospital starts
    keeps_nsaid: bool            # goes on taking an NSAID that the hospital stops
    visit: float                 # uniform: the days to the GP's visit
    named: bool                  # among the diagnoses of another admission
    arrived: date | None = None  # None until settled, and where the record ends before `left`
    left: date | None = None
```

  `Onset.hospital: Hospital | None = None`, the last field. `Onset.due` is the day the AF is found.
- Produces, in `fibrillation_stay.py`:

```python
def at_hospital(
    rng: random.Random, onset: Onset, route: Route, city: bool, cfg: dict[str, Any]
) -> Onset: ...
def settled(record: PatientRecord, onset: Onset, end: date) -> tuple[PatientRecord, Onset]: ...
```

- `with_past(..., end, begun: Onset | None) -> tuple[PatientRecord, Onset | None]`;
  `known_to_hospital(admissions, held, emergency: date | None = None)`, and `_with_senders` with the same last
  parameter; `documents_for(..., echoed, stay: date | None = None)`: the day of admission of the stay whose summary the
  course writes, which it leaves out as it does the one of `glomerular.ANCA`.
- In `tests/fibrillation_cohort.py`: `at(route, **draws) -> Hospital` (not sent in, `rate_out` 80, every uniform 0.5,
  `keeps_nsaid` and `named` True), for `forced(monkeypatch, index, due, hospital=at("emergency"))`.

- [ ] **Step 1: The values**, in `cohort.toml` under `[onset.atrial_fibrillation.hospital]`, each with its source or
  "a judgement (call N of the design)":

```toml
rate_on_arrival = [111, 98, 125]
sent_in = { city = 0.3, elsewhere = 0.5 }
hours_in_department = [4, 8]
nights = [1, 5]
found_on_day = [1, 3]
apart_days = 60
starts = { emergency = 0.6, admission = 0.8, "other admission" = 0.6 }
goes_on_with_nsaid = 0.88
visit_days = [3, 10]
kidneys_settle_days = 28
named_share = 0.55
```

- [ ] **Step 2: Write the failing tests** of the draws and the stays. `_adult(age, admissions=())` is a hand-made record
  of someone that old at `END`.

```python
def test_the_rate_on_arrival_has_the_ruled_curve() -> None:
    onsets = [at_hospital(random.Random(i), EVENT, "emergency", True, CFG) for i in range(20000)]
    direct = sorted(o.rate for o in onsets if not o.hospital.sent_in)
    assert [round(direct[int(q * len(direct))]) for q in (0.25, 0.5, 0.75)] == pytest.approx([98, 111, 125], abs=2)
    assert all(o.rate > 110 for o in onsets if o.hospital.sent_in)
    assert all(o.hospital.rate_out <= min(110, o.rate) for o in onsets)
    assert sum(o.hospital.sent_in for o in onsets) / 20000 == pytest.approx(0.3, abs=0.01)
    assert None not in {o.symptom for o in onsets}


def test_found_during_another_admission_is_without_symptoms_and_never_sent_in() -> None:
    for i in range(500):
        o = at_hospital(random.Random(i), EVENT, "other admission", False, CFG)
        assert o.symptom is None and not o.hospital.sent_in


def test_an_admission_for_it_is_1_to_5_nights_and_a_department_visit_is_no_admission() -> None:
    nights = Counter()
    for u in (0.0, 0.3, 0.5, 0.7, 0.99):
        r, o = settled(_adult(74), onset(hospital=at("admission", length=u)), END)
        (a,) = r.admissions
        assert (a.reason, a.admitted, a.discharged) == (CONCEPT, o.hospital.arrived, o.hospital.left)
        nights[(a.discharged - a.admitted).days] += 1
    assert set(nights) == {1, 2, 3, 4, 5}
    r, o = settled(_adult(74), onset(hospital=at("emergency")), END)
    assert r.admissions == () and o.hospital.arrived == o.hospital.left == o.due


def test_another_admission_is_the_one_there_is_or_a_pneumonia() -> None:
    there = Admission("heart_failure", DUE - timedelta(days=200), DUE - timedelta(days=195))
    r, o = settled(_adult(74, (there,)), onset(hospital=at("other admission", found=0.99)), END)
    assert r.admissions == (there,) and o.due == there.admitted + timedelta(days=2)
    r, o = settled(_adult(74), onset(hospital=at("other admission", found=0.0)), END)
    assert r.admissions[0].reason == "pneumonia" and o.due == r.admissions[0].admitted == DUE


def test_an_admission_from_before_65_is_not_the_one() -> None:
    early = Admission("heart_failure", DUE - timedelta(days=700), DUE - timedelta(days=695))
    r, o = settled(_adult(66, (early,)), onset(hospital=at("other admission")), END)
    assert [a.reason for a in r.admissions] == ["heart_failure", "pneumonia"]
    assert r.person.age_on(o.due) >= 65


@pytest.mark.parametrize("route", ["emergency", "admission"])
@pytest.mark.parametrize("gap", [-70, -61, -60, -10, 0, 2, 4, 6])
def test_stays_do_not_overlap_or_crowd(route: Route, gap: int) -> None:
    """`gap`: from the day drawn to the own admission, 4 days long."""
    own = Admission("acute_kidney_injury", DUE + timedelta(days=gap), DUE + timedelta(days=gap + 4))
    r, o = settled(_adult(74, (own,)), onset(hospital=at(route)), END)
    h = o.hospital
    assert h.left < own.admitted or h.arrived > own.discharged + timedelta(days=60)
    assert list(r.admissions) == sorted(r.admissions, key=lambda a: a.admitted)


def test_a_stay_moved_past_the_end_is_found_at_the_other_one() -> None:
    own = Admission("pneumonia", END - timedelta(days=50), END - timedelta(days=46))
    drawn = onset(due=END - timedelta(days=20), hospital=at("admission"))
    r, o = settled(_adult(74, (own,)), drawn, END)
    assert r.admissions == (own,) and o.hospital.route == "other admission" and o.symptom is None
    assert own.admitted <= o.due <= own.discharged


def test_a_stay_that_is_not_over_at_the_end_leaves_no_trace() -> None:
    record = _adult(74)
    for route in ("admission", "other admission"):
        r, o = settled(record, onset(due=END - timedelta(days=1), hospital=at(route)), END)
        assert r == record and o.hospital.arrived is None


def test_a_gp_sends_in_on_a_working_day() -> None:
    sunday = date(2025, 3, 9)
    _, o = settled(_adult(74), onset(due=sunday, hospital=at("emergency", sent_in=True)), END)
    assert o.due == o.hospital.arrived == date(2025, 3, 10)
    _, o = settled(_adult(74), onset(due=sunday, hospital=at("emergency")), END)
    assert o.due == sunday
```

- [ ] **Step 3: Write the failing tests** of the registration, with identity noise on and `forced`:
  `test_an_emergency_visit_makes_the_patient_known_to_the_hospital` (the hospital's registration has
  `valid_from == hospital.arrived`; with an earlier own admission, that one's day) and
  `test_nobody_is_admitted_for_it_unidentified` (over 400 indices with `unidentified`'s share set to 1 in
  `parameters()["identity"]`, no registration of kind "unidentified" begins on the day of an AF admission, and a
  pneumonia's does).
- [ ] **Step 4: Run** `uv run pytest tests/test_fibrillation_stay.py -q`. Expected: FAIL, no module `fibrillation_stay`.
- [ ] **Step 5: Implement.** `at_hospital` takes the same number of draws for every route and reads both rates off the
  log-normal curve as `fibrillation_course.draw` does (`rate_out` off `rate_with_symptoms`, cut at `rate_at_most`).
  `with_past` calls `settled` right after `_admit`, and skips the placeholder loop for `a.reason == CONCEPT`.
  `simulate` takes `begun` back from `with_past`.
- [ ] **Step 6: Run the gates, compare the two cohorts of Task 1 (equal), commit** "Atrial fibrillation: a hospital's
  visit or stay on the record (#20)".

### Task 3: The course from the hospital on

**Files:** Modify `fibrillation_stay.py`, `fibrillation_course.py` (`played`), `fibrillation_decision.py` (`owed`),
`fibrillation.py` (`Visit`, `Decision`, `Course`, `stopped`, `nsaid_stopped`, `applied`, `pulse`), `model.py:455`,
`data/cohort.toml`. Test: `tests/test_fibrillation_hospital.py`, `tests/test_fibrillation_notes.py:193`.

**Interfaces:**
- Consumes: `Hospital`, `settled`, `read`, `decided`.
- Produces:
  - `Visit.kind` also "sent in" and "after hospital"; `Decision.by_hospital: bool = False`.
  - `Course.tests: Episode | None = None`, the hospital's results, and
    `Course.hospital_pressure: tuple[int, int] | None = None`.
  - `PatientRecord.irregular_from: tuple[date, int, date | None, int] | None`: the day, the rate that day, the day of a
    medicine for the rate, and the rate the later days go by (`rate_out`; for F1 the second again).
  - `owed(record, day, episodes, deciding: bool = True)`: without `deciding`, `TESTS` alone.
  - `[onset.atrial_fibrillation] reason_stopped_after = "not taken beside an anticoagulant"`.
  - In `fibrillation_stay.py`:

```python
PANELS: dict[Route, tuple[str, ...]]  # EUC, FBC; for "admission" also TFT, LFT, COAG

def tested(course: Course, measured: Callable[[Course], tuple[Episode, ...]]) -> Episode: ...
def treated(
    record: PatientRecord, course: Course, tests: Episode | None, rng: random.Random,
    strength: float, coded: float, egfr_now: float,
) -> Course: ...
def seen_after(record: PatientRecord, hospital: Hospital, taken: Collection[date], cfg: dict[str, Any]) -> date: ...
def kidneys_settled(record: PatientRecord, asked: date, decides: date, cfg: dict[str, Any]) -> date | None: ...
```

- [ ] **Step 1: Write the failing tests.** `found_at(monkeypatch, route, **draws)` forces the first index of `SPEC`
  who has AF and is 75 or over with hypertension and no admission, 300 days before the end, with `start=0.0`.

```python
def test_the_hospital_starts_and_the_gp_sees_the_patient_3_to_10_days_later(monkeypatch) -> None:
    r, _, c = found_at(monkeypatch, "emergency", rate=128, starts=0.59)
    left = c.onset.hospital.left
    assert c.diagnosed == c.onset.due and c.entry.onset == c.onset.due
    assert c.decision.by_hospital and c.decision.day == left
    assert {m.drug_class for m in c.started if m.started == left} == {"beta_blocker", "anticoagulant"}
    (after, *later) = c.visits
    assert after.kind == "after hospital" and 3 <= (after.day - left).days <= 14  # a Sunday may move it
    assert not [v for v in later if v.kind == "results"]
    assert c.collections[0][1] == ("TFT",)  # blood count and kidneys were the hospital's


@pytest.mark.parametrize(("route", "starts", "hospital"), [
    ("emergency", 0.59, True), ("emergency", 0.61, False), ("admission", 0.79, True),
    ("admission", 0.81, False), ("other admission", 0.59, True), ("other admission", 0.61, False),
])
def test_who_starts_the_anticoagulant(monkeypatch, route, starts, hospital) -> None:
    _, _, c = found_at(monkeypatch, route, starts=starts)
    assert c.decision.started and c.decision.by_hospital is hospital


def test_the_hospital_never_starts_where_the_stroke_score_is_not_the_higher(many_hospital) -> None:
    for _, c in many_hospital:
        if c.decision and c.decision.by_hospital:
            assert c.decision.stroke[0] > c.decision.bleeding[0]


def test_the_share_treated_is_f1s(many_hospital) -> None:
    for r, c in many_hospital:
        d = c.decision
        if d is not None:
            age = r.person.age_on(d.day)
            assert bool(d.started) == (c.onset.start < chance(d.stroke[0], d.bleeding[0], age, CFG))


def test_after_an_admission_for_it_nothing_is_left_to_ask(monkeypatch) -> None:
    _, _, c = found_at(monkeypatch, "admission", starts=0.99)
    assert c.collections == () and c.echo == c.onset.due
    assert c.decision.day == c.visits[0].day and not c.decision.by_hospital


def test_the_hospitals_tests_are_not_in_the_feed(many_hospital) -> None:
    for r, c in many_hospital:
        assert c.tests is None or c.tests not in r.episodes
        assert "in hospital" not in {x for e in r.episodes for x in e.reasons}


@pytest.mark.parametrize("reason", ["acute_kidney_injury", "heart_failure"])
def test_after_a_stay_that_moves_the_creatinine_the_gp_waits_28_days(monkeypatch, reason) -> None:
    r, _, c = found_at(monkeypatch, "other admission", admission=reason, starts=0.0)
    left = c.onset.hospital.left
    assert c.tests is None and not c.decision.by_hospital
    collected, panels, _ = c.collections[0]
    assert "EUC" in panels and (collected - left).days >= 28 and c.decision.day > collected


def test_a_kidney_injury_before_the_decision_makes_it_wait(monkeypatch) -> None:
    r, _, c = found_at(
        monkeypatch, "emergency", admission="acute_kidney_injury", after=5, starts=0.99
    )
    (aki,) = [a for a in r.admissions if a.reason == "acute_kidney_injury"]
    assert (c.decision.day - aki.discharged).days > 28


def test_an_nsaid_goes_on_until_the_gp_stops_it(monkeypatch) -> None:
    for keeps in (True, False):
        r, _, c = found_at(monkeypatch, "emergency", takes="nsaid", starts=0.0, keeps_nsaid=keeps)
        (row,) = [m for m in r.medications if m.drug_class == "nsaid" and m.stopped]
        assert row.stopped == (c.visits[0].day if keeps else c.onset.hospital.left)
        assert row.reason_stopped == CFG["reason_stopped_after" if keeps else "reason_stopped"]
        assert any(v.kind == "pain review" for v in c.visits)


def test_on_dialysis_the_hospital_starts_warfarin_and_its_inr_follows(monkeypatch) -> None:
    r, _, c = found_at(monkeypatch, "admission", dialysis=True, starts=0.0)
    drug = anticoagulant_of(c)
    assert drug.drug == "warfarin" and drug.started == c.onset.hospital.left
    assert any("warfarin monitoring" in e.reasons and 0 < (e.collected.date() - drug.started).days <= 14
               for e in r.episodes)


def test_a_beta_blocker_of_the_heart_failure_stay_is_the_medicine_for_the_rate(monkeypatch) -> None:
    _, _, c = found_at(
        monkeypatch, "other admission", admission="heart_failure", stay_starts="beta_blocker", rate=130
    )
    assert not [m for m in c.started if m.drug_class in FOR_THE_RATE]


@pytest.mark.parametrize("days", range(1, 15))
def test_found_in_the_last_days_it_is_whole_or_not_there(monkeypatch, days) -> None:
    for route in ("emergency", "admission", "other admission"):
        r, _, c = found_at(monkeypatch, route, due=before_end(days))
        if c.diagnosed is None:
            assert not r.has(CONCEPT) and not r.admissions
        else:
            assert {p.code for p in c.tests.panels} == set(PANELS[route])
            assert all(day < end_of(r) for day in days_of(c))


def test_nothing_shows_it_before_the_hospitals_day(many_hospital) -> None:
    for r, c in many_hospital:
        ours = {(m.drug, m.started) for m in c.started}
        assert all(m.started >= c.diagnosed for m in r.medications if (m.drug, m.started) in ours)
        for d in r.documents:
            if d.written.date() < c.diagnosed:
                assert "fibrillation" not in d.text and "irregularly" not in d.text


def test_later_pulses_go_by_the_rate_at_discharge(many_hospital) -> None:
    for r, c in many_hospital:
        assert c.diagnosed is None or r.irregular_from[3] == c.onset.hospital.rate_out
```

  `many_hospital` is `forced_on_all` with the three routes in turn and `starts`, `rate` and `start` spread, for the
  adults who are 65 by then. The keyword `admission`, `takes`, `dialysis`, `after` and `stay_starts` of `found_at` set
  up the record by patching `record_past._admit` and the condition and medicine draws, as `test_fibrillation_rare.py`
  does for F1's stays.
- [ ] **Step 2: Run** `uv run pytest tests/test_fibrillation_hospital.py -q`. Expected: FAIL.
- [ ] **Step 3: Implement the hospital's part** in `fibrillation_stay.py`.
  - `tested`: asks `measured` for the episodes of a course whose one collection is `(due, PANELS[route], "in hospital")`
    and takes that one, with only those panels, `collected` and `issued` set to the day it was found. `measured` must
    run to a week after `end`, as a collection planned for a Sunday or a public holiday falls on the next working day.
  - `treated`: `rate_control(record, left, onset.rate, ...)`; then, where `tests` is not None, `decided` on its results;
    its outcome is kept only if it started one, the stroke score is above the bleeding score and
    `hospital.starts < cfg["hospital"]["starts"][route]`. `stopped` gets the antiplatelet on `left`; the NSAID on
    `left`, or on the GP's visit where `keeps_nsaid` (nothing where that visit is at the end or after it).
  - Its draws come from the stream `"fibrillation hospital"` (by `person.id`).
  - `kidneys_settled`: the day 28 days after the discharge of a stay with `creatinine_factors` that began by `decides`,
    where that is later than `asked`; otherwise None.
- [ ] **Step 4: Implement `played`.** With a hospital: return the bare course where `left` is None; otherwise `tested`
  (not for a stay with `creatinine_factors`), `treated`, a "sent in" visit on `due`, and `day = seen_after(...)`. Where
  `day >= end`, return. Then F1's steps 2 to 7 from that `day`, with the hospital's episode beside the others for `owed`
  and `read`, `deciding` false where the hospital decided, the EUC always asked and the collection moved where
  `kidneys_settled` says so, and the echocardiogram on `due` for "admission". An abnormal result of a collection without
  a results visit is repeated as in F1.
- [ ] **Step 5: Run the gates, compare the cohorts.** Only patients with a course may differ, and only in the
  fourth item of `irregular_from`. List how many. Commit "Atrial fibrillation: the
  course from the hospital on (#20)".

### Task 4: The GP's notes

**Files:** Create `cohort/fibrillation_after.py`. Modify `fibrillation_notes.py` (`fibrillation_documents`, `_review`,
`_review_day`), `kidney_notes.py:151-190`. Test: `tests/test_fibrillation_summaries.py`.

**Interfaces:**
- Produces:

```python
def sent_in_note(record, course, visit, n, rng, zone) -> Document: ...        # example 3
def after_note(record, course, visit, n, scan: Document | None, rng, zone) -> Document: ...  # examples 2, 5 and 7
```

  with the types of `fibrillation_notes._results_visit`. In `_note`, "{pulse}" in `examined` is the pulse it states.
- The facts of `after_note`: `{"visit": "after hospital", "results": ..., "still_takes": drug or None}`.

- [ ] **Step 1: Write the failing tests**, each on a forced patient of Task 3:
  - example 3: the text has "HR 134", "ventricular rate 134", ends in " - New atrial fibrillation with a fast rate: to
    the emergency department today, with this note and the ECG.", and names no medicine and no test;
  - example 2: "Sent home from the emergency department on 08/03/2025 with new atrial fibrillation.", "Still takes
    meloxicam, which the hospital stopped.", " - Meloxicam stopped: not with an anticoagulant.", "TFT requested.
    Echocardiogram requested" and "Review when the echocardiogram is back."; no "Still takes" with `keeps_nsaid=False`;
  - example 5: "Results (hospital): haemoglobin", the echocardiogram's conclusion, and `decision_line`'s text; no review
    follows, and a severe aortic stenosis in the conclusion brings `ACTIONS`' line;
  - example 7: "In hospital from 03/06/2025 to 08/06/2025 with pneumonia. The discharge summary reports new atrial
    fibrillation on day 2.", and the pulse of "O:" equals the "ventricular rate" of the ECG line;
  - after an acute kidney injury: " - Kidney function to settle first: tests four weeks after the discharge, then
    review.";
  - with heart failure, no routine echocardiogram falls within `echo_recent_days` after an admission for AF, and the
    cardiologist's letter quotes the hospital's;
  - the review after a hospital start quotes the TSH that no results visit read, and repeats `_outside`'s line where it
    is abnormal; it is after the "after hospital" visit, also where heart failure's own echocardiogram came between.
- [ ] **Step 2: Run them.** Expected: FAIL, no module `fibrillation_after`.
- [ ] **Step 3: Implement.** For "admission" the echocardiogram is still made by `scans.echocardiogram`, and handed to
  the note (and in Task 5 to the summary), but is not among the documents. `_review` is not written for that route.
  `fibrillation_notes.py` has 451 lines: if it nears 500, `_kidneys` moves to `fibrillation_after.py`.
- [ ] **Step 4: Run the gates, compare the cohorts (equal to Task 3's), commit** "Atrial fibrillation: the GP's notes
  around a hospital's find (#20)".

### Task 5: The emergency summary, and that of an admission for AF

**Files:** Create `cohort/fibrillation_summaries.py`. Modify `fibrillation_notes.py` (`fibrillation_documents`),
`ed_summaries.py:163` (the age of an adult is "74", not in years and months). Test:
`tests/test_fibrillation_summaries.py`.

**Interfaces:**
- Consumes: `ed_visits.EdVisit`, `ed_summaries.summary_lines`, `Course.tests`, `Course.hospital_pressure`.
- Produces:

```python
def emergency_summary(record, course, rng, zone) -> Document: ...                 # id {pid}-ED-1
def admission_summary(record, course, scan: Document, rng, zone) -> Document: ... # id {pid}-DS-{n}
def new_condition(course: Course, named: str, asked: bool) -> dict[str, Any]: ...
```

- Facts of every summary of the course: `"gp_actions"` (`key`, `action`, `term`, `within_days`, `placement`, as
  `discharge.py` has them; keys `thyroid_function`, `echocardiogram`, `discuss_anticoagulant`), `"medication_changes"`,
  `"hospital_results"` (`creatinine_umol_l` and `potassium_mmol_l` under those keys, which `visits.py` reads), and
  `"new_condition"`, a table of `concept`, `term` ("atrial fibrillation"), `route`, `found`, `rate`, `rate_out`,
  `sent_in`, `named` ("diagnosis" or "course_only"), `asked_of_gp`, `started` and `stopped` (drugs) and `stroke_score`.

- [ ] **Step 1: Write the failing tests:**
  - the emergency summary has the lines of example 1 in its order, `"emergency" in facts`, `triage == 3`, 4 to 8 hours
    between `arrived` and `departed`, "Referred by" only where sent in, and its author's practice is
    `HOSPITAL.format(state)`, so that it goes out under the hospital's registration;
  - with a start: "(CHA2DS2-VA" and its items are there, and a stopped NSAID is not among the usual medicines though the
    record still has it; without one: no "CHA2DS2-VA" anywhere, and the follow-up ends "please discuss the options and
    the risks with the patient in more detail.";
  - the admission's summary has example 4's sections in order; "Admitted for rate control." with a medicine and
    "Admitted for monitoring and investigation." under a rate of 90; the conclusion of the echocardiogram is in it and
    no imaging report is among the record's documents for that day;
  - `test_every_request_is_where_the_facts_say`: over `many_hospital`, each `gp_actions` text is under "Follow-up" or in
    "Clinical course" as its `placement` says, and only there; the admission's is in the course in 0.3, within three
    standard errors;
  - every value of `hospital_results` is printed in the text and equals `course.tests`.
- [ ] **Step 2: Run them.** Expected: FAIL.
- [ ] **Step 3: Implement** after `vasculitis_summary.summary` and `ed_summaries.ed_record`. Troponin "not raised" and
  the clear chest X-ray are fixed words.
- [ ] **Step 4: Run the gates and commit** "Atrial fibrillation: the summaries of the hospital that finds it (#20)".

### Task 6: Found during another admission

**Files:** Modify `discharge.py`, `fibrillation_summaries.py`, `fibrillation_notes.py`, `narrate.py:125-133`. Test:
`tests/test_fibrillation_summaries.py`, `tests/test_narrate_authors.py`.

**Interfaces:**
- Produces, in `discharge.py`, `discharge_summary(ctx, admission, rng, zone, number, added: Added | None = None)` and

```python
@dataclass(frozen=True)
class Added:
    """What a new condition found during the stay adds to its summary."""
    diagnosis: str | None                  # the line "Additional diagnosis: ..."
    course: tuple[str, ...]
    investigations: tuple[str, ...]
    requests: tuple[dict[str, Any], ...]   # like gp_actions, placed already
    started: tuple[tuple[MedicationEntry, str], ...]  # with what for, as in "NEW: x, for y."
    stopped: tuple[MedicationEntry, ...]
    facts: dict[str, Any]
```

  and in `fibrillation_summaries.py`, `added(record, course) -> Added`.

- [ ] **Step 1: Write the failing tests:**
  - named: "Additional diagnosis: New atrial fibrillation" follows the principal diagnosis, and the follow-up has the
    requests of example 6;
  - not named: "fibrillation" stands in the clinical course and in no other section but the reason of a medicine
    change, `gp_actions` has the pneumonia's alone, and `new_condition` has `named == "course_only"` and
    `asked_of_gp is False`; a started anticoagulant is among the medicines and the changes;
  - without `added` the summary of every admission of `SPEC` is the one `main` writes;
  - after an acute kidney injury: no blood results are added, and it says "No anticoagulant was started while the kidney
    function settles";
  - `narrate`'s check reports "new condition dropped: atrial fibrillation" for a rewrite that leaves the words out;
  - the feed of the three routes is written and read back for `compatible` and `strict` with identity noise, as
    `test_the_feed_holds_the_profile_and_the_echocardiogram` does.
- [ ] **Step 2: Run them (FAIL), implement, run the gates, commit** "Atrial fibrillation: found during another
  admission (#20)".

### Task 7: Who finds it

**Files:** Modify `fibrillation_course.py:77-118`, `practice.py:24-52`, `remote.py:62`, `simulate.py:145`,
`data/cohort.toml`. Test: `tests/test_fibrillation_course.py:66-150`, `tests/fibrillation_cohort.py`.

**Interfaces:**
- `begins(spec, index, age, sex, place, years_before, end, born, city: bool)`, the same return.
- `Locality.remoteness: str = ""` as the last field, read from the column where there is one;
  `Locality.city -> bool` is `remoteness == "Major Cities"`. `remote.locality` passes the community's.
- In `cohort.toml`, in place of `gp_share`:

```toml
during_other = 0.55
[onset.atrial_fibrillation.found_by]
city = { gp = 0.45, emergency = 0.15, admission = 0.15, "other admission" = 0.25 }
elsewhere = { gp = 0.60, emergency = 0.15, admission = 0.10, "other admission" = 0.15 }
```

- [ ] **Step 1: Write the failing tests.** The GP's test becomes one of all routes:

```python
@pytest.mark.parametrize("city", [True, False])
@pytest.mark.parametrize(("age", "sex"), [(58, "male"), (70, "female"), (80, "male"), (90, "female")])
def test_each_route_has_the_ruled_share_of_the_curve_inside_the_history(age: int, sex: str, city: bool) -> None:
    inside = onset_age.share(onset_age.weights(CFG, CFG["excess_deaths"], sex, age, 25), 0, SPEC.history_years)
    found = Counter(route_of(begins(SPEC, i, age, sex, p, 9.0, SPEC.as_of, born(age), city)[0])
                    for i, p in enumerate(GRID, 1))
    for route, share in CFG["found_by"]["city" if city else "elsewhere"].items():
        expected = inside * share
        if route == "gp":
            expected *= CFG["without_symptoms"] if age < 65 else 1.0
        elif age < 65:
            expected = 0.0
        elif route == "other admission":
            expected *= CFG["during_other"]
        error = math.sqrt(expected * (1 - expected) / len(GRID))
        assert abs(found[route] / len(GRID) - expected) <= 3 * error + 1 / len(GRID), route


def test_the_shares_of_each_kind_of_practice_add_up_to_one() -> None:
    assert all(sum(x.values()) == pytest.approx(1.0) for x in CFG["found_by"].values())
```

  and `test_nobody_under_65_is_found_by_a_hospital` (ages 58 and 65 to 67, by the day, as the test beside it). The
  existing tests of `begins` run for both values of `city`; `test_every_onset_is_where_todays_draw_could_put_it` has
  `place` 1.0 at 18 to 21, where the whole curve is inside the history: no division by zero, and the onset stays where
  the draw put it.
- [ ] **Step 2: Run them (FAIL). Implement.** With `s` the part of the curve inside the history, route by route in the
  order of the table takes the next `s * share` of `place`, and each reads its day off the curve at its own quantile.
  Above `s` the onset is before the history at the quantile `(place - s) / (1 - s)`. A route that waits (under 65, or
  past `during_other`) reads the curve before the history at its own quantile, as F1's call 2 does.
- [ ] **Step 3: Run the suite and mend pinned patients.** Indices pinned for a situation are searched anew; no expected
  clinical value changes. Any other failure is a finding.
- [ ] **Step 4: Write the checks over the drawn cohort** (`everyone()`): the invariants of Task 3 that take
  `many_hospital` hold for the drawn patients too, and no record has an anticoagulant of the course started within 28
  days after a stay with `creatinine_factors`, one below `min_egfr`, or one beside an antiplatelet.
- [ ] **Step 5: Compare the cohorts of Task 1:** every patient with `has_af` false is equal, in both seeds.
- [ ] **Step 6: Run the gates, commit** "Atrial fibrillation: found by the GP or by a hospital, at the ruled shares
  (#20)".

### Task 8: The remoteness area of a suburb (from 4 January 2027)

**Files:** Create `cohort/remoteness.py`, `tests/test_remoteness.py`. Modify `refdata/sources/abs.py`,
`calibrate.py:339-385` (498 lines: what grows moves to the new module), `practice.py`, `data/localities.csv`
(generated), `docs/refdata.md`, `docs/user/manual/runbook.md:438`.

**Interfaces:**
- Produces: `AREAS = ("Major Cities", "Inner Regional", "Outer Regional", "Remote", "Very Remote")` and
  `areas(rows: Iterable[tuple[str, str, float]]) -> dict[str, str]`, from (postcode, area, people or share of them) to
  the area of each postcode with the most; a tie goes to the less remote. `localities()` returns the area as a fifth
  item, `render_localities` writes it as the column `remoteness`, and `Locality.remoteness` loses its default.

- [ ] **Step 1: Find the file.** On abs.gov.au (ASGS edition 3, correspondences), look for one from 2021 postal areas
  to 2021 remoteness areas weighted by people. If there is none: the allocation files of both, by mesh block, and the
  2021 mesh block counts. Read the licence on the page (CC BY 4.0 is expected), and add a source to `abs_sources()` that
  names the files; `uv run shd-refdata fetch` it. The ABS names areas "Major Cities of Australia" and so on: `areas`
  takes the words before "of Australia" or "Australia".
- [ ] **Step 2: Write the failing tests:** `areas` on hand-made rows (the most people wins over the most rows; a tie);
  every row of `localities()` has one of `AREAS`; Parramatta and Geelong are "Major Cities", Ballarat "Inner Regional",
  Broome "Remote" (read each off the ABS's own map first, not from memory); a postcode without an area stops the
  calibration and is named.
- [ ] **Step 3: Implement, run** `uv run python -m synthetichealthdata.cohort.calibrate`. `git diff` of
  `localities.csv` must show the new column, the date and the source line, and no other change;
  `cohort_calibration.toml` nothing but its date. If another figure moves, stop and report it.
- [ ] **Step 4: Run the suite, mend pinned patients as in Task 7, compare the cohorts again** (without AF: equal),
  **run the gates, commit** "The remoteness area of each suburb (#20)".

### Task 9: Measured, drawn and written down

**Files:** `docs/cohort.md`, `docs/user/generation/` chapters 3, 4, 9 and 10, `docs/user/manual/runbook.md`,
`docs/developer/README.md`, the design ("As built: F2"), `docs/HANDOVER.md`, `docs/ROADMAP.md`.

- [ ] **Step 1: Measure** seeds 4 to 8, 20,000 adults each, by kind of practice: new AF by route beside the table in
  "What a cohort will hold"; the share on an anticoagulant by score beside F1's; hospital starts by route; pneumonias
  brought. A share outside three standard errors is a finding, never a reason to change a value.
- [ ] **Step 2: Draw the examples** to `out/review/adult_atrial_fibrillation_hospital_examples.md` (not committed): one
  patient for each route, sent in and not, started and not, NSAID kept and not, named and not, after a kidney injury,
  after heart failure, and in the last days of a history; every document from the hospital's day on. Read each against
  the design's examples and fix what does not read as a hospital's or a GP's.
- [ ] **Step 3: Documents.** `cohort.md` (contents, parameters, "What it does not do yet"), the guide's chapters, the
  code map with the five new modules, "As built: F2" with the calls above and those made while building, HANDOVER and
  ROADMAP under 500 lines. Grep the docs for "0.30", `gp_share` and the old counts.
- [ ] **Step 4: ReportTriage** is to know that an adult may have an emergency summary (`facts["emergency"]`), and of
  `new_condition`. Write the text of the issue and ask the maintainer before opening it there.
- [ ] **Step 5: Run the gates, commit, push; the PR leaves draft** only with Task 8 in it. It does not close #20.
