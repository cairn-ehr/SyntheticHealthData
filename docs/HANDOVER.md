# HANDOVER — SyntheticHealthData

Read this at the start of every session (the `nextsession` skill). It is true of `main` only. All planned work
is in [ROADMAP.md](ROADMAP.md). What a cohort contains, its sources and its known gaps are in
[cohort.md](cohort.md); how a user runs it is in [user/manual/runbook.md](user/manual/runbook.md).

## State (2026-12-01: `main` as it will be once pull requests 40 and 43 merge, in that order)

- **The cohort generator** (`synthetichealthdata/cohort/`) draws adult GP patients with 16 chronic conditions,
  their medicines (coded: UNII, drugref moiety, PBS item), allergies, visits, pathology, imaging, histology,
  urine cultures, specialist letters and discharge summaries. It writes HL7 v2.4 (`feed.hl7`, optional
  `letters.hl7`), JSON Lines and `cohort.sqlite` (**database format 7**). `simulate.py` holds `draw_patient`
  and `draw_cohort` only; the steps they call are in `spec.py` (the cohort's specification, parameters and
  random streams), `prevalence.py`, `people.py`, `medicines.py`, `admissions.py`, `monitoring.py` and
  `advice.py`.
- **Children** (#20, pull request 1 of 4 in `docs/superpowers/specs/2026-11-30-paediatric-records-design.md`):
  20.2% of patients by default (`--child-share`), nearly all in the household of a parent who is a patient,
  with growth on the WHO and CDC charts, immunisations since birth under the schedule of the day
  (`data/immunisation.toml`), and the practice nurse's visits and notes. No conditions, acute visits, results
  or letters yet. Parameters in `data/children.toml`; research in `research_notes/Children, November 2026/`;
  the reference is [cohort.md](cohort.md), "Children".
- **Options:** the HL7 profile is `strict` by default (the ADRM 2021.1 followed fully; the maintainer's
  decision of 2026-12-01), and `--hl7-profile compatible` keeps the older shape. `--identity-noise 1` adds
  each sender's own registration of a patient, duplicates, missing identifiers, imprecise dates of birth,
  swapped and single names; it is off by default.
- **Decided on 2026-12-01** (recorded in [cohort.md](cohort.md)): a cohort carrying the two SNOMED CT-AU
  document type codes may be shared, provided it is synthetic and holds no real patient data; potassium below
  5.0 mmol/L for starting an ACE inhibitor or ARB, and the ACE inhibitor or ARB before the SGLT2 inhibitor,
  are confirmed. The legacy top-level scripts are retired and removed (#28); they are in the git history.
- **ReportTriage** reads formats 4 to 7 from its PR 108 (merged 2026-12-01). A 300-patient cohort was read
  whole, none rejected, in both profiles and with noise (2026-12-01; [cohort.md](cohort.md), "Checked against
  ReportTriage"). The default now writes the messages that `--hl7-profile strict` wrote then, byte for byte.
- **`shd-refdata`** (`synthetichealthdata/refdata/`) downloads licence-gated reference data outside the
  repository. The cohort needs none of it.
- **Gates:** 337 tests pass (2 `network` tests deselected; the 3 LOINC release tests run only where
  `seed_data/LOINC/` holds a release, and skip in CI); ruff, ruff format and mypy strict are clean. CI runs
  them on Python 3.11 and 3.13; the three checks are required on `main`.
- **Session skills:** `nextsession`, `finalcheck`, `fixall` in `.claude/skills/`.

## Next

Nothing below is blocked on code. Items 1 and 2 need the maintainer first; ask before building.

1. **Owed by the maintainer** (ask at the start of the session):
   - The bundled name list, `address_book.db` (#42): which data set it came from and under which licence.
     Neither is recorded, and the list is redistributed with the repository.
   - `synthetichealthdata/pbs.py`, and the `random_*` functions of `synthetichealthdata/medical.py`: nothing
     calls them since the legacy scripts were retired. Keep them for a later use, or remove them with their
     tests.
   - What is left of #25 now that strict is the default: [cohort.md](cohort.md)'s table decides each of its
     points with evidence. Close it, or name what remains; and say whether the compatible profile stays.
2. **Judgements to confirm** (marked in [cohort.md](cohort.md)): the identity-noise knobs. For children, each
   in `data/children.toml`: nurses per GP, 0.35 (`[practice] nurses_per_gp`); the share of girls by age band
   (`[population] female_share`); how often a child is measured at a visit (`[nurse_visits] measured`, 0.85
   under 24 months and 0.5 from 24); `parent_tries` (`[families]`, 40, which links 98% to 100% of children to
   a parent); the 90-day spread of school doses (`[immunisation] school_spread_days`), and the summer holidays
   they avoid, 10 December to 31 January (in `cohort/immunisation.py`); the 12-month blend where the WHO and
   CDC charts meet (`[growth] chart_blend_months`); the ceiling of a child's weight-for-age z-score
   (`[growth] weight_z_max`, 2.5). For kidney failure (#41, decided 2026-12-01: every patient at stage 5
   has it on record): that the record says so 90 days after the eGFR first falls below 15
   (`[conditions.esrf] recorded_after_days` in `cohort.toml`), and that nobody starts dialysis during the
   history. And in `cohort/immunisation.py` (`outstanding`): a nurse's note drops an
   outstanding dose only when every antigen in it has a later dose given, so a missed hexavalent dose stays
   outstanding after a later DTPa or Hib dose, for its hepatitis B and polio.
3. **Split the remaining oversized modules** before adding to them (see ROADMAP, "Housekeeping"):
   `documents.py` (922 lines) is the largest and the one children's pull requests 2 to 4 will add to. A
   verbatim move, test count unchanged, and the same seed must give byte-identical files before and after
   (how `simulate.py` was split, pull request 40).
4. **Then, without a decision:** children's pull requests 2 to 4 (ROADMAP, "Children"), and the remaining gaps
   of #27 and #20 in ROADMAP order. Research for them is in `research_notes/Open issues, November 2026/` and
   `research_notes/Children, November 2026/`.

## Things to know

- **A cohort change can break ReportTriage.** Raising `FORMAT` in `cohort/database.py` makes ReportTriage
  refuse the file until its `DATABASE_FORMATS` lists the number; its PR is then a merge-order dependency. The
  `finalcheck` skill says how to run ReportTriage's check on a fresh cohort.
- **Clinical parameters are the maintainer's.** Every value in `data/cohort.toml`, `data/children.toml` and
  `data/immunisation.toml` cites a source or is marked a judgement or knob. Never tune one to pass a test.
- **Not in CI:** ReportTriage's check and the `network` tests.
- **An installed wheel cannot draw a cohort:** `address_book.db` is read from the repository root (and
  `seed_data/` by the calibration). Moving the name list into the package waits on #42.
- **ReportTriage's issue 88** (a date of birth known to the year only read as none) was closed by its PR 99:
  with `--identity-noise 1` its bands no longer rise for it (2026-12-01).
