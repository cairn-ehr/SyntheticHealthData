# HANDOVER — SyntheticHealthData

Read this at the start of every session (the `nextsession` skill). It is true of `main` only. All planned work
is in [ROADMAP.md](ROADMAP.md). What a cohort contains, its sources and its known gaps are in
[cohort.md](cohort.md); how a user runs it is in [user/manual/runbook.md](user/manual/runbook.md).

## State (2026-12-02: `main` as it will be once pull requests 48 and 49 merge)

- **The cohort generator** (`synthetichealthdata/cohort/`) draws adult GP patients with 16 chronic conditions,
  their medicines (coded: UNII, drugref moiety, PBS item), allergies, visits, pathology, imaging, histology,
  urine cultures, specialist letters and discharge summaries. It writes HL7 v2.4 (`feed.hl7`, optional
  `letters.hl7`), JSON Lines and `cohort.sqlite` (**database format 7**). `simulate.py` holds `draw_patient`
  and `draw_cohort` only; the steps they call are in `spec.py` (the cohort's specification, parameters and
  random streams), `prevalence.py`, `people.py`, `medicines.py`, `admissions.py`, `monitoring.py`,
  `advice.py` and `kidney_failure.py`. `documents.py` holds `documents_for` only (which documents a record
  calls for, and when); the renderers are in `notes.py`, `letters.py`, `scans.py`, `reports.py` and
  `discharge.py`, what they share (`Context`, the helpers) in `rendering.py`, and the plan lines of a GP's
  note in `note_plans.py`.
