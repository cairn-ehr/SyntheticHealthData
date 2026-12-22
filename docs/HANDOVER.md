# HANDOVER — SyntheticHealthData

Read this at the start of every session (the `nextsession` skill). It is true of `main` only. All planned work
is in [ROADMAP.md](ROADMAP.md). The project's rules, the map of the code, random streams and which documents a
change updates are in the [developer guide](developer/README.md). What a cohort contains, its sources and its
known gaps are in [cohort.md](cohort.md); how a user runs it is in [user/manual/runbook.md](user/manual/runbook.md);
how the data is generated and what it rests on, for users and reviewers, is in
[user/generation/](user/generation/README.md).

## State (2026-12-18)

What is built, in brief. The dated history of each pull request is in git, the [ROADMAP](ROADMAP.md)'s "Done",
the designs in `superpowers/specs/` (each with an "As built"), and the maintainer's rulings in chapter 10 of the
[generation guide](user/generation/10-rulings.md). Where the code lives is the
[developer guide](developer/README.md)'s code map.

- **Output.** HL7 v2.4 in the HL7 Australia profile (`feed.hl7`, ORU^R01; with `--letters-hl7`, `letters.hl7`,
  REF^I12), JSON Lines, `documents/`, `manifest.json` and `cohort.sqlite` at **database format 10**. The
  `strict` profile is the default and `compatible` stays (decided 2026-12-01). `--identity-noise` (off by
  default) reaches adults only; `--narrate` rewords with a local model, and a rewrite that changes a fact is
  rejected.
- **Adults.** Sixteen chronic conditions calibrated to ABS and PBS data, treatment as in 2025; medicines coded
  (UNII, drugref, PBS item), past medicines, allergies (food anaphylaxis brings a 300 microgram adrenaline device,
  #105), one admission at most, visits and blood pressure, pathology with harmonised intervals, imaging,
  histology, cultures, specialist letters and discharge summaries with planted findings and buried requests,
  advice the GP follows. Stage 5 kidney disease goes on record once the results confirm it (#41). Albuminuria is
  staged by the kidney handbook's 5th edition, A2 from a uACR of 3.0 mg/mmol and A3 above 30 for both sexes (#116,
  pull request 119); the laboratory's flag keeps its ranges by sex. Names come from published counts of names (#42;
  `address_book.db` was removed and stays in git history, by decision).
- **Type 2 diabetes found during an adult's history** (#20, 2026-12-17): the first of the five adult onsets,
  about 25 of 2,400 adults at AIHW's rates (`adult_onset.py`, `onset_notes.py`, `monitoring._plan_course`),
  with remission; a raised HbA1c makes the diagnosis whatever the red cell check shows (pull request 115).
