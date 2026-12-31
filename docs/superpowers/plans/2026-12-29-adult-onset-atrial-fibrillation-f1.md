# Atrial fibrillation diagnosed by the GP during an adult's history (step F1) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or
superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Every adult with atrial fibrillation gets the day it began from yearly rates, and those the GP finds
during the history get the visit, the tests, the scores, the decision on an anticoagulant, the medicines, the
echocardiogram and the review, each on its day and each in a note.

**Architecture:** `onset_age.py` holds the curve of the age at onset as pure functions of a rate table.
`fibrillation.py` holds the course's dataclasses and its rules (the two scores, the chance, the reason, the dose, the
medicine for the rate, the pulse), `fibrillation_course.py` draws the event (`begins`, `draw`) and plays it on a
record step by step (`played`, `beside`), `fibrillation_notes.py` writes the notes and the echocardiogram, and
`coagulation.py` measures the three new tests. `Baseline.fibrillation` carries the course to `monitoring`, which plans
its collections and measures the patient step by step, as it does for diabetes and kidney disease found in a history.

**Tech Stack:** Python 3.11+, tomllib, pytest, uv.

**Spec:** `docs/superpowers/specs/2026-12-28-adult-onset-atrial-fibrillation-design.md` (approved 2026-12-29):
"Design (step F1)", "Calls made in bringing the design into line" (calls 1 to 7), "Example notes" A to G (the wording
to follow) and "Non-goals". The patterns are `adult_onset.py` with `onset_notes.py` (diabetes) and `kidney_onset.py`
with `kidney_diagnosis.py` and `kidney_notes.py` (kidney disease).

## Global Constraints

- Gates before every commit: `uv run ruff check && uv run ruff format --check && uv run mypy && uv run pytest -q`,
  with `set -o pipefail` and the exit code read. Before this plan: 1419 passed, 2 deselected.
- uv only; tests never touch the network; code files under 500 lines; an inline explanation a junior can follow.
- Every figure in `cohort.toml` cites its source or is marked a judgement, and none is changed to pass a test. The
  figures are the design's; copy each citation from the design and the two research notes
  (`research_notes/Open issues, November 2026/adult_onsets_atrial_fibrillation.md` and `..._care.md`). A value the
  design does not give is a call: marked so in the file and listed in the design's "As built: F1" (Task 8).
- Everything is synthetic; every fact of a note comes from the record; no priority band. A code (LOINC, UNII, PBS
  item) is read from its source at the time and never written from memory.
- The same seed gives the same cohort. **A patient without atrial fibrillation is byte-identical to `main`.** Every
  patient with it has another day of onset. The course draws from streams of its own: `"fibrillation onset"` (by
  index), `"fibrillation course"`, `"fibrillation routine"`, `"fibrillation notes"` and `"coagulation"` (by
  `person.id`).
- No document names atrial fibrillation, prints an irregular pulse or lists a medicine of the course before the day
  of the diagnosis. No note names a fall risk, a horse or alcohol: nothing in a record says so (call 5).
