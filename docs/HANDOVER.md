# HANDOVER — SyntheticHealthData

Read this at the start of every session (the `nextsession` skill). It is true of `main` only. All planned work
is in [ROADMAP.md](ROADMAP.md). The project's rules, the map of the code, random streams and which documents a
change updates are in the [developer guide](developer/README.md). What a cohort contains, its sources and its
known gaps are in [cohort.md](cohort.md); how a user runs it is in [user/manual/runbook.md](user/manual/runbook.md);
how the data is generated and what it rests on, for users and reviewers, is in
[user/generation/](user/generation/README.md).

## State (2026-12-28)

- **The cohort generator** (`synthetichealthdata/cohort/`) draws adult GP patients with 16 chronic conditions,
  their medicines (coded: UNII, drugref moiety, PBS item), allergies, visits, pathology, imaging, histology,
  urine cultures, specialist letters and discharge summaries. It writes HL7 v2.4 (`feed.hl7`, optional
  `letters.hl7`), JSON Lines and `cohort.sqlite` (**database format 11**). `simulate.py` holds `draw_patient`
  and `draw_cohort` only; the steps they call are in `spec.py` (the cohort's specification, parameters and
  random streams), `prevalence.py`, `people.py`, `medicines.py`, `admissions.py`, `monitoring.py`, `advice.py`
  and `kidney_failure.py`. `documents.py` holds `documents_for` only (which documents a record calls for, and
  when); the renderers are in `notes.py`, `letters.py`, `scans.py`, `reports.py` and `discharge.py`, what they
  share (`Context`, the helpers) in `rendering.py`, and the plan lines of a GP's note in `note_plans.py`.
  `physiology.py` holds each patient's usual values and `measure`; the analytes and their intervals are in
  `analytes.py`, the panels in `panels.py`, the eGFR, CKD stage and LDL equations in `equations.py`, and the
  tests a GP adds to a routine collection in `extras.py`. `database.py` writes `cohort.sqlite` and holds
  `FORMAT`; its tables and views are in `database_schema.py`.
