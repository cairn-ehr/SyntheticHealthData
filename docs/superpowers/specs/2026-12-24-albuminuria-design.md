# Albuminuria with a normal eGFR: chronic kidney disease stages 1 and 2

Status: **ruled on 2026-12-25** ("Ruled", below). **Steps K1 and K2 are built** (2026-12-25; "As built: K1" and "As
built: K2", below; K2 changed on 2026-12-26 after the maintainer read its calls). Issue #134.

## Intent

Kidney Health Australia and KDIGO call a urine albumin/creatinine ratio (uACR) that stays at 3 mg/mmol or more for three
months kidney disease, whatever the eGFR. About 9% of Australian adults have that on one test, more than have an eGFR
below 60. The cohort shows it only in adults of a remote community who had post-streptococcal glomerulonephritis as a
child. The maintainer ruled it a part of its own (2026-12-19) and that it is documented by KDIGO (2026-12-24).

The research is `research_notes/Open issues, November 2026/albuminuria.md` ("note" below, with its section).

## What the cohort holds today

Measured on 6,000 adults (seed 4, `main` at 6c257c2):

- **Diabetes without kidney disease: 500 people, each with a uACR every year. In 80 of them the ratio stays at 3 or more
  for 90 days or longer, and no diagnosis or plan follows.** The note lists the ratio among its results, no more.
- **High blood pressure alone: 1,162 people, and none ever has a uACR.** The handbook asks for one every year.
- **No one with diabetes and no kidney disease has a ratio above 30.** In general practice 13% of first raised ratios
  are that high (note, 3).
- A remote community (`--remote Aurukun`): a ratio stays raised in 319 of 2,151 people with diabetes, again with nothing
  recorded. On one test about 18% of them are raised, against 50% in two Aboriginal health services; all Aboriginal and
  Torres Strait Islander adults together 19%, against the survey's 30.5%.

**An error in what was built on 2026-12-24.** For the adults who had glomerulonephritis as a child, a first raised ratio
is repeated in 0.55, "as no figure for the ratio was found". There was one, in the project's own notes: 30.3% within 6
months (Li 2025). The statement is corrected with this design; the share waits for ruling 3.

## Goals

- **A raised ratio is acted on**: a repeat or none, a diagnosis once KDIGO's rule is met, "CKD G2 A2 by KDIGO".
- **The results decide**, as for a low eGFR: the first raised ratio, a repeat that may be normal, two raised ones 90
  days or more apart.
- **The levels are the survey's**, by age and sex, with some ratios above 30.
- **The two cases in #134's comment are closed** ("Design", 6).

## Non-goals

- A uACR for people with neither diabetes, high blood pressure nor kidney disease outside a remote community (obesity,
  smoking, vascular disease, age 60). Practice does few, and none can be drawn without a share for each.
- Fewer uACRs in diabetes in a city. Everyone with diabetes has one a year there, and 53% to 56% do in practice
  (note, 4). In a remote community they have one at a chance of 0.54 a year, from 2026-12-26 ("As built: K2", call 10).
- Red cells in the urine outside the adults who had glomerulonephritis as a child: no share was found, and glomerular
  disease found in an adult is part D. `kidney_notes.py` draws them today for every kidney disease found by the ratio,
  so the draw is limited to those adults.
- An SGLT2 inhibitor or finerenone started at the diagnosis; a third test after a normal repeat; a first-morning urine.
- A faster fall in eGFR with albuminuria.
- The rest of #134: the albumin of remote patients who already have kidney disease, kidneys that fail faster there, and
  a remote rate of new kidney disease by the eGFR.

## Anti-goals

- A document that treats the patient as having kidney disease before the day of the diagnosis: "CKD" in a problem
  list, a stage. "CKD if it stays raised" does not.
- A note that calls the cause established, or states a result the feed does not hold.
- A change to a child, or to an adult who has no uACR and is not newly given one: their records stay byte-identical.

## Approaches

**A. One rule for everyone whose ratio is measured every year (recommended).** `kidney_albuminuria.played`, built for
the adults who had glomerulonephritis, follows every adult without kidney disease who has a yearly uACR. How high the
ratio usually is comes from the way diabetes has it now: a factor on the median. Little new code, and one GP with one
habit. The cost: every adult with diabetes and no kidney disease (8% of adults) has other results for the same seed, as
a followed patient's collections are each measured from a stream of their own day.

**B. Follow only patients drawn to have lasting albuminuria.** Fewer records change, but some of the 80 patients with
diabetes whose results already meet the rule would stay without a word, which is the fault to be fixed. For a low eGFR
that was accepted for 17 patients in 6,000.

**C. Draw who has lasting albuminuria, and its height from general practice's figures.** Tried in a sketch. It makes
four raised ratios in five stay raised. Published repeats find 52% to 56% with high blood pressure or diabetes on a
first-morning urine (44% of all; a lower bound), and about 63% on two spot urines (note, 2). Approach A gives 63% to 67%
in the city. With ruling 6 it gives 81% in the diabetes of a remote community.

## Ruled

The maintainer ruled on 2026-12-25, each question put on its own:

| | Ruling |
|---|---|
| 1 | Everyone with a yearly uACR is followed (approach A). |
| 2 | 0.15 of people with high blood pressure alone have a yearly uACR. |
| 3 | A first raised ratio is repeated in 0.30. **The adults who had glomerulonephritis as a child keep 0.55.** |
| 4 | The diagnosis is passed over in 0.1. **The adults who had glomerulonephritis as a child are passed over in none.** |
| 5 | 0.25 of those whose ratio is usually raised at the start have kidney disease on record. |
| 6 | All three figures of the remote community. |

1, 2, 5 and 6 are as recommended. In 3 and 4 the maintainer kept what was built for the adults who had
glomerulonephritis as a child, where the design recommended one rule for all. The questions follow as they were put.

## To rule

Each has a recommendation; "yes to all" is an answer.

1. **Who is followed: everyone with a yearly uACR (approach A)?** *Recommended: yes.*

2. **How many people with high blood pressure alone have a yearly uACR?** Per 6,000 adults, over three years:

   | | Tested | A first raised ratio | Kidney disease found |
   |---|---:|---:|---:|
   | Diabetes, everyone tested (as now) | 477 | 132 | 73 |
   | High blood pressure, **0.15** tested, near practice (about 13%) | 169 | 35 | 18 |
   | High blood pressure, everyone tested, by the handbook | 1,152 | 237 | 120 |

   *Recommended: 0.15*, the same people every year. No Australian figure for high blood pressure alone was found. With
   0.15, 79% of first raised ratios are in people with diabetes; in general practice 45% are.

3. **A first raised ratio is repeated at about three months in 0.30 (Li 2025), and otherwise waits for the next yearly
   one?** This would replace 0.55 for the adults who had glomerulonephritis too. *Recommended: yes.* It changes when
   more than whether: 91 are found with 0.30 and 96 with 0.55, as the next yearly test confirms most of the rest.

4. **Is the diagnosis passed over in 0.1 until the next raised ratio, as ruled for a low eGFR?** Practice records about
   a quarter of those who meet the rule, at any stage (ruling 5). *Recommended: 0.1*, as one habit for both tests. The
   adults who had glomerulonephritis are passed over in none now, and would follow the same rule.

5. **How many have it on record when the history starts?** Of 6,000 adults about 90 of those tested usually have a
   raised ratio on their first day. If none has the diagnosis, every case is new. *Recommended: 0.25*, general
   practice's share at any stage (23% of all; 29% with diabetes, at stages 3 to 5), so about 22 known at the start. No
   share for stages 1 and 2 alone was found. The milder the disease the less it is recorded (16% at stage 3a, 33% at
   3b; `adult_onsets_ckd.md`), so 0.25 is more likely too high than too low.

6. **The remote community**, three figures for Aboriginal and Torres Strait Islander adults:
   - with diabetes, 50% raised on one test (Hayes 2025; now about 18%);
   - all adults of an age as many as the survey's national share times 30.5/16.5, remote over national: 16% at 18 to
     34, 36% at 35 to 54 and 50% from 55. A judgement: no figure by remoteness and age together was found. It leaves 3%,
     9% and 27% for those with neither diabetes nor kidney disease;
   - those without diabetes or kidney disease have a uACR in a given year with a chance of 0.25, and 0.31 from 55, the
     rate of health checks. The guideline asks for every year.

   *Recommended: all three.* Of 6,000 such adults about 1,120 would then have kidney disease found by the ratio in three
   years (1,280 with a yearly test for all), before ruling 5. Of them 1,068 have diabetes: 48% of the 2,245 with
   diabetes and no kidney disease, as 81% of their raised ratios are raised again (approach C was set aside for four in
   five). **You have worked in these communities: is one adult in five right, and one in two of those with diabetes?**

**Already ruled, and applied here unless you say otherwise:** kidney disease by KDIGO, "cause not established", with the
conditions to consider; an ACE inhibitor or ARB at its lowest strength for A2 or above if the potassium allows and none
is taken; an NSAID stops; ultrasound and urine microscopy; the handbook's action plan. **The referral by KDIGO** follows
too: above 70, or 30 or more with red cells, or an uncertain cause. Someone with diabetes or high blood pressure has a
cause to consider, so a ratio that stays above 70 sends them. From 30 the plan says "Refer to nephrology if the urine
shows red cells", and theirs shows none (non-goals). The handbook would refer from 30.

## Design

1. **The usual ratio.** `physiology.draw_chemistry` multiplies the median by a factor for diabetes (2.4). High blood
   pressure without diabetes gets one too, by age and sex, fitted so that 13% are raised on one test (note, 1), spread
   over the ages as the survey has it:

   | Factor | 18–44 | 45–64 | 65–74 | 75+ |
   |---|---:|---:|---:|---:|
   | Men | 1.3 | 1.5 | 1.9 | 2.8 |
   | Women | 2.0 | 2.0 | 2.4 | 2.9 |

   It counts only for those who are tested. Refitted when built. The fit is at the survey's cut-offs (2.5 in men, 3.5
   in women), where 15% of men and 11% of women are raised. At the 3.0 that makes the diagnosis 12.8% are: 11% of men
   and 15% of women.
