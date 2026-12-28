# ANCA-associated vasculitis found in an adult (step D2) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or
superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A few adults develop ANCA-associated vasculitis with failing kidneys during their history, at the published
rate times `--glomerular-disease N`, with every test, note, the admission and its discharge summary, the medicines
and the nephrologist's letters, to six months after the discharge.

**Architecture:** `vasculitis.py` holds the course's dataclass and its kidney function on any day (pure functions).
`vasculitis_course.py` draws the days and values once (`begun`), plays what depends on the record and on results
(`played`) and adds the ANCA report (`with_reports`). `vasculitis_notes.py` writes the GP's notes and the urine
report, `vasculitis_summary.py` the discharge summary and the two letters. `Baseline.glomerular` holds either
disease's course, and D1's entry points (`glomerular.usual`, `glomerular_course.drawn`, `played`, `with_serology`,
`glomerular_notes.glomerular_documents`, `cultures`) pass a vasculitis course on to these modules: **`simulate.py`
(495 lines) is not touched**.

**Tech Stack:** Python 3.11+, tomllib, pytest, uv.

**Spec:** `docs/superpowers/specs/2026-12-27-glomerular-adult-design.md` (ruled 2026-12-27), its section "D2" and
its draft notes of the woman of 71, which are the wording to follow. D1's plan, `2026-12-27-iga-nephropathy.md`,
and its modules `glomerular*.py` are the pattern.

## Global Constraints

- Gates before every commit: `uv run ruff check && uv run ruff format --check && uv run mypy && uv run pytest -q`.
- uv only; tests never touch the network; code files under 500 lines; an inline explanation a junior can follow.
- Every figure in `data/glomerular.toml`, `[anca]`, cites its source or is marked a judgement; none is tuned to pass
  a test. A value the design does not give is a call of the session: marked so, and listed in "As built: D2".
- Everything is synthetic; every fact of a document comes from the record; no priority band; LOINC codes only.
- The same seed gives the same cohort. The draws come from the streams D1 named (`"glomerular values"`,
  `"glomerular course"`, `"glomerular notes"`), which a patient with vasculitis did not use so far. A patient
  without vasculitis, one with IgA nephropathy among them, is identical to `main`.
- No document names "ANCA-associated vasculitis", "CKD" or a stage before the discharge summary. The note of the
  second visit says "?ANCA vasculitis", as the ruled draft does. The condition is on the problem list from the
  visit after the discharge, chronic kidney disease from the visit 90 days or more after the admission.
- No note says ANA or anti-dsDNA were asked for.
- No letter says "Consider an ACE inhibitor or ARB" or "Suggest an SGLT2 inhibitor": `advice.py` reads those words.
- `cohort.sqlite` keeps format 11: no column changes.
- Branch `anca-vasculitis` from `main`. Stage files by name.

## Review Focus

- **The history ends, or the patient dies, in the middle** (in hospital on the last day; before the ANCA report;
  before the visit after the discharge): nothing is dated on or after that day, no condition is on record that
  nobody was told of, and no medicine of the discharge is listed before it. Test in Task 2.
- **A collection during the stay or between the first visit and the admission** (a routine one of the practice):
  its low eGFR brings no second nephrologist's letter, no kidney failure on record, and no yearly review that takes
  it for news. Tasks 2 and 3.
- **An allergy to sulfonamides, or an eGFR under 15 at discharge:** no trimethoprim with sulfamethoxazole, and
  neither the summary nor the note lists it. Task 4.
- **A medicine that would start after the admission** (on an endocrinologist's advice, or one the record planned
  for later): no SGLT2 inhibitor and no NSAID ever, nothing below its kidney limit, and `advice.followed` ends.
  Task 2.
- **Identity noise and the compatible profile:** the feed and the letters are written, with the ANCA report and
  the summary in them. Task 4.

---

### Task 1: The course and the kidneys of each day

**Files:**
- Create: `synthetichealthdata/cohort/vasculitis.py`, `tests/test_vasculitis.py`
- Modify: `synthetichealthdata/data/glomerular.toml` (`[anca]`), `cohort/physiology.py` (the type of
  `Baseline.glomerular`), `cohort/glomerular.py` (`usual`), `tests/glomerular_cohort.py`

