# Adult onsets, part 1: type 2 diabetes diagnosed during the history

Status: **draft, waiting on the maintainer's rulings** ("To rule", below). Nothing is built.

## Intent

Eleven of an adult's conditions may begin during the history. Type 2 diabetes, chronic kidney disease, atrial
fibrillation, heart failure and ischaemic heart disease never do (#20): they all predate it, because "nothing yet
describes the event a diagnosis begins with" ([cohort.md](../../cohort.md)). So no cohort holds the moment a GP's
software most needs to read rightly: a result that makes a diagnosis, in a patient whose record does not have it yet.

The maintainer chose this part on 2026-12-16. The five are built one at a time, type 2 diabetes first: the GP finds it
on a blood test and confirms it on a second, so the whole event is in the feed and the GP's notes, with no letter or
admission to design.

The research is `research_notes/Open issues, November 2026/adult_onsets_type_2_diabetes.md`, cited below as "research"
with its section. The incidence of the other four conditions is in `record_gaps.md`, section 3, of the same folder.

## Goals

- **Some adults are diagnosed during the history**, at the published rate of their age and sex (AIHW 2021, per 1,000
  people at risk: research, section 1). It peaks at 65 to 69 (men 6.1, women 4.3) and falls after. Who has diabetes on
  the as-of date does not change; only when it began.
- **Their HbA1c rises to the diagnosis**: normal or intermediate before, at the diagnosis a value from the published
  bands, then the course of their treatment.
- **The event is in the record**: the test that finds it, the confirming test, the GP's note of the diagnosis, the
  medicine if one is started, the 3-month HbA1c and the routine cycle from there.
- **An unfinished event stays unfinished**: where the as-of date falls between the first raised result and the
  diagnosis, the feed has the result and the record has no diabetes.

About 19 of the 2,400 adults in a default cohort of 3,000 patients would be diagnosed in the three years (estimated on
the 2,584 adults of two test cohorts). That is about 1 in 10 of the people with diabetes under 75, and 1 in 25 from 75.

## Non-goals

- The other four conditions (their order is under "After this part").
- Diagnosis in hospital: the Australian share was not found. Insulin from the first day: about 2% in one London study,
  no Australian figure.
- Diagnosis by fasting glucose or a glucose tolerance test. The cohort's laboratory reports no glucose, and the share of
  diagnoses made that way in Australia was not found.
- Prediabetes as a condition on the problem list, and gestational diabetes.
- Reports from an optometrist, podiatrist, dietitian or educator. The note may refer; nothing comes back.
- Remission, and a dose that is titrated: an adult's doses never change yet (ROADMAP).

## Anti-goals

- A document or result that treats the patient as diabetic before the day of diagnosis: a "diabetes review", a
  glucose-lowering medicine, "type 2 diabetes" in a problem list, an endocrinologist's letter.
- A note that states a result the feed does not hold.
- A change to an adult whose diabetes predates the history, to an adult without diabetes, or to a child: their records
  stay byte-identical for the same seed.

## To rule

Each has a recommendation. The figures are in the research.

1. **Is the diagnosis always confirmed by a second HbA1c?** The Australian Diabetes Society asks for a confirming test
   on another day in a person without symptoms; Medicare accepts a single raised result. The share never confirmed in
   Australia was not found; in one London subgroup 36% had no symptoms and no repeat test documented. *Recommended:*
   always confirmed without symptoms, one test enough with symptoms.
2. **What share of first raised results is overlooked?** No Australian figure was found. In two US clinics 6% and 14%
   had no diagnosis a year after the first HbA1c of 6.5% or more. *Recommended:* 0.1, found at the next routine
   collection. It is the case a reader of results most needs to catch. (For a child's results the ruling of 2026-12-06
   was 0.07.)
3. **Who starts metformin, and when?** Australian general practice: 38.8% within 3 months and 48.9% within 12 (Zheng
   2024). The split by HbA1c is a judgement that gives 37.8% and 48.3% over the published bands:

   | HbA1c at diagnosis | Started by 3 months | Started by 12 months |
   |---|---|---|
   | Under 7.0% | 0.20 | 0.30 |
   | 7.0 to 7.9% | 0.55 | 0.70 |
   | 8.0% or more | 0.85 | 0.90 |

   *Recommended:* as in the table; "by 3 months" means at the note of the diagnosis or at the 3-month review, half each
   under 8.0%, and always at the diagnosis from 8.0%.
4. **How complete is the first year's care?** The RACGP asks for an HbA1c every 3 months after a new diagnosis. In the
   calendar year after it, 39.2% had an HbA1c on record and 13.5% a urine albumin/creatinine ratio. The cohort today
   monitors every patient on schedule. *Recommended:* the cohort's own convention, so every new patient has the
   baseline tests and the 3-month HbA1c. Missed monitoring would be a change for all conditions, not this one.
5. **Do the example notes below read as a GP would write them?**

### Example notes

Written by hand for this design, not drawn. The names of the sections are those of today's review note. What is fixed
is the order and the facts; the wording is for the maintainer.

**A. No symptoms, confirmed, no medicine yet**

> New diagnosis: type 2 diabetes
>
> S: Attends for the result of the repeat HbA1c. No polyuria, polydipsia or weight loss.
>
> Results: HbA1c 6.8% (51 mmol/mol) on 3 March 2025, 6.7% (50 mmol/mol) on 18 March 2025.
>
> O: BP 138/84, HR 72 regular.
>
> A/P:
> - Type 2 diabetes, confirmed on two results. Diagnosis discussed.
> - Diet and activity advice; no medicine for now.
> - uACR, EUC and lipids requested. Referred for an eye check.
> - Registered with the NDSS.
> - HbA1c in 3 months, then decide on metformin.

**B. Symptoms, one result, metformin started**

> New diagnosis: type 2 diabetes
>
> S: Thirst and passing urine often for some weeks, some weight loss. Attends for the result.
>
> Results: HbA1c 9.4% (79 mmol/mol) on 12 August 2025.
>
> O: BP 146/88, HR 80 regular.
>
> A/P:
> - Type 2 diabetes with symptoms; one result is enough.
> - Start metformin 500 mg, one tablet with the evening meal.
> - uACR, EUC and lipids requested. Referred for an eye check and to a diabetes educator.
> - Registered with the NDSS.
> - HbA1c in 3 months; sooner if symptoms do not settle.

**C. The overlooked result, found a year later**

> S: Attends to review results. HbA1c 6.9% (52 mmol/mol) today; 6.6% (49 mmol/mol) on 9 April 2024 was not followed up.
>
> A/P:
> - Two raised results on different days: type 2 diabetes. The delay explained to the patient.

## Design

### When it begins (`simulate.py`, parameters in `cohort.toml`)

The onset is drawn now as an even spread over the years before the history. A patient's chance of a diagnosis during
the history becomes

    years of history x rate at risk(age, sex) x (1 - prevalence) / prevalence

with the prevalence the cohort already uses, so that the new diagnoses among people at risk match the rate. The draw
already taken is mapped onto it, as `may_begin_in_history` does: below that chance the onset falls evenly inside the
history, above it before the history exactly as today. No draw is added, so nothing else in the patient moves. Rates
go in a new table `[onset.type_2_diabetes]`, which the later parts extend.

### The HbA1c (`physiology.py`)

A patient diagnosed in the history has, from a stream of their own:

- a value at diagnosis from the bands of an Australian emergency department's screening (6.5-6.9% 0.618, 7.0-7.9% 0.236,
  8.0-8.9% 0.045, 9.0% or more 0.102; 157 people, the weakest figure used);