2. **Above 30.** Of usual ratios of 3 or more in people without kidney disease, 0.125 are 30 to 200, evenly on a log
   scale. The share is near Li 2025's 13.2%; the 200 is a judgement. In the sketch 9% of first raised ratios are above
   30 and their median is 4.0 (Li 2025: 13.2% and 6.2), and 66.5% of people with diabetes meet the ratio's goal (survey
   63.2%, cohort now 65.0%).
3. **Who is tested**: a stream of its own per patient. `monitoring.py` adds the uACR to the yearly collection.
4. **The course**: `kidney_albuminuria.followed` starts for anyone tested. Its share of repeats becomes a parameter of
   its own in `[onset.albuminuria]`, no longer the sum of two from `[onset.ckd]`.
5. **Known at the start**: kidney disease dated before the history, stage by the first results. It is added after the
   medicines are drawn, so it moves none. The calibration of kidney disease to an eGFR below 60 must not count it, nor
   may `kidney_cause`, which gives a cause to advanced disease only.
6. **The two cases of #134's comment.** A patient also drawn to cross an eGFR of 60 has one course that reads both
   tests; the first rule met makes the diagnosis. A ratio raised at 16 or 17 counts towards the three months, and the
   diagnosis is made from 18.
7. **The review note** says what is done about a first raised ratio, for everyone: "uACR raised: repeat uACR in 3
   months, CKD if it stays raised" (today's line without the illness of childhood), or nothing where the GP leaves it.
   As today, one review is written, after the latest routine collection (`documents.py`): a first raised ratio earlier
   in the history has no note. `rendering.kdigo_stage` gives G1 and G2 to every patient, no longer only to those who had
   glomerulonephritis.

