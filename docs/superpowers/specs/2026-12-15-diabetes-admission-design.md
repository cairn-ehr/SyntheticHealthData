# Children, pull request 5a: the admission at diagnosis of type 1 diabetes

Status: approved by the maintainer on 2026-12-16, by four rulings ("Ruled by the maintainer"): a child drawn for a
pump goes home on injections and changes to the pump 6 to 12 months later; the GP's first visit is within a week of
discharge; the clinic's HbA1c falls from the value at diagnosis over 6 months; glucagon is on the medicine list.
Intensive care (point 5) was not asked before the build; the maintainer judged it and the examples on 2026-12-16
("As built").

## Intent

A child diagnosed with type 1 diabetes during the history has today, on one day: the condition, the insulin, and a GP
note that begins "Seen after discharge from hospital" (#67). The hospital stay that note speaks of is in no
document. 4e's non-goals name it first: "the admission at diagnosis (often diabetic ketoacidosis) and its discharge
summary". It is the document a GP's software most needs to read rightly: it adds a lifelong condition and its
medicines to the record.

The research is `research_notes/Children, November 2026/diabetes_admission.md` (2026-12-15), cited below as
"research" with its section.

## Goals

- Every child whose type 1 diabetes is diagnosed during the history has **one admission at diagnosis**, drawn once
  from a stream of its own: how the child reached hospital, whether in ketoacidosis and how severe, the results on
  arrival, the days in hospital, and the day of discharge.
- **The route** (research, section 2; Rodrigues 2021, Melbourne): 0.75 saw a GP first. Of those, 0.53 were sent
  to the emergency department the same day (a GP visit and referral note on the day of diagnosis) and 0.47 were
  not (a GP visit some days before, median 2, at which the diagnosis was not made). 0.25 went straight to the
  department.
- **Ketoacidosis at diagnosis** by age (Bell 2025, New South Wales 2002 to 2019): 0.64 under 2, 0.35 at 2 to 4,
  0.33 at 5 to 9, 0.36 at 10 to 15; 16 and 17 as 10 to 15 (a judgement: not found). No difference by sex. Mild,
  moderate or severe at 0.45, 0.25 and 0.30 (derived by pooling two Melbourne series; a judgement).
- **The ward's discharge summary** to the GP, in 4d's layout (the Commission's 2025 order): the diagnosis with its
  ketoacidosis and severity, the route, the results on arrival (glucose, venous pH, bicarbonate, ketones, HbA1c),
  what was done (fluids and an insulin infusion, or insulin under the skin from the start; intensive care where the
  ketoacidosis was severe), the medicines on discharge, what the family was taught, and the follow-up (the
  educator's calls, the clinic visit the diabetes course already holds).
- **The record follows the summary**, as after 4d: the condition and the insulin are on record from the day of
  diagnosis; the GP files the summary on the next working day after discharge (a filing note); the GP's own first
  visit comes later (#67, to rule).
- Everything in `cohort.sqlite`, `letters.hl7`, the JSON Lines and `documents/`, as 4d's summaries are.

## Non-goals

- Later admissions for ketoacidosis or severe hypoglycaemia (about 0.30 are readmitted within 6 months after
  ketoacidosis at diagnosis: research, section 3.2). The next step.
- A transfer between hospitals (0.28 with ketoacidosis) and cerebral injury (0.5% to 0.9% of episodes); a death.
- Starting insulin with no admission (hospital in the home, day care): the share was not found.
- The hospital's results in the feed (as 4c and 4d). The laboratory tests a GP orders before a delayed referral (a
  fasting glucose in 0.5 of delayed referrals) are a result in the feed worth having, and a step of their own.
- Insulin doses (the record writes none), continuous glucose monitoring as a device, autoantibody results.
- The uplift of 2020 and 2021, and remoteness (the cohort has none).
- Type 1 diabetes diagnosed before the history's start: no document, as now.

## Anti-goals

- A fact in the summary or a note that is not in the record or the drawn stay.
- A visit to the practice, the department or another ward while the child is in hospital.
- A result that contradicts its class: a "moderate" ketoacidosis has a pH from 7.1 to under 7.2 or a bicarbonate
  from 5 to under 10, whichever is the worse (ISPAD 2022 and RCH, research section 1.1).
- A change to an adults-only cohort (byte-identical), to a child without type 1 diabetes, or to who has type 1
  diabetes and when it is diagnosed.

## Ruled by the maintainer (2026-12-16)

1. **Injections on going home, a pump later.** The record gave 0.4 to 0.5 of children a pump from the day of
   diagnosis (2026-12-05: "drawn at diagnosis and kept"). The research (section 6.1): nearly all go home on
   injections; a pump at diagnosis mainly under 2; RCH's wait for one is "approximately 6-12 months". Ruled: a child
   drawn for a pump goes home on glargine with aspart and changes to the pump at a clinic visit 6 to 12 months after
   diagnosis; the clinic's letter says so, and the GP files it (glargine stopped, as 4b's letters change a
   medicine). A child diagnosed under 2 keeps the pump from diagnosis (ruled 2026-12-15).
2. **The GP's first visit (#67)** is within a week of discharge: drawn 2 to 7 days after it (no source gives a
   figure: research, section 7). Its plan lines read "Insulin glargine ... (started in hospital)" in place of
   "Start insulin glargine ...". For type 1 diabetes only: ADHD's notes keep "Start".
3. **HbA1c after diagnosis.** The summary states an HbA1c at diagnosis of about 11% to 11.5% (a judgement guided by
   ADDN at one month, 97 mmol/mol). The clinic's HbA1c falls from that value to the child's own level over the first
   6 months (a judgement of shape), so that the two documents agree. This changes the first one or two clinic values
   of a child diagnosed in the history.
4. **Glucagon** (GlucaGen HypoKit; research, section 6.3) joins the medicine list as the adrenaline device does,
   its PBS item read from the Schedule, so that the summary's medicines are the record's.

Not asked before the build; judged by the maintainer on the examples on 2026-12-16 (it "matches reality where
available"):

5. **Intensive care.** RCH: every severe ketoacidosis and every ketoacidosis under 2. With the severity split above
   that is about 0.33 of ketoacidosis, against 0.19 in New South Wales (Bell 2025). Built to RCH's rule, with the
   disagreement said in the toml.

## Design

### The stay (`cohort/diabetes_admission.py`, new)

`draw_admission(rng, person, diagnosed, zone, cfg) -> DiabetesAdmission`, pure, from
`stream(seed, "child", index, "diabetes", "admission")`. Drawn for every child with a course, in a fixed order,
before anything is left out (as 4d), so that moving the as-of date only drops documents. It returns the route, the
GP visit before it (the day and whether a fingerprick glucose was recorded: 0.83 of same-day referrals, 0.33 of
delayed), `dka` and `severity`, the results on arrival, `intensive_care`, the arrival, the admission to the ward and
the discharge.

- **The day of diagnosis** is the course's onset, as now: the day the child arrives at the department.
- **Length of stay** (Bell 2025): with ketoacidosis a median of 5 days, quartiles 2 and 7; without, 4, quartiles 2
  and 6. Drawn from a curve through the quartiles (the shape beyond them a judgement).
- **Results on arrival**: the class first, then values inside it. Glucose (mean about 27 mmol/L, 29 in
  ketoacidosis), ketones (3 mmol/L or more in ketoacidosis, 0.6 or more in most others), pH and bicarbonate within
  the class's limits, HbA1c at diagnosis. The cut-offs are sourced; the distributions inside them are judgements.
- **A delayed referral** is a GP visit 1 to 31 days before (median 2; 0.27 over 5 days), with a note that records the
  symptoms and no diagnosis. Ketoacidosis is not made more likely by the delay: Rodrigues 2021's table gives 0.35
  after a same-day referral and 0.45 after a delayed one, its text other figures (research, section 2.1), and
  combining either with the shares by age would be a judgement not taken.

Parameters: `[admission]` in `data/diabetes.toml`, each sourced or marked a judgement. `diabetes_checks.py` refuses
shares that do not sum to one and classes whose limits overlap.

### The documents (`cohort/diabetes_admission_summary.py`, new)

- **The GP's note before** (`-DMR-1`): same-day, "sent to the emergency department now" with the fingerprick
  glucose where recorded; delayed, the symptoms and a plan that does not name diabetes. The wording in the toml, a
  judgement.
- **The discharge summary** (`-WARD-n`, facts `ward` with `diagnosis`, so that `visits.py`, `reports.py` and the
  narration's check treat it as any ward summary): written by the paediatric resident for the consultant, at the
  hospital the diabetes course already uses. `ward_summaries.summary_lines` is reused if its sections fit;
  otherwise a renderer of its own in the same order.
- **The filing note** (`-WF-n`) on the next working day after discharge: the condition and the medicines recorded
  from the summary.
- **The GP's first visit** (ruling 2): today's diagnosis visit, moved to 2 to 7 days after discharge.

### What moves in the existing code

- `condition_visits.py` (the diagnosis visit's day and plan wording for type 1 diabetes), `children.py` (the stay
  is drawn after the courses; its days are kept free of nurse's, GP's, department and ward visits), `diabetes.toml`,
  `child_conditions.toml` (`[notes.type_1_diabetes]`, `[medicines]` for glucagon), and `diabetes_course.py` and
  `diabetes_letters.py` for rulings 1 and 3.
- No new column: `FORMAT` stays 10. The feed is unchanged; `letters.hl7` gains the summaries.
- Same seed: an adults-only cohort and a child without type 1 diabetes are byte-identical; a child whose diabetes
  was diagnosed before the history changes only by ruling 1 (the pump's start, and glucagon on the list); a child
  diagnosed in it has the new documents, a later first GP visit, and by ruling 3 other first HbA1c values.

## Tests (first)

- The stay: the shares of each route, of ketoacidosis by age band and of each severity over many draws (tolerance
  from the sample size); the length of stay's quartiles; every result inside its class; the same stream gives the
  same stay.
- The record: the condition and insulin dated the day of diagnosis; no practice, department or other ward visit
  between arrival and discharge; the GP's first visit 2 to 7 days after discharge; one summary for each child diagnosed
  in the history and none for a child diagnosed before it.
- The summary: its facts agree with its text; its medicines are the record's on the discharge day; a child still
  in hospital on the as-of date has the GP's referral note alone (#96).
- Rulings 1 and 3: the pump starts at a clinic visit 6 to 12 months on with a letter and a filing note,
  never under 2; the clinic's HbA1c falls from the summary's value.
- An adults-only cohort is byte-identical; a child without type 1 diabetes has the same documents.
- ReportTriage's check on a cohort with such children (the `finalcheck` skill).

## Open for the maintainer (on examples, after the build)

The severity split, the length of stay (the research suggests a day shorter by 2025: a judgement not taken), the
distributions of the results, the delayed GP note's wording and its share with a fingerprick glucose, the summary's
wording, intensive care (point 5), the shape of the HbA1c's fall and the pump's 6 to 12 months. Type 1 diabetes is
rare: the examples need about 60,000 children, as 4e's.

## As built (2026-12-16)

The build follows the design, with these differences, each for a reason found while building:

- **Ids of its own.** The summary is `-DMA-1`, its filing note `-DMAF-1`, the GP's note before `-DMR-1` and its
  encounter `-DA001`, not `-WARD-n` and `-WF-n`: `ward_record` numbers its summaries from 1, and the admission's
  documents must be in the record before it draws. The summary keeps the facts holder `ward` and
  `ward_summaries.summary_lines` lays it out.
- **Every child with type 1 diabetes has the stay drawn**, also one diagnosed before the history, so that the
  clinic's first visit counts from its discharge for all; the documents are written only from their own day. A child
  still in hospital on the as-of date has no condition, no medicine and no clinic course yet.
- **The day of diagnosis is the arrival**, which is the course's onset or the first day after it from which the whole
  stay is clear of the nurse's visits. The days of the stay and of the GP's visit before are `PatientRecord.kept_free`
  (not written out), read by the GP's, the department's and the ward's draws. Since issue 108 a fracture clinic's and a
  paediatrician's visit, and a collection or a film for a test sent just before, read it too, and the stay is also
  clear of the days of doses given elsewhere (at school, say).
- **A delayed referral's note records no fingerprick glucose and no weight.** The 0.33 of delayed visits with a
  glucose is not drawn (it would belong with the laboratory tests those GPs ordered, a non-goal), and a weight days
  before the admission could disagree with the weight the history says was lost.
- **The pump** is drawn at the end of the diabetes course's stream (no other draw of the course moves), and the
  medicine list changes in `condition_visits` on the day the GP files the letter, so that the GP's later reviews
  continue the right insulin; `diabetes_letters` writes the letter's line and the filing note. A visit that starts
  thyroxine and the pump is filed once, on the pump's day.
- **The checks** of `[admission]` are in `diabetes_checks.py` as designed: the severities sum to one, and the classes
  of pH, bicarbonate and ketones do not overlap.

**Judged on 2026-12-16.** The maintainer saw the examples (`out/review/diabetes_admission_examples.md`): "They appear
realistic. Intensive care admission matches reality where available", and a remote hospital that has to manage the
child in its emergency department until stabilised "is the exception". That exception is not drawn: the cohort has no
remoteness.
