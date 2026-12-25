# Adult risk factors: smoking, height, weight, BMI and alcohol

Status: **ruled on 2026-12-25** ("Ruled", below). **Step S1, smoking, is built** ("As built: S1", at the end); S2 and S3
wait for the ABS tables. Proposal 1 of
`research_notes/Synthea comparison, December 2026/README.md`, chosen by the maintainer on 2026-12-25. Beside #148.

## Intent

A general-practice record says whether the patient smokes, and often what they weigh. No adult of the cohort has either.
A reader of the record, human or model, cannot see that a man with COPD smoked, or that a woman with diabetes has a BMI
of 36. Both follow from published Australian figures, in the city and in a remote community.

The research is `research_notes/Open issues, November 2026/adult_risk_factors.md` ("note" below, with its section).

## What the cohort holds today

Measured on 1,000 patients, 787 of them adults (seed 1, commit 01bd457):

- **No adult has a smoking status, an alcohol intake, a height or a BMI.** Children have height and weight.
- **5 adults have a weight**, all from a heart-failure discharge summary. It is drawn evenly between 65 and 115 kg
  **whoever the patient is** (`discharge.py:110`): a woman of 90 is as likely to weigh 110 kg as a man of 60.
- The review note says "discussed diet and activity" and "exercise and weight management discussed" with no weight.

## Goals

- Every adult has a smoking status, a height and a usual weight that fit their age, sex, conditions and community.
- **The record holds only what the practice wrote down**, dated, with the gaps practices have.
- The review note states them, and the discharge summary's weight is the patient's own.

## Non-goals

