# The paediatrician's ADHD letters: implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A child with ADHD is seen by a paediatrician who writes to the GP after each visit. The GP's
medicine list follows each letter that changes the treatment, with a GP's note that says so.

**Architecture:** A pure function draws the paediatrician's course (visits, the treatment after each,
filing days) from a stream of its own. `condition_visits` calls it after `draw_treatment` and applies its
changes to the medicine list in order of day, so later GP notes name the current dose. A second module
renders the letters and the GP's filing notes from the course.

**Tech Stack:** Python 3.11+, uv, pytest, ruff, mypy strict, TOML parameter files.

**Spec:** `docs/superpowers/specs/2026-12-07-adhd-paediatrician-letters-design.md`

## Global Constraints

- Gates: `uv run ruff check && uv run ruff format --check && uv run mypy && uv run pytest -q`. uv only.
- No database format change; `FORMAT` stays 10.
- An adults-only cohort is byte-identical to `main`'s for the same seed.
- For the same seed each child's conditions, treatment (`Treatment`), diagnosis day and stop day are as on
  `main`. `[conditions.adhd]` and `[treatment.adhd]` do not change, and the dispensing test passes
  unchanged.
- `condition_visits.py` ends at 475 lines or fewer. New modules stay under 500 lines.
- Every new clinical value cites its source or is marked a judgement in its toml comment.
- Stage files by name. Never commit `out/`, `synthetic_demographics.sqlite3*`, `refdata-cache/`,
  `seed_data/NCTS/`.

## Review Focus

1. A stop that falls during titration, or within `filed_days` of the diagnosis. Expect the visits to stay
   strictly in order, no letter after the stop, and the stop filed on `Treatment.stops`. Pinned in Task 3.
2. A diagnosis before the history's start. Expect changes before the start to be silent, with the entry at
   the start carrying that day's dose, and no letter or note before the start. Pinned in Task 4.
3. A filing day on the same day as a GP script review. Expect the review to name the new dose (the change
   is applied first). Pinned in Task 4.
4. Moving the as-of date. Expect it to change only which letters and notes are written, never a dose or a
   day. Pinned in Task 3.
5. Atomoxetine for a child whose weight grows past a capsule size. Expect one change, not one at every
   review. Pinned in Task 3.

---

### Task 1: The dose ladders

**Files:**
- Create: `research_notes/Children, November 2026/adhd_doses.md` (the research agent's findings, with
  sources and dates)
- Modify: `synthetichealthdata/data/child_conditions.toml` (`[medicines.methylphenidate]`,
  `lisdexamfetamine`, `dexamfetamine`, `atomoxetine`)
- Modify: `synthetichealthdata/cohort/condition_visits.py:109-122` (`_medicine`)
- Test: `tests/test_adhd_doses.py` (new), `tests/test_child_conditions.py:190` (allowed keys)

**Interfaces:**
- Produces: each ADHD medicine has `steps = [{form, strength, pbs, directions, mg}, ...]`, lowest first,
  where `mg` is the daily dose as a number. Step 1 is the product information's starting dose (for
  dexamfetamine, `from_years` on a step marks the 5 mg start from 6; under 6 the start is 2.5 mg). The
  top-level `form`, `strength`, `pbs` and `directions` are removed from these four. Atomoxetine has
  `mg_per_kg = [0.5, 1.2]` and `max_mg` and its `steps` are its capsules.
- Produces: `_medicine(key: str, started: date, coded: bool, cfg: dict[str, Any], step: int = 0) ->
  MedicationEntry`, which reads `steps[step]` where the medicine has steps.