## What must follow the date

The problem list, notes, letters and scan requests, the action plan's interval, and `cohort.sqlite`'s condition row: all
follow a kidney disease found in the history now. No column changes, so format 10 stands; ReportTriage's check is run
again. `docs/cohort.md`, chapters 3, 5, 9, 10 and 11, and the draft paper's section on kidney disease change with it.

## Steps

- **K1, the city**: rulings 1 to 5, with drawn examples in `out/review/albuminuria_examples.md`.
- **K2, the remote community**: ruling 6, with drawn examples in `out/review/remote_albuminuria_examples.md`.

## Tests first

- The share raised on one test at the survey's cut-offs: high blood pressure alone 13% ± 2, by age and sex in the
  survey's order; the diabetes goals still met; some above 30.
- One raised ratio never makes a diagnosis; two raised ones 89 days apart do not; 90 days do; a normal one between them
  starts the count again.
- The repeat is at 90 to 100 days in 0.30, and in the rest no collection is added.
- The diagnosis is passed over in 0.1, and made at the next raised ratio.
- A ratio raised at 16 or 17 counts towards the 90 days; no diagnosis is made before 18.
- No document has "CKD" in a problem list, or a stage, before the diagnosis; every ratio a note quotes is in the feed.
- Red cells are drawn only for the adults who had glomerulonephritis as a child.
- An adult with no uACR and a child are byte-identical to `main`, except those newly tested.
- A patient whose ratio and eGFR both meet the rule has one diagnosis.
- Kidney disease known at the start leaves the calibrated prevalence and the drawn medicines as they are.
- K2: in a remote community, the shares raised on one test by age and with diabetes, and the share tested in a year.

