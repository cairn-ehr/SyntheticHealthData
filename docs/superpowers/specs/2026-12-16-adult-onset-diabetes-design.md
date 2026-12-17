# Adult onsets, part 1: type 2 diabetes diagnosed during the history

Status: **ruled**. The maintainer ruled on 1 to 7 on 2026-12-17 ("Ruled"). The build follows on a branch of its own.

## Intent

Eleven of an adult's conditions may begin during the history. Type 2 diabetes, chronic kidney disease, atrial
fibrillation, heart failure and ischaemic heart disease never do (#20): they all predate it, because "nothing yet
describes the event a diagnosis begins with" ([cohort.md](../../cohort.md)). So no cohort holds the moment a GP's
software most needs to read rightly: a result that makes a diagnosis, in a patient whose record does not have it yet.

The maintainer chose this part on 2026-12-16. The five are built one at a time, type 2 diabetes first: the GP finds it
on a blood test, so the whole event is in the feed and the GP's notes, with no letter or admission to design.

The research is `research_notes/Open issues, November 2026/adult_onsets_type_2_diabetes.md`, cited below as "research"
with its section. The incidence of the other four conditions is in `record_gaps.md`, section 3, of the same folder.

## Goals

- **Some adults are diagnosed during the history**, at the published rate of their age and sex (AIHW 2021, per 1,000
  people at risk: research, section 1). It peaks at 65 to 69 (men 6.1, women 4.3) and falls after. Who has diabetes on
  the as-of date does not change; only when it began.
- **Their HbA1c makes the diagnosis**: a value from the published bands, then the course of their treatment.
- **The event is in the record**: the test that finds it, the red cell check, the GP's note of the diagnosis, the
  medicine if one is started, the 3-month HbA1c and the routine cycle from there.
- **An unfinished event stays unfinished**: where the as-of date falls between the first raised result and the
  diagnosis, the feed has the result and the record has no diabetes.

About 24 of the 2,400 adults in a default cohort of 3,000 patients are diagnosed in the three years (306 of 30,000 as
built; the first estimate was 19). That is about 1 in 10 of the people with diabetes under 75, and 1 in 25 from 75.

## Non-goals

- The other four conditions (their order is under "After this part").
- Diagnosis in hospital: the Australian share was not found. Insulin from the first day: about 2% in one London study,
  no Australian figure.
- Diagnosis by fasting glucose or a glucose tolerance test. The cohort's laboratory reports no glucose, and the share of
  diagnoses made that way in Australia was not found.
- Prediabetes as a condition on the problem list, and gestational diabetes.
- An HbA1c before the one that finds it. No adult without diabetes has one in the cohort, so one given only to patients
  about to be diagnosed would give them away. It needs screening for everyone at risk, a part of its own (#114).
- A relapse after remission. It is common (38% within a year in Bangkok), but few histories are long enough to hold it.
- Reports from an optometrist, podiatrist, dietitian or educator. The note may refer; nothing comes back.
- A dose that is titrated: an adult's doses never change yet (ROADMAP).
- Haemoglobin variants and haemolysis. No patient has either, and the cohort's full blood count reports no MCV, film or
  reticulocytes, so a note may not say they were looked for.
- A raised HbA1c in a patient who only has iron deficiency. It is a false alarm worth having, and a step of its own: the
  size of the rise was not found.

## Anti-goals

- A document or result that treats the patient as diabetic before the day of diagnosis: a "diabetes review", a
  glucose-lowering medicine, "type 2 diabetes" in a problem list, an endocrinologist's letter.
- A note that states a result the feed does not hold.
- A change to an adult whose diabetes predates the history, to an adult without diabetes, or to a child: their records
  stay byte-identical for the same seed.

## Ruled by the maintainer (2026-12-17)

1. **The first raised HbA1c makes the diagnosis**, with or without symptoms: "I would always take the first abnormal
   HbA1c (as opposed to elevated BGL) as evidence of diagnosis". It averages the glucose over weeks, so it is not one
   spike, and early action matters because most early type 2 diabetes appears reversible. Lifestyle change starts at
   once.
   - **Red cell causes are excluded**: "for all those patients we need to exclude confounding factors such as red cell
     pathologies that would affect HbA1c".
   - **The diagnosis stands until the HbA1c has stayed normal** "for at least 4 consecutive readings each at least 3
     months apart before considering taking them off the diagnosis again".

   The maintainer calls this "not standard Australian practice (yet)" and rests it on what HbA1c measures and on 17
   years of running a practice. The Australian Diabetes Society asks for a second test on another day, because of the
   laboratory's own variation and sample handling errors (2023). Medicare accepts one raised result, and pays for four
   monitoring tests a year after it. The guide's rulings chapter will say that the cohort departs from the guideline
   here.

   What follows for the cohort: about 62% of new patients are at 6.5 to 6.9%, so some read under 6.5% at 3 months, by
   improvement or by chance. The record cannot tell which, and the diagnosis stays either way.
2. **Overlooked: 0.1 of first raised results**, found at the next routine collection. No Australian figure was found; in
   two US clinics 6% and 14% had no diagnosis a year after the first HbA1c of 6.5% or more. It is the case a reader of
   results most needs to catch. (For a child's results the ruling of 2026-12-06 was 0.07.)
3. **Metformin by HbA1c at diagnosis.** Australian general practice starts 38.8% within 3 months and 48.9% within 12
   (Zheng 2024). The split is a judgement that gives 37.8% and 48.3% over the published bands:

   | HbA1c at diagnosis | Started by 3 months | Started by 12 months |
   |---|---|---|
   | Under 7.0% | 0.20 | 0.30 |
   | 7.0 to 7.9% | 0.55 | 0.70 |
   | 8.0% or more | 0.85 | 0.90 |

   "By 3 months" means at the note of the diagnosis or at the 3-month review, half each under 8.0%, and always at the
   diagnosis from 8.0%.
4. **The first year's care is complete**, as for every condition in the cohort: the baseline tests, and an HbA1c every 3
   months as the RACGP asks. In real practice 39.2% had an HbA1c on record in the calendar year after the diagnosis and
   13.5% a urine albumin/creatinine ratio; missed monitoring would be a change for all conditions, not this one.
5. **The example notes "read OK"**: GPs "have very variable documentation habits", and these are in line with good
   practice. The maintainer had notes A, B and C of the first draft to read. A to C have since changed only as ruling 1
   asks; D and E are new, and go with 6 and 7.

6. **Normal is under 6.0% without medicine**: "I agree with 6% without medication as definition for "normal"". The share
   is the published one, 0.05, not that of the maintainer's own practice ("in the 50% ballpark for sustained remissions
   within a year of diagnosis, probably not representative for general Australian practice - lets stick to the published
   figures"). Published: 56% at 12 months on a meal-replacement programme in Australian general practice (DiRECT-Aus,
   155 people chosen for it); in routine care 3.4% at 1 year (Bangkok) and in Italy 4 to 6% of those who lost under 10%
   of their weight, 13 to 20% of those who lost more. So 0.05 of new patients take that course, and it is on record for
   those whose history goes on long enough for four normal results.
7. **With an abnormal red cell check the HbA1c itself decides nothing, its trend does**: "the absolute HbA1c reading is
   not taken for decision making, but the trend is still valuable for decision making". Iron deficiency raises HbA1c
   falsely; other anaemias tend to lower it (English 2015).

   How it is built: with a ferritin or haemoglobin below the laboratory's interval no diagnosis is made on that HbA1c.
   The GP treats an iron deficiency, starts the diet and activity plan, and repeats all three tests every 3 months. Each
   note gives the readings so far and whether they rise, are steady or fall. The first raised HbA1c with a normal check
   makes the diagnosis. That a rising trend leads to care but not to the diagnosis is this design's reading of the
   ruling. It concerns about two patients in a default cohort.

### Example notes

Written by hand for this design, not drawn. The names of the sections are those of today's review note. What is fixed
is the order and the facts; the wording is for the maintainer.

**A. No symptoms, no medicine yet**

> New diagnosis: type 2 diabetes
>
> S: Attends for results. No polyuria, polydipsia or weight loss.
>
> Results: HbA1c 6.8% (51 mmol/mol) on 3 March 2025. Haemoglobin 142 g/L, ferritin 95 ug/L: no anaemia or iron
> deficiency to explain it.
>
> O: BP 138/84, HR 72 regular.
>
> A/P:
> - Type 2 diabetes on HbA1c. Diagnosis discussed, and that early change can reverse it.
> - Diet, activity and weight plan started today; no medicine for now.
> - uACR, EUC and lipids requested. Referred for an eye check.
> - Registered with the NDSS.
> - HbA1c in 3 months, then decide on metformin.

**B. Symptoms, metformin started**

> New diagnosis: type 2 diabetes
>
> S: Thirst and passing urine often for some weeks, some weight loss. Attends for the result.
>
> Results: HbA1c 9.4% (79 mmol/mol) on 12 August 2025. Haemoglobin 151 g/L, ferritin 180 ug/L.
>
> O: BP 146/88, HR 80 regular.
>
> A/P:
> - Type 2 diabetes with symptoms. Diet and activity plan started today.
> - Start metformin 500 mg, one tablet with the evening meal.
> - uACR, EUC and lipids requested. Referred for an eye check and to a diabetes educator.
> - Registered with the NDSS.
> - HbA1c in 3 months; sooner if symptoms do not settle.

**C. The overlooked result, found a year later**

> S: Attends to review results. HbA1c 6.9% (52 mmol/mol) today; 6.6% (49 mmol/mol) on 9 April 2024 was not followed up.
>
> A/P:
> - Type 2 diabetes, present since the 2024 result. The delay explained to the patient.

**D. Red cell check abnormal**, here at the second test

> S: Attends for results. No polyuria, polydipsia or weight loss.
>
> Results: HbA1c 7.1% (54 mmol/mol) on 12 August 2025. Haemoglobin 118 g/L, ferritin 24 ug/L. Earlier HbA1c 6.6% on 6
> May 2025.
>
> A/P:
> - HbA1c not reliable with iron deficiency: the figure is not used, and no diagnosis of diabetes is made on it.
> - HbA1c trend: rising.
> - Ferritin low: iron deficiency; cause discussed, oral iron advised.
> - Diet and activity plan. HbA1c, full blood count and iron studies in 3 months.

**E. Off the diagnosis**

> S: Attends for results. Has kept to the diet and activity plan. No glucose-lowering medicine.
>
> Results: HbA1c 5.8%, 5.7%, 5.8% and 5.7% at four tests, each 3 months or more apart.
>
> A/P:
> - Type 2 diabetes in remission, taken off the current problem list.
> - Diet and activity to continue: it often returns when they stop.
> - HbA1c every 12 months.

No weight is given: the cohort records none for an adult.

## Design

### When it begins (`simulate.py`, parameters in `cohort.toml`)

The onset is drawn now as an even spread over the years before the history. A patient's chance of a diagnosis during
the history becomes

    years of history x rate at risk(age, sex) x (1 - prevalence) / prevalence

with the prevalence of the population (the one the conditions are drawn from), so that the share of people with diabetes
who are newly diagnosed is the population's. The draw already taken is mapped onto it, as `may_begin_in_history` does:
below that chance the onset falls evenly inside the history, above it before the history exactly as today. No draw is
added, so nothing else in the patient moves. Rates go in a new table `[onset.type_2_diabetes]`, which the later parts
extend.

### The HbA1c (`physiology.py`)

A patient diagnosed in the history has, from a stream of their own:

- a value at diagnosis from the bands of an Australian emergency department's screening (6.5-6.9% 0.618, 7.0-7.9% 0.236,
  8.0-8.9% 0.045, 9.0% or more 0.102; 157 people, the weakest figure used);
- until the diagnosis is made, a rise of about 0.1 percentage points a year;
- for the 0.05 of ruling 6, a fall to about 5.5% over 3 months, the length of DiRECT-Aus's diet, and no medicine;
- for the others no change without medicine, and on metformin a fall from 7.6% to 6.5% on average by 3 to 6 months
  (Zheng 2024). The cohort's metformin lowers HbA1c by 8 mmol/mol; the published fall is 12, so 4 more are given to diet
  and activity over the first 6 months, in proportion to how far the value was above target (a judgement).

The cohort's control of diabetes was fitted to NHMS (50.9% at or below 53 mmol/mol). New patients are better controlled
than the rest and are about a tenth of them, so the share rises a little. It is measured after the build and reported,
not refitted without a ruling.

### The event (`cohort/adult_onset.py`, new)

A pure function from the record, the drawn onset and the stream to the days of the event:

1. **The finding test.** With symptoms: a collection of its own on the drawn day, requested at a GP visit in the week
   before, as every requested test is. Without: an HbA1c added to the routine collection at or last before the drawn
   day (or the first one), so that waiting for the next collection does not lose diagnoses at the end of the history.
   Symptoms in 0.9 of those at 8.0% or more and 0.3 of the rest, which gives 0.39 (a judgement: about 42% had symptoms
   in London, 2008 to 2012, and they go with a higher HbA1c).
2. **The red cell check**: a full blood count and iron studies in the same collection, so that the note can state them
   (the added iron studies have a stream of their own, as the other added tests do).
3. **Overlooked** (ruling 2): nothing happens until the next routine collection, which carries an HbA1c. Only a patient
   without symptoms and with a normal check is overlooked, at 0.16, which makes 0.1 of all.
4. **The diagnosis**: a visit within a week of the raised result, or of the repeat where the check was abnormal (ruling
   7). The condition's `onset` is this day.
5. **The follow-up**: four HbA1c tests, each 96 to 104 days after the last (never under 3 months, so that all can
   count for ruling 1), then every 180 days as now.
6. **Remission** (ruling 6): after the fourth normal result in a row, each 3 months or more after the last and without a
   glucose-lowering medicine, the GP records it and the condition gets its `resolved` date. The column is there since
   format 9 for a child's conditions. The adult readers do not follow it yet (HANDOVER), so they must first.

The order of the steps follows `kidney_failure.py`, which already records stage 5 once the results confirm it.

### What must follow the date

Every reader that asks whether the patient has diabetes must ask whether they have it *on that day*:

| Where | Today | Change |
|---|---|---|
| `monitoring._collection_times`, `_interval` | an HbA1c at every collection, every 180 days | from the diagnosis; before it the interval of the other conditions |
| `documents.documents_for` | an endocrinologist's letter after the first HbA1c over 64 mmol/mol | not until 6 months after the diagnosis |
| `notes.progress_note` | "at target" or not whenever an HbA1c is on file | only once diabetes is on the problem list |
| `medicines._medicines` | metformin and the second-line classes from any day after the onset | metformin by ruling 3; a second class not before 6 months |
| `advice._advised` | starts a medicine after the letter | follows the letter, so no change expected; a test holds it |
| `letters`, `note_plans`, `reports`, database, exports | already follow the date | none; tests hold them |
| every reader above | no adult condition resolves | must follow `resolved` too, for ruling 6 |

### Tests, first

- The share of people with diabetes diagnosed in the history matches the table within 3 standard errors.
- Nobody has a diabetes review, a glucose-lowering medicine, a letter or a problem-list line before the diagnosis.
- Every diagnosis has its raised HbA1c, haemoglobin and ferritin in the feed, and the note states them as printed.
- Nobody is diagnosed on an HbA1c collected with a low ferritin or haemoglobin.
- Nobody comes off the diagnosis with fewer than four normal results in a row, or two of them under 3 months apart.
- Metformin shares at 3 and 12 months, and the overlooked share, are the parameters'.
- An event cut by the as-of date leaves results and no condition.
- Every patient whose diabetes predates the history, or who has none, is byte-identical to `main`.

### As built (2026-12-17)

Measured on 30,000 adults (seed 4): 318 found, 306 diagnosed, 33 overlooked, 29 with an abnormal red cell check at
first, 20 whose HbA1c returns to normal and 13 in remission on record. HbA1c of those who started metformin falls by
about 11 mmol/mol by 3 to 6 months. With the new patients counted, 52.8% of people with diabetes are at or below 53
mmol/mol (NHMS 50.9%) and each treatment share stays within 5 points of its target (20,000 adults).

What the draft did not say:

- The yearly review is not written beside a note of the same results.
- Metformin starts at 500 mg, the usual first dose, and stays there.
- A test requested at the diagnosis is left out if it was done in the 90 days before.
- **An anaemia that does not pass keeps the diagnosis open for good**: a patient with stage 4 kidney disease, symptoms
  and an HbA1c near 8% at eight tests over two years has none. That follows ruling 7, and the laboratory reports no
  glucose.
- No statin or blood pressure medicine is started at the diagnosis: no share was found (#113).

### Files

`adult_onset.py` (the course), `onset_notes.py` (the notes) and their tests are new. `simulate.py` (389 lines) gains a
call. No column changes, so the database format stays 10. For the first time the feed holds an HbA1c, some of them
raised, for a patient with no diabetes on record: ReportTriage's check is run before the merge.

## After this part

In this order, each with a design of its own:

1. **Chronic kidney disease**: two eGFR results below 60, 90 days apart, as stage 5 is confirmed now.
2. **Atrial fibrillation**: needs an ECG or a hospital route.
3. **Heart failure**: needs an echocardiogram, the cardiologist's letter or an admission. The even draw gives about a
   tenth of the rate in Australian general practice at 65 to 74 (0.7 against 7.4 per 1,000; SHAPE), so it needs a much
   shorter course: people live fewer years with it.
4. **Ischaemic heart disease**: needs an admission for a heart attack, or angina and a referral.