- [ ] **Step 1: Write the failing tests** in `tests/test_adhd_doses.py`:
  `test_every_adhd_medicine_has_a_ladder_rising_from_its_starting_dose` (`mg` strictly increasing, the first
  equal to the product information's start in the research note, the last no more than its maximum);
  `test_every_step_has_a_pbs_item_and_a_form` (keys present, `pbs` matches `^\d{4,5}[A-Z]$`);
  `test_a_step_becomes_a_medicine_entry` (`_medicine("methylphenidate", d, True, CFG, 1).strength` is the
  second step's). Add `steps`, `mg_per_kg` and `max_mg` to the allowed keys at
  `tests/test_child_conditions.py:190`.
- [ ] **Step 2: Run** `uv run pytest tests/test_adhd_doses.py -q`. Expected: FAIL (no `steps`).
- [ ] **Step 3:** Write the research note, then the `steps` from it with cited comments, and replace the
  dexamfetamine "10 mg a day at any age" note. Make `_medicine` merge `steps[step]` over the medicine's
  fields.
- [ ] **Step 4: Run** `uv run pytest -q`. Expected: PASS. Any test that read the old single strength is
  updated to read step 1.
- [ ] **Step 5: Commit** "ADHD medicines: the dose ladders of their product information".

### Task 2: Move `_write` out of `condition_visits.py`

**Files:**
- Create: `synthetichealthdata/cohort/condition_notes.py` (`_write`, verbatim, with the imports it needs)
- Modify: `synthetichealthdata/cohort/condition_visits.py:399-475` (removed; one import added)

- [ ] **Step 1:** Record `uv run pytest -q | tail -1` and the SHA-256 of a cohort's files
  (`uv run python -m synthetichealthdata.cohort <scratch>/before --patients 300 --seed 3`).
- [ ] **Step 2:** Move the lines by exact range (check the first and last line moved), import `_write` in
  `condition_visits.py`.
- [ ] **Step 3: Run** the gates, the same test count, and the same cohort to `<scratch>/after`.
  Expected: byte-identical files.
- [ ] **Step 4: Commit** "Split condition_visits.py: a condition visit's note moves to condition_notes.py".

### Task 3: The course

**Files:**
- Create: `synthetichealthdata/cohort/adhd_course.py`
- Modify: `synthetichealthdata/data/child_letters.toml` (`[paediatrician]`)
- Test: `tests/test_adhd_course.py`

**Interfaces:**
- Consumes: `Course`, `Treatment` (child_conditions.py), `Growth`, `measure` (growth.py), `_person`
  (rendering.py), `clinic_day` (child_letters.py), `working_day`, `is_working_day` (workdays.py).
- Produces:

```python
@dataclass(frozen=True)
class PaedVisit:
    n: int                 # from 1, in order
    day: date              # the visit
    filed: date            # the day the GP files its letter
    kind: str              # "assessment", "titration", "review", "stop"
    medicine: str | None   # key of [medicines] after the visit, None untreated or stopped
    step: int | None       # index into its steps, None with no medicine
    change: str | None     # "start", "increase", "stop", or None
    dose_stated: bool      # False only for an undosed start
    scripts_by: str        # "paediatrician" or "gp", after the visit
    weight: float          # kg, measured at the visit
    height: float          # cm
    next_day: date | None  # the next visit, None after a stop
    filer: int             # index into the practice's GPs: who files the letter
    hour: int              # the time the letter and the note are written
    minute: int

@dataclass(frozen=True)
class AdhdCourse:
    paediatrician: Clinician
    visits: tuple[PaedVisit, ...]   # every visit from the assessment, past as_of by one
    handover: date | None           # the filing day from which the GP writes the scripts

def adhd_course(rng: random.Random, onset: date, plan: Treatment, person: Person, growth: Growth,
                gps: int, usual_gp: float, as_of: date, cfg: dict[str, Any],
                conditions: dict[str, Any], growth_cfg: dict[str, Any]) -> AdhdCourse
```

`cfg` is `[paediatrician]`; `conditions` is child_conditions.toml (for the steps). `filer` is 0 (the
child's GP) with `usual_gp`, or 1 to `gps - 1`. Every draw is taken whatever `as_of` is.

The schedule (`[paediatrician]`, each value marked with its source or as a judgement):
`clinic = "Synthetic Paediatrics, {state}"`, `signed = "Consultant Paediatrician"`, `filed_days`,
`titration_days`, `review_months = { paediatrician = 6, gp = 12 }`, `untreated_review_months = 12`,
`growth_step` (chance a year of one step up at a review), `undosed`, and `settled` (shares of the settled
step by medicine). Values are pinned after the research (Task 1's note).

- The assessment is filed on `onset`. Its day is the last clinic day on or before `onset - filed_days`.
- Titration visits every `titration_days` after the last visit (`clinic_day`), each one step up until the
  settled step. The next visit confirms the dose ("no change"), and if `plan.reviewed` it hands the
  scripts to the GP (`handover` = its filing day).
- Reviews every `review_months[scripts_by]` after the last visit. A review steps up with chance
  `growth_step * months / 12` (atomoxetine: the dose by weight changes only if its nearest capsule
  changes), never past the top step.
- With `plan.stops`, the stop visit is filed on `plan.stops`, placed as the assessment is. Visits on or
  after it are dropped. If that day is not after the previous visit, the stop visit is the day after the
  previous one.
- Untreated: the assessment, then reviews every `untreated_review_months`.
- One visit past `as_of` is drawn, for `next_day`.

- [ ] **Step 1: Write the failing tests**:
  `test_the_assessment_is_filed_on_the_diagnosis_day`,
  `test_titration_raises_one_step_a_visit_to_the_settled_step`,
  `test_the_gp_takes_the_scripts_at_the_visit_after_the_settled_dose` (only where `plan.reviewed`),
  `test_reviews_follow_who_writes_the_scripts` (gaps of 6 and 12 months, within the clinic-day shift),
  `test_the_stop_is_filed_on_the_treatments_stop_day_and_ends_the_visits`,
  `test_a_stop_during_titration_keeps_the_visits_in_order` (Review Focus 1),
  `test_an_untreated_child_is_reviewed_yearly_without_a_medicine`,
  `test_atomoxetine_changes_only_when_its_capsule_changes` (Review Focus 5),
  `test_moving_as_of_changes_no_visit` (Review Focus 4: two `as_of`, the common visits equal),
  `test_the_same_rng_gives_the_same_course`.
  Build `Treatment` and `Growth` by hand, as `tests/test_condition_visits.py` does.
- [ ] **Step 2: Run** `uv run pytest tests/test_adhd_course.py -q`. Expected: FAIL (no module).
- [ ] **Step 3:** Implement `adhd_course` and the `[paediatrician]` table.
- [ ] **Step 4: Run** the gates. Expected: PASS.
- [ ] **Step 5: Commit** "The paediatrician's course of a child with ADHD".

### Task 4: The record follows the course

**Files:**
- Create: `synthetichealthdata/cohort/adhd_letters.py`
- Modify: `synthetichealthdata/cohort/condition_visits.py` (the ADHD branch), `children.py` (the
  stream)
- Test: `tests/test_adhd_letters.py`, `tests/test_child_mental_health.py:154-178`

**Interfaces:**
- Consumes: `AdhdCourse`, `PaedVisit` (Task 3); `_medicine` with `step` (Task 1).
- Produces, in `adhd_letters.py`:
  - `paediatrician_letter(record: PatientRecord, course: AdhdCourse, visit: PaedVisit, zone: ZoneInfo,
    cfg: dict[str, Any], conditions: dict[str, Any]) -> Document`: id `<patient>-PAED-<n>`, kind
    `specialist_letter`, specialty "Paediatrics", title "Paediatrician's letter", recipient
    `record.gp`, written `visit.day` at `hour:minute`. Its facts are `visit`, `medicine`, `step`, `dose`
    (the line, or None when not stated), `change`, `scripts_by`, `weight_kg`, `height_cm`,
    `next_visit`.
  - `filing_note(letter: Document, visit: PaedVisit, before: MedicationEntry | None, after:
    MedicationEntry | None, author: Clinician, n: int, zone: ZoneInfo) -> Document`: a progress note
    with no encounter, id `<patient>-CON-<n>`, title "Correspondence: paediatrician", text as in the
    spec, with facts `condition = "adhd"`, `visit = "correspondence"`, `letter`, `change`, `medicine`,
    `dose_stated`.
  - `start_line(entry: MedicationEntry, letter: Document, dose_stated: bool) -> str`: the diagnosis
    note's line, "Start <line>, as advised in Dr X's letter of <date>." or the undosed wording.
  - `CHANGED_ON_ADVICE = "changed on the paediatrician's advice"`,
    `STOPPED_ON_ADVICE = "stopped on the paediatrician's advice"`.
- `condition_visits(..., paediatrician: random.Random)`: a new last parameter. `children.py` passes
  `stream(spec.seed, "child", index, "paediatrician")`.

In `condition_visits`:
- Draw the course right after `draw_treatment` for ADHD (its own rng). The GP's ADHD reviews start the day
  after `course.handover` (none without one).
- Push each visit with a change as an event on its `filed` day, ordered before any visit on that day
  (Review Focus 3). A change before the start is silent. One in the history stops the old entry
  (`CHANGED_ON_ADVICE` or `STOPPED_ON_ADVICE`), begins the new one at its step, and appends a filing
  note. The assessment's start is the diagnosis visit's line (`start_line`), with no filing note.
- New entries take `coded` from the first entry, with no new draw.
- Each letter whose visit is on or after the start and before `as_of` goes into `documents`.
- The ADHD medicine is no longer begun at the onset nor stopped by its own `stop` event.

- [ ] **Step 1: Write the failing tests** in `tests/test_adhd_letters.py`, over a cohort with enough ADHD
  (the `children` fixture of `test_child_mental_health.py`, a tolerance from its size):
  `test_every_change_filed_in_the_history_is_one_entry_stopped_and_one_started`,
  `test_every_change_has_a_filing_note_naming_its_letter` (and no note for "no change"),
  `test_an_undosed_start_is_filed_at_the_first_step`,
  `test_a_diagnosis_before_the_history_puts_no_letter_before_it` (Review Focus 2),
  `test_a_letter_states_its_facts` (medicine, dose line, weight, height, next visit in the text),
  `test_a_review_on_a_filing_day_names_the_new_dose` (Review Focus 3).
  Rewrite `test_an_adhd_medicine_starts_at_diagnosis_and_stops_without_a_visit` as
  `test_an_adhd_medicine_starts_at_diagnosis_and_stops_on_its_day` (the first entry starts on the onset,
  the last stops on `Treatment.stops` with `STOPPED_ON_ADVICE`, entries do not overlap).
  `test_adhd_is_reviewed_only_while_the_gp_writes_its_scripts` keeps its assertions.
- [ ] **Step 2: Run** the new tests. Expected: FAIL.
- [ ] **Step 3:** Implement `adhd_letters.py`, the ADHD branch, the stream in `children.py`, and the wording
  variants under `[paediatrician.wording]` (assessment, titration, review, stop, untreated; history
  lines that say how the child is doing).
- [ ] **Step 4: Run** the gates, and `wc -l synthetichealthdata/cohort/condition_visits.py` (≤ 475).
- [ ] **Step 5: Commit** "A child's medicine list follows the paediatrician's ADHD letters".

### Task 5: The cohort, the feed, the examples and the docs

**Files:**
- Test: `tests/test_adhd_letters.py` (cohort-level), `tests/test_child_letters.py` (if a shared test of
  letters lists their prefixes)
- Modify: `docs/cohort.md`, `docs/user/generation/` (the children chapter and chapter 10),
  `docs/ROADMAP.md`, `docs/HANDOVER.md`, this plan's spec ("As built")

- [ ] **Step 1: Write the failing tests**:
  `test_the_letters_are_in_the_feed_and_the_database`
  (`letters.hl7` holds `-PAED-` messages; `cohort.sqlite` documents of kind `specialist_letter` with
  specialty Paediatrics).
- [ ] **Step 2: Run, implement any missing wiring, and run the gates.** Expected: PASS.
- [ ] **Step 2b: Same seed, checked by hand:** an adults-only cohort (`--child-share 0`, seed 3, 300
  patients) drawn on `main` and on the branch hashes the same, file by file. The JSON Lines records of
  the children without ADHD are equal (`cohort.sqlite`'s clinician numbers may move, as in 4a). Report
  both in the PR.
- [ ] **Step 3:** Draw a cohort and write examples to `out/review/adhd_letters_examples.md`: three children's
  medicine histories, each with its letters and filing notes in order of day, and a table of the settled
  doses, review gaps and undosed starts across the cohort.
- [ ] **Step 4:** Update the docs (the maintainer's principle of 2026-12-07 goes in chapter 10 and
  `cohort.md`; the judgements owed go in ROADMAP's "Decisions owed"), then rerun the gates.
- [ ] **Step 5: Commit** "Docs: the paediatrician's ADHD letters (children's pull request 4b)", push,
  and mark PR #79 ready with its description.