- **Children** (#20, pull request 1 of 4 in `docs/superpowers/specs/2026-11-30-paediatric-records-design.md`):
  20.2% of patients by default (`--child-share`), nearly all in the household of a parent who is a patient,
  with growth on the WHO and CDC charts, immunisations since birth under the schedule of the day
  (`data/immunisation.toml`), and the practice nurse's visits and notes. No conditions, acute visits, results
  or letters yet. Parameters in `data/children.toml`; research in `research_notes/Children, November 2026/`;
  the reference is [cohort.md](cohort.md), "Children".
- **Names** (#42) come from `data/given_names.csv` (South Australian baby names 1944 to 2013, CC BY 4.0) and
  `data/surnames.csv` (United States 2010 census, public domain), built by `cohort/namelist.py`, which
  refuses a source file whose SHA-256 is not the published file's. `address_book.db` is removed: it probably
  held the names of real people (a public data set extracted from the 2021 Facebook leak). An installed wheel
  can now draw a cohort. **The same seed gives other names than before**; age and sex are the same, and so
  are the conditions but for stage 5 kidney disease. In about one patient in five the onset dates, usual
  results or medicines differ too. The maintainer confirmed the two sources and the knob `HISPANIC_BELOW`
  on 2026-12-02, and decided that `address_book.db` stays in the git history: no rewrite of `main`.
- **Stage 5 kidney disease** (#41): `esrf` is on record for every patient at G5 at entry, and is added during
  the history once the results confirm an eGFR below 15 for 90 days (`[conditions.esrf]`): on the working
  day after the confirming result is issued, and without counting the results of an acute admission or the
  60 days after it (`cohort/kidney_failure.py`). This replaces the rule of pull request 44, which was on
  `main` for a few hours (the row 90 days after the patient's own eGFR fell below 15, whatever the results
  showed): the maintainer's choice of 2026-12-02, who confirmed both readings the same day (the working
  day after; no result of an acute admission).
- **Options:** the HL7 profile is `strict` by default (the ADRM 2021.1 followed fully), and
  `--hl7-profile compatible` keeps the older shape; it stays (decided 2026-12-01). `--identity-noise 1` adds
  each sender's own registration of a patient, duplicates, missing identifiers, imprecise dates of birth,
  swapped and single names; it is off by default. A patient whose date of birth is recorded imprecisely
  keeps their real age (`Person.true_birth_date`, in no file): what is measured follows it, and what the
  laboratory calculates (the eGFR, the reference intervals) follows the recorded date (#45, fixed
  2026-12-02).
- **Decided on 2026-12-01** (recorded in [cohort.md](cohort.md)): strict is the default and #25 is closed; a
  synthetic cohort carrying the two SNOMED CT-AU document type codes may be shared; potassium below 5.0 mmol/L
  for starting an ACE inhibitor or ARB, and that medicine before the SGLT2 inhibitor, are confirmed; the
  legacy top-level scripts are removed (#28); `synthetichealthdata/pbs.py` and the `random_*` functions of
  `synthetichealthdata/medical.py` are kept for a later use, though nothing calls them.
- **ReportTriage** reads formats 4 to 7 from its PR 108 (merged 2026-12-01). A 300-patient cohort with the
  new names and stage 5 on record was read whole, none rejected, in both profiles and with noise
  (2026-12-02; [cohort.md](cohort.md), "Checked against ReportTriage"); the format is still 7. The
  `finalcheck` skill runs it.
- **`shd-refdata`** (`synthetichealthdata/refdata/`) downloads licence-gated reference data outside the
  repository. The cohort needs none of it.
- **Gates:** 350 tests pass (2 `network` tests deselected; the 3 LOINC release tests run only where
  `seed_data/LOINC/` holds a release, and skip in CI); ruff, ruff format and mypy strict are clean. CI runs
  them on Python 3.11 and 3.13; the three checks are required on `main`.
- **Session skills:** `nextsession`, `finalcheck`, `fixall` in `.claude/skills/`.

## Next

Nothing below is blocked on code. Every decision and judgement that was owed was given on 2026-12-02
(recorded in [cohort.md](cohort.md)); only item 1 needs the maintainer, so ask before building it.

1. **Owed by the maintainer, #47:** with identity noise an adult with one name is never a parent, so 2 to 5
   of about 630 children in 3,000 patients have another parent than without noise (family name, sometimes
   Indigenous status and immunisations). May a person with one name be a parent (and what is the child's
   family name), or does a parent never have only one name? Then the fix, and a test that compares a
   cohort with children with and without noise: the identity tests draw none (`child_share=0.0`).
2. **Split the remaining oversized modules** before adding to them (see ROADMAP, "Housekeeping"):
   `physiology.py` (725 lines) is the largest, and children's pull request 3 (paediatric reference
   intervals) will add to it. A verbatim move by exact line ranges, test count unchanged, and the same seed
   must give byte-identical files before and after (how `simulate.py` and `documents.py` were split, pull
   requests 40 and 49).
3. **Then, without a decision:** children's pull requests 2 to 4 (ROADMAP, "Children"), and the remaining gaps
   of #27 and #20 in ROADMAP order. Research for them is in `research_notes/Open issues, November 2026/` and
   `research_notes/Children, November 2026/`.

## Things to know

- **A cohort change can break ReportTriage.** Raising `FORMAT` in `cohort/database.py` makes ReportTriage
  refuse the file until its `DATABASE_FORMATS` lists the number; its PR is then a merge-order dependency. The
  `finalcheck` skill says how to run ReportTriage's check on a fresh cohort.
- **Clinical parameters are the maintainer's.** Every value in `data/cohort.toml`, `data/children.toml` and
  `data/immunisation.toml` cites a source or is marked a judgement or knob. Never tune one to pass a test.
- **Not in CI:** ReportTriage's check and the `network` tests.
- **Tests that count rare things break when the cohort changes.** A new name list broke eight tests. Give a
  tolerance from the sample's size (as `test_buried_actions_are_only_in_the_clinical_course` does), not a
  round number that the seed of the day happens to meet, and count enough for it to mean something. For a
  rare kind of identity noise, turn the noise up: `--identity-noise` is a multiplier, and
  `test_an_imprecise_date_of_birth_changes_no_measurement` draws at 40.
- **`Person.age_on` is the person's real age; `recorded_age_on` is the age by the recorded date of birth.**
  Use the second only for what a laboratory or another holder calculates from the date it was given.
- **`seed_data/` is read only by the calibration** and by `synthetichealthdata.medical`, from the repository
  root. A cohort needs none of it.
- **ReportTriage's issue 88** (a date of birth known to the year only read as none) was closed by its PR 99:
  with `--identity-noise 1` its bands no longer rise for it (2026-12-01).