- **Children** (#20): 20.2% of patients by default (`--child-share`), nearly all in a parent's household. Built:
  part 1 (households, growth, immunisations, the nurse's visits), 2a (acute illnesses), 2b (asthma, eczema,
  food allergy, rhinitis, ADHD, teenage anxiety and depression, type 1 diabetes, influenza for children at
  risk), 3 (tests and their reports, intervals by age), 4a to 4e (the letters of the fracture clinic and the
  ADHD paediatrician, the emergency department's and the ward's summaries, the diabetes team's letters and
  copied reports) and 5a (the admission at the diagnosis of type 1 diabetes). The maintainer judged the examples
  of parts 3 to 5a realistic; the judgements still owed are under Next. The reference is
  [cohort.md](cohort.md), "Children", and the guide's [chapter 7](user/generation/07-children.md).
- **ReportTriage** reads format 10 since its pull request 129. Last checks, 2026-12-17: on `main` with type 2
  diabetes onsets (its `main`, 805a8b3), its 9 database tests pass and its survey reads all 9,166 messages of 2,400
  patients (seed 1), none rejected, in both profiles and with noise; after #116 (its `main`, 09d93f1), the same
  tests pass and its survey reads all 1,021 messages of 300 patients (seed 1), none rejected. Its worker last ran on
  2026-12-12: 34,588 reports triaged on 3,000 patients (seed 3; IMMEDIATE 160, SOON 525) and 9,808 on a
  child-heavy cohort. It reads no letters, so letters need no check.
- **`shd-refdata`** downloads licence-gated reference data outside the repository; a cohort needs none of it.
- **Gates:** 1080 tests, of which 1077 pass and the 3 LOINC release tests skip where `seed_data/LOINC/` holds no
  release, as in CI (2 `network` tests deselected; about 10 minutes, 2026-12-21); ruff, ruff format and mypy
  strict are clean. CI runs them on Python 3.11 and 3.13; the three checks are required on `main`.
- **Documentation** was brought in step with `main` on 2026-12-18, and the [developer guide](developer/README.md)
  is new. Keep them in step: its table "Which documents a change updates" says what each change touches.

## Next

Nothing below is blocked on code. The judgements of items 3 and 4 wait on the maintainer; the earlier ones were all
given on 2026-12-02 (recorded in [cohort.md](cohort.md)).

1. **Conditions that begin during an adult's history** (#20; the maintainer's choice of 2026-12-16): type 2 diabetes,
   CKD, atrial fibrillation, heart failure and ischaemic heart disease, each with a consultation and note. Type 2
   diabetes is built (2026-12-17) and **chronic kidney disease is built** (2026-12-18; the State entry above, the
   design `docs/superpowers/specs/2026-12-17-adult-onset-ckd-design.md` with its "As built", the rulings in the
   guide's chapter 10). The build's branch holds pull requests 118 (the design) and 119 (#116) too: merge those two
   first, or this one alone. The maintainer judged its examples on 2026-12-18 (chapter 10). **Owed by the
   maintainer**: the judgements listed in chapter 10's "Decisions owed" (the days of `[onset.ckd]`); and
   `out/review/adult_diabetes_onset_examples.md`, still to judge. **Next: the diseases that lead to kidney failure**
   (glomerulonephritis, above all APSGN in Indigenous communities: #120; the maintainer on 2026-12-18, "while the memory
   is fresh, lets continue with kidney"). **Ruled on 2026-12-19, nothing built** (draft pull request 126): the design
   `docs/superpowers/specs/2026-12-18-kidney-causes-design.md` (five parts, its six rulings in chapter 10). Two
   designs now **await rulings**, each with its questions under "To rule":
   `2026-12-19-remote-practice-design.md` (the maintainer's ruling 1: a flag that makes the practice a remote
   Aboriginal and Torres Strait Islander community's; three approaches, six questions; notes in `remote_practice.md`)
   and `2026-12-19-kidney-cause-design.md` (part A: a cause for those with kidney failure or an eGFR below 30, with an
   immunosuppressant on the medicine list as ruled; five questions; notes in `kidney_causes_immunosuppression.md`).
   Order after the rulings: part A, the remote practice's steps R1 and R2, then APSGN (parts B, C, E), then D. Every
   figure of the two new notes is checked at its source before it becomes a parameter (the remote agent transcribed
   after a context reset). Found on the way: #127 (no patient has a kidney transplant), #124 (kidney disease is tied to
   hypertension too loosely). Atrial fibrillation follows, with research and a design of its own. A medicine a GP starts
   in a history starts low ("Unless there is a very good reason, always starting with a low dose is good practice",
   2026-12-18; #123 for what does not yet). What the kidney build leaves out is #121. Children's later admissions for
   ketoacidosis or severe hypoglycaemia follow.
2. **Run ReportTriage's check again** after the next change to the feed or `cohort.sqlite` (the `finalcheck` skill says
   how; last run 2026-12-17, above). The examples in `out/review/` (not committed) are drawn by the script beside each,
   which takes `<patients> <out.md>` (20000 for the ward and department, 30000 for ADHD, 60000 children for diabetes).
3. **The judgements of `data/acute.toml` are the maintainer's to confirm** (as those of `children.toml` were on
   2026-12-02): the acute share of visits, the presentation weights, treatment shares, review and attendance
   shares, the safety net, the age for capsules, the infant fever rule and the asthma flare. Each is marked
   there. A child's tests are settled (2026-12-06). To judge shares or wording the maintainer wants examples and
   tables, not a list of parameters.
4. **The judgements of `data/child_conditions.toml`**, each marked there (ROADMAP, "Decisions owed"), and eczema at
   15-17 (HealthNuts' figures with the judged remission give about 13%; the ABS survey 3%). The ICD-11 entities of
   eczema, allergic rhinitis, food hypersensitivity and ADHD were read from Wikidata: to be read from WHO's API. For
   ADHD and mood (ROADMAP, "Decisions owed"): the 0.75 and 0.4 treated, the stopping after 5 years, the GP's share of
   scripts, the forms and doses, the review rates and the note wording are judgements. For type 1 diabetes, severe
   asthma and the influenza of children at risk (ROADMAP, "Decisions owed"): the prevalence by band, the pump share from
   5, the reviews, the 0.2 severe, the uptake of 0.4 and 0.6 and the brands at 5 to 17 are judgements; type 1 diabetes's
   ICD-11 entity is from Wikidata too; whether montelukast added to an inhaled steroid carries its PBS item is to decide.
   For the HbA1c of type 1 diabetes (`[hba1c]`): the 0.2 a laboratory reports to the GP, the means by age and the spread
   are judgements.
5. **Split a module before it passes 500 lines.** None is over since pull request 99; `calibrate.py` (498),
   `test_diabetes_course.py` (490), `test_adhd_letters.py` (489), `test_database.py` (483), `test_acute_tests.py`
   and `test_immunisation.py` (479), and `analytes.py` and `diabetes_course.py` (477) are close. A verbatim move by exact line ranges,
   test count unchanged, and the same seed must give byte-identical files before and after (pull request 99).
6. **The remaining gaps of #27 and #20**, in ROADMAP order; after 5a, later admissions for ketoacidosis or severe
   hypoglycaemia, the laboratory tests a GP orders before a delayed referral, the diabetes clinic's GP route and a
   coeliac condition (ROADMAP, "Children"). Needing a judgement: #92 (a floor for HDL) and a subclinical TSH's `low`
   of 5.5 mIU/L, which is under the upper limit of the interval before 14 years (5.8 to 7.3), so that the low end of
   its curve is drawn again until the laboratory flags it: about 7% of draws at 5 to 9 and a third under 1 year (found
   by #95's checks, which hold only the median over that limit; ROADMAP, "Decisions owed"). Found with the kidney
   research (2026-12-17): eGFR falls by a mean of 2.5 a year in kidney disease, uncited, where published figures are
   near 1 (#117).

## Things to know

- **A cohort change can break ReportTriage.** Raising `FORMAT` in `cohort/database.py` makes ReportTriage
  refuse the file until its `DATABASE_FORMATS` lists the number; its PR is then a merge-order dependency. The
  `finalcheck` skill says how to run ReportTriage's check on a fresh cohort.
- **Clinical parameters are the maintainer's.** Every value in `data/cohort.toml`, `data/children.toml`,
  `data/immunisation.toml`, `data/acute.toml`, `data/child_conditions.toml`, `data/child_letters.toml`,
  `data/ed.toml`, `data/ward.toml` and `data/diabetes.toml` cites a source or is marked a judgement or knob. Never
  tune one to pass a test. A curve marked "derived" in `child_conditions.toml` is fitted to cited figures
  (non-negative least squares on the onset increments: `cohort/onset_fit.py`); a test holds it to them, and
  another holds it to the fit.
- **Not in CI:** ReportTriage's check and the `network` tests.
- **Streams that must not move.** Each collection of an adult whose type 2 diabetes is found during the history is
  measured from a stream of its own day and panel, so that a later step never moves an earlier result: keep it so,
  as the steps rest on it. A child's tests, what follows each result (`"results"` and the illness's number), the
  department's route 3, a second-line antibiotic (`after(n, "second")`) and every part from 4a on draw on streams of
  their own for the same reason (the developer guide, "Random streams").
- **Conditions can end.** A condition's `resolved` date (format 9): every reader of a child's condition list follows
  it. An adult's type 2 diabetes can go into remission, and its readers follow `ConditionEntry.active_on`. `has()`
  follows neither, nor do the adult pipeline's other readers, as no other adult condition ends.
- **A child's `kept_free` days** (the admission at the diagnosis of type 1 diabetes and the GP's visit before it) are
  read by the GP's, the department's and the ward's draws, the fracture clinic, the paediatrician and a child's
  tests: `working_day`, `clinic_day` and `clinic_day_before` take them as `away` (#108). The admission itself is
  placed clear of every vaccination day.
- **A child's age for the laboratory.** No eGFR is reported before 18 (by the recorded date of birth, #57), and an
  adult's result collected while still a child carries the interval of that age.
- **Same seed and a child with ADHD (4b):** within the child's own condition-visit stream, later draws shift
  after the dropped GP reviews (those before the hand-over), so other conditions' note wording and later
  medicine draws for that child can differ from `main`; conditions, `Treatment` and the diagnosis day hold, the
  stop is filed on the next working day on or after the drawn stop day (a day or two later for about one stop in
  six; the calibration is in years, so it holds), and every other child and an adults-only cohort are
  unchanged.
- **Tests that count rare things break when the cohort changes.** A new name list broke eight tests. Give a
  tolerance from the sample's size (as `test_buried_actions_are_only_in_the_clinical_course` does), not a
  round number that the seed of the day happens to meet, and count enough for it to mean something. For a
  rare kind of identity noise, turn the noise up: `--identity-noise` is a multiplier, and
  `test_an_imprecise_date_of_birth_changes_no_measurement` draws at 40.
- **A mutation check can leave stale bytecode.** A file changed to text of the same length and restored within
  the same second keeps its `.pyc` (Python compares the source's size and its time to the second): tests then
  fail on code that `git status` shows clean. Restore with `git checkout`, then delete `__pycache__`, or run the
  check with `PYTHONDONTWRITEBYTECODE=1`.
- **`Person.age_on` is the person's real age; `recorded_age_on` is the age by the recorded date of birth.**
  Use the second only for what a laboratory or another holder calculates from the date it was given. It is
  the practice's date: a laboratory's own registration can hold a mistyped one, which the message carries
  while its results were calculated from the practice's (#62).
- **`seed_data/` is read only by the calibration** and by `synthetichealthdata.medical`, from the repository
  root. A cohort needs none of it.
- **With identity noise**, a patient whose date of birth is recorded imprecisely keeps their real age
  (`Person.true_birth_date`, in no file): what is measured follows it, what the laboratory calculates follows the
  recorded date (#45). A person with only one name can be a parent, and the one name is then the child's family
  name (#47).