**Interfaces:**
- Produces, in `vasculitis.py` (it imports `equations` and `model` only):
  - `Course` (frozen). Drawn by `begun`: `start: date` (the first day of the history), `sex: str`, `age: int` (on
    `first`), `first: date`, `weeks: int`, `weight_loss: int`, `nose: bool`, `cough: bool`, `rash: bool`,
    `collected: date`, `urine: date`, `admitted: date`, `serology: date`, `antibody: str` (`"anti_mpo"` or
    `"anti_pr3"`), `titre: float`, `discharged: date`, `rituximab: date`, `review: date`,
    `tests: tuple[date, ...]`, `letters: tuple[date, date]`, `kidney_review: date`, `times: float`, `out: float`,
    `settled: float`, `settles_days: int`, `haemoglobin: float`, `crp: float`, `red_cells: int`,
    `glomeruli: int`, `crescents: int`. Added by `played`: `stopped: tuple[str, ...] = ()` (drugs withheld or
    ceased at the admission), `back: tuple[str, ...] = ()` (drugs restarted at the first letter),
    `stage: tuple[str, str] | None = None` (KDIGO's, where the kidney review records kidney disease).
  - `multiple(course: Course, day: date) -> float`: the creatinine of `day` as a multiple of the patient's own. 1
    before `collected`; `times` from `collected` to the day before `discharged`; from `discharged` a straight line
    from `out` to `settled` over `settles_days`; `settled` after.
  - `egfr(course: Course, own: float, day: date) -> float`:
    `egfr_ckd_epi(multiple(course, day) * creatinine_for(own, course.age, course.sex), course.age, course.sex)`.
  - `usual(baseline: Baseline, day: date) -> Baseline`: unchanged before `collected`; from then `egfr` is that of
    `egfr()` for the patient's own line on `day` (`baseline.egfr - baseline.egfr_decline * years since start`) with
    `egfr_decline` 0, since `physiology.measure` counts the fall itself. `haemoglobin` is `course.haemoglobin`
    until `discharged`, then a straight line back to the patient's own over `settles_days`. `extras.crp` is
    `course.crp` from `collected` to the day before `discharged`.
- `Baseline.glomerular: glomerular.Course | vasculitis.Course | None`. `glomerular.usual` returns
  `vasculitis.usual(baseline, day)` for a vasculitis course.
- `tests/glomerular_cohort.py`: `found()` keeps only `glomerular.Course`; new `anca() -> dict[int, tuple[
  PatientRecord, Baseline, vasculitis.Course]]` for the others. One cohort for both steps' tests.

`glomerular.toml`, `[anca]`. "Design" means the ruled design's section D2; PEXIVAS and Victoria are cited in the
file's head already:

| Key | Value | Source |
|---|---|---|
| `symptom_weeks` | [3, 12] | design, a judgement |
| `weight_loss_kg` | [2, 6] | the session's call |
| `nose`, `cough`, `rash` | 0.28, 0.42, 0.11 | PEXIVAS, Table 1: ear, nose and throat; lungs; skin |
| `creatinine_times` | [2, 5] | design, a judgement |
| `crp`, `haemoglobin` | [14, 107], [84, 105] | PEXIVAS's quartiles, used as a range (design); drawn evenly |
| `red_cells` | [50, 500] | as `[iga]`, a judgement |
| `mpo` | 0.59 | PEXIVAS; the others have anti-PR3 |
| `positive` | [10, 100] | IU/mL, design |
| `stay` | [8, 16] | days, design |
| `discharge_creatinine` | [0.5, 0.8] | of the highest; design, a judgement |
| `settles_days` | 90 | design: "over three months" |
| `egfr_least` | 15 | the session's call: the usual eGFR once settled, since nobody stays on dialysis |
| `no_prophylaxis_below_egfr` | 15 | design |
| `glomeruli`, `crescents` | [12, 30], [0.2, 0.7] | as `[iga]`; the share of glomeruli with crescents is the session's call |
| `rituximab_day` | [3, 6] | days after the admission; the session's call. The second dose 14 days later (KDIGO: 1 g at weeks 0 and 2) |
| `prednisolone_days` | 364 | from the day after the admission: week 52 (KDIGO 2024, Figure 9) |
| `withheld` | acei_arb, loop_diuretic, thiazide_diuretic, mra, metformin | design; `mra` read as a diuretic |
| `ceased` | nsaid, sglt2_inhibitor | design |
| `no_culture_days` | 14 | as `[iga]` |
| `[anca.days]` `collected`, `admitted` | [1, 1], [1, 1] | the first visit; the collection (design: the result the next day) |
| `urine`, `serology` | [2, 3], [3, 7] | the collection, as `[iga.days]` |
| `review` | [1, 7] | the discharge; design: "within 7" |
| `tests_every`, `tests_until` | [14, 30], [84, 183] | days after the discharge; design |
| `letters` | [[42, 56], [175, 195]] | the discharge; design: "6 to 8 weeks and at 6 months" |
| `kidney_review` | [3, 10] | the first of `tests` 90 days or more after the admission; `[onset.ckd]` `seen_days` |

The reasons a medicine stopped: `withheld_reason = "withheld in hospital: kidney function"`,
`ceased_reason = "stopped in hospital: vasculitis of the kidneys"`,
`not_restarted = "stopped: kidney function after vasculitis"`.

- [ ] **Step 1: Write the failing tests**, on a `Course` built by hand (`times=3.0, out=1.8, settled=1.4`):

```python
def test_the_creatinine_is_the_patient_s_own_until_the_first_tests():   # multiple == 1.0 the day before `collected`
def test_it_is_the_drawn_multiple_until_the_discharge():                # 3.0 on `collected` and the day before `discharged`
def test_it_settles_over_three_months():   # 1.8 on `discharged`, 1.6 after 45 days, 1.4 after 90 and after 400
def test_the_egfr_is_that_of_the_creatinine():   # creatinine_for(egfr(c, 85.0, day), age, sex) == approx(3 * creatinine_for(85.0, age, sex))
def test_usual_changes_nothing_before_the_first_tests():                # usual(b, day) is b
def test_usual_gives_the_illness_its_haemoglobin_and_crp():             # and the patient's own again once settled
def test_the_parameters_are_in_order():    # each range of [anca] and [anca.days] has two numbers, low <= high; shares in (0, 1)
```

- [ ] **Step 2:** Run `uv run pytest tests/test_vasculitis.py -q`. Expected: import error.
- [ ] **Step 3:** Implement; add `[anca]` with a comment for each key as in the table.
- [ ] **Step 4:** Tests pass; D1's tests pass unchanged. Gates; commit "The kidneys of a patient with vasculitis, day
  by day".

### Task 2: The course

**Files:**
- Create: `synthetichealthdata/cohort/vasculitis_course.py`, `tests/test_vasculitis_course.py`
- Modify: `cohort/glomerular_course.py` (`drawn`, `played`, `with_serology` pass a vasculitis on),
  `cohort/kidney_diagnosis.py` (`_without_nsaids(record, day, reason, drug_class="nsaid")`),
  `cohort/documents.py` (no `discharge_summary` for an admission whose reason is not in `discharge.DIAGNOSES`),
  `cohort/kidney_failure.py` (`recorded`: no stage 5 for a record with `anca_vasculitis`),
  `data/glomerular.toml` (`[anca.medicines]`), `data/cohort.toml` (`[unii]`: rituximab)

**Interfaces:**
- Consumes: Task 1; `kidney_diagnosis.Course`, `added`, `free_day`, `span`, `_without_nsaids`, `_potassium_limit`;
  `medicines.min_egfr`, `moiety_of`; `monitoring._episodes`; `adult_onset.with_condition`.
- Produces, in `vasculitis_course.py` (it does not import `glomerular_course`):
  - `begun(seed, record, baseline, onset: glomerular.Onset, start: date, end: date) -> tuple[PatientRecord, Baseline]`
  - `played(seed, record, baseline, history_start: date, end: date) -> tuple[PatientRecord, Baseline]`
  - `with_reports(rng, record, course, episodes, end) -> tuple[Episode, ...]`
  - `REASON = "anca_vasculitis"`, the admission's; `FIRST = "unwell with weight loss"`,
    `MONITORING = "monitoring on immunosuppression"`, the collections' reasons.

**`begun`** (every draw taken, whatever comes of it; both unchanged where the first visit would not be before
`end`): the days in the table's order on `"glomerular course"`, the values on `"glomerular values"`.

- `first = free_day(record, onset.day)`, then `collected`, `admitted`, `discharged = admitted + stay`. The record
  gets `Admission(REASON, admitted, discharged)` **before** the later days are drawn, so that `free_day` keeps them
  out of the stay. `creatinine_factors` stays None: `vasculitis.usual` moves the creatinine.
- `tests`: the discharge plus 14, 28, ..., 84 days, then plus 114, 144, 174; each a `free_day`.
- `kidney_review`: the first of `tests` 90 days or more after `admitted`, plus its range.
- `settled`: `1 + u * (out - 1)`, `out = times * share`; then lowered until `vasculitis.egfr` of the patient's own
  eGFR on `end` is `egfr_least` or more.
- `haemoglobin`: the drawn value less `[effects.haemoglobin]` of the stage of the eGFR on `collected`, so that the
  first result is as drawn.
- `Baseline.kidney = kidney_diagnosis.Course(None, parameters()["onset"]["ckd"])` with the collections:
  `collected` (EUC, FBC, LFT, CRP; `FIRST`) and each of `tests` (EUC, FBC, CRP; `MONITORING`), the one before the
  kidney review with ACR too.

**`played`**, each step only where its day is before `end`:

1. **The admission.** Every medicine of a class in `withheld` or `ceased` that is taken on `admitted` stops that
   day, with its reason; none of a `ceased` class starts later (`_without_nsaids` with the class). A medicine that
   starts on or after `admitted` and whose `min_egfr` is above the lowest usual eGFR from its first day to `end`
   is left out. `Admission.withheld` lists the classes stopped; `Course.stopped` the drugs.
2. **The discharge.** `[anca.medicines]`, all from `discharged`:

   | Drug | Class | PBS | Form, strength | Directions | Until |
   |---|---|---|---|---|---|
   | prednisolone | corticosteroid | 1917X | Tablet 5 mg | "reducing by the renal unit's plan: 30 mg daily in week 2, 25 mg in weeks 3 and 4, 20 mg in weeks 5 and 6, then 15, 12.5, 10 and 7.5 mg for two weeks each, 5 mg from week 15 to week 52" | the day after `admitted` plus 364 |
   | trimethoprim + sulfamethoxazole | antibiotic (concepts antibiotic, trimethoprim) | 2951H | Tablet 160 mg-800 mg, 160 mg + 800 mg | "one tablet three times a week" | not stopped |
   | calcium + colecalciferol | calcium_vitamin_d | none | | "one tablet daily" | as prednisolone |
   | rituximab | immunosuppressant | none | "Intravenous infusion" | "six-monthly, renal unit" | not stopped |

   No trimethoprim with sulfamethoxazole with an allergy to sulfonamides, or where `vasculitis.egfr` on
   `discharged` is under `no_prophylaxis_below_egfr`. Rituximab's UNII is read from GSRS by an exact root-name
   search, as `[unii]` says of the others, and dated in the file; if it cannot be read the row is typed without a
   code, and "As built" says so.
3. **The visit after the discharge** (`review`): `ConditionEntry("anca_vasculitis", ...)` dated that day, coded or
   not as `glomerular_course.played` does it.
4. **The first letter** (`letters[0]`), by the latest results on file that day (`_episodes` of the record so far):
   a withheld medicine comes back, the same drug and strength, if the eGFR is at or above its `min_egfr` and, for
   an ACE inhibitor or ARB, the potassium under `_potassium_limit()`; it carries a `check_after` drawn here, so
   that the tests' stream takes no draw for it. One that does not come back keeps its day and gets the reason
   `not_restarted`. `Course.back` lists the drugs restarted.
5. **The kidney review**, by the latest eGFR and uACR on file that day: under 60, `ConditionEntry("ckd", ...)`
   dated that day, `Course.stage = (kdigo_g(egfr), albuminuria_category(uacr))`, and `Baseline.kidney` gets
   `diagnosed`, `stage`, `category` and `plan_category`, so that `monitoring.py` follows the action plan. At 60 or
   more, nothing.

**`with_reports`:** the report of the antibodies (`-G001`, panels ANCA and GBM, reasons `("rapidly failing
kidneys",)`), collected with the first tests and issued on `serology`: the antibody of the course at `titre`, the
other and anti-GBM normal as `[iga]` `antibodies`. The first collection is issued 4 to 8 hours after it was taken
(the session's call: a laboratory reports such a creatinine the same day), so that the visit of the next working
day follows it. Without the report where `serology >= end`.

- [ ] **Step 1: Write the failing tests**, on `anca()` of Task 1 and `without`, the same patients at
  `glomerular_disease=0`:

```python
def test_who_is_left_out():            # len(anca) > 40; none with kidney disease or diabetes found, none remote, one admission each
def test_the_days_follow_each_other(): # first < collected < admitted < serology; 8 <= stay <= 16; discharged < review <= discharged + 9;
                                       # tests in order, none in the stay; letters after discharged; kidney_review >= admitted + 90
def test_the_first_creatinine_is_two_to_five_times_the_patient_s_own():  # against `without` on a result before `first`, within the noise
def test_the_first_crp_and_haemoglobin():      # CRP flagged H; haemoglobin 84 - 12 to 105 + 12
def test_exactly_one_antibody_is_raised():     # the course's, flagged H at 10 to 100; the other and anti-GBM N; 0.59 +- 4 se have anti-MPO
def test_the_antibodies_come_back_during_the_stay():   # issued after `admitted` for all, before `discharged` for 0.8 or more
def test_what_stops_at_the_admission():        # nothing of `withheld` or `ceased` is taken on the day after `admitted`
def test_no_nsaid_or_sglt2_inhibitor_ever_again():
def test_nothing_starts_below_its_kidney_limit():      # a made-up metformin and SGLT2 inhibitor started after the stay: `played` drops both
def test_the_medicines_of_the_discharge():     # prednisolone, calcium and rituximab from `discharged`; calcium stops with prednisolone
def test_no_prophylaxis_with_the_allergy_or_a_low_egfr():
def test_the_condition_is_dated_at_the_visit_after_the_discharge():
def test_what_comes_back_at_the_first_letter():        # restarted iff the results of the day allow; never metformin with an eGFR under 30
def test_the_tests_after_the_discharge():      # EUC, FBC and CRP on each day of `tests` before the end
def test_kidney_disease_is_on_record_only_if_it_lasts():   # ckd iff the eGFR of the kidney review is under 60; dated that day; once
def test_no_kidney_failure_on_record():        # no esrf, no haemodialysis; the usual eGFR is 15 or more from discharged + 90
def test_a_history_that_ends_early():          # one patient, as_of in each gap of the course: nothing on or after it (Review Focus 1)
def test_advice_ends():                        # draw_patient returns for every patient of `anca()` (it did); none has two acei_arb at once
```

- [ ] **Step 2:** Run them; they fail on the import.
- [ ] **Step 3:** Implement `begun`, then `played`, then `with_reports`; wire the three dispatches in
  `glomerular_course.py` (its `drawn` no longer returns early for `ANCA`; its docstring's "shortcut" goes).
- [ ] **Step 4:** Tests pass. By hand, once: the sha256 of `repr(draw_cohort(spec))` for
  `CohortSpec(seed=1, patients=600)`, `CohortSpec(seed=7, patients=300, identity_noise=1.0)` and
  `CohortSpec(seed=1, patients=300, remote="Aurukun")` is the same on `main` and here, at `glomerular_disease=0`
  and at the default; and every patient of `found()` (IgA nephropathy, at 1000) is equal to `main`'s.
- [ ] **Step 5:** Gates; commit "Play the course of ANCA-associated vasculitis".

### Task 3: The GP's notes and the urine report

**Files:**
- Create: `synthetichealthdata/cohort/vasculitis_notes.py`, `tests/test_vasculitis_notes.py`
- Modify: `cohort/glomerular_notes.py` (`glomerular_documents` and `cultures` pass a vasculitis on)

**Interfaces:**
- Consumes: `kidney_notes._note`, `printed`, `PLANS`; Task 4's `summary` and `letters` (added there).
- Produces: `vasculitis_notes.documents(record, course, written, rng, zone, end) -> tuple[Document, ...]` and
  `vasculitis_notes.cultures(course, reports) -> tuple[Document, ...]`. Ids `-NOTE-AAV1` to `AAV4`, `-AAVU-1`.

`documents` leaves out of `written`: another nephrologist's letter (`kind == "specialist_letter"` of Nephrology),
and the yearly review (`-NOTE-1`) written since `first` about a routine collection before `kidney_review`.
`cultures` leaves out a urine culture collected from `no_culture_days` before `first` to `admitted`.

What each says (the design's draft is the wording; the facts are the record's):

- **AAV1**, `first`, `facts["visit"] = "consultation"`: title "Tired for {weeks} weeks". S: tired and off food,
  lost about {weight_loss} kg, aching shoulders and knees; "Blood-stained crusts from the nose." if `nose`; "Dry
  cough." if `cough`, else "No cough."; "Passing urine normally." O: T 37.2 to 37.8; "Pale. Chest clear."; "Purpuric
  rash on both shins." if `rash`, else "No rash." Plan: "Unwell with weight loss, cause not clear."; "EUC, LFT,
  FBC, CRP and urine M/C/S requested."; "Review with the results."
- **Urine report**, `urine`: as `glomerular_notes._urine`, with `course.red_cells`, "Red cell casts seen.", clinical
  notes "Tired, weight loss. ?cause".
- **AAV2**, `admitted`: title "Urgent result: creatinine". S: "Called back about the result of {collected}. No
  worse." Results: creatinine, eGFR, the creatinine before it with its date where there is one, potassium, CRP,
  haemoglobin, all as printed. O: "Urine dipstick: blood +++, protein ++." Plan: "Rapidly failing kidneys with
  blood in the urine: ?ANCA vasculitis."; "Discussed with the renal registrar: to the emergency department now,
  letter given."; "ANCA and anti-GBM added to the sample of {collected}."; "{drugs} not to be taken." for
  `course.stopped`, if any.
- **AAV3**, `review`: title "Review after hospital". S: "Home for {n} days. Stronger, eating. Sleeping badly on
  the prednisolone." Plan: "ANCA-associated vasculitis, on prednisolone (reducing) and rituximab with the renal
  unit. Medicine list updated."; "Anti-MPO {titre} IU/mL on the result that came while in hospital: known to the
  renal team." (the antibody's name; only where the report is on file); "EUC, FBC and CRP every 2 weeks; forms
  given."; "Fever or breathlessness: to be seen the same day. No NSAIDs."
- **AAV4**, `kidney_review`: title "Kidney function after vasculitis". Results: eGFR and uACR with their dates.
  With `course.stage`: "Chronic kidney disease {G} {A} by KDIGO, after ANCA-associated vasculitis: on the problem
  list. No further tests for a cause: under the renal unit."; "Avoid NSAIDs."; `PLANS[colour]`. Without: "Kidney
  function recovered: eGFR {value}. No chronic kidney disease."

- [ ] **Step 1: Write the failing tests**

```python
def test_each_document_is_there_on_its_day_and_none_after_the_end():
def test_no_document_names_the_disease_early():   # none of "ANCA-associated vasculitis", "CKD", "chronic kidney disease" in a document
                                                  # written before `discharged`; "?ANCA vasculitis" in AAV2 only
def test_no_note_asks_for_ana():                  # no "ANA" or "dsDNA" as a word in any document
def test_every_result_quoted_is_in_the_record():  # AAV2, AAV3 and AAV4: each value in facts["results"] is its collection's, as printed
def test_the_symptoms_at_their_shares():          # nose, cough, rash: 0.28, 0.42, 0.11 +- 4 se, and each in its note
def test_each_note_has_its_encounter_and_blood_pressure():
def test_what_is_not_to_be_taken_is_what_stopped():   # AAV2 names exactly `course.stopped`
def test_no_review_takes_the_illness_for_news():  # no -NOTE-1 about a routine collection from `first` to `kidney_review`
def test_no_other_nephrologist_writes():          # no letter that denies a rapid process (Review Focus 2)
def test_the_kidney_review_says_what_the_record_has():  # the stage iff ckd is on record
def test_no_urine_culture_passes_the_illness_by():
def test_every_test_asked_for_has_a_result():     # EUC, LFT, FBC, CRP, the urine and the antibodies, unless the history ended first
```

- [ ] **Step 2:** Run them; they fail. **Step 3:** Implement. **Step 4:** They pass. Gates; commit "Write the
  notes of ANCA-associated vasculitis".

### Task 4: The discharge summary and the nephrologist's letters

**Files:**
- Create: `synthetichealthdata/cohort/vasculitis_summary.py`, `tests/test_vasculitis_summary.py`
- Modify: `cohort/vasculitis_notes.py` (`documents` adds them)

**Interfaces:**
- Consumes: `rendering.Context`, `_day`, `_listed`, `_moment`, `_person`, `patient_named`; `letters._letter`;
  `identity.HOSPITAL`, `RENAL_CLINIC`; `[admissions]` `buried_share`.
- Produces: `summary(record, course, rng, zone) -> Document` (id `-DS-1`, kind `discharge_summary`, specialty
  "Nephrology") and `letters(record, course, rng_seed: float, zone, end, first_number: int) -> list[Document]`.

- **The summary**, written on `discharged`, laid out as `discharge.discharge_summary` (the same headings, in its
  order), signed by a resident for the nephrologist.
  - Principal diagnosis: "ANCA-associated vasculitis (microscopic polyangiitis, anti-MPO positive) with kidney
    involvement", or "(granulomatosis with polyangiitis, anti-PR3 positive)" (Victoria: 17 and 11 of 28, as the
    antibodies' shares).
  - Presenting complaint: the weeks and symptoms of AAV1, and "Referred by the GP with a creatinine of {the first
    result} umol/L."
  - Course: "Kidney biopsy: pauci-immune crescentic glomerulonephritis, crescents in {crescents} of {glomeruli}
    glomeruli. Methylprednisolone 500 mg IV daily for 3 days, then prednisolone. First dose of rituximab 1 g on
    {rituximab}. Creatinine {highest} umol/L at its highest, {out} at discharge. No dialysis needed." `highest` is
    the greater of the GP's first result and the usual creatinine at `times`; `out` the usual one on `discharged`.
  - Investigations: the antibody and its titre, anti-GBM negative; CRP and haemoglobin of the first tests.
  - Medicines on discharge: `record.taking(discharged)`, the new ones marked `[NEW]`; changes "NEW", "WITHHELD"
    and "CEASED" as the record has them; "Rituximab: second dose {rituximab + 14 days}, day unit, then every six
    months."
  - Follow-up, each a `gp_action` of the adults' shape (`key`, `action`, `term`, `within_days`, `placement`, a
    share of `buried_share` stated in the course only): `repeat_bloods` "Please check EUC, FBC and CRP every 2
    weeks, results to the renal clinic." (14); `no_live_vaccines` "No live vaccines while on rituximab and
    prednisolone."; `avoid_nsaids` "Please avoid NSAIDs in future.". Then "Renal clinic in 6 weeks."
  - Facts as the adults' summary: `admission` (`reason`, `diagnosis`, `hospital`, `unit`, `admitted`,
    `discharged`, `length_of_stay_days`, `arrived_as` None), `problems`, `medications`, `allergies`,
    `medication_changes`, `hospital_results` (`creatinine_umol_l: [highest, out]`), `gp_actions`.