## Files

| File | Change |
|---|---|
| `cohort/kidney_albuminuria.py` (118 lines) | anyone tested; the share of repeats; the overlooked; both tests in one course |
| `cohort/kidney_onset.py`, `kidney_notes.py` | both tests in one course; red cells only after glomerulonephritis; the passed-over diagnosis's wording |
| `cohort/albuminuria_level.py` (new) | the factor by age and sex, the ratios above 30, who is tested, who is known at the start; K2: the community's factors and chance, and their fit |
| `cohort/simulate.py` (458) | two calls; no other growth |
| `cohort/physiology.py`, `monitoring.py`, `note_plans.py`, `rendering.py` | the factor on the median; the yearly uACR; the plan's line; the stage for everyone |
| `data/cohort.toml`, `data/remote.toml` | `[onset.albuminuria]`, with each source |
| `tests/test_albuminuria_level.py` (new), `tests/test_kidney_albuminuria.py` (449) | the tests above; a new file before one passes 500 lines |

## Draft notes, to judge

Written by hand for this design in the wording of the notes the generator draws now. The one new line is "uACR raised"
in the second note's plan. Both patients are invented.

### A man of 67 with type 2 diabetes: left until the next yearly test

Every uACR (mg/mmol): 14/03/2024: 5.8; 20/03/2025: 7.1

```text
New diagnosis: chronic kidney disease
S: Attends for results. Well. No urinary symptoms.
Results: uACR (mg/mmol) 5.8 on 14/03/2024 and 7.1 on 20/03/2025: raised for 12 months. eGFR 78 on 20/03/2025. Potassium 4.4 mmol/L.
O: BP 138/80, HR 72 regular.
A/P:
 - CKD G2 A2 by KDIGO, cause not established. To consider: type 2 diabetes and hypertension. Diagnosis discussed.
 - Kidney ultrasound and urine M/C/S (?red cells ?casts) requested.
 - Already on perindopril. BP target below 130/80.
 - Avoid NSAIDs.
 - Advised to stay well hydrated and to restrict salt in the diet.
 - Sick day plan explained.
 - Yellow action plan: review with eGFR and uACR every 12 months.
```

### A woman of 71 with high blood pressure: repeated at three months, and normal

Every uACR (mg/mmol): 06/05/2025: 3.9; 11/08/2025: 2.2

```text
Chronic condition management review
S: Attends to review results collected 06/05/2025. Taking medicines as prescribed. No new symptoms reported.
Problems:
 - Hypertension (since 2014)
Medications:
 - amlodipine 5 mg daily
Allergies and adverse reactions:
 - no known allergies
O: BP 142/82, HR 70 regular.
Results: eGFR 74; creatinine 71 umol/L; K 4.3 mmol/L; Na 140 mmol/L; uACR 3.9 mg/mmol
A/P:
 - Hypertension: BP above target; home BP readings requested.
 - uACR raised: repeat uACR in 3 months, CKD if it stays raised.
 - GPMP reviewed (MBS item 732); review in 3 months.
```

