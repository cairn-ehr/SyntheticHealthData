# Children in the cohort: design

Status: approved by the maintainer 2026-11-30. Settles the
ROADMAP decision "Children: conditions, tests and paediatric reference intervals (#20)".

## Intent

The generator is used for ReportTriage, but also to fill demonstration copies of an EHR and to simulate
workloads. For all three, a cohort should look like a general practice's records. A practice's list includes
children, and today every patient is 18 or over: every part of the generator assumes an adult.

A child's chart must survive the way a GP reads it (the maintainer's own order):

1. **Previous progress notes**, for anything that still needs following up.
2. **New incoming reports**, and whether they answer something a note asked for.
3. A glance at **past history, medicines and allergies**.
4. **Age, weight and height**: is the child growing within parameters?

And, as in any Australian practice, **immunisations** must be in the record (the practice nurse's work).

## Goals

- Children aged 0 to 17 drawn into the cohort in the share in which they attend GPs, each in a household with
  a parent, sharing the address and Medicare card.
- Acute illness as **episodes**: a visit writes a progress note with a plan; some plans bring a follow-up visit
  whose note picks the problem up, some order a test whose report arrives in the feed, and a few are left
  open, so a reader finds something still to follow up.
- **Growth** as a trajectory: each child keeps near their own centile; a few cross centiles (faltering growth,
  rising into overweight). Measured at the visits where a GP or nurse would measure.
- **Immunisations** on the National Immunisation Program schedule, as record entries (vaccine, brand, batch,
  site, date, who gave it), with the coverage and lateness the Australian Immunisation Register reports.
- A short list of childhood conditions, with their medicines and allergies.
- Paediatric pathology and imaging with age-specific reference intervals, for the tests a child's episodes
  order.
- Later: paediatrician letters and emergency department discharge summaries.

## Non-goals

- Acute episodes for adults. The episode code should be reusable by adults later, but adults do not get it in
  this work.
- Developmental assessments, child-protection records, care plans, school reports.
- HL7 messages for immunisations. Immunisations are in the record (`context.jsonl`, `cohort.sqlite`) only.
- Rare paediatric disease, neonatal intensive care, congenital heart disease.

## Anti-goals (failure even if it runs)

- A child's chart that is a list of empty visits, or of unconnected one-off notes.
- Adult reference intervals or critical limits applied to a child's result.
- Growth points that jump between centiles from one visit to the next without a reason.
- A child with no vaccines recorded as the norm.
- Adult output changing beyond what children's presence forces. Forced, and accepted: fewer adults for a given
  `--patients`, and the remaining adults re-enrolled across practices sized for the whole list. Not
  accepted: any change to how an adult is drawn (age, sex, conditions, medicines, results) or to the adult
  calibration. Tests that compare adults compare distributions, not byte-identical records.
- A clinical parameter without a source, or tuned to pass a test.

## Constraints

- Every value in the paediatric calibration cites a source or is marked a judgement or knob, as in
  `data/cohort.toml`. The maintainer's GP knowledge is a decade old (emergency medicine since): GP and
  practice-nurse conventions (schedule, brands, recording practice) are researched and cited, not taken from
  recall. Research goes in `research_notes/` as for earlier work.
- Same seed, same cohort: all draws through `simulate.stream()` with their own labels, so adding children
  does not reshuffle the draws of the adults that remain.
- New modules stay under 500 lines (ROADMAP, "Housekeeping"); do not add to `simulate.py` beyond the hand-off.
- Australian spelling; ruff, ruff format and mypy strict clean; tests for every new piece of logic.
- **ReportTriage dependency:** new record content (immunisations, growth) means `FORMAT = 7` in
  `cohort/database.py`. ReportTriage refuses the file until its `DATABASE_FORMATS` lists 7, so its pull request
  merges first (HANDOVER, "Things to know").

## Approaches

- **A. A child path beside the adult one (chosen).** `draw_patient` hands anyone under 18 to a new child
  module. It reuses identity, enrolment, practice, `Person` and every writer, and draws its own conditions,
  episodes, immunisations and growth from a new paediatric calibration. The adult path is unchanged. Chosen
  because adult cohorts, their calibration and ReportTriage's checks do not move, and the 1,751-line
  `simulate.py` need not be rewritten first. Cost: a patient who turns 18 during the history stays on the
  child path; shared pieces must really be shared or the paths drift.
- **B. Every step age-aware.** One path for all ages. Rejected: it touches nearly every function and
  calibration, adult output would shift in ways hard to review, and the owed split of `simulate.py` would have
  to come first.
- **C. A separate child-only generator merged afterwards.** Dropped: children must share a household, Medicare
  card and practice with a parent in the same cohort.

## Decided

- **Who is a child:** under 18 at the cohort's `as_of` date. The child path owns them for the whole history.
- **How many:** the share of GP attenders aged 0 to 17 in 2025, from the same MBS source as `age_weights`.
  `--patients` counts everyone, so a 300-patient cohort has fewer adults than before.
- **The chronic share** (`--chronic-share`, default 0.8) applies to adults only. Children's conditions are
  drawn at their own prevalences, so most children have none.
- **Practice nurse:** a new kind of clinician at each practice. Immunisation visits are the nurse's, with a
  short nurse's note, often with a weight and height.
- **Immunisation history** (the maintainer, 2026-11-30): always the full history since birth, whatever the
  length of the cohort's history. Each dose follows the schedule in force on the day it was given
  (designer's call, following from "full history": a 17-year-old's infant doses are those of about 2009), so
  the calibration holds a dated table of schedule eras back to about 2008, each cited. Doses before the
  history's start, or before the child joined the practice, are entries with the less detail a register
  import carries.
- **Display order** (the maintainer): a reader shows immunisations newest first, in a scrollable list. The
  generator has no screen; it serves this with a dated entry per dose and a `cohort.sqlite` view that lists
  them newest first.
- **Immunisations:** the NIP schedule, confirmed from the Australian Immunisation Handbook
  (pneumococcal, RSV and state meningococcal B programs changed recently); extra doses for Aboriginal and
  Torres Strait Islander children, and for medically at-risk children from pull request 2, when children
  first have conditions; yearly influenza from 6 months to under 5. Most
  children on time, some late, some catching up, a small share with none recorded or a recorded objection.
  Doses given elsewhere carry less detail. School-program doses (HPV and dTpa in year 7, meningococcal ACWY in
  year 10) appear for some adolescents only.
- **Growth charts:** those Australian practices use, expected to be WHO to age 2 and CDC from 2; confirm with
  a source. Weight, length or height, head circumference under 2, BMI centile from 2.
- **Which patient numbers are children** (builder's call, as the designer's): each patient number decides
  child or adult from a stream of its own, so an adult keeps the draws its number gives today.
- **A child's parent** (designer's call): an adult patient already drawn whose age and sex fit (the parent's
  age at the child's birth within a cited range), at the same practice; siblings may share one parent and
  household. An adult is never redrawn to fit. When no adult fits, the parent is next of kin only, not a
  patient. The share of children linked to a parent in the cohort is reported in the manifest.
- **Practice size** (designer's call): practices are sized for the whole list, children included. The
  number of GPs follows from the cohort's expected adults and the existing `adults_per_gp_fte`, whose source
  derives it from 750 patients of all ages per GP, 83% of them adults: the same arithmetic, and no new
  figure.
- **Growth history** (designer's call): measurements from the later of birth and the history's start, at the
  practice's own visits.
- **Child GP visits in pull request 1** (designer's call): only the nurse's immunisation visits and the
  growth checks that go with them. A child's other GP visits come with their notes in pull request 2, so no
  pull request leaves a child with note-less consultations.
- **Notes:** rendered from the record by templates like the adults' progress notes, with a facts sidecar;
  `--narrate` may reword them under the same rules.

## Delivery, in order (one pull request each)

1. **Children exist.** The child path, the population share, household and parent link, growth,
   immunisations with the practice nurse, and the nurse's immunisation visits and notes (a child's only
   visits). Database format 7.
2. **Acute episodes.** Visits at paediatric rates: presentations at the frequencies children bring them to
   GPs, notes with plans, follow-up visits, open items, short medicine courses; the childhood conditions with
   their medicines and allergies.
3. **Paediatric reports.** The tests and imaging episodes order, paediatric reference intervals and critical
   limits, sent through the feed as now.
4. **Letters.** Paediatrician letters and emergency department discharge summaries.

Each step updates `docs/cohort.md` (including "What it does not do yet"), the runbook, README ("A cohort is a
set of adult patients"), ROADMAP and HANDOVER.

## Left to the builder

- The figures, with sources: attender share by age, paediatric visit rates, presentation mix, condition
  prevalences, immunisation coverage and lateness, growth reference data.
- The starting list of childhood conditions (expected: asthma, eczema, food allergy, ADHD, anxiety and
  depression in adolescents, type 1 diabetes, which ReportTriage's child HbA1c rules need), and of acute
  presentations.
- Whose paediatric reference intervals, with sources, preferring Australian harmonised intervals where they
  exist.
- Module layout, file names, the shape of the new tables and `context.jsonl` fields.