- before it a slow rise of about 0.1 percentage points a year, with a step of 0.3 in the last year;
- after it no change without medicine, and on metformin a fall from 7.6% to 6.5% on average by 3 to 6 months (Zheng
  2024). The cohort's metformin lowers HbA1c by 8 mmol/mol; the published fall is 12, so 4 more are given to diet and
  activity over the first 6 months, in proportion to how far the value was above target (a judgement).

The cohort's control of diabetes was fitted to NHMS (50.9% at or below 53 mmol/mol). New patients are better controlled
than the rest and are about a tenth of them, so the share rises a little. It is measured after the build and reported,
not refitted without a ruling.

### The event (`cohort/adult_onset.py`, new)

A pure function from the record, the drawn onset and the stream to the days of the event:

1. **The finding test.** With symptoms: a GP visit, and a collection within 3 days. Without: an HbA1c added to the
   first routine collection on or after the drawn onset. Symptoms in 0.9 of those at 8.0% or more and 0.3 of the rest,
   which gives 0.39 (a judgement: about 42% had symptoms in London, 2008 to 2012, and they go with a higher HbA1c).
2. **Overlooked** (ruling 2): nothing happens until the next routine collection, which carries an HbA1c.
3. **The confirming test** (ruling 1), without symptoms: a collection 3 days to 6 weeks later, median 2 weeks (a
   judgement; no Australian figure).
4. **The diagnosis**: a visit within a week of the deciding result. The condition's `onset` is this day.
5. **The 3-month review**: HbA1c 80 to 100 days after, then every 180 days as now.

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

### Tests, first

- The new diagnoses per 1,000 at risk match the table within 3 standard errors, by age band and sex.
- Nobody has a diabetes review, a glucose-lowering medicine, a letter or a problem-list line before the diagnosis.
- Every diagnosis has its deciding results in the feed, and the note states them as printed.
- Metformin shares at 3 and 12 months, and the overlooked share, are the parameters'.
- An event cut by the as-of date leaves results and no condition.
- Every patient whose diabetes predates the history, or who has none, is byte-identical to `main`.

### Files

`adult_onset.py` and its test are new. `simulate.py` (389 lines) gains a call. No column changes, so the database format
stays 10. For the first time the feed holds an HbA1c, some of them raised, for a patient with no diabetes on record:
ReportTriage's check is run before the merge.

## After this part

In this order, each with a design of its own:

1. **Chronic kidney disease**: two eGFR results below 60, 90 days apart, as stage 5 is confirmed now.
2. **Atrial fibrillation**: needs an ECG or a hospital route.
3. **Heart failure**: needs an echocardiogram, the cardiologist's letter or an admission. The even draw gives about a
   tenth of the rate in Australian general practice at 65 to 74 (0.7 against 7.4 per 1,000; SHAPE), so it needs a much
   shorter course: people live fewer years with it.
4. **Ischaemic heart disease**: needs an admission for a heart attack, or angina and a referral.
