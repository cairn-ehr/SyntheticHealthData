# HANDOVER — SyntheticHealthData

Read this at the start of every session (the `nextsession` skill). It is true of `main` only. All planned work
is in [ROADMAP.md](ROADMAP.md). What a cohort contains, its sources and its known gaps are in
[cohort.md](cohort.md); how a user runs it is in [user/manual/runbook.md](user/manual/runbook.md).

## State (2026-11-29, `main` at PR 35)

- **The cohort generator** (`synthetichealthdata/cohort/`) draws adult GP patients with 16 chronic conditions, their
  medicines (coded: UNII, drugref moiety, PBS item), allergies, visits, pathology, imaging, histology, urine
  cultures, specialist letters and discharge summaries. It writes HL7 v2.4 (`feed.hl7`, optional
  `letters.hl7`), JSON Lines and `cohort.sqlite` (**database format 6**).
- **Options:** `--hl7-profile strict` follows the ADRM 2021.1 fully; `--identity-noise 1` adds each sender's own
  registration of a patient, duplicates, missing identifiers, imprecise dates of birth, swapped and single
  names. Both are off by default.
- **ReportTriage** reads formats 4 to 6 from its PR 89 (merged 2026-11-29): a 300-patient cohort is read whole,
  none rejected, in both profiles and with noise.
- **`shd-refdata`** (`synthetichealthdata/refdata/`) downloads licence-gated reference data outside the
  repository. The cohort needs none of it.
- **Gates:** 263 tests pass (2 `network` tests deselected; the 2 LOINC release tests skip, as in CI, where
  `seed_data/LOINC/` holds no release); ruff, ruff format and mypy strict are clean. CI runs them on Python
  3.11 and 3.13; the three checks are required on `main`.
- **Session skills:** `nextsession`, `finalcheck`, `fixall` in `.claude/skills/`.

## Next

Nothing below is blocked on code. Items 1 and 2 need a decision from the maintainer first; ask before building.

1. **Decisions the maintainer owes** (ask at the start of the session):
   - Whether `--hl7-profile strict` becomes the default, now that ReportTriage's PR 89 is merged (#25).
   - Whether a data set carrying SNOMED CT-AU document types (strict profile) may be shared (#25).
   - The legacy scripts: package them with tests, or retire them in favour of `synthetichealthdata.cohort`
     (#28). This also settles that an installed wheel cannot draw a cohort: `address_book.db` and `seed_data/`
     are read from the repository root.
   - Children (#20): which conditions and tests a child has, and whose paediatric reference intervals to use.
     Every part of the generator assumes an adult.
2. **Judgements to confirm** (marked in [cohort.md](cohort.md)): potassium below 5.0 mmol/L as "allows an ACE
   inhibitor or ARB"; ACE inhibitor or ARB before SGLT2 inhibitor when a letter advises both; the identity-noise
   knobs.
3. **Split the oversized modules** before adding to them (see ROADMAP, "Housekeeping"): `simulate.py` is
   1,751 lines. A verbatim move, test count unchanged.
4. **Then, without a decision:** the remaining gaps of #27 and #20 in ROADMAP order. Research for them is in
   `research_notes/Open issues, November 2026/`.

## Things to know

- **A cohort change can break ReportTriage.** Raising `FORMAT` in `cohort/database.py` makes ReportTriage
  refuse the file until its `DATABASE_FORMATS` lists the number; its PR is then a merge-order dependency. The
  `finalcheck` skill says how to run ReportTriage's check on a fresh cohort.
- **Clinical parameters are the maintainer's.** Every value in `data/cohort.toml` cites a source or is marked a
  judgement or knob. Never tune one to pass a test.
- **Not in CI:** ReportTriage's check, the `network` tests, and the legacy top-level scripts.
- **Open finding in ReportTriage:** a date of birth known to the year only is read as none (ReportTriage
  issue 88). It affects only `--identity-noise` cohorts.