The repeat of 2.2 is under 3.0. No kidney disease is recorded, and the next uACR is the yearly one.

## As built: K1 (2026-12-25)

The city, by rulings 1 to 5. Drawn examples: `out/review/albuminuria_examples.md` (12,000 adults, seed 4; the script
beside it takes `<patients> <out.md> [seed]`).

| 12,000 adults, seed 4 | diabetes | high blood pressure alone |
|---|---:|---:|
| Kidney disease known by the ratio when the history begins | 44 | 5 |
| Followed, the ratio never raised | 633 | 246 |
| A first raised ratio, no diagnosis by the end | 148 | 36 |
| Found by the ratio during the history | 129 | 18 |
| of these, after two raised ratios were passed over | 7 | 1 |
| Also drawn to cross an eGFR of 60: one course reads both tests | 90 | 18 |

Of 2,110 people with high blood pressure alone when the history begins, 321 are tested (15%). Of 443 first raised
ratios 119 were repeated (27%; 30% of 433 at seed 9), and of 152 courses that met the rule 13 were passed over (9%;
13% of 142 at seed 9). The figures were counted again after the ruling of call 12, which moved a few patients.

**The session's calls, to judge:**

1. **The factors of high blood pressure were fitted again**, as the design said: men 1.0, 1.4, 1.8 and 2.4, women
   1.7, 1.8, 2.0 and 2.5 (the sketch had 1.3 to 2.8 and 2.0 to 2.9). They are printed by
   `python -m synthetichealthdata.cohort.albuminuria_level`. Out of sample (seed 9, 6,000 adults, everyone tested)
   14.4% of 1,027 are raised on one test, and 9.0% of first raised ratios are above 30 (Li 2025: 13.2%).
2. **Known at the start is dated 3 months to 5 years before the history** (`known_years_before`, a judgement), and its
   stage is KDIGO's of the usual eGFR on the first day, where the design said "by the first results". It moves no
   medicine, as designed: a patient with kidney disease on record for years and a ratio of 5 may take no ACE inhibitor
   or ARB (SHD002276 of the examples).
3. **An adult who had glomerulonephritis as a child is never known at the start** (`[adult.ratio]` of `apsgn.toml`):
   not ruled, kept as built on 2026-12-24.
4. **High blood pressure that begins during the history brings no yearly ratio**, and a patient whose diabetes is
   found during the history is followed from that diagnosis and is never known at the start.
5. **The ACE inhibitor or ARB of type 2 diabetes was fitted again**: `[treatment.type_2_diabetes] acei_arb` from 0.32 to
   0.29 (it was 0.18 while every diagnosis started one: call 12). A diagnosis in the history starts one in some
   people with diabetes, and the target is the share on the last day: 0.518 against 0.52 (`[treatment_targets]`; seeds
   3, 5 and 7, 12,000 adults each). **Everyone with diabetes may have other medicines for the same seed, also those
   with kidney disease on record**, whom nothing else here touches. The research of 2026-12-25
   (`acei_arb_use_in_diabetes.md`) found the target at the low end of what is published (48% to 66%; 69% with
   albuminuria), and that 26% of the cohort's people with diabetes have high blood pressure on record against 61% to
   67% in general practice: issue 148, not changed here.
6. **The calibration of kidney disease's medicines counts an eGFR below 60 only** (`tests/test_treatment.py`), as its
   target does. Kidney disease on record rises by about 200 in 12,000 adults.
7. **A yearly ratio can be late** (issue 146, not built here). The ratio comes with a routine collection, and one is
   due from 11 months after the last. High blood pressure alone is reviewed every 10 to 14 months, so about 3 in 10
   yearly ratios wait for the next review and come two years apart; and a repeat at three months counts as the last
   one, so the next is 15 to 21 months after it. Both are how the routine collections worked before.
8. **One course for both tests** (design, 6): the earliest unanswered first result of either test is answered first;
   the first rule met makes the diagnosis, the eGFR's where both are met on one day. A diagnosis that is passed over
   waits for the next abnormal result of its own test (`shortcut:` in `kidney_onset.py`).