- **Children** (#20, pull requests 1, 2a, 2b (its last part pull request 66) and 3 (pull request 70), of
  `docs/superpowers/specs/2026-11-30-paediatric-records-design.md`): 20.2% of patients by default
  (`--child-share`), nearly all in the household of a parent who is a patient, with growth on the WHO and CDC
  charts, immunisations since birth under the schedule of the day (`data/immunisation.toml`), and the practice
  nurse's visits and notes. Since pull request 53 (2a) a child brings acute illnesses to the GP at the rate of
  their age: twelve presentations, a GP's note with a plan, a short course dosed by weight, a safety net, a
  review attended or left open, a temperature (`data/acute.toml`; `cohort/acute.py` draws,
  `cohort/acute_visits.py` writes); no two GP visits on one day (#55). Since 2b's first half a child may have
  asthma, eczema, food allergy (egg, peanut, tree nuts, cow's milk) or allergic rhinitis, each with an onset and
  a remission drawn from curves derived to meet the cited prevalence; the medicines by age (Asthma Handbook),
  adrenaline devices by weight, the food allergy list, the GP's diagnosis, review and resolution visits with
  notes, and asthma flares among the acute illnesses (`data/child_conditions.toml`; `cohort/child_conditions.py`
  draws, `cohort/condition_visits.py` writes). A condition has a `resolved` date (database format 9), and every
  reader of the condition list a child's record reaches follows it (#58); `has()` and the adult pipeline's own
  readers (`admissions.py`, `history.py`, `kidney_failure.py`, the films' onsets in `reports.py`) do not, as no
  adult condition resolves. Since 2b's second half (in part, pull request 61) a child may have ADHD (from 4) and
  a teenager anxiety or depression (from 15), with the medicine of `[treatment]` (`draw_treatment`): stimulants
  started by a paediatrician, continued by the GP for half (Qld 0.8) with 6-monthly reviews from the
  paediatrician's hand-over, the onset and stopping calibrated to dispensing by age (#63, pull request 65); one
  SSRI for 0.4 of teenagers, with a mental health plan and 2.5 reviews a year. Since 2b's last part a child may
  have type 1 diabetes at its true prevalence (about one child in 3,000 patients), on a pump (aspart) or on
  glargine with aspart, a medicine's `with` naming what is taken beside it, reviewed by the GP 0.5 times a year;
  a fifth of asthma is severe (`Course.severe`, drawn with the course) and takes the regimens marked `severe`;
  and a child with severe asthma or type 1 diabetes is offered influenza every season at any age
  (`influenza_risks`, passed to `draw_immunisations`, so the courses are drawn before the immunisations). The
  true prevalence, the insulin regimens and severe asthma's medicines are the maintainer's choices of
  2026-12-05; the rest are judgements still owed (below). Since pull request 3 (its design is
  `docs/superpowers/specs/2026-12-06-paediatric-reports-design.md`) a child's visits send tests (`[tests]` in
  `data/acute.toml`; `cohort/acute_tests.py` draws them, `cohort/child_reports.py` and `reports.py` write the
  reports): a urine culture for a urinary infection, an X-ray for an injured ankle or wrist, a chest X-ray for 1
  pneumonia in 50 and a full blood count with CRP for a few, with urinary infection, pneumonia and limb injuries
  among sixteen presentations. The reports are in the feed, with the reference interval and alert limits of the
  age at the collection (`analytes.py`, from the sources the maintainer chose on 2026-12-06; a child's values
  are drawn in `child_results.py`), and an adult's result collected before 19 carries the interval of that age
  too. The review states the result, and a result needing action is answered at the review or at a visit of its
  own (reason `results review`, note `-ACU-nC`), but for the 0.07 missed (the maintainer's ruling of 2026-12-06:
  every such result answered, some missed; the share is a judgement). Since pull request 4a (pull request 77;
  its design is `docs/superpowers/specs/2026-12-07-fracture-clinic-letters-design.md`) the fracture clinic
  writes to the GP who referred a fracture, after each visit on RCH's schedule, until it has healed
  (`cohort/child_letters.py`, `data/child_letters.toml`; the maintainer, 2026-12-07: a letter after each visit,
  discharge after healing); a letter's REF^I12 names its recipient, who may be another GP of the practice. Since
  pull request 4b (pull request 79; its design is
  `docs/superpowers/specs/2026-12-07-adhd-paediatrician-letters-design.md`) a child with ADHD is seen by one
  paediatrician whose letters (`-PAED-n`) change the medicine, by the maintainer's principle of 2026-12-07 (a
  specialist's letter changes the treatment and the GP's note records it; a medicine named without a dose starts
  at the lowest recommended starting dose): `cohort/adhd_course.py` draws the visits (titration to a settled
  dose, reviews, the hand-over of the scripts, the stop) from a stream of its own, `cohort/adhd_letters.py`
  writes the letters and the GP's filing notes, and `condition_visits.py` changes the medicine list on each
  filing day. The dose ladders are the `steps` of the ADHD medicines in `data/child_conditions.toml`; the
  schedule, shares and wording are `[paediatrician]` of `data/child_letters.toml`, all judgements or readings
  owed to the maintainer on the examples. Diagnosis, treatment and medicine are as before; a stop is filed on the
  next working day on or after the drawn stop day (`Treatment.stops`). Since pull request 4c (pull request 81; its
  design is `docs/superpowers/specs/2026-12-08-emergency-department-summaries-design.md`) a child sent home from an
  emergency department brings the GP a discharge summary (`-ED-n`, facts `emergency`, no `admission`), by one of
  three routes: straight there, sent by the GP (a GP visit `-E{n:03d}` and note `-EDR-n` the same day), or on the
  GP's advice after a safety net that names the department. `cohort/ed_visits.py` draws the visits (17
  presentations at AIHW's rates by age and sex) and `cohort/ed_summaries.py` writes the summaries; a course the
  department starts joins the medicine list with a filing note `-EDF-n` (the maintainer, 2026-12-08). A stream of
  its own (`"ed"`), route 3 on a stream drawn from it (#87): adults unchanged, format 10 still; `visits.py` and
  `reports.py` skip a summary with `emergency` or `ward`. Since pull request 4d (pull request 85; its design is
  `docs/superpowers/specs/2026-12-08-children-admissions-design.md`, approved 2026-12-08) a child admitted from the
  department brings the ward's discharge summary (`-WARD-n`, facts `ward`): nine of 4c's presentations at the share
  4c does not send home, x (1 - `home`), and the febrile infant of 28 days or under, always admitted; four routes,
  4c's three and the infant whose pneumonia is not settling at the GP's review (route 4, `not_settling`
  "hospital"). `cohort/ward_stays.py` draws the stays (the course first, the hours from its rows),
  `cohort/ward_summaries.py` writes the summary (the Commission's 2025 order), route 2's GP note `-WR-n` and visit
  `-W{n:03d}`, and the filing note `-WF-n` of a course sent home; a GP course of the same drug running on the day of
  admission stops that day ("changed in hospital"). A stream of its own (`"ward"`): an adults-only cohort is
  byte-identical to `main`; a mixed one (seed 13) differs by its ward documents and what they bring to the children
  who have them, and by 4c's summaries of the under-6s sent home with asthma (`young`, prednisolone for half of them)
  and what follows in those children's draws. Routes 3 and 4 draw on streams of their own. Since pull request 4e
  (its design is `docs/superpowers/specs/2026-12-09-diabetes-care-letters-design.md`, approved 2026-12-09) a child
  with type 1 diabetes is under a hospital clinic (0.79, the department's hospital) or a private specialist (0.21),
  drawn once: `cohort/diabetes_course.py` draws the course from the diagnosis on a stream of its own (`"diabetes"`):
  visits 3.4 a year, an HbA1c at each from `[hba1c]`, the ISPAD 2022 screen with abnormal results at researched rates.
  `cohort/diabetes_reports.py` writes the laboratory reports (every private visit, 0.2 of the hospital's), requested by
  the team and copied to the GP (MSH-6 the GP's practice, OBR-28 and PV1-9 the GP); `cohort/diabetes_letters.py` writes
  a letter after each visit (`-DM-n`) and, where hypothyroidism starts levothyroxine, the medicine entry and the GP's
  filing note (`-DMF-n`). TSH, free T4, lipids and ACR have SA Pathology's intervals by age, tTG-IgA and total IgA the
  adult's (the maintainer, 2026-12-09); `child_monitoring.py` keeps only `ngsp` and the reason. Format 10 still; an
  adults-only cohort differs from `main` only where an adult's TSH, free T4, lipid or ACR was collected under 18 (the
  child's interval, ruled) and in the manifest, whose LOINC list gains 46128-5 and 2458-8, moving its `content_digest`.
  Parameters in `data/children.toml`, `data/acute.toml`, `data/child_conditions.toml`, `data/child_letters.toml`,
  `data/ed.toml`, `data/ward.toml` and `data/diabetes.toml`; research in `research_notes/Children, November 2026/`; the
  reference is [cohort.md](cohort.md), "Children".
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
  2026-12-02). A person with only one name can be a parent, and the one name is then the child's family
  name (#47, the maintainer's decision of 2026-12-02): a child has the same parent at any noise.
- **Decided on 2026-12-01** (recorded in [cohort.md](cohort.md)): strict is the default and #25 is closed; a
  synthetic cohort carrying the two SNOMED CT-AU document type codes may be shared; potassium below 5.0 mmol/L
  for starting an ACE inhibitor or ARB, and that medicine before the SGLT2 inhibitor, are confirmed; the
  legacy top-level scripts are removed (#28); `synthetichealthdata/pbs.py` and the `random_*` functions of
  `synthetichealthdata/medical.py` are kept for a later use, though nothing calls them.
- **ReportTriage** reads format 8 since its PR 119 and format 9 since its PR 120 (both merged 2026-12-03, before
  pull request 56). PR 120 also reads a condition's `resolved`: a resolved condition is current only before that
  day. Its database tests pass and its survey reads all 999 messages, none rejected, on a format 9 cohort in
  both profiles and with noise (2026-12-03; [cohort.md](cohort.md), "Checked against ReportTriage"). Its worker,
  run on 3,000 patients (seed 3) in formats 8 and 9, triages 34,445 reports to the same bands as format 7 (its
  PR 121, after 120). The `finalcheck` skill runs the check. Found there: adults whose history began before 18
  are monitored as adults while still under 18 and were sent an eGFR; since #57 no eGFR is reported before 18
  (by the recorded date of birth; the age confirmed by the maintainer on 2026-12-03). The cohort models no
  pregnancy, so the issue's eGFR in pregnancy does not arise. On 2026-12-06 its `main` (its pull request 127)
  passed its 9 database tests and its survey read all 1,013 messages of a cohort with a child's tests, none
  rejected, in both profiles and with noise; its rules for a child's haemoglobin and HbA1c are now reached (the
  three HbA1c reports of a child with type 1 diabetes were IMMEDIATE on the value alone: the survey reads no
  record). Its worker was not run on this version: owed. **Format 10** (who requested a collection, 2026-12-06)
  is read by its `main` since its pull request 129 (merged 2026-12-06). On that branch the same tests and survey
  passed on a format 10 cohort, in both profiles and with noise. On 2026-12-09 (4e) its `main` (commit 27b730d)
  passed its 9 database tests and its survey read all 3,997 messages, none rejected, in both profiles and with
  noise, on 6,000 patients at `--child-share 0.9`, seed 5 (11 children with type 1 diabetes on both routes, 40
  reports copied to the GP). **On 2026-12-12, on `main` after pull request 102** (ReportTriage at its commit
  72c022b): its 9 database tests pass on 300 patients (seed 1) in both profiles and with noise, on 3,000 (seed 3)
  and on that child-heavy cohort; its survey reads every message, none rejected (1,013, 11,430 and 3,997); its
  worker stores and triages 34,588 reports on the 3,000 (IMMEDIATE 160, SOON 525) and 9,808 on the child-heavy
  cohort (IMMEDIATE 19, SOON 128 with its example site file), and a second run stores nothing. ReportTriage
  reads no letters (`letters.hl7`), so there is no check of them to run.
- **`shd-refdata`** (`synthetichealthdata/refdata/`) downloads licence-gated reference data outside the
  repository. The cohort needs none of it.
- **Debt sweep (pull request 93, 2026-12-09, after 4e):** #87 (route 3 of the department on a stream of its own, so the
  summaries no longer move with the as-of date; **the same seed gives other draws in the department's summaries of most
  children who have one** (the wording, the weight and the doses by it, the temperature, the doctor and the course: the
  draw that seeds route 3 moves the stream for every child), and other visits and ward stays on the GP's advice for a
  child with an eligible GP note; a child with no department visit and no eligible note, and the adults, are unchanged),
  #91 (the diabetes screen's abnormal rates tested against `diabetes.toml`; a redraw that cannot succeed raises), #75 (a
  child's tests keep their stream, though the visit or call that answers one still draws on the acute stream: #94; the
  `feed.hl7` and `documents.jsonl` of 120 adults are pinned in `tests/test_children.py`) and #88 (dexamfetamine's lines
  state each dose's mg in brackets, the maintainer's wording of 2026-12-09). Its final review lodged #94 and #95
  (`diabetes.toml`'s values are not checked when read).
- **Second debt sweep (pull request 97, 2026-12-10):** #94 (what follows a child's test, the visit or call that answers
  a result and the course a result starts, draws on a stream of the illness's own, `"results"` and its number; **the
  same seed gives other draws for a child with a test sent**, 420 of 3,000 children at seed 13: the result's visit and
  call, and the child's later first visits and reviews, which are now those of the same child with no test sent; every
  other child and the adults are unchanged), #95 (`cohort/diabetes_checks.py` refuses a `diabetes.toml` the screen
  cannot be drawn from, by table and key, when `childdata.diabetes()` reads it; the share of IgA-deficient children is
  tested), #82 (a department stay past midnight is held to the day it departs as to the day it arrives, on every route:
  the draws are the same and such a visit is dropped; at seed 3, 20,000 patients, 1,868 summaries where there were
  1,876, #94's changed notes among the causes; its second point, a referral dropped whole at the as-of date, is #96, the
  ward's too) and, of #86, a review of another presentation than pneumonia marked "hospital" is an error, with two tests
  it asked for.
- **Referrals in progress and housekeeping (#96, pull requests 98 and 99, 2026-12-10):** a child the GP sent to the
  department or the ward who is still there on the as-of date keeps the GP's visit and referral note; the summary and
  what it brings wait for the departure. The six modules over 500 lines were split by verbatim moves. Of #86: route 3
  takes its draws for a note whose review was attended, or that a 4c visit already follows, and then drops it (**other
  route 3 draws** for such a child). #82 is closed.
- **Third debt sweep (pull request 102, 2026-12-11):** #69 (a child diagnosed with asthma from the 2nd, 6th or 12th
  birthday on, or given an adrenaline device from the 5th, has no review for that birthday: the diagnosis gave the new
  age's medicine) and, found beside it, the device review now goes to the first allergy given a device before 5 and
  still current, so that a child whose first such allergy resolved no longer keeps the 150 microgram device for years;
  **the same seed gives other condition visits** for a child with such a diagnosis or two allergies with a device (15
  of 4,047 children at seed 3, 20,000 patients; 1 of 625 at seed 13, 3,000), every other child and the adults
  unchanged. #86: a stay spans no clinic visit and no collection (`ward_stays.elsewhere`; one on the day of arrival
  before it is kept), and the rate the stays achieve is tested. #100: the department's route 3 drops a visit past the
  as-of date last, as the ward does; it could not matter at `managed_days` 7, as two such visits never share a day.
  #86 and #100 change nothing at either seed. #101 (lodged and ruled on the same day: "usually continue, if residual
  symptoms late in the course, consider change"): no medicine is written twice at once (`cohort/courses.py`,
  `[taking]` of `acute.toml`): the note continues the course, and for the same illness with less than 2 days or 25% of
  it left says to consider a change; a department visit or ward stay whose course a GP's later visit would start again
  is dropped. The febrile infant is now 29 to 90 days old. In all 54 of those 4,047 children and 6 of the 625 differ
  from `main` before it; at seed 3 4c's summaries are 1,862 (were 1,863), and of 4d's 363 stays 240 came straight and
  27 from the GP (were 239 and 28). #73, #80 and #86 are closed by the maintainer's answers, and #84 by those of
  2026-12-11 and 12: a GP's review after asthma is within 3 days of a department visit that sends the child home on
  prednisolone, else a week, and the next day after the ward's severe attack.
- **Narration (#78, #83, pull request 103, 2026-12-12):** `narrate.py` tells the model who signs a child's letter or
  summary (`SIGNED_BY`, by kind and specialty: the fracture clinic's orthopaedic registrar, the consultant
  paediatrician, the paediatric endocrinologist, the ward's paediatric resident, the department's registrar); the adult
  clinics' prompts are unchanged. A rewritten discharge summary must keep its diagnosis up to a comma, semicolon or
  bracket (most have none, so all of it; a hyphen may be a space), or it is rejected. With Inkling-2-Mini, 28 of 28
  letters and summaries of seed 5 were accepted (`out/review/narration_authors_examples.md`). A cohort without
  `--narrate` is unchanged. Measured on 2026-12-15 (#104, closed): of 108 summaries, two of each of the 57 distinct
  discharge diagnoses of seed 5 (6,000 patients, child share 0.9), 105 were accepted, 3 rejected for an added em dash
  and none for a reworded diagnosis (`out/review/narration_diagnosis_examples.md`, its script beside it): the check of
  #83 needs no loosening.
- **Medicine questions (#54, #59, #68, pull request 106, 2026-12-15):** the maintainer ruled on researched sources
  (`research_notes/Children, November 2026/medicine_questions.md`; guide, chapter 10). A late review not improving on
  amoxicillin switches otitis media to amoxicillin with clavulanic acid (RCH) and adds azithromycin to pneumonia
  (Children's Health Queensland): a presentation's `second` in `acute.toml`, `second_line` in `acute.py`, drawn on a
  stream of its own (`after(n, "second")`). The GP's ondansetron is half RCH's dose (2 mg under 30 kg, 4 mg from 30,
  from 8 kg), as many doses as the 4-wafer pack holds; the department's is capped at 4 mg. Cefalexin stays. A child
  diagnosed with type 1 diabetes under 2 is on a pump. A food allergy recorded as anaphylaxis always brings a device
  (ASCIA). Peanut after 2016 is 0.84 (Soriano 2022). `_course` and `COURSE_DONE` moved verbatim from
  `acute_visits.py` (which would have passed 500 lines) to `courses.py`. **The same seed gives other records for
  children** with such a review, ondansetron, anaphylaxis, an early diagnosis or a peanut allergy born from 2016 (90
  of 2,971 patients at seed 13, 3,000; the feed is unchanged); an adults-only cohort is byte-identical to `main`.
  The examples (`out/review/medicine_questions_examples.md`, its script takes `<patients> <out.md>`, 16000 used) were
  judged "Realistic as shown". ReportTriage (its `main`, a968886): 9 database tests pass and its survey reads every
  message, none rejected, on seed 1 (300) and seed 13 (3,000).
- **The onset curves' fit (#59, pull request 107, 2026-12-15):** `cohort/onset_fit.py` makes a "derived" onset curve
  again: non-negative least squares on the steps between the ages of a curve's points (chosen by hand), each cited
  figure counted by its relative miss. `uv run python -m synthetichealthdata.cohort.onset_fit` prints each curve of
  `child_conditions.toml` beside its fit, and a test holds the file's curves to it (within 2% of each share; 10 of
  the 12 agree to the fourth decimal). Not eczema's and ADHD's, which have more steps than cited figures: eczema's
  shape is a judgement, and ADHD's was smoothed in a throwaway script that was not kept; both meet their figures.
  No curve changed, so a cohort is byte-identical to `main`. #59 is closed; the adult's device is #105.
- **Children's pull request 5a is built (pull request 109): the admission at the diagnosis of type 1 diabetes.**
  `cohort/diabetes_admission.py` draws the stay on a stream of its own before every visit but the nurse's (how the child
  came: straight there, sent by a GP that day, or seen days before by a GP who did not make the diagnosis; ketoacidosis
  by age and its severity; the results on arrival; intensive care; the days in hospital), and
  `cohort/diabetes_admission_summary.py` writes the GP's note before (`-DMR-1`), the ward's discharge summary (`-DMA-1`,
  facts `ward`, laid out as 4d's) and the GP's note filing it (`-DMAF-1`), each from its own day; `[admission]` and
  `[pump]` of `data/diabetes.toml`, checked by `diabetes_checks.py`. The condition is dated the day of arrival with its
  medicines (glargine and aspart from 2, a pump under 2, and a glucagon kit, PBS 1449G); the GP's "diagnosis" note is
  the first visit 2 to 7 days after the discharge and says "(started in hospital)" (#67); the clinic's first visit
  counts from the discharge and its HbA1c falls from the value at diagnosis over 183 days; a child drawn for a pump
  changes at the first clinic visit 183 to 365 days after the diagnosis, the medicine list on the day the GP files the
  letter (`-DMF-n`). The days of the stay and of the GP's visit before are `PatientRecord.kept_free` (not written out),
  read by the GP's, the department's and the ward's draws, and since #108 by the fracture clinic's, the paediatrician's
  and an acute illness's tests (the stay is itself placed clear of the vaccinations, and the diabetes team's begin
  14 days or more after it). A child still in hospital on the as-of date has the GP's note alone. Format 10 still; an
  adults-only cohort and a child without type 1 diabetes are byte-identical; **the same seed gives another record to a
  child with type 1 diabetes**. The design's "As built" lists where the build differs from it. ReportTriage (its `main`,
  a968886, 2026-12-16): 9 database tests pass and its survey reads all 1,256 messages of 6,000 children (seed 3, child
  share 1.0; two admissions in its history), none rejected. Inkling-2-Mini narrated two documents of each new kind (16):
  every rewrite passed the fact check. **The maintainer judged the examples on 2026-12-16**
  (`out/review/diabetes_admission_examples.md`, 60,000 children): they "appear realistic", and intensive care by RCH's
  rule "matches reality where available" (a remote hospital manages the child in its emergency department until
  stabilised: the exception, not drawn).
- **Clinics off the admission (#108, pull request 110, 2026-12-16):** a fracture clinic's or a paediatrician's visit, or
  a blood collection, due on a day of `kept_free` moves to the next day that suits, and an X-ray's working days to its
  report are counted without those days; the paediatrician's assessment and the visit that stops a medicine move to the
  last clinic day before (the stop to a later one if none is left after the visit before it). `working_day`,
  `clinic_day` and `clinic_day_before` take the days `away`. The X-ray was not in the issue: its message dates it by its
  report, so one reported during the stay read as taken then. The review added two things: the visit after the
  assessment is never before the ADHD diagnosis (a long stay moved the assessment so far back that a dose could be
  raised before the medicine was in the record, a KeyError), and the stay is placed clear of doses given at school or
  elsewhere, not only of the nurse's visits. Every record is identical to `main`'s at seed 3 (20,000 children, 33 with
  an admission drawn) and seed 13 (3,000 patients): no such meeting falls in them, so the rules rest on
  `tests/test_kept_free_days.py`.
- **Two rulings (#90, #105, 2026-12-16):** an adult whose food allergy is recorded as anaphylaxis has one 300
  microgram adrenaline device (PBS 8698T) from the day the first such entry was recorded (`with_adrenaline_device` in
  `history.py`; its code is left off as any medicine's may be, on a stream of its own). The diabetes letter keeps
  ISPAD's cut-offs for the ACR and LDL whatever the laboratory's flag on the copied report; the ACR is judged as
  printed, and an LDL is "above the target", never "raised". **The same seed gives another medicine list, and the
  documents that state it, to an adult with food anaphylaxis** (9 of 1,000 adults at seed 2; 14 of 2,000 patients at
  seed 13). A child with type 1 diabetes may have another letter (the LDL's wording, or an ACR that prints as 3.0);
  none of 4,000 children at seed 3 differs. Format 10 still. ReportTriage (a968886): 9 database tests pass and its
  survey reads all 2,454 messages of 600 patients (seed 13), none rejected, in both profiles and with noise.
- **Type 2 diabetes found during an adult's history (#20, 2026-12-17)**, the first of the five adult onsets: about 25 of
  2,400 adults, at AIHW's rates. `adult_onset.py` draws the course (`draw`) and plays it out step by step (`unfold`);
  `onset_notes.py` writes its notes (`-NOTE-DMn`); `monitoring._plan_course` its collections. The rulings are in the
  guide, chapter 10, and the design's "As built" has what was measured. Every collection of such a patient is measured
  from a stream of its own day and panel, so that a later step never moves an earlier result: **keep it so**, as the
  steps rest on it. Readers of an adult's diabetes follow its dates (`ConditionEntry.active_on`), as it can go into
  remission; `has()` does not. **The same seed gives another record to these patients only**. Format 10 still.
- **Albuminuria by the handbook's 5th edition (#116, 2026-12-17):** A2 is a uACR from 3.0 mg/mmol and A3 one above 30,
  for men and women alike (`[monitoring]` of `cohort.toml`; the maintainer: "use the 5th's"). The 4th edition's cut-offs
  by sex stood there under a citation of the 5th. They decide the colour of the kidney action plan, and so the days
  between collections, and the ACE inhibitor or ARB a GP starts on a nephrologist's advice; the laboratory's flag keeps
  the ranges by sex. **The same seed gives other collections to a patient with kidney disease whose usual uACR lies
  between the two sets** (14 of 321 at seed 13, 3,000 patients; 36 of 596 at seed 4, 6,000 adults); nobody else changes.
  Format 10 still.
- **Chronic kidney disease found during an adult's history (#20, 2026-12-18)**, the second of the five: about 70 of
  2,400 adults at stage 3a have an eGFR that crosses 60 during it (AusDiab's rate), and about half are diagnosed in it.
  `kidney_onset.py` draws the day (`day_drawn`, `crossing`: 60 as measured on the medicines of that day) and plays the
  course step by step (`played`): each first low result is answered (handbook, one repeat, nothing) before the results
  after it are read; two low results 90 days apart make the diagnosis (`kidney_failure.confirmed_on`); then the tests,
  the stopped NSAID and its pain management review, and an ACE inhibitor or ARB for albuminuria. `kidney_notes.py`
  writes the notes (`-NOTE-CKDn`), the urine report (`reports.urine_culture`, with `casts`) and the ultrasound
  (`scans.renal_ultrasound`, with `normal`); `monitoring._collection_times` takes the course's collections and, from the
  diagnosis, its action plan. Every collection of such a patient is measured from a stream of its own day and panel, as
  for diabetes: **keep it so**. A patient whose diabetes is found in the same history has both managed (ruled
  2026-12-18): `kidney_onset.beside` plays the two courses in turn until the kidney course is the one the diabetes
  course read, and raises an error if they do not settle. An ACE inhibitor or ARB a GP starts in the history, here or on
  a nephrologist's advice, starts at its lowest strength (`_dosed(..., lowest=True)`; #123 for what does not).
  `PatientRecord.ckd_stage` is None for a drawn patient; readers of kidney disease on a day use `active_on`. **The same
  seed gives another record to these patients only** (148 of 5,000 adults at seed 11; 59 of 3,000 patients at seed 13; 3
  of the 120 pinned adults). Format 10 still. One test's tolerance was widened for one share, with the maintainer's
  permission (2026-12-18): `OUTLIERS` in `tests/test_treatment.py` (a SABA with COPD).
- **Advanced kidney disease may have a named cause (#120, part A; built 2026-12-19 and 20, pull request 128).**
  `kidney_cause.py` draws one for an adult with kidney disease on record before the history and kidney failure or an
  eGFR below 30 (about 78 of 2,400 adults; about 11 get a named cause): a glomerular disease, polycystic kidney disease
  or reflux nephropathy, at ANZDATA's shares for a patient on dialysis and CKD.QLD's for the others (`[kidney_cause]`),
  by the patient's age and, for a glomerular disease, sex (ruled 2026-12-20). It is a condition of its own, read by the
  nephrologist's letter and the renal ultrasound; a diabetic, hypertensive or uncertain cause is still read off the
  problem list. Lupus nephritis has hydroxychloroquine and, for some, prednisolone (A2), and the letter suggests no
  SGLT2 inhibitor where the PBS excludes the cause. `simulate.py` reaches it through `kidney_cause.on_record`, which
  also records stage 5. **Dialysis follows age** (ruled 2026-12-20, #129): the share of patients at stage 5 on dialysis
  is AIHW's treated share of new kidney failure at that age (0.93 under 55 to 0.18 at 75 and over;
  `prevalence.dialysis_share`). Format 10 still.
- **A remote practice, step R1 (#120; built 2026-12-20, pull request 130).** `--remote [COMMUNITY]`
  (`CohortSpec.remote`, `data/remote.toml`, `cohort/remote.py`) makes the cohort the one clinic of one of 31 remote
  Aboriginal and Torres Strait Islander communities, named or drawn by the seed: every patient lives there, has the
  community's share and origin of Aboriginal and Torres Strait Islander status (2021 Census) and the ages of remote
  residents (34.8% children). **The record is a city general practice's**. An ordinary cohort is unchanged by
  `--remote`; format 10 still. A twin and a same-name relative have the status of the patient they are drawn with
  (#131), and the nephrologist continues no SGLT2 inhibitor where the PBS excludes the cause (#132).
- **A remote practice, step R2 (#120; built 2026-12-22, pull request 135).** The Aboriginal and Torres Strait Islander
  adults of a remote cohort have rates of their own for type 2 diabetes, high blood pressure, kidney disease (more
  severe, half of stage 5 on dialysis) and back pain (`[rates]` of `data/remote.toml`, `remote.rates`,
  `prevalence.prevalence`). An ordinary cohort is unchanged. The design's "As built: R2" has the session's calls and
  what is left out. The drawn patients were approved on 2026-12-23.
- **Step R3 (#120; built 2026-12-23 and 24, pull requests 138 and after).** The children of a remote community have
  skin sores in place of impetigo (`skin_sores.py`) and post-streptococcal glomerulonephritis (`apsgn*.py`: the note,
  four new tests, the hospital, the follow-up). **The household** (`apsgn_household.py`, `children.with_households`):
  where the illness is notifiable (not New South Wales) the brothers and sisters who are patients are seen for 0.63 of
  cases and given penicillin by their state's rule. `draw_cohort` draws them again with the visit, the one place where
  a child's record depends on another's: `draw_child` alone gives no such visit. **The adult who had it as a child**
  (`apsgn_adult.py`, `[adult]` of `data/apsgn.toml`): one in twenty, a line of the problem list, a yearly ACR raised
  by age and sex as in Hoy 2012, and kidney disease by KDIGO once it stays raised (`kidney_albuminuria.py`; a referral
  and the nephrologist's letter, `kidney_referral.py`; ruled 2026-12-24). **The same seed gives another record to those
  adults only.** The design's four "As built" sections have the calls. Format 10 still.
- **Lipids in diabetes (#133; built 2026-12-23).** The survey's LDL and triglyceride targets were read from a table that
  counts people who had not fasted as misses; corrected, one smaller shift meets every goal (guide, chapter 5).
- **Albuminuria with a normal eGFR, step K1 (#134; ruled and built 2026-12-25).** Every adult without kidney disease who
  has a yearly uACR is followed for one that stays raised (`kidney_albuminuria.py`; `kidney_onset.played` takes the
  steps of both tests): everyone with diabetes, and 0.15 of those with high blood pressure alone, whose testing and
  level are in `albuminuria_level.py` (`[onset.albuminuria]`). 0.30 of first raised ratios are repeated, 0.1 of
  diagnoses passed over, 0.25 known at the start; the adults who had glomerulonephritis keep 0.55 and none. Ruled again
  after the examples: an ACE inhibitor or ARB starts at a diagnosis only at a pressure that allows it, and then in 0.4
  (`[onset.ckd]`; `acei_arb` of diabetes refitted, 0.29); a medicine started at a visit no longer lowers its reading.
  **The same seed gives another record to every adult with diabetes, to those newly tested, to kidney disease with an
  eGFR of 60 or more and to a reading on a medicine's first day** (18 of the 120 pinned, 370 of 3,000). Format 10.
- **Albuminuria in a remote community, step K2 (#134; built 2026-12-25 on ruling 6, changed 2026-12-26 after its calls
  were read).** For the Aboriginal and Torres Strait Islander adults of a remote practice (`[rates.albuminuria]` of
  `data/remote.toml`): half of those with diabetes are raised on one test, all adults 16%, 36% and 50% from 18, 35 and
  55 (two fitted factors, none below 1). Without kidney disease on record the ratio comes at a chance with a routine
  collection (`Course.years`, drawn once): 0.54 a year with diabetes (nKPI PI18), 0.25 (0.31 from 55) without. Known at
  the start: 0.6 with diabetes, 0.2 of the others (researched, a judgement). Kidney disease is on record for 20% of them
  on the first day and 29% on the last (#152, ruled to stay: residents 14% and 21%, Fitzroy Valley 17% and 19%). **The
  same seed gives another record to those adults of a remote cohort only**; an ordinary cohort is unchanged. Format 10.
- **Gates:** 1419 tests pass (2 `network` tests deselected; the 3 LOINC release tests run only where `seed_data/LOINC/`
  holds a release, and skip in CI); ruff, ruff format and mypy strict are clean. CI runs them on Python 3.11 and 3.13;
  the three checks are required on `main`. A test job cancelled at 15 minutes is a slow runner (#153): rerun it.
- **Session skills:** `nextsession`, `finalcheck`, `fixall` in `.claude/skills/`.
- **User guide to generation** (`docs/user/generation/`, begun 2026-12-04, in step with `main` to the maintainer's
  rulings of 2026-12-15): eleven chapters explaining the pipeline, each domain's method and sources, a consolidated
  source list (ch. 9), a dated register of the maintainer's rulings and the decisions owed (ch. 10), and limitations
  (ch. 11). It summarises [cohort.md](cohort.md) and the parameter files and links to them. **Keep it in step**: a new
  ruling goes in chapter 10 as well as beside its parameter, and a change to what a cohort contains updates the
  chapter it belongs to.

## Next

Nothing below is blocked on code. The judgements of items 3 and 4 wait on the maintainer; the earlier ones were all
given on 2026-12-02 (recorded in [cohort.md](cohort.md)).

1. **Conditions that begin during an adult's history** (#20; the maintainer's choice of 2026-12-16): type 2 diabetes,
   CKD, atrial fibrillation, heart failure and ischaemic heart disease, each with a consultation and note. Type 2
   diabetes (2026-12-17) and chronic kidney disease (2026-12-18) are built: the State entries above. **Owed by the
   maintainer**: the judgements listed in chapter 10's "Decisions owed" (the days of `[onset.ckd]`); and
   `out/review/adult_diabetes_onset_examples.md`, still to judge. **The diseases that lead to kidney failure**
   (glomerulonephritis, above all APSGN in Indigenous communities: #120) were ruled on 2026-12-19 (chapter 10;
   `docs/superpowers/specs/2026-12-18-kidney-causes-design.md`, five parts). `2026-12-19-kidney-cause-design.md` (part
   A) **is built**: the cause (A1), the medicines of lupus nephritis (A2, ruled 2026-12-20) and the cause by age and
   sex. **To judge**: the redrawn examples `out/review/kidney_cause_examples.md`, the session's calls listed in the
   design's "As built: the cause by age and sex", and the session's calls behind dialysis by age (built 2026-12-20 on
   the ruling "Dialysis should depend on age", #129: new cases stand for those living with stage 5, and the age is the
   patient's today; the design's "As built: dialysis by age"). `2026-12-19-remote-practice-design.md` (`--remote`, a
   remote Aboriginal and Torres Strait Islander community's clinic): approach 2 in the steps R1 (place and people), R2
   (diabetes, kidney disease, blood pressure), R3 (APSGN); **R1 is built** (2026-12-20; to judge: the session's calls
   in the design's "As built: R1", and a drawn cohort, `--remote Aurukun`; its hospitals are confirmed, and not used
   yet). **R2 is ruled and built** (2026-12-22), its drawn patients approved (2026-12-23); **R3 is ruled and built**
   (`2026-12-23-apsgn-design.md`; the adult who had it as a child on 2026-12-24). **To judge**:
   `out/review/remote_apsgn_adult_examples.md` and the design's "As built: the adult" (the shares from 40 on and what
   counts as an uncertain cause are accepted). **Albuminuria with a normal eGFR** (#134,
   `2026-12-24-albuminuria-design.md`) is ruled, and **K1, the city, and K2, the remote community, are built**
   (2026-12-25). **To judge**: `out/review/albuminuria_examples.md` and "As built: K1" (above all call 12, the ACE
   inhibitor or ARB at the diagnosis, and #146); `out/review/remote_albuminuria_examples.md` and "As built: K2" (call
   5, the shares known at the start; what is on record is ruled there; #152 asks it of every practice). **Comorbidity
   (#148)** waits on a design. **Part D**, a glomerular disease in an adult (`2026-12-27-glomerular-adult-design.md`),
   **is built** (2026-12-27; `--glomerular-disease N`): D1, IgA nephropathy (`glomerular*.py`), and D2,
   ANCA-associated vasculitis (`vasculitis*.py`); a cohort at 0 is as before. **To judge**: the calls of "As built:
   D1" not marked as ruled, those of "As built: D2", and `out/review/glomerular_anca_examples.md`. What D2 leaves out
   is #159. Found: #127 (no patient has a kidney transplant), #124 (kidney disease is tied to hypertension too
   loosely). **Atrial fibrillation is researched and designed, to rule** (2026-12-28;
   `docs/superpowers/specs/2026-12-28-adult-onset-atrial-fibrillation-design.md`, ten questions, with its two research
   notes): step F1, the GP finds it, in full; F2, a hospital finds it, and F3, paroxysmal and the cardiologist, with
   designs of their own. **Next: the maintainer's rulings, then F1's plan and build.** Found: #160 (anticoagulation
   ignores stroke risk), #161 (heart failure's beta blockers given without it), #162 (one prevalence from 45 to 64,
   none for a remote community). A medicine a GP starts in a history starts low (#123 for what does not yet). What the
   kidney build leaves out is #121, #143 and #144. Adult risk factors: S1 built, to judge (ROADMAP).
2. **Run ReportTriage's check again** after the next change to the feed or `cohort.sqlite` (the `finalcheck` skill says
   how; last run 2026-12-28 after D2, format 11, 300 patients at `--glomerular-disease 1000` in both profiles, its
   `main` a779436: 9 database tests pass, its survey rejects no message). Every ruling asked of 4b, 4c and 4d is given
   (chapter 10). The ward's, the department's, the ADHD and the diabetes examples in `out/review/` were drawn on
   2026-12-12; each script beside them takes `<patients> <out.md>` (20000 for the ward and department, 30000 for ADHD,
   60000 children for diabetes; 3000 for the household).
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
5. **Split a module before it passes 500 lines.** None is over; `calibrate.py` (498), `test_kidney_onset.py` (496),
   `simulate.py` (495), `reports.py` and `test_diabetes_course.py` (490), `test_adhd_letters.py` (489),
   `test_database.py` (487), `test_kidney_albuminuria.py` (486) and `export.py` (480) are closest. A verbatim move by
   exact line ranges, test count unchanged, and the same seed must give byte-identical files before and after.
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
