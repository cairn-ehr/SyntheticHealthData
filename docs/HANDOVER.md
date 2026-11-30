# HANDOVER — SyntheticHealthData

Read this at the start of every session (the `nextsession` skill). It is true of `main` only. All planned work
is in [ROADMAP.md](ROADMAP.md). What a cohort contains, its sources and its known gaps are in
[cohort.md](cohort.md); how a user runs it is in [user/manual/runbook.md](user/manual/runbook.md).

## State (2026-12-01: `main` as it will be once the pull request "Children exist" merges after PR 38)

- **The cohort generator** (`synthetichealthdata/cohort/`) draws adult GP patients with 16 chronic conditions,
  their medicines (coded: UNII, drugref moiety, PBS item), allergies, visits, pathology, imaging, histology,
  urine cultures, specialist letters and discharge summaries. It writes HL7 v2.4 (`feed.hl7`, optional
  `letters.hl7`), JSON Lines and `cohort.sqlite` (**database format 7**).
- **Children** (#20, pull request 1 of 4 in `docs/superpowers/specs/2026-11-30-paediatric-records-design.md`):
  20.2% of patients by default (`--child-share`), nearly all in the household of a parent who is a patient,
  with growth on the WHO and CDC charts, immunisations since birth under the schedule of the day
  (`data/immunisation.toml`), and the practice nurse's visits and notes. No conditions, acute visits, results
  or letters yet. Parameters in `data/children.toml`; research in `research_notes/Children, November 2026/`;
  the reference is [cohort.md](cohort.md), "Children".
- **Options:** `--hl7-profile strict` follows the ADRM 2021.1 fully; `--identity-noise 1` adds each sender's own
  registration of a patient, duplicates, missing identifiers, imprecise dates of birth, swapped and single
  names. Both are off by default.
- **ReportTriage** reads formats 4 to 6 from its PR 89 (merged 2026-11-29). Format 7 needs its pull request
  for format 7 (7 in `DATABASE_FORMATS`, one line and its test), **which must merge first**: until then its
  `main` refuses every `cohort.sqlite` this project writes. With that change a 300-patient cohort was read
  whole, none rejected, in both profiles and with noise (2026-12-01; [cohort.md](cohort.md), "Checked against
  ReportTriage").
- **`shd-refdata`** (`synthetichealthdata/refdata/`) downloads licence-gated reference data outside the
  repository. The cohort needs none of it.
- **Gates:** 319 tests pass (2 `network` tests deselected; the 3 LOINC release tests run only where
  `seed_data/LOINC/` holds a release, and skip in CI); ruff, ruff format and mypy strict are clean. CI runs
  them on Python 3.11 and 3.13; the three checks are required on `main`.
- **Session skills:** `nextsession`, `finalcheck`, `fixall` in `.claude/skills/`.

## Next

Nothing below is blocked on code. Items 1 and 2 need the maintainer first; ask before building.

1. **Owed by the maintainer** (ask at the start of the session):
   - **ReportTriage's pull request for format 7, a merge-order dependency.** The change was made and checked
     in a clone of ReportTriage and handed over as a patch (`git format-patch`, adding 7 to `DATABASE_FORMATS`
     in `src/report_triage/adapters/cohort_database.py`, the comment beside it, and its test). It is to be
     opened on ReportTriage and merged before the children pull request here.
   - **The WHO growth standard tables** (`data/growth_who.csv`, birth to 24 months): WHO's terms ask for
     written permission for substantial reproduction. Whether they may be distributed with this repository is
     to be decided (`research_notes/Children, November 2026/growth.md`, and the header of the file).
   - Whether `--hl7-profile strict` becomes the default, now that ReportTriage's PR 89 is merged (#25).
   - Whether a data set carrying SNOMED CT-AU document types (strict profile) may be shared (#25).
   - The legacy scripts: package them with tests, or retire them in favour of `synthetichealthdata.cohort`
     (#28). This also settles that an installed wheel cannot draw a cohort: `address_book.db` and `seed_data/`
     are read from the repository root.
2. **Judgements to confirm** (marked in [cohort.md](cohort.md)): potassium below 5.0 mmol/L as "allows an ACE
   inhibitor or ARB"; ACE inhibitor or ARB before SGLT2 inhibitor when a letter advises both; the
   identity-noise knobs. For children, each in `data/children.toml`: nurses per GP, 0.35
   (`[practice] nurses_per_gp`); the share of girls by age band (`[population] female_share`); how often a
   child is measured at a visit (`[nurse_visits] measured`, 0.85 under 24 months and 0.5 from 24);
   `parent_tries` (`[families]`, 40, which links 98% to 100% of children to a parent); the 90-day spread of
   school doses (`[immunisation] school_spread_days`), and the summer holidays they avoid, 10 December to 31
   January (in `cohort/immunisation.py`); the 12-month blend where the WHO and CDC charts meet
   (`[growth] chart_blend_months`); the ceiling of a child's weight-for-age z-score (`[growth] weight_z_max`,
   2.5).
3. **Split the oversized modules** before adding to them (see ROADMAP, "Housekeeping"): `simulate.py` is 1,777
   lines. A verbatim move, test count unchanged.
4. **Then, without a decision:** children's pull requests 2 to 4 (ROADMAP, "Children"), and the remaining gaps
   of #27 and #20 in ROADMAP order. Research for them is in `research_notes/Open issues, November 2026/` and
   `research_notes/Children, November 2026/`.

## Things to know

- **A cohort change can break ReportTriage.** Raising `FORMAT` in `cohort/database.py` makes ReportTriage
  refuse the file until its `DATABASE_FORMATS` lists the number; its PR is then a merge-order dependency. The
  `finalcheck` skill says how to run ReportTriage's check on a fresh cohort.
- **Clinical parameters are the maintainer's.** Every value in `data/cohort.toml`, `data/children.toml` and
  `data/immunisation.toml` cites a source or is marked a judgement or knob. Never tune one to pass a test.
- **Not in CI:** ReportTriage's check, the `network` tests, and the legacy top-level scripts.
- **ReportTriage's issue 88** (a date of birth known to the year only read as none) was closed by its PR 99:
  with `--identity-noise 1` its bands no longer rise for it (2026-12-01).
