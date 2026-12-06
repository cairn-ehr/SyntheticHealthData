# Children, pull request 3: paediatric reports — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development
> (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use
> checkbox (`- [ ]`) syntax for tracking.

**Goal:** A child's visits order tests whose reports reach the feed, with the reference intervals
and alert limits of the child's age, and the notes follow the results.

**Architecture:** Intervals and alert limits become bands by age in `analytes.py`. A child's value
is drawn from the printed interval (`child_results.py`). `acute_tests.py` decides what each
illness sends and what it finds, and builds the reports; `acute_visits.py` writes the notes that
name and follow them. `child_monitoring.py` draws the HbA1c of type 1 diabetes.

**Tech Stack:** Python 3.11+, uv, pytest, ruff, mypy strict. TOML parameter files.

**Spec:** `docs/superpowers/specs/2026-12-06-paediatric-reports-design.md`. Research:
`research_notes/Children, November 2026/paediatric_reports.md` ("the research") and
`acute_episodes.md`.

## Global Constraints

- Gates before every commit: `uv run ruff check && uv run ruff format --check && uv run mypy &&
  uv run pytest -q`. Baseline: 463 passed, 2 deselected.
- Every value in `data/acute.toml` and `data/child_conditions.toml`, and every band in
  `analytes.py`, cites its source or is marked a judgement or a knob. None is tuned to a test.
  **Each interval and alert limit is read again from its source document before it is written**
  (SA Pathology PUB-0816 v5; Tate et al. 2014, Table 2; the RCPA-AACB draft of 28 August 2025).
- `cohort.sqlite`'s columns do not change: `FORMAT` stays 9.
- A patient aged 19 or over when their history begins is byte-identical for a seed.
- No module over 500 lines: `reports.py` is 466 and takes two default arguments only;
  `condition_visits.py` (475) is not touched; new code goes in the new modules.
- Draws for tests come from streams of their own (`"child", index, "tests"` and `"hba1c"`).
- Pure functions; docstrings a junior contributor can follow; lines to 100 columns.

## Review Focus

- A test sent in the last days of the history has no report yet: the note names it, no report is
  in the record, and no review or contact states a result. (Task 5 test.)
- A review on the very day the report is issued states it; one the day before says it is awaited.
  (Task 5 test.)
- A result contact never falls on a day the child has another visit, nor on or after the as-of
  date. (Task 5 test.)
- An infant's normal lymphocyte count (above the adult's alert limit of 10) is flagged neither H
  nor HH. (Task 1 test.)
- A cohort without children, and every patient of 19 or over at the start of their history, is
  what it was (`test_without_children_the_cohort_is_what_it_was`, re-pinned in Task 1 with the
  proof that only intervals and flags under 19 moved).

---

### Task 1: Intervals and alert limits by age

**Files:** Modify `synthetichealthdata/cohort/analytes.py`; create
`tests/test_paediatric_intervals.py`; modify `tests/test_children.py` (the pinned digest).

**Interfaces — produces:**
- `Analyte.by_age: tuple[tuple[float, Interval, Interval], ...]`: `from_age` in years, may be a
  fraction. Constants `DAY = 1 / 365.25`, `WEEK = 7 * DAY`, `MONTH = 1 / 12`.
- `Analyte.critical_by_age: tuple[tuple[float, float | None, float | None], ...]`: (from this age,
  critical low, critical high), youngest first; `critical_low` and `critical_high` are then the
  limits below the first age.
- `Analyte.interval(sex, age: float | None = None)` and `Analyte.flag(value, sex, age=None)`: with
  no age, an adult's (`ADULT = 19.0`).

- [ ] Read the three source documents again (download to the scratchpad, extract the text) and
  correct the research note where a cell differs.
- [ ] Tests first: each band of haemoglobin, white cells, neutrophils, lymphocytes, platelets,
  sodium, potassium (serum set), urea and creatinine at its first day and the day before; the
  adult's interval at 18 (19 for creatinine) is `main`'s; HbA1c has no interval under 18; CRP is
  below 5 at every age; alert limits by age (haemoglobin 80 at 8 months, 90 before; platelets 50
  under 18 and 20 from 18; potassium under 6 months); an infant's lymphocytes of 11 are `N`.
- [ ] Implement; run the gates.
- [ ] Re-pin `test_without_children_the_cohort_is_what_it_was`: show first, with a script in the
  scratchpad run on `main` and on the branch, that the digest is unchanged once the interval and
  flag of every result collected under 19 are left out; say so in the test's comment.
- [ ] Commit.