- Making conditions come together more often. That is #148 (see approach B).
- Medicines to lose weight, and weight change (medicines to stop smoking are in since ruling 8's amendment): a patient's usual weight stays the same for the whole
  history, also on a GLP-1 receptor agonist (18 of the 787). No figure was looked for.
- Someone who starts or stops smoking during the history; pack-years; vaping; waist circumference; drinks per day.
- Pregnancy, and children (their growth exists).
- Absolute cardiovascular risk. It needs these factors, and could follow.

## Anti-goals

- **A change to any condition, medicine, result, visit or blood pressure**: the same seed keeps them all. Only notes,
  the summaries of ruling 7 and the new entries differ. A course of a medicine to stop smoking (ruling 8, amended) is a
  new entry: it is added to a smoker's medicines and to the lists of the time, and changes none of the others.
- A national figure built from a search engine's summary, or a gap in a table filled by guessing.
- A remote community described by city figures, or by a figure its source marks as unreliable without saying so.

## Approaches

**A. Draw them after the conditions, given the conditions (recommended).** Who has COPD is already decided; Bayes' rule
then says how likely that patient is to have smoked, from the smoking shares at their age and the published ratios. The
draw has a stream of its own, so nothing else moves. Ordinary prevalences stay calibrated because they are not touched.
If #148 later changes who has which condition, the risk factors follow without rework.

**B. Draw them first, and let them cause the conditions**, as Synthea does. It is closer to nature, and the Synthea note
suggested it as a way into #148. Tried on paper, **it does not solve #148**: a shared BMI alone makes high blood pressure
1.2 times as common with diabetes in men and 1.3 to 1.4 times in women, where the published ratio is 1.8 to 2.1. The
direct links would still be needed, every adult would change, and sixteen conditions would need calibrating again.

**C. Draw them independently of conditions.** Simplest, and wrong where it shows most: three in five people with COPD
would never have smoked, as in everyone else.

What A gives, in a sketch of 20,000 adults (seed 4; how, at the end), age 45 and over:

| % | Current / ex / never smoked | Obese |
|---|---|---:|
| With COPD | 31 / 53 / 16 | |
| Without | 11 / 30 / 59 | |
| With type 2 diabetes | 12 / 38 / 50 | 66 |
| Without | 12 / 31 / 57 | 34 |
| With high blood pressure | 11 / 35 / 54 | 46 |
| Without | 13 / 30 / 58 | 34 |

The obesity column rests on a **provisional** national table (ruling 4) and shows the size of the effect only.

## Ruled

On 2026-12-25 the maintainer accepted all nine recommendations below ("the 9 recommendations accepted"), and amended
ruling 8 the same day: "one amendment re smoking: while recommended, not every visit will record smoking cessation
advice, and medications (such as Varenicline or Nicotine replacement) are often used". So advice is recorded at a share
of reviews, not at every one, and some smokers have a course of a medicine.

## The nine questions, as put

1. **Drawn after the conditions (approach A)?** *Recommended: yes.*

2. **Smoking from MedicineInsight 2022**, 1.4 million general-practice patients: status by age and sex, and its ratios
   for COPD (10.5 for current and 5.4 for former smokers, against never), cardiovascular disease (used for ischaemic heart disease), diabetes and high blood
   pressure (note, 1)? *Recommended: yes.* It is the cohort's own setting, and of 2022. In the sketch 84% of people with
   COPD have smoked. **Does that match your patients?**

3. **How much is on record?** *Recommended:*
   - smoking: a status for 86% to 92% by age, as MedicineInsight has for people who attend regularly. The national
     quality measure has 68.6% of regular clients, a wider group;
   - weight with height: 60% a year with diabetes or ischaemic heart disease, **20%** a year for everyone else. Only the
     60% is published for such patients. The 20% is chosen so that about 26% of adults are weighed in a year, against
     26.7% nationally.

4. **BMI by age and sex, nationally: wait for the ABS?** The table is on a site that is offline until 4 January 2027, and
   what search engines quote from it conflicts. *Recommended: wait, and build smoking first.* Or download "Waist
   circumference and BMI, 2022" and "Alcohol consumption, 2022" from the ABS once it is back, or AIHW's data tables in a
   browser now, and I can go on at once.

5. **BMI and conditions by the ratios of Guh 2009** (type 2 diabetes 6.7 in obese men and 12.4 in obese women, high blood
   pressure 1.8 and 2.4, and five more; note, 2)? Two in three people with diabetes would then be obese, and one in three
   of the others. The ratios are for new disease and not adjusted, so they may be somewhat high. *Recommended: yes*, with
   osteoarthritis and back pain in it, although their studies counted joint replacements and early retirement.

6. **A remote community**, Aboriginal and Torres Strait Islander adults (others have the national figures):
   - smoking by the survey's remote figures by age: 56% current, 18% ex, 25% never over a community's ages. Clinics in
     very remote areas recorded 55, 13 and 32;
   - **leaner than the national figure for First Nations people**: the survey's shape by age and sex, moved to what very
     remote clinics recorded in 2025 (9% underweight, 29% normal, 25% overweight, 36% obese), or remote ones;
   - the link of diabetes with obesity by the First Nations survey (about 1.9), not by Guh: 54% of adults with diabetes
     would be obese and 25% of the others. By Guh it would be 73% and 18%;
   - weighed in a year: 36% very remote, 42% remote, calculated from the clinics' 59% and 67% in two years as if each year
     were a separate chance.

   *Recommended: all four.* **You have worked in these communities: is a little over half of the people with diabetes
   obese about right, and one adult in eleven underweight?** Whether an Aboriginal or Torres Strait Islander organisation
   should see such figures first is the open question of the Synthea note, and applies here.

7. **A heart-failure discharge summary uses the patient's own weight?** On discharge the usual weight, on admission 2 to
   7.5 kg more, as now. *Recommended: yes.* It changes those summaries (5 in 1,000 patients) for the same seed.

8. **What the review note says of a smoker.** *Recommended:* a line in the plan, "Smoking: advised to stop, Quitline
   offered.", at every review of a patient on record as a current smoker, and nothing for the others. No medicine. No
   figure says how often it is done, so this is a judgement of yours.

9. **Alcohol last, once the ABS tables are there?** Its record would be one of "does not drink", "within the guideline"
   and "above the guideline", for 65% of adults. *Recommended: yes.* The remote figures are in hand, the national ones by
   age and sex are not, and it is linked to fewer of the cohort's conditions.

## Design

As proposed. Where S1 was built otherwise, "As built: S1" holds.

1. **`cohort/risk_factors.py`**, new: `draw(spec, index, age, sex, has, own)` returns the true smoking status, height and
   usual weight, from a stream "risk factors". It weighs each class by its share at that age and sex and by how well it
   explains the conditions held and not held. Conditions are taken as independent of each other within a class.
2. **Height** is normal about the mean for age and sex. The means are read at the ABS first; the spread needs a source
   or your judgement. **BMI** is drawn inside its class, on a curve fitted to the class shares. Weight follows from both.
3. **What is recorded** comes at the end of `simulate.draw_patient`, after `visits`, from a stream "risk factors
   recorded". Smoking is recorded once, at a visit in person. Weight is measured at a visit in person of a year in which
   the patient is weighed, preferably a review, with a day-to-day spread of about 1 kg (a judgement). An adult's height
   is measured once and carried forward.
4. **Truth and record.** What the practice does not know stays in the generator and is in no file, as for
   `Person.true_birth_date`. A summary of a hospital may state a weight the practice never measured.
5. **Storage.** Weight and height are the existing kinds of `observation`. BMI is worked out in the note and not stored.
   Smoking (and later alcohol) is a status, which `observation` cannot hold, so it goes in a new table:
   `risk_factor (patient_id, n, recorded, kind, status, encounter_id)`. **That is database format 11**, and ReportTriage's
   `DATABASE_FORMATS` must gain it first. The table is made for both kinds at once, so the format rises once. The JSON
   Lines record gains the same list.
6. **The note** has a line for smoking and, when measured that day, weight and BMI. The narrator's check of facts must
   accept both.
7. **Parameters**: `data/cohort.toml` `[risk_factors]`, `data/remote.toml` `[risk_factors]`, each with its source.

## What must follow the date

- A status, a weight or a BMI appears in no note before the day it was recorded, and only one of the last two years is
  repeated in a later note.
- An ex-smoker stopped before the history starts, so no status changes within it.

## Steps

- **S1. Smoking**, city and remote (rulings 1, 2, 3, 6, 8), with the table and format 11. Can start on your rulings.
- **S2. Height, weight and BMI**, city and remote (3 to 7). Needs the national table (ruling 4).
- **S3. Alcohol** (9). Needs the national table.

Each ends with drawn examples in `out/review/` for you to judge.

## Tests first

- The same seed gives the same conditions, medicines, results, visits and pressures with and without the change.
- Over a large cohort: smoking by age within the figures of ruling 2, for patients drawn without `--chronic-share`; COPD
  mostly in people who have smoked; obesity by sex and age, and with and without diabetes; the remote shares of ruling 6.
- The share recorded matches ruling 3, and what is not recorded appears in no file.
- Weight in the note, the observation and BMI agree; a discharge weight is the patient's own.
- Nothing appears before its day. A child has no smoking status.

## Files

| File | Change |
|---|---|
| `cohort/risk_factors.py` | new: the draw and what is recorded |
| `cohort/simulate.py` | two calls (470 lines now, limit 500) |
| `cohort/model.py` | `RiskFactor`; a field of `PatientRecord` (454 lines) |
| `cohort/notes.py`, `note_plans.py` | the lines of the note |
| `cohort/discharge.py` | the weight (S2) |
| `cohort/database.py`, `database_schema.py`, `export.py` | the table; format 11 |
| `data/cohort.toml`, `data/remote.toml` | the figures and sources |
| `docs/cohort.md`, `docs/user/` | what is drawn, and from what |

## Draft notes, to judge

Written by hand, no real or drawn patient. New lines are marked with `>`.

### A man of 66 with COPD who smokes

```text
Chronic condition management review
S: Attends to review results collected 02/11/2026. Taking medicines as prescribed. No new symptoms reported.
Problems:
 - Chronic obstructive pulmonary disease (since 2016)
 - Hypertension (since 2011)
> Smoking: current smoker (recorded 14/03/2025).
O: BP 138/84, HR 82 regular.
> Weight 71.2 kg, BMI 23.5.
A/P:
> - Smoking: advised to stop, Quitline offered.
 - Hypertension: BP at target.
```

### A woman of 58 with type 2 diabetes, not weighed that day, smoking not on record

```text
Problems:
 - Type 2 diabetes (since 2014)
> Smoking: not recorded.
O: BP 132/80, HR 76 regular.
> Last weight 94.6 kg, BMI 35.2 (11/02/2026).
```

"Smoking: not recorded." is a call of mine: many systems show the gap, and leaving the line out would hide it.

## How the figures were made

A sketch of 2026-12-25 on today's generator: 20,000 adults (seed 4), with their conditions as drawn, then the shares of
smoking and BMI class each patient would have under approach A.

- Smoking: the shares by age of the note, not split by sex.
- BMI, national: **placeholders**. AIHW's figures at 18–24 and 65–74 (from a search summary) and the ages between filled
  in by hand. They are for sizing only and must not become parameters.
- The ratio of 1.2 to 1.4 in approach B: diabetes and blood pressure each depending on BMI by Guh's ratios, and on
  nothing else in common, at 30, 55 and 70.
- Remote: 18,521 Aboriginal and Torres Strait Islander adults of `--remote Maningrida`.

The built cohort will differ a little, and the tests hold it to the sources, not to the sketch.

## As built: S1

`cohort/risk_factors.py`, `[risk_factors]` in `data/cohort.toml` and `data/remote.toml`, `tests/test_risk_factors.py`;
2026-12-25. Every figure and sum is in the research note, sections 1, 4 and 6.

**What an adult has.** A true status, in no file; for about nine in ten a recorded one, in the table `risk_factor` and
`context.jsonl`; a line in the yearly review, "Smoking: ex-smoker (recorded 14/03/2025)." or "Smoking: not recorded.".

**The amendment.** For a patient on record as a current smoker the plan of the review has one of three things:

- on a course that day: "Smoking: on nicotine patches to stop; continue." (or varenicline, or bupropion);
- else, at 49% of reviews (65% for an Aboriginal or Torres Strait Islander adult of a remote community), "Smoking:
  advised to stop, Quitline offered.";
- else nothing.

A smoker starts a course with a chance of 8% a year (17% remote): varenicline, nicotine patches or bupropion, with its PBS
item, its directions, an end, and "course completed" or "course not completed". 60% of varenicline ends with the starter
pack. It is on the medicines of the day in the note, the letters and a discharge summary.

**Proof that nothing else moved.** 700 ordinary patients (seed 3) and 500 of Maningrida (seed 12), before and after: the
same conditions, other medicines, allergies, results, visits, observations and admissions, and the same documents once the
lines that name smoking or a course are left out. One review differs besides: it said "No regular medicines", and the
patient now has patches.

**As drawn** (2,500 patients of each, seed 21, on `main` with albuminuria's step K2; `out/review/adult_smoking_examples.md`):

| | City | Maningrida |
|---|---|---|
| Adults with a status on record | 91% | 92% |
| Current / former / never, of those | 12 / 27 / 61% | 53 / 21 / 26% |
| The same with COPD | 31 / 56 / 13% | 68 / 30 / 2% |
| Recorded smokers with a course in the three years | 22% | 44% |
| Reviews of a recorded smoker: advice / on a medicine / neither | 46 / 2 / 53% | 61 / 3 / 37% |

**Ruled after the build** (the maintainer, 2026-12-25): "Keep 8% and 17%", the smokers a year who start a medicine on
prescription, in the city and in a remote community. That settles call 1; the other nine are open.

**Calls of the session, for the maintainer to confirm or change**:

1. **Two supplies of patches a person**, which the 8% a year rests on. One would make it 12%, three 6%. *Settled: 8% kept.*
2. **At most one course in the three years of the history**, and none in an ex-smoker's: people try more often.
3. **Patches instead of either tablet below an eGFR of 30, and instead of bupropion** beside an antidepressant, an opioid,
   insulin or a sulfonylurea. Who gets which is otherwise the same at every age and with every condition, where in fact
   older and sicker people get patches more often.
4. One strength of patch, 21 mg/24 hours, with no step down; bupropion always for its nine weeks.
5. Whoever takes a course is on record as a smoker by the review: the prescriber knew.
6. Smoking is recorded at one visit in person in the two years before the last one, so a review never repeats an older
   status. The date is the visit's; the visit's reason does not say so.
7. A sex's share over everyone's is applied at every age, as the paper does not cross the two. Its ratios for ages 50 to 70
   are used at every age, and those of cardiovascular disease stand for ischaemic heart disease.
8. **Remote**: the survey's shares by age, for both sexes alike (men smoke more: 65% against 52% very remote). The ratios
   and the share on record are the national ones, as no remote figure was found.
9. An Aboriginal or Torres Strait Islander adult of an *ordinary* cohort has the national figures, though smoking is
   commoner: S1 was ruled for the city and the remote community only.
10. The notes of a new diagnosis (diabetes, kidney disease) and the specialists' letters do not state smoking.

**Database format 11**: the table `risk_factor`, for smoking and, later, alcohol.