9. **The stage of every kidney disease is KDIGO's** (design, 7): a patient with kidney disease on record whose eGFR is
   60 or more reads "stage G2 A1" in the problem list, where the stage was left out before.
10. **The referral is as built on 2026-12-24** (`[adult.referral]` of `apsgn.toml`, used for everyone): a ratio that
    stays above 70. With diabetes or high blood pressure the cause is never "uncertain", and no urine shows red cells,
    so "Refer to nephrology if the urine shows red cells" (from 30) is never followed by a referral in the city.
11. **Wording.** The review's line is the design's, written only where the GP repeats. A diagnosis that was passed
    over reads: "uACR (mg/mmol) 6.1 on 05/02/2026; 3.0 on 22/01/2024 and 4.3 on 04/02/2025 were not acted on", "S:
    Attends to review results" and "Diagnosis discussed, and the delay explained" (the last as for the eGFR).
12. **The ACE inhibitor or ARB at the diagnosis was ruled again on 2026-12-25**, after the examples. As first built it
    started whatever the blood pressure, as for an eGFR below 60 (2026-12-18). The maintainer: "starting an ACEI or ARB
    regardless of blood pressure is not blanket warranted". The research (`acei_arb_normal_blood_pressure.md`,
    `acei_arb_use_in_diabetes.md`) found the guidelines split, Kidney Health Australia's own algorithm starting none
    below 130/80, no trial of A2 at a normal pressure, and a start within six months to a year in 27% to 45% of those
    with a raised ratio overseas. Ruled: one may start with high blood pressure on record or 130/80 and over at the
    visit, with A3 at a normal pressure too, never with a systolic under 100; and of those who may, 0.4 do at that visit
    (`[onset.ckd]`). Of the 12,000, 248 are diagnosed with a ratio of A2 or above: 91 take one already, had one or have
    one drawn for a later day, 8 have a potassium of 5.0 or more, 62 have a pressure that allows none (3 of them a
    systolic under 100), and of the 87 who may start 29 do (3 with A3). **The calls made in building it:**
    - The rule holds for a diagnosis by the eGFR too, and the 0.4 for A3 as for A2.
    - The 100 holds for everyone, also with high blood pressure on record.
    - A reading counts where either number is at or over 130/80. People without high blood pressure read 122/77 on
      average, and 47% of them are at or over it on a given day (516 of 1,099, seed 9).
    - Where the pressure allows none the note reads "BP 128/73: no ACE inhibitor or ARB for now. BP target below
      130/80." Where one may start and none does, the note says nothing of it.
    - Who starts none at the diagnosis starts none later (the published figures count six months to a year).
    - The note of the diagnosis states the reading the decision was made on. That showed an error in every reading:
      a medicine started at a visit had already lowered that visit's blood pressure (9.1/5.5 mmHg a class). Fixed in
      `visits.blood_pressure` for every visit, so a reading on the day a medicine starts differs from before.

## As built: K2 (2026-12-25, changed 2026-12-26)

The remote community, by ruling 6, for the Aboriginal and Torres Strait Islander adults of a remote practice
(`[rates.albuminuria]` of `data/remote.toml`). Drawn examples: `out/review/remote_albuminuria_examples.md` (12,000
adults of Aurukun, seed 4; the script beside it takes `<patients> <out.md> [seed] [place]`).

| Aboriginal and Torres Strait Islander adults | Aurukun, seed 4 (9,077) | Fitzroy Crossing, seed 9 (6,234) | Ruled |
|---|---:|---:|---:|
| With diabetes and no kidney disease by the eGFR, raised on one test | 53% | 52% | 50% |
| All adults at 18 to 34, raised on one test | 18% | 19% | 16% |
| at 35 to 54 | 36% | 38% | 36% |
| from 55 | 52% | 48% | 50% |
| of these, with neither diabetes nor kidney disease | 4%, 8%, 23% | 5%, 9%, 24% | "3%, 9%, 27%" |
| A ratio in a year without diabetes or kidney disease, under 55 | 25%, 24%, 23% | 27%, 22%, 23% | 25% |
| from 55 | 32%, 26%, 27% | 32%, 27%, 27% | 31% |
| A ratio in a year with diabetes and no kidney disease on record | 52%, 48%, 48% | 54%, 49%, 47% | 54% (nKPI) |
| Found by the ratio in the three years, per 6,000 | 489 | 535 | sketch: 1,120 |
| With diabetes and no kidney disease by the eGFR: found, and known at the start | 13%, 27% | 14%, 26% | sketch: 48%, none |
| A usually raised ratio with diabetes on record: on record the first day, the last | 53%, 80% | 52%, 81% | 0.6 at the start |
| Kidney disease on record, of all these adults: the first day, the last | 20%, 29% | 19%, 29% | see call 9 |