### Task 2: A child's values

**Files:** Create `synthetichealthdata/cohort/child_results.py`, `tests/test_child_results.py`.

**Interfaces — produces:**
- `years_old(birth: date, day: date) -> float`.
- `healthy(rng, key: str, sex: str, age: float) -> float`: log-normal with the interval's limits
  as the 2.5th and 97.5th centiles.
- `from_quartiles(rng, median: float, q1: float, q3: float) -> float`: log-normal.
- `result(key: str, value: float, sex: str, age: float) -> Result`: rounded, with the interval
  and flag of the age.
- `blood_count(rng, sex, age, neutrophils: float | None = None) -> Panel` (FBC): the white cell
  count is (neutrophils + lymphocytes) / `OTHER_CELLS` (0.9, a judgement).
- `panel(code: str, results: tuple[Result, ...]) -> Panel`, from `PANELS`.

- [ ] Tests first: about 5% of 4,000 healthy draws fall outside the interval (tolerance from the
  sample's size), at 6 months, 5 years and 15 years; the white cell count equals its parts over
  0.9 before rounding; a result carries the interval of its age; quartile draws have the median
  and quartiles asked for (tolerance).
- [ ] Implement; gates; commit.

### Task 3: Presentations, medicines and test parameters

**Files:** Modify `synthetichealthdata/data/acute.toml`, `tests/test_acute.py`.

- `[presentations.uti]`, `.pneumonia`, `.ankle_sprain`, `.wrist_injury`: weights from
  `acute_episodes.md` section 2 (uti 0.8, 0.8, 0.6, 1.0; pneumonia 0.6, 0.4, 0.3, 0.3; the sprain
  row 0.3, 1, 3, 3 halved between ankle and wrist, a judgement); `months = [3, 216]` for uti and
  pneumonia; pneumonia `respiratory = true`; reviews and wording as section 5 and judgement;
  pneumonia's review read from the RCH guideline. Treatments: pneumonia amoxicillin 0.70, 30 mg/kg
  (max 1000) three times daily for 5 days; uti cefalexin 0.90, 20 mg/kg (max 750) three times
  daily for 5 days, and trimethoprim with sulfamethoxazole 0.10, 4 mg/kg of trimethoprim (max
  160) twice daily for 5 days (trimethoprim alone and amoxicillin with clavulanate have no
  children's PBS item read: their shares go to cefalexin, said so there).
- `[medicines.trimethoprim_sulfamethoxazole]`: liquid 40 mg trimethoprim per 5 mL, PBS 3103H.
  Each antibiotic of a urinary infection names its `susceptibility` (the name a culture reports).
- `[results] missed = 0.07` (knob, Casalino 2009).
- `[tests.<kind>]` for `urine_culture`, `chest_xray`, `ankle_xray`, `wrist_xray`, `fbc_crp`:
  `plan` (the note's line), `awaited`, and `[[tests.<kind>.findings]]` rows with `key`, `weight`,
  `says` (the review's words), and, where the finding calls for action, `action` (`switch`,
  `treat`, `splint` or `refer`) with its `act` words and `mode` (`in_person` or `telehealth`).
  Urine culture rows carry the adult renderer's fields (`culture`, `organism`, `susceptible`,
  `resistant`, `finding`, `term`, `comment`) and `weights_by_age` for mixed growth (0.25 under 3,
  0.15, 0.08 from 5). E. coli 0.85, Proteus 0.08, Klebsiella 0.07 of positives (judgement on the
  research's section 4; Enterococcus left out, its treatment not researched). E. coli patterns,
  nested so that an oral choice is always left (judgement): none 0.58; amoxicillin 0.08;
  amoxicillin and trimethoprim 0.22; amoxicillin and amoxicillin-clavulanate 0.04; those and
  cefalexin 0.08 (AURA 2023's marginals 0.42, 0.22, 0.12, 0.08).
- Each presentation lists `tests = { kind = share }`: uti urine_culture 0.95; pneumonia
  chest_xray 0.02 and fbc_crp 0.10; viral_illness fbc_crp 0.03; ankle_sprain ankle_xray 0.40;
  wrist_injury wrist_xray 0.57. `[tests.fbc_crp.values]`: neutrophils and CRP as median and
  quartiles by state (`viral`, `no_consolidation`, `consolidation`; the research's section 6).

- [ ] Tests first (`test_acute_toml_holds_together` extended): finding weights of a kind sum to
  1; every `action` is a known one; every antibiotic of `uti` has a `susceptibility`; the E. coli
  rows give AURA's marginals; no uti or pneumonia under 3 months
  (`test_presentations_keep_to_their_ages`).
- [ ] Write the parameters; gates; commit.

### Task 4: Report renderers

**Files:** Create `synthetichealthdata/cohort/child_reports.py`, `tests/test_child_reports.py`;
modify `synthetichealthdata/cohort/reports.py` (`urine_culture` gains
`specimen: str = "Midstream urine"` and `notes: str = "Dysuria and frequency."`),
`synthetichealthdata/cohort/hl7_codes.py` (`XRANKLE`, `XRWRIST`).

**Interfaces — produces:**
- `chest_xray(record, rng, zone, day, number, finding: dict[str, Any]) -> Document`
- `limb_xray(record, rng, zone, day, number, site: str, finding: dict[str, Any]) -> Document`
  (`site` is `ankle` or `wrist`). Both on `reports._imaging`; facts carry `procedure`, `section`
  `RAD`, `modality` `XR`, `outcome` (the finding's key) and `_planted_facts`.

- [ ] Tests first: each finding's report states its words and carries its key; a fracture or
  consolidation is the report's actionable finding and a normal film has none; `encode_imaging`
  writes each; an adult's urine culture text is unchanged by the new arguments.
- [ ] Implement; gates; commit.

### Task 5: Tests sent, and the notes that follow them

**Files:** Create `synthetichealthdata/cohort/acute_tests.py`, `tests/test_acute_tests.py`;
modify `synthetichealthdata/cohort/acute_visits.py`, `synthetichealthdata/cohort/children.py`,
`tests/test_acute_visits.py`.

**Interfaces — produces:**
- `Sent(kind: str, finding: dict[str, Any] | None, issued: date, report: Document | Episode |
  None, answered: bool)`: `report` is None when it would be issued on or after the as-of date.
- `tests_for(rng, record, illnesses, zone, as_of, cfg) -> list[tuple[Sent, ...]]`, one tuple per
  illness, in order. Every pneumonia draws its film state whether or not a film is sent.
- `needs(sent: Sent, drug: str | None, cfg) -> str | None`: the action a report calls for, given
  the antibiotic written at the first visit.
- `acute_visits(..., sent: list[tuple[Sent, ...]])`: adds the reports to `documents` and
  `episodes`, the plan lines, what a review says, and the result contacts
  (`Encounter.reason = "results review"`, note id `{person}-ACU-{n}C`, `facts["result_of"]`).

- [ ] Tests first: shares of tests and findings within tolerance; a first note names every test
  sent; the four Review Focus cases; a switch only when the organism resists the drug given, and
  to a medicine it is susceptible to; results needing action are answered within tolerance of
  0.93 and a normal result brings no contact; every child's result has the interval of the
  child's age (never the adult's); blood results follow the film state.
- [ ] Implement; wire into `draw_child`; gates; commit.

### Task 6: HbA1c in type 1 diabetes

**Files:** Create `synthetichealthdata/cohort/child_monitoring.py`,
`tests/test_child_monitoring.py`; modify `synthetichealthdata/data/child_conditions.toml`
(`[hba1c]`), `synthetichealthdata/cohort/children.py`.

**Interfaces — produces:** `hba1c_episodes(rng, person, diagnosed: date, start: date, as_of:
date, cfg: dict[str, Any]) -> tuple[Episode, ...]`: a Poisson count at `per_year * to_gp` (3.4 and
0.2) from the later of diagnosis and the history's start; the level is the mean of the age band
plus the child's own offset (SD 12.5) plus each measurement's (SD 6), floor 38 (judgements whose
total SD is the research's 14).

- [ ] Tests first: none without type 1 diabetes or before diagnosis; the rate within tolerance;
  both units agree by the master equation; no interval and flag `N`; the mean by band.
- [ ] Implement; wire; gates; commit.

### Task 7: The cohort as a whole, and the documents

- [ ] Draw 3,000 patients: children's reports are in `feed.hl7`, `documents.jsonl` and
  `cohort.sqlite`; the same seed twice gives the same files; count what a default cohort carries
  (for `docs/cohort.md`).
- [ ] `docs/cohort.md` ("Children", the laboratory's intervals, "What it does not do yet"), the
  user guide (chapters 5, 7, 9, 10 and 11), README where it says a child has no results, ROADMAP
  (done; type 2 diabetes in obese older children as a candidate) and HANDOVER.
- [ ] ReportTriage's check on a fresh cohort (`finalcheck`); gates; commit; the pull request
  leaves draft.