- Not in F1 (the design's non-goals): a hospital finding it, a Holter, a cardiologist, a change of dose or drug
  later, a second medicine for a rate that stays fast, a second look at a patient not started, fewer starts in a
  remote community, dementia.
- `cohort.sqlite` keeps format 11: no column changes.
- Branch `atrial-fibrillation-f1`, from `main` once PR 163 is merged, else from `atrial-fibrillation-design`. Stage
  files by name.

## Review Focus

- **The patient is in hospital on a day of the course, or a medicine of the course is withheld there:** the visit
  moves to the next free working day, nothing of the course is dated inside the stay, and a medicine started before
  an acute kidney injury is withheld as `_started_on_advice` does. Test in Task 6.
- **No direct anticoagulant is allowed** (dialysis, or an eGFR that allows none at the start or at the end of the
  history): warfarin starts, its INR collections follow from that day, and dialysis counts in the bleeding score.
  Tests in Tasks 4 and 6.
- **A history that is not three years long, and a patient of 18 to 21:** every onset stays inside what today's
  draw allows, with a history of 1 and of 5 years. Test in Task 6.
- **The recalibration for diltiazem moves another medicine's figures:** the diff of `cohort_calibration.toml` is one
  added table and nothing else, or the task stops. Check in Task 5.
- **Identity noise and both message profiles:** the feed is written with the coagulation profile and the
  echocardiogram in it, for `compatible` and `strict`. Test in Task 7.

## Calls of this plan (to correct)

The design leaves these to the builder. Each is marked where it is built and listed in "As built: F1". The
maintainer reviewed them on 2026-12-29 and ruled on calls 6 and 7; the others stand, to correct on the drawn examples.

1. **A year of life is a year before today:** the year of life `age - k` lies k to k+1 years before the as-of date,
   for k from 0 to `longest - 1`, with `longest = min(25, max(1, age - 18))` as today's draw has it.
2. **A patient under 65 drawn with symptoms** has the onset read off the curve's part before the history at the same
   quantile (the design says only that it stays before the history).
3. **The blood is collected 1 to 3 days after the diagnosis.** The results visit is 4 to 8 days after it (the
   design) and not before the day after the report is issued.
4. **PT follows the INR as printed: PT = INR x 11 seconds** (the middle of 9 to 13). APTT and fibrinogen have a
   usual value for the patient and a variation from test to test, around the middle of the interval, with a quarter
   of its width as the standard deviation of the two together. Illustrative: no distribution was read.
5. **The pulse of a later note** is the ECG's rate, 15 lower from 14 days after a medicine for the rate starts, plus
   a third of the distance of the usual draw from 72.
6. **A patient with an echocardiogram on record in the 24 months before** the course's would be due has no second
   one; the review quotes the one there is. *Ruled 2026-12-29:* "echo is repeated more often as needed - for
   example, a decompensating heart failure without obvious reason, else the 24 months holds". The repeat at a
   decompensation is heart failure's, the next onset, and is not built here.
7. **A patient who already takes digoxin** gets no medicine for the rate. *Ruled 2026-12-29:* "Digoxin as
   monotherapy OK for now, but not unusual to require more than one drug for rate control". A second medicine added
   because the rate stays fast is not built here.
8. **At a score of 0** the note says no anticoagulant is recommended at this score. Where one is recommended and the
   patient prefers not to start, the words are "The patient prefers not to start one; not started."
9. **The targets of `tests/test_treatment.py`** leave out a patient whose atrial fibrillation the GP found in the
   history, as they leave out diabetes found in it. The cohort's shares are measured in Task 8 and reported.

**Made while building** (2026-12-30), to correct with the others. The first ruling is of that day, on the chronology
of a history: the design's "As built: F1" and the guide's chapter 10 quote it.

10. **The wordings "changed to {drug}" and "dose changed"** (`reason_changed`, `reason_dose_changed`), after that
    ruling.
11. **The course is an adult's.** The GP makes no diagnosis on a day the patient is under 18, by the true age or by
    the recorded birth date (the laboratory reports no eGFR before 18); such an onset is read as call 2 reads one. A
    kidney panel that reports no eGFR does not count as recent: the EUC is asked again.
12. **The anticoagulant of the course loses its code at `[coding] uncoded_medicines`**, as every medicine a history
    starts does (one more draw of the course's stream).
13. **The review is never before `pulse_fall_days` after a medicine for the rate started**, so that no note says "rate
    controlled" beside a pulse that has not fallen.
14. **The deciding visit avoids the days of the visits of the kidney and diabetes courses.**
15. **The `left_atrium` fact of an echocardiogram is written only from the diagnosis on**, as an exported fact must
    not tell the future; the review reads an earlier report's atrium from its text.
16. **Two test tolerances, not clinical values.** `tests/test_cohort.py` allows 0.04 or three standard errors,
    whichever is wider, for the uncoded share of a condition (0.04 was 1.2 standard errors at 151 rows).
    `tests/test_history.py` holds "no direct anticoagulant before its listing" on a hand-made record: the ruled onset
    curve leaves 1 to 3 adults in 4,000 on warfarin before 2013, where there were 8 to 11.
17. **Task 5 was built in two commits** (5a and 5b), where the plan shows one.
18. **The plan's constraint "no note names a fall risk" was worded too broadly**: example F of the approved design
    ("The risk of bleeding with a fall was weighed with the patient") is written word for word.
19. **The pain management review after an NSAID the course stops** is the kidney course's, in its code: this plan had
    left it out, though question 9 of the design has it. The design's "As built: F1" says what was decided.

## Where the code differs from the design's words

- `egfr_now` is a variable of `draw_patient` (`simulate.py:200`), passed to the functions of `advice.py`.
- `stepped` is a local of `monitoring._episodes` (`monitoring.py:307`).
- The diabetes course is `adult_onset.draw` and `unfold`; only kidney disease has `played`. This course follows
  kidney disease: a `Course` that grows, and `applied(record, course)`.
- `bleeding_score` takes the systolic pressure and the results as arguments: a reading is on the record only after
  `visits()` has run, which is after the course.
- A heart failure patient has one echocardiogram in a history (`documents.py:92-120`); there is no 24-month rule in
  the code. Call 6 above is that rule.
- `measure` draws every value from one stream whichever analytes are asked for (`physiology.py:235-273`): a draw
  added there moves every patient. The three new tests are measured in a module of their own.
- The design plays the kidney course again only where an NSAID stops. The course's collection also holds an eGFR
  the kidney course has not read, so the courses are played beside each other until they agree (`beside`, Task 6).
- A signature too long for one line is in a code block below, not in a code span broken over two lines.

## Files

| File | Change |
|---|---|
| `cohort/record_past.py` | New (Task 1): lines 258 to 315 of `simulate.py`, moved verbatim. |
| `cohort/onset_age.py` | New (Task 2): the curve. |
| `cohort/coagulation.py` | New (Task 3): PT, APTT and fibrinogen of a collection. |
| `cohort/fibrillation.py` | New (Tasks 4, 5): `Onset`, `Visit`, `Decision`, `Course`, the rules, `applied`. |
| `cohort/fibrillation_course.py` | New (Task 6): `begins`, `draw`, `played`, `beside`. |
| `cohort/fibrillation_notes.py` | New (Task 7): the notes `-NOTE-AFn` and the echocardiogram's place. |
| `cohort/simulate.py` (495) | Task 1 takes about 65 lines out; Task 6 adds a branch, an entry and a call. |
| `cohort/analytes.py` (479), `panels.py`, `hl7_codes.py` | Task 3: three analytes, `COAG`, three codes. |
| `cohort/monitoring.py` (370), `physiology.py` (387) | Tasks 3 and 6: the `COAG` branch; `Baseline.fibrillation`. |
| `cohort/medicines.py` (377), `model.py` | Task 5: `at_strength`. Task 7: `PatientRecord.irregular_from`. |
| `cohort/notes.py`, `onset_notes.py`, `kidney_notes.py`, `scans.py` | Task 7: the pulse; the report's second form. |
| `data/cohort.toml`, `data/cohort_calibration.toml` | Tasks 2, 4, 5: `[onset.atrial_fibrillation]`; diltiazem. |
| `tests/test_onset_age.py`, `test_coagulation.py`, `test_fibrillation.py` | New (Tasks 2 to 5). |
| `tests/test_fibrillation_course.py`, `test_fibrillation_notes.py` | New (Tasks 6 and 7). |

---

### Task 1: Room in `simulate.py` (a verbatim move)

**Files:**
- Create: `synthetichealthdata/cohort/record_past.py`
- Modify: `synthetichealthdata/cohort/simulate.py:258-315` and its imports and module docstring;
  `docs/developer/README.md` (the code map, near line 148); `docs/ROADMAP.md` where it gives `simulate.py`'s size

**Interfaces:**
- Produces, in `record_past.py`:

```python
def with_past(
    spec: CohortSpec, index: int, record: PatientRecord, baseline: Baseline, age: int,
    old_home: tuple[str, str, str, str], history_start: date, end: date,
) -> PatientRecord: ...
```

- [ ] **Step 1: Count.** `wc -l synthetichealthdata/cohort/simulate.py` gives 495. Read lines 258 to 315: they run
  from `record = past_medicines(` to the closing bracket of `with_adrenaline_device(`. Check both ends by eye.
- [ ] **Step 2: Move them** into the body of `with_past`, unchanged but for one new first line,
  `person = record.person`, and a last line, `return record`. Move with them the imports only they use
  (`_admit`, `_not_before_diagnosis`, `_restart`, `_medicine`, `allergy_list`, `past_medicines`,
  `with_adrenaline_device`, `unidentified`, `_dose`, `_leave_uncoded`, `_past_entry`, `class_drugs`,
  `substance_moiety`, `_names_as_held`, `_with_senders`; check each with a search of what is left). In
  `simulate.py` the block becomes one call. The module docstring of each file says what is where.
- [ ] **Step 3: Check the move.** `git diff --stat`; `wc -l` (about 430); the moved lines, compared with
  `git show HEAD:synthetichealthdata/cohort/simulate.py | sed -n '258,315p'` by `diff`, differ in nothing.
- [ ] **Step 4: Gates.** Expected: 1419 passed, 2 deselected, the pinned digests among them.
- [ ] **Step 5: Commit** `record_past.py`, `simulate.py` and the two documents: "Move the past of a record out of
  simulate.py, unchanged (#20)".

### Task 2: The age at onset from yearly rates (`onset_age.py`)

**Files:**
- Create: `synthetichealthdata/cohort/onset_age.py`, `tests/test_onset_age.py`
- Modify: `synthetichealthdata/data/cohort.toml` (a new `[onset.atrial_fibrillation]` after `[onset.albuminuria]`)

**Interfaces:**
- Produces:
  - `rate(table: Mapping[str, Any], sex: str, age: int) -> float`: new diagnoses a year for one person of `age`:
    the figure of the band `age` is in, over 1,000 (`ages`, `male`, `female`, as `[onset.type_2_diabetes]`).
  - `weights(table: Mapping[str, Any], excess_deaths: float, sex: str, age: int, longest: int) -> list[float]`:
    `weights[k]` for the year of life `a = age - k`, k from 0 to `longest - 1`:
    `rate(a) * exp(-(the rates of the years of life 18 to a - 1, added up)) * exp(-excess_deaths * k)`.
  - `share(weights: Sequence[float], start: float, stop: float) -> float`: the share of the whole curve between
    `start` and `stop` years ago; a part of a year counts in proportion.
  - `years_ago(weights: Sequence[float], start: float, stop: float, quantile: float) -> float`: the point of that
    part with `quantile` of its weight on the older side: 0 gives `stop`, 1 gives `start`.

- [ ] **Step 1: The table.** In `cohort.toml`: `ages = [18, 30, 40, 55, 65, 75, 85]`,
  `male = [0.14, 0.41, 1.12, 4.32, 11.6, 24.3, 33.5]`, `female = [0.08, 0.14, 0.43, 2.05, 7.1, 18.5, 27.4]`,
  `excess_deaths = 0.07`, `gp_share = 0.30`, each with the design's source (England's rates times 1.35, ruled
  2026-12-29; the deaths and the GP's share as ruled).
- [ ] **Step 2: Write the failing tests**

```python
TABLE = parameters()["onset"]["atrial_fibrillation"]
FLAT = {"ages": [18], "male": [10.0], "female": [10.0]}  # 10 per 1,000 a year at every age
W = [4.0, 3.0, 2.0, 1.0]


def test_a_rate_is_the_figure_of_its_age_band_for_one_person() -> None:
    assert rate(TABLE, "male", 18) == pytest.approx(0.00014)
    assert rate(TABLE, "male", 70) == pytest.approx(0.0116)
    assert rate(TABLE, "female", 84) == pytest.approx(0.0185)
    assert rate(TABLE, "female", 85) == pytest.approx(0.0274)


def test_without_deaths_an_earlier_year_weighs_more_by_those_still_at_risk() -> None:
    w = weights(FLAT, 0.0, "male", 60, 25)
    assert len(w) == 25
    assert w[1] / w[0] == pytest.approx(math.exp(0.010))


def test_deaths_move_the_onset_towards_today() -> None:
    w = weights(FLAT, 0.07, "male", 60, 25)
    assert w[1] / w[0] == pytest.approx(math.exp(0.010 - 0.07))


def test_a_share_counts_a_part_of_a_year_in_proportion() -> None:
    assert share(W, 0, 4) == pytest.approx(1.0)
    assert share(W, 0, 2.5) == pytest.approx(0.8)
    assert share(W, 3, 4) == pytest.approx(0.1)
    assert share(W, 2, 2) == 0.0


def test_a_quantile_is_counted_from_the_oldest_day_of_the_part() -> None:
    assert years_ago(W, 0, 4, 0.0) == pytest.approx(4.0)
    assert years_ago(W, 0, 4, 1.0) == pytest.approx(0.0)
    assert years_ago(W, 0, 4, 0.1) == pytest.approx(3.0)
    assert years_ago(W, 1, 3, 0.4) == pytest.approx(2.0)
    for q in (0.05, 0.3, 0.77):
        t = years_ago(W, 0.5, 3.5, q)
        assert share(W, t, 3.5) / share(W, 0.5, 3.5) == pytest.approx(q)


def test_the_years_drawn_follow_the_weights_and_none_is_further_back_than_the_curve() -> None:
    w = weights(TABLE, 0.07, "male", 80, 25)
    n = 20000
    years = Counter(int(years_ago(w, 0, 25, (i + 0.5) / n)) for i in range(n))
    for k, weight in enumerate(w):
        assert years[k] / n == pytest.approx(weight / sum(w), abs=0.001)
    assert max(years) == 24
```

- [ ] **Step 3: Run** `uv run pytest tests/test_onset_age.py -q`. Expected: fails on the import.
- [ ] **Step 4: Implement** the four functions. No draw, no date, no condition's name: any condition's table fits.
  The module docstring gives the formula, what the term for deaths is for, and plan call 1.
- [ ] **Step 5: Run** the file (passes), then the gates. The cohort is unchanged: nothing calls the module yet.
- [ ] **Step 6: Commit** the three files: "The age at onset from yearly rates, as pure functions (#20)".

### Task 3: The coagulation profile

**Files:**
- Create: `synthetichealthdata/cohort/coagulation.py`, `tests/test_coagulation.py`
- Modify: `cohort/analytes.py` (near the INR, line 258), `cohort/panels.py`, `cohort/hl7_codes.py` (`LOINC`),
  `cohort/monitoring.py:346-356`, `tests/test_loinc_release.py` (`PROPERTIES`, `WORDS`)

**Interfaces:**
- Produces:
  - Analytes `pt` ("Prothrombin time", `s`, 9 to 13), `aptt` ("APTT", `s`, 25 to 38) and `fibrinogen` ("Fibrinogen",
    `g/L`, 1.7 to 4.5, one decimal), the same for both sexes (the design's call 1, with its two sources).
  - `PANELS["COAG"] = ("Coagulation profile", "HM", ("pt", "inr", "aptt", "fibrinogen"))`.
  - `coagulation.measured` (below): the results in the order of `analytes`. The INR is `physiology.measure`'s,
    from `rng`. `own` is the patient's stream, read from its start at every call, so the usual APTT and fibrinogen
    are the same at every collection; their variation of the day comes from `rng`.

```python
def measured(
    record: PatientRecord, usual: Baseline, history_start: date, day: date, analytes: tuple[str, ...],
    effects: dict[str, Any], rng: random.Random, laboratory: dict[str, Any] | None, own: random.Random,
) -> tuple[Result, ...]: ...
```

- [ ] **Step 1: Write the failing tests**

```python
def test_the_profile_is_four_tests_in_the_haematology_section() -> None:
    assert PANELS["COAG"] == ("Coagulation profile", "HM", ("pt", "inr", "aptt", "fibrinogen"))
    assert ANALYTES["pt"].interval("female", 70) == (9, 13)
    assert ANALYTES["aptt"].interval("male", 70) == (25, 38)
    assert ANALYTES["fibrinogen"].interval("male", 70) == (1.7, 4.5)
    assert all(key in LOINC for key in PANELS["COAG"][2])


def test_the_pt_follows_the_inr_as_printed(patient) -> None:  # any adult of a small cohort
    record, usual = patient
    for n in range(200):
        by = {r.analyte: r for r in _profile(record, usual, n)}
        assert by["pt"].value == round(by["inr"].value * 11)
        assert [r.analyte for r in _profile(record, usual, n)] == ["pt", "inr", "aptt", "fibrinogen"]


def test_about_one_result_in_twenty_is_outside_its_interval(patients) -> None:  # 400 adults, one profile each
    for key in ("aptt", "fibrinogen"):
        flags = [r.flag for record, usual in patients for r in _profile(record, usual, 0) if r.analyte == key]
        assert 0.90 <= flags.count("N") / len(flags) <= 0.99


def test_a_patient_has_a_usual_value_of_their_own(patients) -> None:
    """Two profiles of one patient are nearer each other than those of two patients."""
    first = [_value(record, usual, 0, "aptt") for record, usual in patients]
    second = [_value(record, usual, 1, "aptt") for record, usual in patients]
    assert statistics.correlation(first, second) > 0.4
```

  `patients` is a module fixture of the first 400 adults of `CohortSpec(seed=4, patients=400, child_share=0.0)`,
  as `draw_patient` gives them, and `patient` the first. `_profile(record, usual, n)` calls `coagulation.measured`
  for the day `START + n` with `rng = stream(4, "advised check", record.person.id, day.isoformat(), "COAG")` and
  `own = stream(4, "coagulation", record.person.id)`.
- [ ] **Step 2: Run** `uv run pytest tests/test_coagulation.py -q`. Expected: fails on the import.
- [ ] **Step 3: The codes.** Read the three LOINC codes from the release under `seed_data/LOINC/` (git ignores it;
  the comment in `hl7_codes.py` near the eGFR says how the last ones were read): status ACTIVE, property Time for the
  two in seconds and MCnc for fibrinogen, in platelet poor plasma by a coagulation assay. Add them to `LOINC` with a
  dated comment, `"s": {"Time"}` to `PROPERTIES`, and each analyte's words to `WORDS` in words of our own.
  `uv run pytest tests/test_loinc_release.py -q` passes with the release present.
- [ ] **Step 4: Implement.** The analytes and the panel; `coagulation.measured` (plan call 4: the middle of the
  interval, a standard deviation of 0.8 of a quarter of the width for the usual value and 0.6 of it for the day;
  `child_results.result(key, value, sex, age)` makes each `Result` with the recorded age of the day); and in
  `_episodes` a branch for `code == "COAG"` that calls it with
  `stream(seed, "coagulation", record.person.id)` as `own`.
- [ ] **Step 5: Run** the file (passes), then the gates. Nobody has the panel yet: the pinned digests pass.
- [ ] **Step 6: Commit** by name: "A coagulation profile: PT, INR, APTT and fibrinogen (#20)".

### Task 4: The rules of the course (`fibrillation.py`)

**Files:**
- Create: `synthetichealthdata/cohort/fibrillation.py`, `tests/test_fibrillation.py`
- Modify: `synthetichealthdata/data/cohort.toml` (`[onset.atrial_fibrillation]`, the course's values)

**Interfaces:**
- Produces (all in `fibrillation.py`; the dataclasses frozen, each field with a docstring):
  - `CONCEPT = "atrial_fibrillation"`; `NEW = "new atrial fibrillation"` (the reason of its collection).
  - The dataclasses below. `Onset` is every draw of the event; its `days` are the uniform draws for the
    collection, the results visit, the echocardiogram and the review. A `Visit` is of kind `"diagnosis"` or
    `"results"`. `Course.planned` is as `kidney_diagnosis.Course.planned`.

```python
class Onset:
    due: date
    symptom: str | None
    rate: int
    start: float
    drug: float
    days: tuple[float, float, float, float]
    uncoded: float

class Visit:
    day: date
    kind: str
    tests: tuple[date, ...] = ()

class Decision:
    day: date
    stroke: tuple[int, tuple[str, ...]]
    bleeding: tuple[int, tuple[str, ...]]
    started: str | None
    reason: str | None

class Course:
    onset: Onset
    cfg: dict[str, Any]
    diagnosed: date | None = None
    entry: ConditionEntry | None = None
    collections: tuple[tuple[date, tuple[str, ...], str], ...] = ()
    visits: tuple[Visit, ...] = ()
    pressure: tuple[int, int] | None = None
    decision: Decision | None = None
    started: tuple[MedicationEntry, ...] = ()
    stopped: tuple[tuple[str, date], ...] = ()
    echo: date | None = None
    kidney_every: tuple[date, int] | None = None

    def planned(self, plan: Callable[[date, str, str], None]) -> None: ...

def bleeding_score(
    record: PatientRecord, day: date, systolic: int, results: Mapping[str, Result]
) -> tuple[int, tuple[str, ...]]: ...
```

  - `score(record: PatientRecord, day: date) -> tuple[int, tuple[str, ...]]`: the conditions active on `day`. Items,
    in this order and these words: "age 65 to 74" (1) or "age 75 or over" (2), "heart failure", "hypertension",
    "diabetes", "coronary disease" (`ischaemic_heart_disease`), 1 each.
  - `bleeding_score` (above): "age over 65", "systolic pressure over 160", "creatinine 200 umol/L or more" or
    "dialysis", and "haemoglobin {printed} g/L" where its flag is low; 1 each (call 4 of the design). A result that
    is not in `results` counts nothing.
  - `chance(stroke: int, bleeding: int, age: int, cfg: Mapping[str, Any]) -> float`.
  - `reason(stroke: int, bleeding: int, age: int) -> str`: "score 0", else "bleeding" where `bleeding > stroke`,
    else "fall" from 85, else "score 1" at 1, else "prefers" (call 5 of the design, and plan call 8).
  - `label_dose(drug: str, age: int, creatinine: float, egfr: float) -> str | None`: the strength, or None where the
    drug does not start at this kidney function.
  - `anticoagulant(u: float, age: int, creatinine: float, egfr: float, egfr_now: float) -> str`: the drug by the
    cohort's PBS shares (`calibration_medicines()["anticoagulant"]["drugs"]` without warfarin), among those with a
    `label_dose` at the start and allowed at `egfr_now` (`medicines.min_egfr`); "warfarin" where none is.
  - `pbs_met(record: PatientRecord, day: date) -> bool`: age 75 or over, hypertension, diabetes or heart failure on
    `day` (the restriction's risk factors, care note 3.1; a stroke is not in the cohort).

- [ ] **Step 1: The values.** Add these to `[onset.atrial_fibrillation]`, each with the design's source or
  "judgement" (the rates are medians with their quartiles; `anticoagulant_at` is by a score of 0, 1, and 2 or more):

```toml
without_symptoms = 0.4
symptoms = { palpitations = 51.7, "breathlessness on exertion" = 41.6, tiredness = 18.9, dizziness = 16.0 }
rate_with_symptoms = [86, 72, 110]
rate_without_symptoms = [80, 70, 95]
rate_at_most = 110
rate_treated_from = 90
anticoagulant_at = [0.0, 0.2, 0.85]
anticoagulant_from_85 = 0.63
bleeding_higher_odds = 0.53
recent_test_days = 90
collected_days = [1, 3]
results_days = [4, 8]
repeat_days = 42
echo_days = [14, 42]
echo_recent_days = 730
review_after_echo_days = [3, 14]
review_days = [28, 42]
kidney_every_days = 182
kidney_every_egfr = [30, 50]
pulse_fall = 15
pulse_fall_days = 14
reason_stopped = "stopped when an anticoagulant started"
```

  And a table `[onset.atrial_fibrillation.dose]` with the design's rule ("The medicines"; rulings 7 and 8):
  apixaban 5 mg, 2.5 mg from 80 with a creatinine of 133 or more; rivaroxaban 20 mg, 15 mg at an eGFR of 30 to 49,
  none below 30 at a start; dabigatran 150 mg, 110 mg from 75 or at an eGFR of 30 to 50. The lower limits of
  apixaban (25) and dabigatran (30) stay in `[prescribing.min_egfr]`.
- [ ] **Step 2: Write the failing tests.** Hand-made records as `tests/test_kidney_onset.py` makes them.

```python
CFG = parameters()["onset"]["atrial_fibrillation"]


def test_the_stroke_score_counts_what_is_on_record_that_day() -> None:
    day = date(2025, 3, 3)
    assert score(_record(age=60), day) == (0, ())
    assert score(_record(age=72, has=["hypertension"]), day) == (2, ("age 65 to 74", "hypertension"))
    assert score(_record(age=88, has=["heart_failure", "type_2_diabetes", "ischaemic_heart_disease"]), day) == (
        5, ("age 75 or over", "heart failure", "diabetes", "coronary disease"))  # fmt: skip
    later = _record(age=60, has=["hypertension"], onset=day + timedelta(days=1))
    assert score(later, day) == (0, ())  # not yet on record


def test_the_bleeding_score_counts_what_stays_after_what_can_be_corrected() -> None:
    day = date(2025, 3, 3)
    well = {"creatinine": _result("creatinine", 88), "haemoglobin": _result("haemoglobin", 139, flag="N")}
    assert bleeding_score(_record(age=65), day, 150, well) == (0, ())
    assert bleeding_score(_record(age=66), day, 160, well) == (1, ("age over 65",))
    low = well | {"haemoglobin": _result("haemoglobin", 108, flag="L")}
    assert bleeding_score(_record(age=68), day, 161, low) == (
        3, ("age over 65", "systolic pressure over 160", "haemoglobin 108 g/L"))  # fmt: skip
    high = well | {"creatinine": _result("creatinine", 200)}
    assert bleeding_score(_record(age=50), day, 120, high) == (1, ("creatinine 200 umol/L or more",))
    assert bleeding_score(_record(age=50, has=["haemodialysis"]), day, 120, {}) == (1, ("dialysis",))
    on_aspirin = _record(age=50, takes=["antiplatelet", "nsaid"])
    assert bleeding_score(on_aspirin, day, 120, well) == (0, ())  # both stop with the start


def test_the_chance_of_an_anticoagulant_is_the_ruled_one() -> None:
    assert chance(0, 0, 70, CFG) == 0.0
    assert chance(1, 1, 70, CFG) == 0.2
    assert chance(2, 1, 70, CFG) == 0.85
    assert chance(4, 2, 84, CFG) == 0.85
    assert chance(3, 1, 85, CFG) == 0.63
    assert chance(1, 2, 70, CFG) == pytest.approx(0.117, abs=0.001)  # the odds times 0.53
    assert chance(2, 3, 70, CFG) == pytest.approx(0.750, abs=0.001)
    assert chance(2, 3, 86, CFG) == pytest.approx(0.474, abs=0.001)
    assert chance(0, 1, 70, CFG) == 0.0


def test_the_reason_where_none_starts_is_the_first_that_applies() -> None:
    assert reason(0, 1, 90) == "score 0"
    assert reason(1, 2, 90) == "bleeding"
    assert reason(3, 1, 85) == "fall"
    assert reason(1, 1, 70) == "score 1"
    assert reason(2, 1, 84) == "prefers"


def test_the_dose_is_the_labels_for_the_age_and_the_kidneys() -> None:
    assert label_dose("apixaban", 70, 90, 74) == "5 mg"
    assert label_dose("apixaban", 80, 133, 40) == "2.5 mg"
    assert label_dose("apixaban", 80, 132, 40) == "5 mg"
    assert label_dose("apixaban", 79, 150, 40) == "5 mg"
    assert label_dose("apixaban", 70, 250, 24) is None
    assert label_dose("rivaroxaban", 70, 90, 50) == "20 mg"
    assert label_dose("rivaroxaban", 70, 110, 49) == "15 mg"
    assert label_dose("rivaroxaban", 70, 150, 30) == "15 mg"
    assert label_dose("rivaroxaban", 70, 180, 29) is None
    assert label_dose("dabigatran", 74, 90, 51) == "150 mg"
    assert label_dose("dabigatran", 75, 90, 80) == "110 mg"
    assert label_dose("dabigatran", 60, 120, 50) == "110 mg"
    assert label_dose("dabigatran", 60, 200, 29) is None


def test_the_drug_is_one_the_kidneys_allow_then_and_at_the_end_and_warfarin_where_none_is() -> None:
    assert anticoagulant(0.0, 70, 90, 74, 70) == "apixaban"
    assert anticoagulant(0.999, 70, 90, 74, 70) == "dabigatran"
    assert anticoagulant(0.999, 70, 110, 45, 28) == "rivaroxaban"  # dabigatran not at the end of the history
    assert anticoagulant(0.5, 70, 300, 12, 10) == "warfarin"
    drugs = Counter(anticoagulant((i + 0.5) / 1000, 70, 90, 74, 70) for i in range(1000))
    assert drugs["apixaban"] / 1000 == pytest.approx(0.63, abs=0.005)
    assert drugs["rivaroxaban"] / 1000 == pytest.approx(0.32, abs=0.005)
    assert "warfarin" not in drugs


def test_the_pbs_item_needs_one_of_the_restrictions_risk_factors() -> None:
    day = date(2025, 3, 3)
    assert not pbs_met(_record(age=70, has=["ischaemic_heart_disease"]), day)
    assert pbs_met(_record(age=75), day)
    assert pbs_met(_record(age=50, has=["hypertension"]), day)
```

- [ ] **Step 3: Run** `uv run pytest tests/test_fibrillation.py -q`. Expected: fails on the import.
- [ ] **Step 4: Implement.** Where the bleeding score is the higher, `chance` is `odds / (1 + odds)` with
  `odds = 0.53 * p / (1 - p)`. `Course.planned` and the dataclasses as given; `applied` comes in Task 5.
- [ ] **Step 5: Run** the file (passes), then the gates.
- [ ] **Step 6: Commit** by name: "The rules of atrial fibrillation found by the GP: scores, chance, dose (#20)".

### Task 5: The medicines of the course

**Files:**
- Modify: `synthetichealthdata/data/cohort.toml` (`[medicines.rate_ccb]`, `[unii]`, `[dosing]`),
  `synthetichealthdata/data/cohort_calibration.toml` (regenerated), `cohort/medicines.py` (after `_dosed`),
  `cohort/fibrillation.py`, `tests/test_fibrillation.py`

**Interfaces:**
- Consumes: `kidney_diagnosis._start(record, drug_class, day, rng, egfr_now, low=True) -> list[MedicationEntry]`,
  `medicines._entry`, `_dosed`, `_strengths`, `strength_of`, `advice._started_on_advice`,
  `adult_onset.with_condition`, and `kidney_diagnosis.without(record, drug_class, day, reason) ->
  tuple[PatientRecord, str | None]` (the stopped drug's name or None), which `fibrillation.py` imports.
- Produces:
  - `medicines.at_strength(m: MedicationEntry, strength: str, directions: str | None = None) -> MedicationEntry`:
    the PBS item of the drug with that strength, its form, and the directions given or else those of `[dosing]`.
    Raises `ValueError` where the drug has no item of that strength.
  - In `fibrillation.py`:

```python
def rate_control(
    record: PatientRecord, day: date, rate: int, rng: random.Random, egfr_now: float
) -> list[MedicationEntry]: ...

def anticoagulated(
    record: PatientRecord, day: date, drug: str, strength: str | None, u: float
) -> MedicationEntry: ...

def stopped(record: PatientRecord, course: Course) -> PatientRecord: ...

def applied(record: PatientRecord, course: Course) -> PatientRecord: ...
```

  - `rate_control`: none below `rate_treated_from`, none for one who takes digoxin; for one who takes a beta
    blocker, or has asthma and heart failure, digoxin 62.5 micrograms daily; with asthma, diltiazem controlled
    release 180 mg daily; with heart failure, `_start` with `"beta_blocker"` (the cohort's beta blocker for heart
    failure at its lowest strength, call 6 of the design); otherwise metoprolol tartrate, its 50 mg tablet, "half a
    tablet twice daily". One draw from `rng` seeds what the rule draws, whatever the patient; the code is left off
    at `[coding] uncoded_medicines`, as `_start` does.
  - `anticoagulated`: the entry at `strength` (`at_strength`), or for warfarin as `_dosed` draws it; its PBS item
    only where `pbs_met` (warfarin's is unrestricted and stays).
  - `stopped`: the record without the classes in `course.stopped` from their day, by `without`, with
    `reason_stopped`.
  - `applied`: the condition, `stopped`, and `course.started` through `_started_on_advice`. The record itself where
    `course.entry` is None.

- [ ] **Step 1: Diltiazem.** In `cohort.toml`: a class `[medicines.rate_ccb]` with `atc = ["C08DB01"]` and
  `drugs = { diltiazem = 1.0 }` (in no `[treatment]` table: only this course starts it); its UNII read from FDA's
  Global Substance Registration System as the comment above `[unii]` says, with the INN number beside it;
  `[dosing.directions]` "daily". Then the calibration, as the runbook's section 6 says
  (`uv sync --extra calibrate`, `uv run python -m synthetichealthdata.cohort.calibrate`).
  **`git diff --stat` and `git diff` of `cohort_calibration.toml` must show one added table,
  `[medicines.rate_ccb]`, and no other line changed.** If another line changes (a newer release of the supply
  data), stop: put the table back as it was and report to the maintainer. The 180 mg controlled release item must be
  among its strengths (care note 3.2 names 1312C).
- [ ] **Step 2: Write the failing tests** (in `tests/test_fibrillation.py`)

```python
def test_a_rate_under_90_is_left_alone() -> None:
    assert rate_control(_record(age=70), DAY, 89, random.Random(1), 70.0) == []


def test_metoprolol_starts_as_half_a_50_mg_tablet_twice_a_day() -> None:
    (m,) = rate_control(_record(age=70), DAY, 90, random.Random(1), 70.0)
    assert (m.drug, m.pbs_code, m.directions) == ("metoprolol tartrate", "1324Q", "half a tablet twice daily")
    assert (m.strength, m.started) == ("50 mg", DAY)


def test_with_asthma_it_is_diltiazem_and_never_a_beta_blocker() -> None:
    (m,) = rate_control(_record(age=70, has=["asthma"]), DAY, 104, random.Random(1), 70.0)
    assert (m.drug, m.strength, m.directions) == ("diltiazem", "180 mg", "daily")
    assert m.pbs_code == "1312C"  # the controlled release 180 mg item (care note 3.2; the calibration has it)


def test_one_who_takes_a_beta_blocker_or_has_asthma_and_heart_failure_gets_digoxin() -> None:
    for record in (_record(age=70, takes=["beta_blocker"]), _record(age=70, has=["asthma", "heart_failure"])):
        (m,) = rate_control(record, DAY, 100, random.Random(1), 70.0)
        assert (m.drug, m.pbs_code, m.directions) == ("digoxin", "2605D", "daily")  # 62.5 micrograms
    assert rate_control(_record(age=70, takes=["digoxin"]), DAY, 100, random.Random(1), 70.0) == []


def test_heart_failure_without_a_beta_blocker_gets_one_indicated_for_it_at_its_lowest_strength() -> None:
    allowed = parameters()["prescribing"]["indicated"]["heart_failure"]["beta_blocker"]
    for seed in range(40):
        (m,) = rate_control(_record(age=70, has=["heart_failure"]), DAY, 100, random.Random(seed), 70.0)
        assert m.drug in allowed
        assert m.strength == _lowest(m.drug)  # as test_kidney_onset finds the lowest strength


def test_the_anticoagulant_has_its_item_only_where_the_restriction_is_met() -> None:
    covered = anticoagulated(_record(age=76), DAY, "apixaban", "5 mg", 0.5)
    assert (covered.strength, covered.directions, covered.pbs_code) == ("5 mg", "twice daily", "2735Y")
    private = anticoagulated(_record(age=70, has=["ischaemic_heart_disease"]), DAY, "apixaban", "5 mg", 0.5)
    assert private.pbs_code is None and private.strength == "5 mg"
    assert anticoagulated(_record(age=60), DAY, "warfarin", None, 0.5).pbs_code is not None


def test_applied_puts_the_course_on_a_record_and_nothing_before_its_days() -> None:
    record = _record(age=72, has=["hypertension"], takes=["antiplatelet", "nsaid"])
    entry = ConditionEntry(CONCEPT, "Atrial fibrillation", None, DAY)
    drug = anticoagulated(record, DAY + timedelta(days=6), "apixaban", "5 mg", 0.5)
    stops = (("antiplatelet", drug.started), ("nsaid", drug.started))
    course = Course(_onset(DAY), CFG, diagnosed=DAY, entry=entry, started=(drug,), stopped=stops)
    after = applied(record, course)
    assert after.taking(DAY) == record.taking(DAY)
    assert {m.drug_class for m in after.taking(drug.started)} == {"anticoagulant"}
    assert any(c.concept == CONCEPT and c.onset == DAY for c in after.conditions)
    assert applied(record, Course(_onset(DAY), CFG)) == record
```

- [ ] **Step 3: Run** the file. Expected: the new tests fail on the import.
- [ ] **Step 4: Implement** `at_strength`, then the four functions of `fibrillation.py`.
- [ ] **Step 5: Run** the file (passes), then the gates. Nobody takes diltiazem yet: the pinned digests pass.
- [ ] **Step 6: Commit** by name: "The medicines of atrial fibrillation found by the GP; diltiazem (#20)".

### Task 6: The course, played on the record (no commit: Task 7 commits both)

**Files:**
- Create: `synthetichealthdata/cohort/fibrillation_course.py`, `tests/test_fibrillation_course.py`
- Modify: `cohort/physiology.py` (`Baseline`, after `glomerular`), `cohort/monitoring.py:81-193,296-323`,
  `cohort/simulate.py` (the loop near line 152, `unfound`, the glomerular draw, `course()`),
  `tests/test_treatment.py:48` (plan call 9)

**Interfaces:**
- Consumes: Tasks 2, 4 and 5; `kidney_diagnosis.free_day`, `span`; `monitoring._episodes`;
  `visits.blood_pressure(record, day, rng, cfg) -> tuple[int, int]`; `child_results.from_quartiles`.
- Produces:
  - `Baseline.fibrillation: fibrillation.Course | None = None`.
  - In `fibrillation_course.py`. `begins` gives the event of a diagnosis by the GP in the history, or None and the
    years before the as-of date that it began; `draw` takes ten draws, whatever the patient:

```python
Played = tuple[PatientRecord, Baseline]

def begins(
    spec: CohortSpec, index: int, age: int, sex: str, place: float, years_before: float, end: date
) -> tuple[Onset | None, float]: ...

def draw(rng: random.Random, due: date, cfg: dict[str, Any]) -> Onset: ...

def played(
    seed: int, onset: Onset, record: PatientRecord, usual: Baseline, history_start: date, end: date,
    egfr_now: float,
) -> Played: ...

def beside(
    onset: Onset | None,
    others: Callable[[PatientRecord, Course | None], Played],
    play: Callable[[PatientRecord, Baseline], Played],
    record: PatientRecord,
) -> Played: ...
```

**What each does**

`begins`. `cfg` is `[onset.atrial_fibrillation]`; a remote practice's rates are not merged; the day it gives is
before `end`.

```python
longest = int(min(25, max(1, age - 18)))
w = onset_age.weights(cfg, cfg["excess_deaths"], sex, age, longest)
gone = (spec.as_of - end).days / 365.25  # the years since a patient died
inside = onset_age.share(w, gone, spec.history_years)
before = onset_age.share(w, spec.history_years, longest)
gp = inside / (inside + before) * cfg["gp_share"]
```

Where `place < gp`: with `q = place / gp`, the day is the as-of date less
`onset_age.years_ago(w, gone, spec.history_years, q)` years, and the event is `draw` on
`stream(spec.seed, "fibrillation onset", index)` for that day. If the patient's age that day (`age` less the whole
years ago) is under 65 and the event has a symptom, it is no diagnosis of F1: the onset is
`onset_age.years_ago(w, spec.history_years, longest, q)` (plan call 2). Any other `place` gives the same with
`(place - gp) / (1 - gp)` for `q`. Where `before` is 0 (a patient of 18 to 21 with a three-year history) an onset
that is not the GP's keeps `years_before`.

`draw`: the symptom (None at `without_symptoms`, else one of `symptoms` by its weight); the rate, from the quartiles
of its kind, **cut at `rate_at_most`, not clamped**: one uniform draw `u` read off the part of the log-normal curve
at or under 110 (`statistics.NormalDist`); then `start`, `drug`, the four `days` and `uncoded`.

`played`, each step on the record as `applied` leaves it after the step before, on the stream
`"fibrillation course"` of `record.person.id`; a step on or after `end` is left out with everything after it:

1. The diagnosis on `free_day(record, onset.due)`: the condition (its ICD-11 entity left off where `onset.uncoded`
   is below `[coding] uncoded_conditions`), a `Visit(day, "diagnosis")`, the stroke score, and `rate_control`.
2. The tests owed: FBC, EUC, TFT, and at a score of 1 or more LFT and COAG, without those collected in the
   `recent_test_days` before (read from `_episodes` of the record so far, as `adult_onset.py:243-249` does). One
   collection, reason `NEW`, on a free working day `collected_days` after the diagnosis.
3. The echocardiogram's day, `echo_days` after the diagnosis (`Course.echo`; Task 7 writes the report).
4. The deciding visit: with tests owed, a `Visit(day, "results", tests=(the collection's day,))` on a free working
   day that is `results_days` after the diagnosis, after the day the report was issued and no day of a collection;
   without, the diagnosis itself. The pressure of that visit is read here (`visits.blood_pressure`) and kept in
   `Course.pressure`. The results are the collection's, or the last on record before the visit. Then
   `bleeding_score`, `chance`, and a start where `onset.start` is below it: `anticoagulant`, `label_dose`,
   `anticoagulated`, and `("antiplatelet", day)` and `("nsaid", day)` in `Course.stopped`. Else `reason`.
5. A panel of the collection with a result outside its interval is collected again `repeat_days` after the
   collection, alone, reason "repeat of an abnormal result".
6. Where a direct anticoagulant starts at an eGFR of `kidney_every_egfr`: `Course.kidney_every = (day, 182)`.

`beside`, as `kidney_onset.beside` does it for diabetes and kidney disease: where no event, `others(record, None)`
alone. Else, up to `kidney_onset.ROUNDS` times: `others` on the record, beside the course of the round before (none
at first), then `play` on what it gives; where the course `play` gives is that of the round before, done; else
`RuntimeError` naming the patient. From the second round on, `others` gets `fibrillation.stopped(record, course)`
and the course: the other courses then read this one's collections (a kidney course must respond to an eGFR below 60
in them) and the creatinine without the NSAID it stopped. Nothing else of this course moves a result (`[effects]`).
`Course.stopped` names both classes at every start, taken or not, so that the course is the same in the round in
which the NSAID is already stopped. `play` starts a new course whatever `usual.fibrillation` holds.

`monitoring`: `_collection_times` takes `fibrillation: fibrillation.Course | None = None`, calls its `planned`,
counts its collections as tests had (the loop at line 150, for both courses), and from the day of `kidney_every`
takes the shorter of the interval and its days. `_episodes` passes it, and the patient is `stepped`; the routine
walk is `"diabetes routine"`, else `"kidney routine"`, else `"fibrillation routine"`.

`simulate.py`: in the loop, after the branch of diabetes, `begins` gives `begun` and `years_before` for this
concept, with `continue` where `begun` is not None; `unfound` gets `fibrillation.CONCEPT` where `begun` is not None;
the glomerular draw is taken only where `begun` is None too. In `course()`, the call of `kidney_onset.beside` becomes
a function `others(r, f)` that plays it on `replace(baseline, fibrillation=f)`, which `with_diabetes` takes as a
fourth argument in place of the `baseline` of the closure; `fibrillation_course.beside` is called with it.

- [ ] **Step 1: Write the failing tests.** `SPEC = CohortSpec(seed=4, patients=9000, child_share=0.0)`;
  `GRID = [(i + 0.5) / 2000 for i in range(2000)]`; a module fixture `drawn` of `(record, baseline.fibrillation)`
  for every adult with a course; and a helper `_forced(monkeypatch, index, due)` that replaces
  `fibrillation_course.begins` so that the adult `index` is diagnosed on `due`, for the rare cases.

```python
@pytest.mark.parametrize(("age", "sex"), [(58, "male"), (70, "female"), (80, "male"), (90, "female")])
def test_the_gp_diagnoses_the_curves_share_inside_the_history_times_the_gps_share(age: int, sex: str) -> None:
    w = onset_age.weights(CFG, CFG["excess_deaths"], sex, age, 25)
    expected = onset_age.share(w, 0, SPEC.history_years) * CFG["gp_share"]
    expected *= CFG["without_symptoms"] if age < 65 else 1.0
    found = [begins(SPEC, i, age, sex, place, 9.0, SPEC.as_of)[0] for i, place in enumerate(GRID, 1)]
    error = math.sqrt(expected * (1 - expected) / len(GRID))
    assert abs(sum(f is not None for f in found) / len(GRID) - expected) <= 3 * error + 1 / len(GRID)


@pytest.mark.parametrize("years", [1.0, 3.0, 5.0])
def test_every_onset_is_where_todays_draw_could_put_it(years: float) -> None:
    spec = replace(SPEC, history_years=years)
    start = spec.as_of - timedelta(days=round(years * 365.25))
    for age in range(18, 101):
        longest = min(25.0, max(1.0, age - 18))
        for place in (0.0, 0.01, 0.2, 0.5, 0.99, 1.0):
            found, ago = begins(spec, age, age, "female", place, years + 0.5, spec.as_of)
            if found is not None:
                assert start <= found.due < spec.as_of
            elif longest > years:
                assert years <= ago <= longest
            else:
                assert ago == years + 0.5


def test_the_rate_at_the_ecg_is_110_or_under_and_its_median_is_that_of_the_cut_curve() -> None:
    events = [draw(random.Random(i), date(2025, 3, 3), CFG) for i in range(4000)]
    assert max(e.rate for e in events) <= 110
    assert sum(e.symptom is None for e in events) / 4000 == pytest.approx(0.4, abs=0.03)
    assert statistics.median(e.rate for e in events if e.symptom) == pytest.approx(79, abs=2)
    assert sum(e.rate == 110 for e in events) / 4000 < 0.02  # cut, not clamped
```

  And over `drawn` (each a test of its own, named for what it holds):
  - nothing of the course is dated before the diagnosis or on or after the end: every visit, collection,
    `started` and `stopped` day `d` has `diagnosed <= d < end`; the condition's onset is `diagnosed`;
  - nobody with a score of 0 starts; nobody with a rate under 90 starts a medicine for the rate; nobody with asthma
    starts a beta blocker; nobody takes two beta blockers; nobody takes an antiplatelet or an NSAID on or after the
    day an anticoagulant starts;
  - at a score of 1, at 2 or more under 85, and from 85, the number started is within 3 standard errors of the
    sum of `chance(...)` over those patients; `decision.reason` is `reason(...)` of its scores where none started,
    None where one did;
  - COAG is in the collection exactly where the score is 1 or more; no panel of it was collected in the 90 days
    before the diagnosis; a panel repeated has a result outside its interval in the first collection;
  - every anticoagulant started is at `label_dose` of the results the decision read, and is allowed at the eGFR of
    the end of the history; warfarin only where `anticoagulant` gives it; a PBS item on a direct anticoagulant
    exactly where `pbs_met`;
  - with `kidney_every`, no two EUC after its day are more than 182 days and a routine interval's spread apart;
  - `draw_patient(SPEC, i)` twice gives the same record and course (the advice loop plays the course many times).

  And with `_forced`:
  - a diagnosis 5 days before the end: the condition, the visit and the collection are there; no decision, no
    anticoagulant, nothing dated on or after the end;
  - a diagnosis due on a day in hospital: `diagnosed` is the first working day after the discharge (Review Focus);
  - a patient on dialysis, and one whose `egfr_now` is under 15: warfarin where one starts, with an INR collected
    after its start; "dialysis" among the bleeding score's items (Review Focus);
  - a patient whose kidney disease is found in the same history: an eGFR below 60 in a collection of this course
    is among the results the kidney course responded to or made its diagnosis on; where an NSAID stopped, no result
    after that day shows it;
  - a patient whose diabetes is found in the same history has both courses, and diabetes counts in the score only
    from its diagnosis.
- [ ] **Step 2: Run** `uv run pytest tests/test_fibrillation_course.py -q`. Expected: fails on the import.
- [ ] **Step 3: Implement** in the order above: `Baseline.fibrillation`, `monitoring`, `draw`, `begins`, `played`,
  `beside`, then `simulate.py`. `wc -l synthetichealthdata/cohort/simulate.py` stays under 500.
- [ ] **Step 4: Run** the file (passes), then `tests/test_treatment.py`, `tests/test_conditions.py`,
  `tests/test_clinical_consistency.py` and `tests/test_history.py`. In
  `test_each_condition_is_treated_in_the_2025_shares` leave out the patients with a course, where diabetes found in
  a history is left out (plan call 9). The two pinned digests fail now, and nothing else may: say which tests fail
  and why before going on.
- [ ] **Step 5: No commit.** The record of a drawn patient has visits without notes until Task 7.

### Task 7: The notes, the echocardiogram, and what follows the date

**Files:**
- Create: `synthetichealthdata/cohort/fibrillation_notes.py`, `tests/test_fibrillation_notes.py`
- Modify: `cohort/model.py` (`PatientRecord`), `cohort/fibrillation.py` (`applied`, `pulse`), `cohort/scans.py:143`,
  `cohort/notes.py:42-43`, `cohort/onset_notes.py:78`, `cohort/kidney_notes.py:166-170`, `cohort/simulate.py`
  (`course()`, after the kidney documents), `tests/test_children.py:47,474`, `tests/test_diabetes_letters.py:400`
  if it moves

**Interfaces:**
- Consumes: `kidney_notes._note` (`kidney_notes.py:147`) with `key="AF"`, the pressure of the course and what
  was examined; `kidney_notes.printed(r)`; `onset_notes.beside_the_notes(written, record, lasts)`;
  `rendering.Context(record, day).results()`.
- Produces:
  - `PatientRecord.irregular_from: tuple[date, int, date | None] | None = None`: the day the GP found atrial
    fibrillation in the history, the rate at the ECG, and the day a medicine for the rate started. How the record
    was drawn, as `MedicationEntry.check_after` is: written nowhere. `applied` sets it.
  - `fibrillation.pulse(record: PatientRecord, day: date, drawn: int) -> tuple[int, str]`: the rate and "regular"
    or "irregularly irregular". Before the diagnosis, or with `irregular_from` None: `drawn`, and the rhythm by
    whether the condition is active on `day` (so a patient who had it before the history reads as today). From the
    diagnosis: plan call 5. The three note writers call it with the draw they take today.
  - `scans.echocardiogram(ctx, rng, zone, number, failing: bool = True) -> Document`: with `failing=False` the
    report of atrial fibrillation without heart failure (the design's step 3): indication "Atrial fibrillation.
    Assess left ventricular function and left atrial size."; a left ventricle of normal size and systolic function
    with an LVEF drawn from 55 to 65; a left atrium "mildly" or "moderately" dilated; "No significant valve
    disease."; facts `lvef`, `reduced` False and `left_atrium`. In both forms the rhythm, the atrium and the
    diastolic function go by the condition **active on `ctx.day`**.
  - `fibrillation_notes.fibrillation_documents` (below): `written` with the notes `-NOTE-AF1`, `-AF2` and so on,
    the echocardiogram where one is due (plan call 6; the heart failure form for a patient with heart failure that
    day), the review, and without the yearly review of results a note here is already about.

```python
def fibrillation_documents(
    record: PatientRecord, course: Course, written: tuple[Document, ...], rng: random.Random, zone: ZoneInfo,
    end: date,
) -> tuple[Document, ...]: ...
```

**The notes** follow the design's examples in order and facts; every number is read from the record:

- The diagnosis (A, C): S the symptom or "Attends for a blood pressure check." with the four denials; O with the
  rate of the ECG as the pulse, "Chest clear, no ankle oedema." and the line "ECG (in practice): atrial
  fibrillation, ventricular rate N, no acute ST changes."; the plan lines of A or C by the rate, the medicine
  started, the score with its items and what it recommends (0: none recommended; 1: may be considered, the benefit
  less certain; 2 or more: recommended), the tests requested by name, "Echocardiogram requested." where one is due,
  and the review. The fact `"visit"` is the symptom, or "blood pressure check".
- The results (B, E, F, G): the results as printed (`printed`), any outside its interval named and "to be repeated
  in six weeks"; O with `Course.pressure`; both scores with their items; then the start with drug, strength and
  directions and "Bleeding advice given.", with "Aspirin stopped." or the NSAID by name where one stopped; or the
  words of the reason (E, F, G; plan call 8).
- The review (D): the echocardiogram's date and findings from its facts; "rate controlled" where a medicine for the
  rate is taken; "Alcohol and exercise discussed." Its day: `review_after_echo_days` after the report, or
  `review_days` after the diagnosis where the course has no echocardiogram of its own.

- [ ] **Step 1: Write the failing tests** over the `drawn` of Task 6 (shared through `tests/conftest.py` or
  redrawn; say which):
  - the notes of a course are numbered from 1 in the order of their days, and none is dated on or after the end;
  - every result a results note prints is in `record.episodes` on the day the note names, as `printed` gives it;
    the four of the coagulation profile are there where the score is 1 or more;
  - every deciding note names "CHA2DS2-VA N" and "HAS-BLED N" with the items of `course.decision`, and where none
    started holds the words of its reason; where one started it names the drug, the strength and the directions
    of the entry on the record;
  - no document dated before the diagnosis holds "irregularly irregular" or "atrial fibrillation"; every note from
    it on does; an echocardiogram of a heart failure patient dated before it says "sinus rhythm";
  - the pulse of the diagnosis note is `onset.rate`; a note 14 days or more after a medicine for the rate started
    has a pulse within 10 of `onset.rate - 15`;
  - the echocardiogram the review quotes is among the documents with the same LVEF and atrium; a patient with one
    in the 24 months before has no second one;
  - `write_cohort` of 300 adults with a forced patient among them, with `identity_noise` above 0, in the
    `compatible` and in the `strict` profile: the feed holds the profile's four results under their codes and the
    echocardiogram (Review Focus);
  - `cohort.sqlite`'s tables and columns are those of `main` (`FORMAT` is 11).
- [ ] **Step 2: Run** `uv run pytest tests/test_fibrillation_notes.py -q`. Expected: fails on the import.
- [ ] **Step 3: Implement**, then call `fibrillation_documents` in `course()` on
  `stream(spec.seed, "fibrillation notes", person.id)` where `usual.fibrillation` is not None.
- [ ] **Step 4: Run** the three fibrillation test files. Expected: pass.
- [ ] **Step 5: Who changed.** With `main` checked out beside the branch (`git worktree add <scratch>/main main`,
  never a `cd` into it) and `PYTHONPATH` naming one tree and then the other, write for seeds 3 and 4 a digest of
  each of 3,000 adults (`_adult_digest` of `tests/test_children.py`, one record at a time). **Every patient who has
  atrial fibrillation in neither tree has the same digest in both.** Any other difference is a defect: find it
  before going on. List the indices of the 120 pinned adults (seed 3) that differ: each has atrial fibrillation.
- [ ] **Step 6: The pins, once.** Replace the digests of `tests/test_children.py` (lines 47 and 474), and
  `FROZEN` of `tests/test_diabetes_letters.py` only if Step 5 shows its patient has atrial fibrillation, each with a
  comment dated 2026-12-29 that names the adults who changed and why.
- [ ] **Step 7: Gates.** All pass. The count is 1419 and the new tests.
- [ ] **Step 8: Commit** Tasks 6 and 7 by name: "Atrial fibrillation found by the GP during an adult's history:
  the course, its notes and its echocardiogram (#20)".

### Task 8: Measure, show, document

**Files:**
- Create (not committed): `out/review/adult_af_onset_examples.py`, `out/review/adult_af_onset_examples.md`
- Modify: `docs/cohort.md` (and its "What it does not do yet"), `docs/user/generation/03-conditions.md`,
  `04-medicines.md`, `05-pathology.md`, `06-documents.md`, `10-rulings.md`, `11-limitations.md`,
  `docs/developer/README.md` (the code map), the design ("As built: F1"), `docs/HANDOVER.md`, `docs/ROADMAP.md`

- [ ] **Step 1: Measure** on 20,000 resident adults (seed 4, `chronic_share=0.0`, `child_share=0.0`), and write the
  figures into "As built: F1" beside the design's: the share of patients with atrial fibrillation whom the GP found
  in the history (the design measured 35% in three years for every route, so about a tenth here); their ages
  against Bezabhe's; the shares started by score and from 85; the drugs and strengths; how many had a test
  repeated; and the cohort's shares of an anticoagulant, a beta blocker and digoxin among all with atrial
  fibrillation against `[treatment_targets.atrial_fibrillation]` (0.60, 0.50, 0.10). **Report them; refit
  nothing.**
- [ ] **Step 2: Examples for the maintainer**, as `out/review/adult_ckd_onset_examples.py` does it: whole courses
  (every note, the results, the report) of at least one patient for each of the design's examples A to G and each
  medicine for the rate, a repeated test, a warfarin start if the cohort has one, and one cut by the end.
- [ ] **Step 3: The documents.** What a cohort now holds and what it still does not (F2, F3, the other fifteen
  conditions' ages at onset, the non-goals); the new modules in the code map; "As built: F1" with this plan's nine
  calls and any made while building; HANDOVER and ROADMAP under 500 lines, with every figure they give (test count,
  the sizes of `simulate.py` and `analytes.py`) brought up to date.
- [ ] **Step 4: Gates**, then ReportTriage's check as the `finalcheck` skill says: the feed has reports for these
  patients, and a new panel.
- [ ] **Step 5: Commit** the documents by name, push, open the PR to `main` (issue 20; not `Closes`: F2 and F3
  remain), with the measured figures and the path of the examples in its body.