- **The letters**, one nephrologist (as `glomerular_letters.letters`), reason "ANCA-associated vasculitis",
  opening "I reviewed {called} today.".
  - First: impression "ANCA-associated vasculitis with kidney involvement, {n} weeks after rituximab. Creatinine
    {value} umol/L, eGFR {value} on {date}." Advice: "Restarted today: {course.back}." where any; "Not restarted:
    {the others withheld}, stopped." where any; "Prednisolone reducing by the plan."; "EUC, FBC and CRP every 2
    weeks until 3 months after discharge, then monthly."; "No NSAIDs. No live vaccines."; "Review in renal clinic
    in 4 months."
  - Second: impression "ANCA-associated vasculitis in remission on rituximab. eGFR {value} on {date}", with "CKD
    {G} {A} by KDIGO" where on record. Advice: "Prednisolone 5 mg daily until {its last day}."; "Rituximab every
    six months with the renal unit."; "Trimethoprim with sulfamethoxazole to continue." where taken; "EUC and FBC
    every 3 months with the practice."; "Review in renal clinic in 6 months."

- [ ] **Step 1: Write the failing tests**

```python
def test_the_summary_is_written_on_the_day_of_discharge():   # one -DS-1 for each discharged before the end; facts["admission"]
def test_its_creatinines_agree_with_the_results():   # highest >= the GP's first result; out < highest; observations of both in the record
def test_its_medicines_are_the_record_s():           # the lines of record.taking(discharged); NEW, WITHHELD and CEASED as on record
def test_no_sulfamethoxazole_in_the_summary_without_it_on_the_list():   # Review Focus 3
def test_the_diagnosis_names_the_antibody_of_the_report():
def test_the_actions_for_the_gp():                   # the three keys; each in the follow-up or in the course, by its placement
def test_the_letters_are_from_one_nephrologist():    # and their ids are unique, numbered after the others
def test_no_letter_gives_advice_that_advice_py_reads():      # neither phrase of Global Constraints
def test_the_first_letter_says_what_came_back():     # exactly course.back, and the rest of the withheld as stopped
def test_the_second_letter_states_the_stage_on_record():
def test_the_feed_is_written_in_both_profiles_with_noise():  # main() on 300 adults at 1000, strict and compatible, --identity-noise 1,
                                                             # --letters: exits 0; an OBX of 6969-0 in feed.hl7 (Review Focus 5)
```

