# Developer guide

For anyone changing the code. It covers the project's rules, how a cohort flows through the code,
a map of the modules, random streams, how a new part is added, and which documents each change
must update. It describes `main` on 2026-12-25 (database format 11).

What the work stands at, and what comes next, is in [HANDOVER](../HANDOVER.md); everything
planned is in the [ROADMAP](../ROADMAP.md). What a cohort contains, column by column, is in the
[cohort reference](../cohort.md); how the data is generated and what each value rests on, for
users and reviewers, is in the [generation guide](../user/generation/README.md).

## Set up and the gates

You need git and [uv](https://docs.astral.sh/uv/). Use uv only: never pip or a hand-made
virtual environment.

```bash
uv sync
```

Every commit passes all four gates (CI runs them on Python 3.11 and 3.13, and `main` requires
them):

```bash
uv run ruff check && uv run ruff format --check && uv run mypy && uv run pytest -q
```

- **Tests never touch the network.** The checks against the real upstream servers are marked
  `network` and run only on request: `uv run pytest -m network`.
- **The three LOINC release tests** run only where `seed_data/LOINC/` holds a release, and skip
  in CI.
- **The suite takes about ten minutes**, as many tests draw whole cohorts. While working on one
  module, run its test file first (`uv run pytest -q tests/test_ward_stays.py`), and the whole
  suite before committing.
- **mypy is strict** over `synthetichealthdata`. A `pyproject.toml` that no longer matches
  `uv.lock` fails CI's `uv sync --locked`: run `uv lock` and commit the lock.

The session skills in `.claude/skills/` (`nextsession`, `finalcheck`, `fixall`) hold the same
rules for an assistant, with the steps of a final pre-merge check.

## The rules

These are the project's hard constraints. A pull request that breaks one is not merged.

1. **Everything generated is synthetic.** Never bring real patient data into the repository or
   a cohort, not even as a test fixture.
2. **Licensed reference data is never committed or redistributed.** The PBS Schedule,
   SNOMED CT-AU and AMT, RCPA SPIA and the full LOINC release are fetched by `shd-refdata` to a
   folder outside the repository ([refdata.md](../refdata.md)), and a generator refuses what
   their terms do not allow. `out/`, `refdata-cache/`, `seed_data/NCTS/` and
   `synthetic_demographics.sqlite3*` are never committed: stage files by name, never
   `git add -A` or `git add .`.
3. **Structured first, then rendered.** Every fact a document states comes from the patient's
   record (`PatientRecord` in `cohort/model.py`), and is in its facts sidecar. No model writes a
   fact, and codes never pass through a model (`--narrate` only rewords, and a rewrite that
   changes a fact is rejected).
4. **No priority bands.** The expected band of a report is a clinician's judgement, written
   independently of the generator. No document, sidecar or table says how urgent a report is.
5. **Every clinical parameter cites its source or is marked a judgement or a knob**, beside it
   in its TOML file under `synthetichealthdata/data/` and in [cohort.md](../cohort.md). Clinical
   values live in those files, never in code. Never change one to make a test pass, and never
   invent one: clinical judgements are the maintainer's. Treatment represents calendar year 2025;
   an older Australian figure is carried forward to it.
6. **The same seed gives the same cohort.** See "Random streams" below. A change that moves
   existing draws is allowed only when the pull request says so, and says which patients change
   (HANDOVER records each: "the same seed gives another record to …").
7. **`cohort.sqlite` has a format.** A change to its tables or columns raises `FORMAT` in
   `cohort/database.py`. ReportTriage refuses a format its `DATABASE_FORMATS` does not list, so
   its pull request is a merge-order dependency (see "ReportTriage" below).

And the coding rules:

- **Pure functions in small modules.** A draw takes its parameters, its stream and the record,
  and returns a new value; records are frozen dataclasses changed with `dataclasses.replace`.
- **Test-driven.** Write the failing test first.
- **Inline documentation a junior contributor can follow** is mandatory: every module opens with
  a docstring saying what it does and where its parameters and design are.
- **Files under 500 lines.** Split a module before it passes 500, by a verbatim move of exact
  line ranges: the test count unchanged, and the same seed giving byte-identical files before and
  after. HANDOVER lists the files close to the limit.
- **No technical debt.** An error found is fixed, or lodged as a GitHub issue.
- **Every session ends in at least a draft pull request** to `main`, whose body says what is
  done, what is not and what blocks it. Write `Closes #N` only when the pull request completes
  the issue.

## How a cohort is made

```mermaid
flowchart TD
    CLI["__main__.py: the command line"] --> SPEC["spec.CohortSpec: seed, size, as-of date"]
    SPEC --> DRAW["simulate.draw_cohort"]
    DRAW --> ADULT["simulate.draw_patient (an adult)"]
    DRAW --> CHILD["children.draw_child (a child)"]
    ADULT --> REC["model.PatientRecord"]
    CHILD --> REC
    REC --> NAR["narrate.narrate (only with --narrate)"]
    NAR --> OUT["export.write_cohort"]
    REC --> OUT
    OUT --> FEED["hl7.py: feed.hl7 (ORU^R01)"]
    OUT --> LET["hl7_letters.py: letters.hl7 (REF^I12)"]
    OUT --> JSON["context.jsonl, documents.jsonl, documents/, manifest.json"]
    OUT --> DB["database.py: cohort.sqlite"]
```

- `simulate.draw_cohort` draws each patient from its index: `spec.is_child` says, from a stream
  of the index's own, whether it is a child (by `--child-share`), and each patient's draws are
  labelled with its index, so growing a cohort keeps every patient the smaller one had.
- An adult is built in the fixed order of `simulate.draw_patient`: who (age, sex, conditions),
  where, the person, onsets, physiology, medicines, past medicines, an admission, registrations,
  doses and coding, allergies, then the course (collections, results, documents), the
  specialist advice the GP follows (which draws the course again from that day), and the visits.
  Chapter 1 of the generation guide draws it.
- A child is built in `children.draw_child` on a path of its own: household, practice, person,
  growth, the condition courses, immunisations and the nurse's visits, the admission at the
  diagnosis of type 1 diabetes and the diabetes course, the condition visits (ADHD's
  paediatrician among them), flares and acute illnesses, tests, the GP's acute notes, then the
  fracture clinic's letters, the diabetes admission's and team's documents, and the emergency
  department's and the ward's summaries.
- `export.write_cohort` writes every file from the same records, and `database.py` the SQLite
  file, under a temporary name renamed when complete. Tests hold the files and the database
  equal byte for byte.

## Code map

All of the generator is in `synthetichealthdata/cohort/`. Each module's docstring says more.

### The cohort and its records

| Module | What it does |
|---|---|
| `__main__.py` | The command line: parses options, draws, narrates if asked, writes. |
| `spec.py` | `CohortSpec`, `parameters()` (`data/cohort.toml`, read once), `stream(seed, *labels)`, `weighted`. Imports nothing else of the generator. |
| `childdata.py` | The children's parameter files, each read once: `parameters()` (`children.toml`), `schedule()` and `influenza()` (`immunisation.toml`), `acute()`, `conditions()`, `letters()`, `ed()`, `ward()`, `diabetes()`, and the growth charts. |
| `model.py` | The record: `Person`, `Registration`, `Clinician`, `ConditionEntry`, `MedicationEntry`, `AllergyEntry`, `Result`, `Panel`, `Episode` (a collection), `Encounter`, `Observation`, `Document`, `Admission`, `PatientRecord`. |
| `simulate.py` | `draw_patient` (an adult, in order) and `draw_cohort`. |
| `record_past.py` | `with_past`: an adult's past on the record (earlier medicines, admissions, allergies). |
| `workdays.py` | `working_day`: a collection or visit due on a Sunday or a fixed national holiday, or on a day `away` (a child's `kept_free` days), moves to the next working day. |

### Adults

| Module | What it does |
|---|---|
| `prevalence.py` | Which chronic conditions an adult has, by age and sex. |
| `people.py`, `practice.py` | Who the patient is (name, status, household, next of kin); practices, GPs, nurses and laboratories sized to the cohort. |
| `identifiers.py`, `namelist.py`, `translit.py` | Valid-in-form IHI, Medicare and provider numbers; the name lists and how they are built; names in ASCII for HL7. |
| `medicines.py`, `history.py` | Current medicines by condition, drug, strength and coding; stopped and replaced medicines, allergies, an adult's adrenaline device. |
| `risk_factors.py` | Whether an adult smokes, a course of a medicine to stop, what the practice has on record, and the smoking lines of the yearly review. |
| `admissions.py`, `advice.py` | A hospital admission and what it does to the medicines; the specialist advice the GP follows. |
| `adult_onset.py`, `onset_notes.py` | Type 2 diabetes found during the history: its course (`draw`, `unfold`) and the GP's notes. |
| `kidney_onset.py`, `kidney_albuminuria.py` | Kidney disease found during the history: by an eGFR that stays below 60, or by a urine albumin that stays raised. `kidney_onset.played` takes the steps of both. |
| `albuminuria_level.py` | Who with high blood pressure alone has a yearly urine albumin, how high the ratio of those followed usually is, and kidney disease known by it when the history begins. In a remote community: the factors and the yearly chances of its Aboriginal and Torres Strait Islander adults, with diabetes or without (`[rates.albuminuria]` of `remote.toml`; the shares known at the start are read in `kidney_albuminuria.followed`). Run as a module it fits `[onset.albuminuria.hypertension_factor]` again, and with `remote` the community's factors. |
| `kidney_diagnosis.py`, `kidney_notes.py` | What either diagnosis brings (the `Course`, medicines, tests, reviews), and its notes and reports. |
| `kidney_referral.py` | Whether the GP refers kidney disease found by its albuminuria, and the nephrologist's letter. |
| `onset_age.py` | The age at which a condition began, from yearly rates of new diagnoses, given that the person has it today. Used for atrial fibrillation; the other conditions are to follow. |
| `fibrillation.py`, `fibrillation_course.py` | Atrial fibrillation that the GP finds during the history: the rules (scores, chances, doses, the medicine for the rate) and `applied`, which puts the course on a record; who is found and when (`begins`, `draw`), the course played (`played`), and beside those of diabetes and kidney disease (`beside`). |
| `fibrillation_decision.py` | The tests asked for at a new atrial fibrillation (`owed`), the results read by a day (`read`), and the decision about an anticoagulant on them (`decided`), for the GP and for a hospital. |
| `fibrillation_stay.py` | The hospital that finds an atrial fibrillation: the draws of its route (`at_hospital`), and its stay on the record before any course is played (`settled`, called by `record_past.with_past`); then what the hospital measured and started (`tested`, `treated`) and when the GP sees the patient (`seen_after`). |
| `fibrillation_slow.py` | What the GP does about a slow pulse in that course. The notes draw the pulse, so they are written first: `next_answer` finds a slow pulse without an answer, and `simulate.course` plays the patient again with it (`with_answers`, `in_notes`, `pulse_note`). |
| `fibrillation_documents.py` | Which documents that course brings, and when: the GP's notes, the day of the review, its echocardiogram (`scans.py` renders it) and the hospital's summary. |
| `fibrillation_notes.py` | The GP's notes of the diagnosis, the results, the review and a change of the anticoagulant, and the words they share with those after a hospital (the pain management review is `kidney_notes.pain_review_note`). |
| `fibrillation_after.py` | The GP's notes around a hospital that finds it: of the visit that sends the patient in (`sent_in_note`), and of the first visit after it (`after_note`). |
| `fibrillation_summaries.py` | What a hospital that finds it writes: the emergency department's summary (`emergency_summary`), the discharge summary of an admission for it (`admission_summary`), what another admission's summary says of it (`added`), and the facts of the new condition (`new_condition`). The layout of every adult's discharge summary is `discharge.laid_out`. |
| `repeats.py` | Which results outside their interval are repeated at a new atrial fibrillation: clear abnormalities, by the variation within one person; the minor ones; those of known kidney disease. Read by the course and by its note. |
| `glomerular.py`, `glomerular_course.py` | IgA nephropathy found during the history: who has it (the rates of `data/glomerular.toml`), its `Course`; the days, values, diagnosis and treatment. Called by `simulate.draw_patient`; `played` stands in for `kidney_onset.played`. |
| `glomerular_notes.py`, `glomerular_letters.py` | Its documents: the GP's notes, the urine report and the ultrasound; the nephrologist's three letters. |
| `vasculitis.py`, `vasculitis_course.py` | ANCA-associated vasculitis found during the history (`[anca]` of `data/glomerular.toml`): its `Course` and the kidney function of each day (`usual`, reached through `glomerular.usual`); the days and values (`begun`), the admission, what stops and comes back, the conditions (`played`), the report of the antibodies (`with_reports`). The entry points of `glomerular_course.py` and `glomerular_notes.py` pass a `vasculitis.Course` on, so `simulate.py` does not know of it. |
| `vasculitis_notes.py`, `vasculitis_summary.py` | Its documents: the GP's four notes and the urine report; the discharge summary (in place of `discharge.py`'s, which has no such diagnosis) and the nephrologist's two letters. |
| `kidney_failure.py`, `kidney_cause.py` | Stage 5 kidney disease on record once results confirm it; a named cause of advanced kidney disease. |
| `physiology.py`, `analytes.py`, `panels.py`, `equations.py`, `extras.py` | Usual values and `measure`; analytes and intervals by age; panels; eGFR, CKD stage and LDL; the tests a GP adds. |
| `coagulation.py` | The coagulation profile of a new atrial fibrillation: PT, INR, APTT and fibrinogen. A module of its own, as a draw added to `measure` would move every patient's results. |
| `monitoring.py`, `visits.py` | When blood and urine are collected; visits to the GP and blood pressure. |

### Documents

| Module | What it does |
|---|---|
| `documents.py` | `documents_for`: which documents a record calls for, and when. |
| `one_consultation.py` | The yearly review and a course's note of the same day as one note (`simulate.py` calls it once every course has written its notes, before the films, CT, histology and cultures are added). |
| `rendering.py` | What every renderer shares: the `Context` of the day, dates, lists, result lines, who signs. |
| `notes.py`, `note_plans.py` | The GP's chronic condition review and its plan lines. |
| `letters.py`, `scans.py`, `reports.py`, `discharge.py` | Specialist letters; renal ultrasound and echo; films, CT, histology and urine culture; adult discharge summaries. |
| `findings.py` | Planted actionable findings and decoys (`data/imaging_findings.toml`). |
| `narrate.py` | Optional rewording by a local model, with the checks a rewrite must pass. |

### Children

| Module | What it does |
|---|---|
| `children.py` | `draw_child`: the order a child is built in, and which stream each part uses. |
| `growth.py`, `immunisation.py`, `nurse_visits.py` | Growth on the WHO and CDC charts; every dose since birth; the practice nurse's visits and notes. |
| `acute.py`, `acute_visits.py`, `courses.py` | Acute illnesses and doses; the GP's notes, reviews and courses; no medicine written twice. |
| `skin_sores.py` | Skin sores in a remote community, in place of impetigo: visits, treatment, the swab and its answer. |
| `apsgn.py`, `apsgn_record.py`, `apsgn_reports.py`, `apsgn_notes.py` | Post-streptococcal glomerulonephritis in a remote community: the case drawn, its days and measurements, its laboratory reports, its documents. |
| `apsgn_household.py` | The household of such a case: whether it comes, and each brother's or sister's visit. `children.with_households` joins them: the one place where a child's record depends on another child's, so `draw_cohort` draws those children twice. |
| `apsgn_adult.py` | An adult who had it as a child: the problem list's line and a urine albumin that is more often raised (then `kidney_albuminuria.py`). Called by `simulate.draw_patient`. |
| `acute_tests.py`, `child_reports.py`, `child_results.py` | The tests a visit sends and what they find; a child's films; laboratory values from the interval of the age. |
| `child_conditions.py`, `condition_visits.py`, `condition_notes.py`, `onset_fit.py` | Long-term conditions and their courses; what they put in the record; the notes; how a "derived" onset curve is fitted. |
| `adhd_course.py`, `adhd_letters.py` | The ADHD paediatrician's visits and letters, and the GP's filing notes. |
| `child_letters.py` | The fracture clinic's letters. |
| `ed_visits.py`, `ed_summaries.py` | Emergency department visits by route; their summaries, referral and filing notes. |
| `ward_stays.py`, `ward_summaries.py` | Admissions from the department; the ward's summaries and notes. |
| `diabetes_admission.py`, `diabetes_admission_summary.py` | The admission at the diagnosis of type 1 diabetes, and its documents. |
| `diabetes_course.py`, `diabetes_reports.py`, `diabetes_letters.py`, `diabetes_checks.py`, `child_monitoring.py` | The diabetes team's course, copied laboratory reports and letters; the checks of `diabetes.toml`; the HbA1c's units. |

### Identity, messages and files

| Module | What it does |
|---|---|
| `identity.py`, `sending.py` | Each holder's registrations of a patient (identity noise); a patient's drawn for every sender, and which one a message is sent under. |
| `hl7.py`, `hl7_codes.py`, `hl7_letters.py` | ORU^R01 result messages; LOINC codes, document types and fixed values; REF^I12 letters. |
| `export.py` | `write_cohort`: the text files and the manifest. |
| `database.py`, `database_schema.py` | `cohort.sqlite`, `FORMAT`, `APPLICATION_ID` and the content digest; its tables and views. |

### Calibration and other packages

| Module | What it does |
|---|---|
| `cohort/calibrate.py`, `cohort/pbs_calibration.py` | Rebuild `data/cohort_calibration.toml` from ABS tables and PBS Date of Supply (`uv sync --extra calibrate`). |
| `cohort/pbs_trend.py` | Months of supply by class and year, to carry a share to 2025. |
| `synthetichealthdata/refdata/` | `shd-refdata`: licence gate, ledger, downloads, profiles ([refdata.md](../refdata.md)). |
| `synthetichealthdata/medical.py`, `pbs.py` | Kept for a later use; no cohort calls them. They read `seed_data/` from the repository root. |

## Random streams

Determinism rests on `spec.stream(seed, *labels)`: each draw takes a `random.Random` seeded from
the seed and its own labels (`stream(seed, "child", index, "ward")`). Two consequences:

- **A new draw gets a new stream.** Never take a new draw from an existing stream: every later
  draw on it would move, and with it every patient who reaches that point. A new part of the
  record gets labels of its own, and so does a draw that only some patients make (a child's
  tests, what follows a result, route 3 of the department).
- **Order within a stream is part of the output.** Moving a draw earlier or later on a stream,
  or skipping it for some patients, changes what follows. Where that is unavoidable, measure
  which patients change (a cohort drawn before and after, compared file by file), and say so in
  the pull request and in HANDOVER.

Tests pin what must not move: an adults-only cohort's files are pinned in
`tests/test_children.py`, and `tests/test_database.py` checks that the same seed gives the same
digest.

## Adding a part

The children's parts and the adult onsets were each built in the same steps; follow them.

1. **Research.** A note in `research_notes/` with every figure, where it was read, and whether
   from the full text, an abstract or a search summary. Australian sources first: do not assume
   another country's practice.
2. **Design.** A spec in `docs/superpowers/specs/YYYY-MM-DD-<topic>-design.md`: what is drawn,
   from which stream, what the record gains, the documents and their facts, what changes for the
   same seed, and the questions for the maintainer. The maintainer approves it, usually by
   rulings on its questions, before code is written. A plan in `docs/superpowers/plans/` may
   follow.
3. **Parameters.** Each value in a TOML file under `synthetichealthdata/data/`, with its source
   or its status (cited, derived, judgement, knob) beside it. A file whose values can be edited
   into a state the code cannot draw from gets checks when it is read (as `diabetes_checks.py`).
4. **Code, test first.** Pure functions in new modules, a stream of their own, the record
   changed by `replace`. Tests for the rules, the rates (with a tolerance from the sample's
   size, not a number the seed of the day happens to meet), and for what must not move.
5. **Examples.** For a part with documents, a script that draws examples into `out/review/`
   (never committed) for the maintainer to judge. Shares and wording are judged on examples
   and tables, not on a list of parameters.
6. **ReportTriage.** If the feed or `cohort.sqlite` changed, run its check (below).
7. **Documents.** Update them as the next section says, then open the pull request.

## Which documents a change updates

| A change to… | Update |
|---|---|
| Anything | [HANDOVER](../HANDOVER.md) and the [ROADMAP](../ROADMAP.md): what is done, what is next. Keep both under 500 lines; summarise what is done briefly. |
| What a cohort contains | [cohort.md](../cohort.md), with its "What it does not do yet"; the chapter of the [generation guide](../user/generation/README.md) it belongs to, and [chapter 11](../user/generation/11-limitations.md) |
| How a user runs it, or what they get | The [runbook](../user/manual/runbook.md) and the [README](../../README.md) |
| A source | [Chapter 9](../user/generation/09-sources.md) of the generation guide |
| A ruling of the maintainer | Beside its parameter, in [chapter 10](../user/generation/10-rulings.md), and in cohort.md |
| The modules | This guide's code map |
| `cohort.sqlite`'s columns | `FORMAT`, cohort.md's "cohort.sqlite", the runbook's section 4, and ReportTriage |

## ReportTriage

[ReportTriage](https://github.com/cairn-ehr/ReportTriage) is the main consumer. Its check is not
in CI: run it after any change to the feed or to `cohort.sqlite`. The `finalcheck` skill says
how: its database tests on a fresh cohort in both profiles and with identity noise, its survey
(every message read, none rejected), and where the change warrants it its worker. HANDOVER
records the last run and its counts. ReportTriage reads no letters, so a change to letters alone
needs no check.

## Things to know

HANDOVER's "Things to know" lists the pitfalls met so far: tests that count rare things, stale
bytecode after a mutation check, the patient's real age against the age by the recorded date of
birth, and others. Read it before a first change.
