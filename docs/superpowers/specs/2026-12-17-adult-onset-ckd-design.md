# Adult onsets, part 2: chronic kidney disease found during the history

Status: **built** (2026-12-18; "As built"). The maintainer ruled on 1 to 6 on 2026-12-17 ("Ruled") and confirmed four
further points on 2026-12-18 ("Confirmed"), and judged the drawn examples that day ("As built", at its end).

## Intent

Every adult of the cohort who has chronic kidney disease had it before the history began (#20). So no cohort holds the
event a reader of results most needs to follow: an eGFR that falls below 60, the repeat tests that show it has stayed
there, and the day the GP writes the diagnosis down. Type 2 diabetes got its event on 2026-12-17
([its design](2026-12-16-adult-onset-diabetes-design.md)); chronic kidney disease is the second of the five, in the
order the maintainer chose on 2026-12-16.

The research is in `research_notes/Open issues, November 2026/`: `adult_onsets_ckd.md` (published figures, cited
below as "figures" with its section) and `adult_onsets_ckd_guidelines.md` (what Kidney Health Australia's handbook,
the PBS and the MBS say, cited as "guidelines"). The handbook is *CKD Management in Primary Care*, 5th edition, 2024.

## What the cohort holds today

Measured on 6,000 adults (seed 4, `main` at cb4a0ed):

- 596 have chronic kidney disease, all dated before the history. Prevalence is calibrated to measured eGFR below 60
  (National Health Measures Survey), and every such patient has it on record.
- A patient without it starts at an eGFR of 70 or more. Creatinine is measured with 5% variation, so 125 of them
  have at least one eGFR below 60, and 17 have two such results 90 days or more apart. The GP's review note already
  says "eGFR 57, no CKD recorded: repeat EUC with uACR to confirm, CKD if it persists beyond 3 months". Nobody ever
  repeats it.
- The interval between routine collections, the yearly uACR and the kidney ultrasound (G3b and worse only) are set by
  the stage at the start of the history (`PatientRecord.ckd_stage`), not by the stage of the day.

## Goals

- **Some adults' kidney disease is found during the history**, at the published rate of their age and sex. Who has it
  on the as-of date does not change; only when it began.
- **The results decide, not a drawn date.** The patient's usual eGFR crosses 60 on a drawn day. What the GP does
  follows from what the laboratory then reports, with its test-to-test variation: a first result below 60, a repeat
  that may be 60 or more, a diagnosis only once the rule is met.
- **The event is in the record**: the first low result, the repeats, the uACR, the GP's note of the diagnosis with
  its stage, the tests requested at it, a medicine if one is started, and monitoring by the handbook's plan from there.
- **An unfinished event stays unfinished**: where the as-of date falls before the rule is met, the feed has the low
  results and the record has no kidney disease.

By AusDiab's rates about 75 of the 2,400 adults in a default cohort of 3,000 patients cross 60 during the three
years (186 of 6,000, by the formula under "Design"). That is 31% of everyone with kidney disease and 56% of those at
stage 3a. How many are diagnosed before the as-of date depends on ruling 2 and on the results, and is measured after
the build.

## Non-goals

- Atrial fibrillation, heart failure and ischaemic heart disease (parts 3 to 5).
- Kidney disease shown by albuminuria alone, at an eGFR of 60 or more (stages 1 and 2). The cohort has none.
- A cause for the kidney disease. The handbook asks for one ("CKD stage 3b with microalbuminuria in the presence of
  type 2 diabetes"); the cohort records none, and the note names the conditions the patient has.
- The tests of the handbook's work-up that the cohort cannot report: uric acid, ESR and fasting glucose. A note may
  not say a test was requested whose result never comes.
- A cause for the kidney disease in the urine sent at the diagnosis: casts, dysmorphic red cells, an infection.
  The diseases that lead to kidney failure are a part of their own (#120); until then every such urine is reported
  as unremarkable.
- An HbA1c at the diagnosis for a patient without diabetes. It belongs to screening (#114).
- A possible acute kidney injury at the 7-day repeat (a fall of 20% or more). From variation alone that is about one
  pair of results in 400; the cohort's acute injuries are those of its admissions. Such a repeat counts as any other
  result below 60.
- A dose that changes with kidney function (metformin, gabapentinoids, anticoagulants): an adult's doses never change
  yet (ROADMAP).
- A referral to a nephrologist at the diagnosis. The handbook refers below 30, and the cohort's letter already
  follows the first eGFR below 30.
- A new GP chronic condition management plan (MBS item 965) at the diagnosis.
- A statin or an SGLT2 inhibitor started at the diagnosis (ruling 5 says why).

## Anti-goals

- A document or result that treats the patient as having kidney disease before the day of diagnosis: "CKD" in a
  problem list, a kidney ultrasound "for chronic kidney disease", a plan line that stages it.
- A note that states a result the feed does not hold.
- A change to an adult whose kidney disease predates the history, to an adult who has none, or to a child: their
  records stay byte-identical for the same seed.

## Approaches

**A. The course is played only for the patients drawn for it (recommended).** As for diabetes: a patient drawn to
cross 60 during the history has every collection measured from a stream of its own day, and the steps are taken one
after the other. Every other patient is byte-identical. The 17 in 6,000 without kidney disease who happen to have two
low results stay as they are: results that meet the rule, a note that says so, and nothing recorded. Three in four
such patients have nothing recorded in Australian general practice (figures, 3), so they are true to life, and they
are the fault a reader is to find.

**B. The rule applies to every adult.** One GP, one rule: whoever has a first eGFR below 60 gets the repeats. It is
more consistent, and it adds about 3% to the number with kidney disease. But the steps need each collection on a
stream of its own (HANDOVER: "keep it so"), and giving that to every adult gives every adult other results for the
same seed. Not worth it for 17 patients in 6,000.

**C. Move the onset date only.** Date the condition inside the history and change nothing else. Rejected: the
results would not show it, which is the point of the part.

## Ruled by the maintainer (2026-12-17)

1. **The handbook's 5th edition makes the diagnosis** ("yes, the 5th edition's"): repeat the eGFR within 7 days, then
   again within 3 months; kidney disease "if minimum of two eGFRs <60 mL/min/1.73m2 over 3 months" (guidelines, 1).
   The 4th edition asked for three. It is counted as stage 5 is counted now (`kidney_failure.confirmed_on`): the
   first result below 60 that comes 90 days or more after an earlier one, with every result between them below 60
   too. A result of an acute admission or the 60 days after it does not count. A repeat of 60 or more ends the
   episode, and the next low result starts a new one.

2. **Most first low results are not followed up by the handbook**: "I have the impression that your suggestion sadly
   matches reality". The suggestion, from the published figures:

   | | Published (Australian general practice) |
   |---|---|
   | Repeat eGFR within 6 months of a first low result | 55.0% of 220,841; with diabetes 66.8% (Li 2025) |
   | Repeat within 18 months | 79.9% |
   | Days to the repeat, of those repeated within a year | median 73, middle half 17 to 173 |
   | Diagnosis on record, of patients with two low results 90 days apart | 23.2%; stage 3a 16%, 3b 33%, stage 4 52% (Kitsos 2019) |

   | What the GP does with a first low result | Share | Why |
   |---|---|---|
   | By the handbook: repeat within 7 days, again at 3 months | 0.15 | a quarter of repeats come within 17 days |
   | Notes it and repeats once, at about 3 months | 0.40 | with the row above, the 55% repeated within 6 months |
   | Nothing until the next routine collection | 0.45 | the 45% not repeated within 6 months |

   Once the GP has two low results 90 days apart in front of them, the diagnosis is recorded, but for 0.1 overlooked
   and found at the next routine collection (the share ruled for a first raised HbA1c). The published 16% recorded at
   stage 3a is not built: every patient whose kidney disease predates the history has it on record, so new patients
   alone would be unlike them. Under-recording would be a change for every patient.

3. **AusDiab's rate** ("yes"), per 1,000 people at risk a year, men / women: 25 to 34: 0 / 1; 35 to 44: 1 / 1; 45 to
   54: 2 / 3; 55 to 64: 4 / 7; 65 to 74: 17 / 17; 75 and over: 39 / 36 (`record_gaps.md`, section 3). It is the only
   Australian table by age and sex. It counts one measurement below 60, by the older MDRD equation, in 1999 to 2012;
   confirmed rates agree where they overlap (Tasmania 13.7 at 55 to 74, Alberta 23.6 at 65 to 79 and 37.7 from 80:
   figures, 1). One measurement is the right count here: the drawn day is when the usual eGFR crosses 60, and the
   results then confirm it or not. It makes more than half of the cohort's stage 3a new in three years. That is high
   but follows from how fast prevalence rises with age (about 4% at 60 to 69 and 15% at 70 to 79: Radford 2019), and
   the cohort's own kidney function agrees: 134 of its 336 patients at stage 3a were at 60 or more three years
   before the history, at their mean fall of 2.5 a year.

4. **The tests at the diagnosis include a midstream urine, and the ultrasound is mostly normal**: "ultrasound mostly
   normal. Tests should include msu m/c/s, ?casts". The handbook's "always indicated" list is urine microscopy, full
   blood count, fasting lipids, glucose, HbA1c, uric acid, liver function, CRP, ESR and an ultrasound of the kidneys,
   ureters and bladder "at least once" (guidelines, 3). Built from it:
   - a uACR with the first repeat test (the handbook's Kidney Health Check is eGFR, uACR and blood pressure), and
     again at 3 months if the first is raised;
   - at the diagnosis a midstream urine for microscopy, culture and sensitivities, asking for casts (the cohort's
     urine report, with a line for casts), a full blood count and lipids unless done in the last 90 days, and a
     kidney ultrasound;
   - the ultrasound reads as normal for 0.8 and as today's report ("mildly echogenic kidneys in keeping with chronic
     medical renal disease") for the rest (confirmed 2026-12-18).

5. **An NSAID is stopped at the diagnosis**: "most definitely stop NSAID". The medicine ends that day with the reason
   "stopped at diagnosis of chronic kidney disease", and the note says so. 16.8% of patients with kidney disease are
   prescribed one (figures, 5).

   A pain management review follows the cessation ("Confirmed", below).

   The rest of the proposal was confirmed on 2026-12-18: an ACE inhibitor
   or ARB is started at the diagnosis where the uACR is A2 or above, the potassium is below 5.0 and the patient takes
   neither, with electrolytes checked 1 to 2 weeks later. It is the rule confirmed on 2026-12-01 for the
   nephrologist's advice, now applied by the GP. The handbook calls the medicine "first-line treatment for all people
   with CKD" on one page and ties it to raised blood pressure or proteinuria on three others; KDIGO starts one for
   albuminuria (guidelines, 4); 65.2% are prescribed one within 18 months, most of them for hypertension (figures,
   5). Nothing else is started: a statin needs a cardiovascular risk the cohort does not calculate (the handbook:
   risk of 10% or more; no longer "50 and over"), and the PBS wants 4 weeks on an ACE inhibitor or ARB before an
   SGLT2 inhibitor. Both are follow-ups, as #113 is for diabetes.

6. **The albuminuria cut-offs are the 5th edition's** ("use the 5th's"): A2 from 3.0 mg/mmol and A3 above 30, for
   everyone. `cohort.toml` had the 4th edition's (2.5 and 3.5, 25 and 35 by sex) under a citation of the 5th (#116).
   They decide the colour of the plan, and so the interval between collections, and the ACE inhibitor of ruling 5.
   Built on its own, before this part: it moves the monitoring of patients between the two sets of cut-offs.

## Confirmed by the maintainer (2026-12-18)

- **0.8 of the ultrasounds at the diagnosis read as normal** ("0.8 will do"); the rest read as today's report does.
- **The ACE inhibitor or ARB of ruling 5** ("yes").
- **Nothing replaces a stopped NSAID on the day, and a pain management review follows**: "that is OK - there should
  always be a pain management review after cessation, where alternatives and ongoing needs get explored". Built: a
  GP visit 2 to 4 weeks after the diagnosis with a note of its own, which names what the NSAID was taken for, how
  the pain has been since, and the alternatives discussed. Regular paracetamol is started there where the patient
  takes none (the handbook: "Regular paracetamol is safe in kidney failure"). The interval, the paracetamol and the
  wording are proposals, to be judged on drawn examples.
- **The unremarkable urine is a stopgap.** Asked whether the urine at the diagnosis is always unremarkable: "we will
  have to model disease processes that lead to renal failure, such as the various types of glomerulonephritis, and
  especially APSGN which is very common in all indigenous communities in Australia". That is a part of its own, with
  research and a design first (#120). Until it is built, every urine sent at the diagnosis has no casts, no red
  cells and no growth.

## Still to judge

**7. The wording of the notes.** The three below were written by hand, not drawn; the sections are those of the
diabetes notes. They, and the pain management review, are judged on examples drawn after the build
(`out/review/`), as the diabetes notes are.

   **A. Diagnosis by the handbook, no albuminuria**

   > New diagnosis: chronic kidney disease
   >
   > S: Attends for results. Well. No urinary symptoms.
   >
   > Results: eGFR 57 on 3 March 2025, 56 on 10 March 2025 and 55 on 6 June 2025: below 60 for 3 months. uACR 1.2
   > mg/mmol on 10 March 2025.
   >
   > O: BP 136/82, HR 70 regular.
   >
   > A/P:
   > - CKD stage 3a, no albuminuria (A1), with hypertension. Diagnosis discussed.
   > - Kidney ultrasound, urine M/C/S (?casts), FBC and lipids requested.
   > - Already on perindopril. BP target below 130/80.
   > - Stop ibuprofen: NSAIDs to be avoided from now on. Pain management review in 2 to 4 weeks.
   > - Sick day plan explained.
   > - Yellow action plan: review with eGFR and uACR every 12 months.

   **B. Albuminuria, an ACE inhibitor started**

   > Results: eGFR 52 on 12 August 2025 and 50 on 17 November 2025: below 60 for 3 months. uACR 14.0 mg/mmol on 17
   > November 2025, 11.5 on 12 August 2025. Potassium 4.4 mmol/L.
   >
   > A/P:
   > - CKD stage 3a with microalbuminuria (A2), with type 2 diabetes. Diagnosis discussed.
   > - Start perindopril 2.5 mg daily. EUC in 1 to 2 weeks.
   > - Kidney ultrasound, urine M/C/S (?casts) and FBC requested.
   > - Avoid NSAIDs; sick day plan explained.
   > - Orange action plan: review every 3 to 6 months.

   **C. Left to the next routine collection**

   > S: Attends to review results. eGFR 54 today; 57 on 9 April 2024 was not repeated.
   >
   > A/P:
   > - CKD stage 3a: eGFR below 60 on two tests more than 3 months apart.

   A repeat of 60 or more has no note of its own: the next review passes over it, as now. Between the first low
   result and the diagnosis the review note keeps today's line ("no CKD recorded: repeat EUC with uACR to confirm").

## Design

### When it begins (`simulate.py`, parameters in `cohort.toml`)

As for diabetes. A patient with kidney disease at stage 3a has the chance

    years of history x rate at risk(age, sex) x (1 - prevalence) / prevalence / share at stage 3a

of crossing 60 during the history, at most 1 (`adult_onset.chance`, which already takes any table of rates). New
disease is nearly all stage 3a (80.2% of first low results are 45 to 59, mean 50.4: figures, 4), and a patient the
cohort draws at G3b or worse cannot have been above 60 three years before. The draw already taken for the onset is
mapped onto the chance, so no draw is added and nothing else in the patient moves. Rates go in `[onset.ckd]`.

### The eGFR (`physiology.py`)

A drawn patient's usual eGFR is 60 on the drawn day and falls at their own rate before and after it (at least 1 a
year, so that it does cross: a judgement). That rate is the cohort's as it stands, a mean of 2.5 a year; published
figures are nearer 1 (#117, not changed here). So it starts the history above 60, where today it starts at 45 to 59.
Everything else about the patient is drawn as for stage 3a, as now: the uACR, and what moves with the eGFR of the
day (potassium, urea, haemoglobin).

With 5% variation in creatinine the results hover: at a usual eGFR of 62, three results in ten read below 60, and
at 58, three in ten read 60 or more (20,000 draws by the cohort's equations). So a first
low result often comes before the drawn day, and many repeats come back at 60 or more. That is the published
picture (17% to 41% of single low results are not confirmed: figures, 2), and nothing is added to produce it.

### The event (`cohort/kidney_onset.py`, new)

A pure function from the record, the collections so far and a stream, taken step by step as `adult_onset.unfold`
does:

1. **A first low result**: the first eGFR below 60 on any collection that is not one of an acute admission or the
   60 days after it.
2. **The response** (ruling 2), drawn once per episode: by the handbook (an EUC and uACR 5 to 7 days later, an EUC
   90 to 100 days after the first result, with a uACR if the first was raised), one repeat (the second of those
   alone, with a uACR), or nothing. Each repeat is a collection of its own, requested at a GP visit.
3. **The rule** (ruling 1) is read off the results after each collection. A repeat of 60 or more ends the episode.
   Left to the routine collections, the rule is met when one of them is low 90 days or more after the first.
4. **The diagnosis**: a visit within a week of the result that meets the rule, unless overlooked (ruling 2), and
   then at the next routine collection. The condition's `onset` is this day. Its row is coded or not as any kidney
   disease row is (23% uncoded).
5. **At the diagnosis**: the tests of ruling 4 (the urine report and the ultrasound are documents, drawn from a
   stream of their own); an NSAID stops and an ACE inhibitor or ARB may start (ruling 5).
6. **The pain management review**, where an NSAID was stopped: a visit 14 to 28 days after the diagnosis, with its
   note; paracetamol starts there where none is taken.
7. **From the diagnosis**: routine collections at the interval of the handbook's plan for the stage and albuminuria
   of that day, with a uACR every year.

Stage 5 and the nephrologist's letter need no change: both already follow the results.

### What must follow the date

| Where | Today | Change |
|---|---|---|
| `monitoring._interval`, `_collection_times` | the plan and the yearly uACR by the stage at the start | for a drawn patient, from the diagnosis and by the stage of that day; before it, as a patient without kidney disease |
| `documents.documents_for` | an ultrasound early in the history for G3b and worse at the start | for a drawn patient, the one requested at the diagnosis |
| `notes.progress_note` | "CKD G3a: repeat EUC and uACR" wherever the record has kidney disease at all (`has`) | only from the diagnosis (`active_on`); before it, the line it already has for a low eGFR with none recorded |
| `medicines._medicines` | the medicines drawn for kidney disease start any day after its onset | none drawn for a drawn patient before the course; ruling 5 at the diagnosis |
| `admissions` | an acute kidney injury may be drawn for anyone with kidney disease | a drawn patient counts as without it: admissions are drawn before the results |
| `rendering.Context.problems`, database, exports | already follow the date | none; tests hold them. `ckd_stage_at_start` is null for a drawn patient, which is true |

### Tests, first

- The share of patients with kidney disease who are drawn matches the table within 3 standard errors.
- Nobody has kidney disease in a problem list, a staged plan line, its ultrasound or its plan's interval before the
  day of diagnosis.
- Every diagnosis rests on results in the feed that meet ruling 1, and the note states them as printed.
- No diagnosis rests on a result of an acute admission or the 60 days after it.
- A repeat of 60 or more leaves no diagnosis; an event cut by the as-of date leaves results and no condition.
- The shares of the three responses, and of the overlooked, are the parameters'.
- An ACE inhibitor or ARB starts at the diagnosis only with a uACR of A2 or above and a potassium below 5.0, and has
  its check.
- Nobody takes an NSAID from the day of the diagnosis on, and the note names the one it stops.
- Every stopped NSAID has its pain management review, 14 to 28 days later, unless the history ends first.
- Every diagnosis has its urine report, with no casts, and its ultrasound; the share of normal ultrasounds is the
  parameter's.
- Every patient whose kidney disease predates the history, or who has none, and every child, is byte-identical to
  `main`.

### Files

`kidney_onset.py` (the course) and its notes and tests are new; `adult_onset.chance` and `with_condition` are used
as they are. `simulate.py` is at 450 lines, so the wiring goes in the new module and `simulate.py` gains a call. No
column changes: the database format stays 10. The feed gains repeat EUCs and uACRs for patients with no kidney
disease on record, so ReportTriage's check is run before the merge.

## As built (2026-12-18)

`cohort/kidney_onset.py` (the day, the eGFR, the course) and `cohort/kidney_notes.py` (the two notes, the urine report,
the ultrasound), with `tests/test_kidney_onset.py`. `simulate.py` gained the draw and two calls (499 lines).

Measured on 12,000 adults (seed 4): 365 drawn, of whom 188 are diagnosed in the history, 120 have low results and no
diagnosis yet, and 57 have no low result yet. First low results: 82 by the handbook, 175 repeated once, 167 left. Of
197 confirmed, 15 were passed over. Of the 188 diagnoses, 110 follow the repeats, 72 a first result left to the next
routine collection, 6 one passed over; 40 start an ACE inhibitor or ARB; 6 stop an NSAID. The median from the first
low result to the diagnosis is 196 days. Every other patient is byte-identical for the same seed (148 of 5,000 adults
differ at seed 11, all drawn; 59 of 3,000 patients at seed 13; 3 of the 120 pinned adults).

Where the build went beyond the design, each the builder's call for the maintainer to overrule:

- **The eGFR is 60 on the drawn day as measured on the medicines of that day.** An ACE inhibitor or ARB raises the
  creatinine by a tenth, which is 6 or 7 off an eGFR of 60: without this, most patients on one would have started
  the history below 60. The published rate counts measured results.
- **A passed-over diagnosis is made at the next low routine result**, not at the next routine collection whatever it
  shows: a GP who sees a result of 60 or more does not then make the diagnosis. If none follows, nothing is recorded.
- **The uACR that stages** is the latest of the last year. Where there is none, the note says so, a uACR is requested
  with the tests of the diagnosis, the action plan is "to be set when the uACR is back", and the routine collections
  go by the patient's usual uACR. No ACE inhibitor or ARB starts when it comes back raised (#121).
- **About 15% fewer adults have kidney disease on record** (1,003 against 1,180), as about half of those drawn are
  not diagnosed before the history ends (#121). Accepted on 2026-12-18.
- **The pain management review** states what the NSAID was taken for (the conditions the cohort treats with one) and
  that the pain since was discussed; it does not say how the pain has been, which the record does not hold. Its
  encounter is a consultation, in person, with the patient's own GP.
- **The request for a repeat** is at a visit up to 3 days before it (a week for any other collection), so that it
  is after the result it repeats. The repeat at 3 months is collected even where a routine collection has made the
  diagnosis a few days earlier (#121).
- **The visit of the diagnosis is never on a day blood is collected** (about 1 in 500 would have been): it moves to
  the next free day, so that what starts and stops at the diagnosis cannot move a result the GP has read.
- **Acute kidney injury admissions** are drawn as for a patient without kidney disease through the whole history,
  the years after the diagnosis too (#121).
- **The days** from a result to its visit, from the diagnosis to its tests, the ultrasound and the pain management
  review, and the least fall in eGFR, are judgements in `[onset.ckd]`.
- **One test's tolerance** was widened for one share: a short-acting beta agonist with COPD at seed 11 in
  `tests/test_treatment.py`, 3.1 standard errors from its target by chance once one drawn patient had other draws
  (0.606 against 0.60 at two other seeds). Accepted on 2026-12-18.

The maintainer judged the drawn examples on 2026-12-18, and three things were built on it:

- **The note of the diagnosis advises** to stay well hydrated and to restrict salt (`kidney_notes.ADVICE`). A
  patient with heart failure has the fluid restriction reinforced instead, with the signs of dehydration to
  recognise, and the salt restriction emphasised (`ADVICE_IN_HEART_FAILURE`; ruled the same day, when asked).
- **An ACE inhibitor or ARB starts at the lowest strength the PBS lists for it** ("no higher than 150 mg
  (typically 75 mg even)" for irbesartan; `medicines._dosed(..., lowest=True)`): at the diagnosis and on a
  nephrologist's advice. One started in hospital does not, and no adult dose is titrated (#123). The maintainer
  confirmed the reading: "Unless there is a very good reason, always starting with a low dose is good practice".
- **Diabetes and kidney disease found in the same history are both managed** (8 of the 12,000). Each course reads
  the other's collections and changes to the record, so `kidney_onset.beside` plays them in turn until the kidney
  course is the one the diabetes course read (`kidney_onset.applied` gives a record with a course's changes). One
  rule looks ahead: diabetes without symptoms is found at the last routine collection before the day it is due. For
  one patient that had no answer: found in November it made the uACR A2 and the plan orange, whose July collection
  was then where it was found, and so on in turn. So the day it is found on is chosen beside the kidney course as
  it would be without the diabetes: it is then a routine collection whatever follows. Every such patient of 48,000
  adults (four seeds) settles in one or two rounds; one that did not within 12 would raise an error.

ReportTriage (its `main`, 09d93f1) on 600 patients (seed 1): 9 database tests pass, and the survey reads all 2,096
messages, none rejected. Not run in the compatible profile or with identity noise.

## After this part

Unchanged from the diabetes design: atrial fibrillation, then heart failure, then ischaemic heart disease, each with
a design of its own.