- [ ] **Step 2:** Run them; they fail. **Step 3:** Implement. **Step 4:** They pass. Gates; commit "Write the
  discharge summary and the letters of ANCA-associated vasculitis".

### Task 5: Examples, documents and ReportTriage

**Files:**
- Create: `out/review/glomerular_anca_examples.py` and `.md` (not committed)
- Modify: `docs/cohort.md`, `docs/user/generation/` chapters 2, 3, 5, 6, 9, 10, 11, `docs/developer/README.md` (the
  code map), the design ("As built: D2", and its status line), `docs/ROADMAP.md`, `docs/HANDOVER.md` (both under
  500 lines)

- [ ] **Step 1:** Draw six patients in full: anti-MPO; anti-PR3 with a blocked nose and a rash; on an ACE
  inhibitor, a diuretic and metformin before; kidneys that recover to 60 or more; an allergy to sulfonamides; a
  history that ends in hospital.
- [ ] **Step 2:** Measure on 20,000 adults at 1000: the number against `rate`, men, the ages, the first creatinine
  and eGFR, the antibodies, the days from the sample to the report against the stay, kidney disease on record at
  the review, what came back at the first letter. Put them in the design's "As built: D2" with the session's
  calls: the step in the creatinine at the first tests (a routine collection in the weeks of symptoms has the
  patient's own); the settled eGFR of 15 or more; the uACR left as it was; the result issued the day it is
  collected; the tests on the working day after the first visit; a medicine with a kidney limit that is not one of
  the withheld classes stays (an anticoagulant); the hospital's registration with identity noise; the EUC that
  every discharge brings; the wording the draft did not have.
- [ ] **Step 3:** Update the documents. The limitations say: vasculitis a fifth under its rate; nobody stays on
  dialysis; no relapse; no glucose and no white cell rise on prednisolone; the kidneys fail on the day of the first
  tests. Lodge an issue for what the build leaves out.
- [ ] **Step 4:** ReportTriage's check as the `finalcheck` skill says, on cohorts of 300 at 1000 in both profiles.
  Lodge there what it has no rule for.
- [ ] **Step 5:** Gates; commit; push; mark the pull request ready ("Refs #120").