The seed of the fit is 4; the other column is out of sample. **Every figure of ruling 6 was read again at its source**
before it became a parameter (research note, section 5): all agree. The ABS tables were read from the Internet Archive,
as its site was offline, and Hayes 2025 from its abstract only.

**Changed on 2026-12-26**, on the maintainer's reading of the calls below ("Research the rate of kidney disease in
remote adults a bit more and make the figures match accordingly"; of the share known at the start, "please research
actual figures, I'd estimate them much higher"; calls 2, 4 and 8 accepted). As first built everyone with diabetes had
a ratio every year and 0.25 of them were known at the start, so that the practice had kidney disease on record for 15%
of these adults on the first day and 32% on the last: it found most of it within the three years of the history. The
research is section 6 of the research note; calls 5, 9 and 10 are the result.

**The session's calls, to judge:**

1. **Two factors on the median ratio, fitted** (`python -m synthetichealthdata.cohort.albuminuria_level remote`): 1.8
   with diabetes at every age, on top of the 2.4 everyone with diabetes has (Hayes 2025 gives no ages), and 1.0, 1.4
   and 2.2 from 18, 35 and 55 for those with neither diabetes nor kidney disease. Raised is the survey's (2.5 mg/mmol
   in men, 3.5 in women), as for the city's fit. Those with kidney disease by the eGFR, and the adults who had
   glomerulonephritis as a child, count towards "all adults" with the ratio they have.
2. **No factor is below 1** (accepted 2026-12-26). At 18 to 34 the fit asks for 0.8: the cohort's young adults have
   more diabetes than the survey's, as four adults in five are drawn with a chronic condition. With 1.0 about 18% of
   them are raised on one test, not 16%, and 4% of those with neither, where the ruling had 3%.
3. **Whose they are.** Those of `remote.rates`: the Aboriginal and Torres Strait Islander adults, a status not stated
   included (step R2). The other patients of the practice are followed as in a city. High blood pressure alone has the
   community's chance and factor, not the city's 0.15 and its factor by sex.
4. **A chance at each routine collection at which a ratio is due** (accepted 2026-12-26), none having come in the 11
   months before, not in each calendar year. Routine collections are about a year apart, so a year has a little fewer
   than ruled (the table). A year without a ratio does not put off the next, where a yearly ratio does (issue 146).
   Which of them have one is drawn once, at the start (`Course.years`).
5. **Known at the start: 0.6 with diabetes on record and 0.2 of the others** whose ratio is usually raised that day
   (`[rates.albuminuria.known_at_start]`), in place of the city's 0.25 and of 0.25 times the chance of a year. A
   judgement from three figures, each read at its source. Of the Aboriginal adults of the Northern Territory with kidney
   disease, 39% have it coded in a record of NT Health (5,000 of 12,823 estimated by capture-recapture, the same share
   under and over 50: NT Health 2022). Of those a clinician finds to have it on reading the record, 72% have a coded
   diagnosis (Chen 2022, Territory Kidney Care; a sample chosen for kidney disease, not a clinic's patients: call 9).
   And 49.3% of those with kidney disease in Territory Kidney Care have diabetes (CKD Consortium 2025). The two shares
   give the first figure (0.49 × 0.6 + 0.51 × 0.2 = 0.40) and are 0.72 of 0.83 and of 0.28, about the shares with two
   ratios on record after four or five years at the chances of a year. **The other reading is 0.72 for everyone with
   diabetes**, whose record has had ratios for years. Those who had glomerulonephritis as a child keep none, and none is
   known before diabetes is found.
6. **The adults who had glomerulonephritis as a child keep what was ruled for them**: a ratio every year, 0.55
   repeated, none passed over, none known at the start.
7. **Diabetes found during the history brings no ratio before its diagnosis**, as in the city (K1, call 4), though new
   diabetes is common here (3 to 37 a year per 1,000). After it the ratio has the chance of diabetes.
8. **Everything after the first raised ratio is the city's** (accepted 2026-12-26): 0.30 repeated, 0.1 passed over,
   one usual ratio in eight above 30, the ACE inhibitor or ARB at a pressure that allows it, the referral. **An
   uncertain cause refers everyone found who has neither diabetes, high blood pressure nor heart failure** (ruled
   2026-12-24 for the adults who had glomerulonephritis): 124 of the 740 found at seed 4, and 81 for a ratio above
   70. The letter comes from the state's one synthetic renal clinic.
9. **What it adds up to** (researched again on 2026-12-26: the note's section 7). Of these adults 35% have kidney
   disease (a usual eGFR under 60 or a usual ratio of 3 or more), and the practice has it on record for 20% on the first
   day and 29% on the last, where the Territory estimates 26.7% and its records code 10%. Much of that gap is the
   cohort's design, as four adults in five are drawn with a chronic condition: all of it in who has the disease, and in
   what is on record three fifths on the first day and two fifths on the last. As the community's residents
   (`--chronic-share 0`) 26% have it, diabetes is on record for 27% and 31% (28.6% of adults from 20 on the lists of the
   Territory's remote clinics, Hare 2022), and kidney disease for 14% and 21%. The Territory's 10% is a code in NT
   Health's own four collections, over every Aboriginal adult of the Territory, towns included. The shared record of the
   Fitzroy Valley's 22 communities had kidney disease nearly as often as diabetes (2011, Davis 2015: 14% and 17% of
   those over 15, which for kidney disease is 17% and 19% at the residents' ages on the first and the last day), and
   that of a Central Australian community with screening had 29% (Gador-Whyte 2014). The share rises through a history
   because a cohort's adults are all alive on its last day: 24 per 1,000 residents a year, where Fitzroy Valley's record
   gained about 16 per 1,000 aged 15 and over. **What still differs, and stays** (ruled 2026-12-26: "leave both as they
   are for the remote practice"): every usual eGFR under 60 when the history begins is on record (the kidney build, in a
   city too), where general practice has a term for 16% at stage 3a to 65% at stage 5 (Kitsos 2019); and of the
   residents with only a raised ratio 38% have it on record on the first day and 71% on the last (41% and 73% in a
   default cohort), where no remote clinic's figure was found and those from elsewhere are far lower (1% to 19%, in the
   United States and in the national survey). Chen's 72% is of a sample chosen for kidney disease, and its rows by stage
   are the stage a code names. Issue 152 keeps the first, for the whole cohort.
10. **With diabetes a ratio in a year at a chance of 0.54** (`tested_with_diabetes`), not every year: a ratio was
    recorded in 12 months for 53.5% of the regular clients with type 2 diabetes of Remote services and 54.2% of Very
    Remote ones (AIHW nKPI PI18, June 2025), and screening of people with diabetes sat "around 50%" in Territory
    Kidney Care (CKD Consortium 2025). The reviews of diabetes come twice a year, so the chance is one a year: a
    review without a ratio puts off the next for a year. A year has 47% to 54% with one, and 87% have one in three
    years. With kidney disease on record the action plan asks for the ratio, as before.

## How the figures were made

The tables of rulings 2, 3 and 6 and the factors come from a sketch: today's adults (12,000, seed 4), their ratios moved
as described, and three yearly tests played with the generator's test-to-test variation of 0.35. The sketch leaves out
visits, admissions and the medicine started at a diagnosis, does not apply rulings 4 and 5, and counts a medicine taken
on the as-of date for all three years. The built cohort will differ a little; the fit is repeated then. The scripts are
in `out/review/albuminuria_sketch/`, on the maintainer's computer only.
