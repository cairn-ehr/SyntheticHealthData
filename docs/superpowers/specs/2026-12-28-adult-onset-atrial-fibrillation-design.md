# Adult onsets, part 3: atrial fibrillation diagnosed during the history

Status: **step F1 is built** (2026-12-30): "As built: F1", at the end. Approved on 2026-12-29 ("design approved"),
after two rounds of rulings ("Ruled by the maintainer" and "The open points, ruled"): "Design (step F1)" with the
seven calls listed under "Calls made in bringing the design into line". The plan of step F1 makes nine calls of its
own, reviewed by the maintainer the same day; the thirteen made while building are in "As built: F1", and so is what
was ruled on the drawn examples on 2027-01-01, which changes some of the design below:
`docs/superpowers/plans/2026-12-29-adult-onset-atrial-fibrillation-f1.md`. F2 (a hospital finds it) and F3
(paroxysmal, the cardiologist) are not built. Issue 20; the third of the five adult onsets, after type 2 diabetes
(`2026-12-16-adult-onset-diabetes-design.md`) and chronic kidney disease (`2026-12-17-adult-onset-ckd-design.md`).

## Intent

A man of 72 comes for a blood pressure check and his pulse is irregular. The ECG shows atrial fibrillation. A week
later he is on apixaban, and six weeks later his echocardiogram is back. No cohort holds any of this: every patient
with atrial fibrillation has had it for 3 to 25 years (a median of 14), the anticoagulant began on some day in
between, and no note says how it was found.

The maintainer chose the five adult onsets on 2026-12-16, in this order. Atrial fibrillation differs from the two
before it: a blood test does not find it. A pulse and an ECG do, and more often a hospital than a GP.

## What the sources give

The research is in `research_notes/Open issues, November 2026/`: `adult_onsets_atrial_fibrillation.md` (who, and how
it is found; "research" below) and `adult_onsets_atrial_fibrillation_care.md` (the guideline, the PBS, the MBS and
measured Australian practice; "care" below). Both say how each figure was read and what was not found.

| | Figure | From |
|---|---|---|
| New diagnoses a year per 1,000, men / women | 0.83 / 0.32 at 40 to 54; 3.20 / 1.52 at 55 to 64; 8.61 / 5.24 at 65 to 74; 18.0 / 13.7 at 75 to 84; 24.8 / 20.3 at 85 and over | England, general practice records, 2004 to 2018 (Mendonça 2020). **No Australian table by age and sex was found.** It fits ASPREE (men of 70 and over 15.3) and Western Australia's first admissions |
| Newly diagnosed in Australian general practice | 53.7% men, mean age 72.4 | MedicineInsight, 63,212 patients (Bezabhe 2021, abstract) |
| Where it is first found | first in the GP's record 41.9%, in hospital 58.1% (as the reason for the admission 12.9%, during another admission 45.2%, by subtraction) | England 2017 (Wu 2022). An emergency department visit without admission counts with the GP there |
| | hospital 51.8%, emergency department 19.2%, outpatient 29.0% | Alberta (Sandhu 2011, abstract). **No Australian split was found** |
| No symptoms at the diagnosis | 25.4%; these are more often found in an office (43% against 25%) | GARFIELD-AF, 35 countries; its offices are mostly cardiologists' |
| Symptoms, of those who have any | palpitations 51.7%, breathless 41.6%, chest pain 25.9%, tired 18.9%, dizzy 16.0%, fainting 5.3% | GARFIELD-AF |
| Pulse at the diagnosis | mean 90 (SD 27); median 86 (72 to 110) with symptoms, 80 (70 to 95) without | GARFIELD-AF |
| A stroke as the first sign | 1.7% the same day, 3.4% within 30 days | Framingham |
| Tests at a new diagnosis | 12-lead ECG, full blood count, electrolytes and kidney function (with calcium and magnesium), TSH; an echocardiogram "in all patients with newly diagnosed AF". A GP review adds a 24-hour Holter | Australian guideline 2018, still current; Verma and Wong, AJGP 2019 |
| Sent to hospital the same day | hypotension, a rate over 110 or very symptomatic, signs of heart failure, syncope, angina at rest | Verma and Wong, AJGP 2019 |
| An anticoagulant | recommended at a CHA2DS2-VA score of 2 or more, "should be considered" at 1, not recommended at 0; a direct anticoagulant before warfarin; no antiplatelet for stroke prevention | Australian guideline 2018 |
| Started in practice | 64.6% of new patients, at a median of 6 days; 72.2% in 2019; 94% of starts a direct anticoagulant by April 2019 | MedicineInsight (Bezabhe 2021, abstract only) |
| | at a score of 2 or more: 83% and 85% within 3 months (six NSW practices), 82% and 75% on one in eight rural practices; at a score of 0, 25.1% within 60 days | Giskes 2023 and Orchard 2020 (small); Kefale 2023 |
| Dose | 19.4% of apixaban and 20.3% of rivaroxaban starts are below the label's dose | MedicineInsight 2019 (Bezabhe 2022, abstract only) |
| The PBS | a direct anticoagulant: streamlined authority 4269, non-valvular atrial fibrillation and one of prior stroke or TIA, age 75 or over, hypertension, diabetes, heart failure. Metoprolol tartrate, atenolol, diltiazem and verapamil unrestricted; bisoprolol, nebivolol, carvedilol and metoprolol succinate for heart failure only | pbs.gov.au, read 2026-12-28 |
| The ECG | MBS item 11714: a trace and the GP's own clinical note, "does not require a formal report". 89.8% of 463 surveyed GPs record a 12-lead ECG in their own practice | MBS Online; Wong 2020 |
| Rate control | a beta blocker, or diltiazem or verapamil, first; digoxin added (the guideline's text; its table of key recommendations lists digoxin among the first); target under 110 a minute | Australian guideline 2018 |

Not found, among much else (the notes list all): how many new patients get an echocardiogram, a TSH, a cardiologist or
each rate-control drug; a starting dose for atrial fibrillation of metoprolol, diltiazem or digoxin; an irregular
pulse or an ECG that was not acted on.

**What that means for a cohort.** Counted on today's cohort with England's rates (20,000 resident adults, seed 4; the
formula of the diabetes design): 192 of the 518 adults with atrial fibrillation, 37%, were diagnosed within the three
years. In a default cohort of 3,000 patients that is about 35 of 93, averaged over 30,000 patients (type 2 diabetes
about 25, kidney disease about 38). Unlike kidney disease, most of these are new disease, not old disease found late:
one screen finds unknown atrial fibrillation in only 1.1% to 1.5% of Australians of 65 and over.

| On record | Today | With every route built | With the GP's route alone (question 3) |
|---|---|---|---|
| The first day of the history | 100% of those of the last day | 63% | 89% |
| Diagnosed in the history, default cohort | 0 | about 35 | about 10 |

The patients a new diagnosis falls on (the same 518, each weighted by the chance of one): 15% are under 65; a score of
0 in 10%, of 1 in 15%, of 2 or more in 75%; 51% already take a beta blocker for something else; 13% have asthma, 6%
heart failure, 4% take an antiplatelet.

## Goals

- **Some adults are diagnosed during the history**, at the published rate of their age and sex. Who has atrial
  fibrillation on the as-of date does not change; only when it began.
- **The event is in the record**: the visit that finds it, the ECG in the GP's note, the tests and their results, the
  echocardiogram, the stroke risk score, the medicines started on their day, the review.
- **The treatment follows the patient**: an anticoagulant by the score, at the label's dose for the patient's age and
  kidneys; rate control by the pulse; nothing the patient's other conditions forbid.
- **Nothing shows it early**: no irregular pulse, no anticoagulant and no problem-list line before the day of the ECG.

## Non-goals

- **The hospital's routes** (step F2) and **paroxysmal atrial fibrillation, the Holter and the cardiologist** (F3):
  each a design of its own. Until its route is built, a patient who would take it has atrial fibrillation from before
  the history, as today.
- A stroke as the first sign: no patient has a stroke or TIA, so nobody scores for one either (#160).
- Atrial flutter; thyrotoxicosis as the cause (1.2% of new patients tested, Sweden); a valve disease behind it.
- Heart failure first found by this echocardiogram. It is the next onset, with a design of its own.
- A referral to a cardiologist, cardioversion, ablation, flecainide, sotalol, amiodarone: with F3.
- Under-dosing, though one start in five is under-dosed in practice: a reader of results cannot see it.
- A dose that changes: an adult's doses never do yet (#123). So a beta blocker is not raised, nor an anticoagulant
  reduced. *Ruled 2026-12-30*: it is changed for another when the kidneys fall below its limit ("As built: F1").
- The score counted again later: a patient who turns 65 or 75, or gains high blood pressure, after a diagnosis
  without an anticoagulant is not started on one (in practice 65% are, a median of 2 years late).
- Warfarin's first weeks (an INR daily for five days). Warfarin is started only where no direct anticoagulant is
  allowed (question 7), with the INR every 28 days it has today.
- Calcium and magnesium: the cohort measures neither. The ECG as data: it is a line of the note.
- The patients who have it already. Their anticoagulant ignores the score (#160) and many take a beta blocker the PBS
  keeps for heart failure (#161); both are older faults, lodged.
- A second medicine for the rate where one does not slow it enough ("not unusual to require more than one drug
  for rate control", ruled 2026-12-29), and an echocardiogram repeated within 24 months because it is needed
  ("for example, a decompensating heart failure without obvious reason"): the second with heart failure, the next
  onset.
- A patient not started is not reconsidered when their score rises later in the history. Dementia, a stroke, a
  past bleed, alcohol and liver disease do not count in either score or in the share, because no adult of the
  cohort has one on record. Fewer starts in a remote community (the second round's ruling 4) wait for the remote
  step.
- A remote clinic's way of finding it (a nurse's ECG, a call to the doctor, an echocardiogram at a regional centre),
  and the rates of Aboriginal and Torres Strait Islander people, diagnosed about 15 years younger (#162). A remote
  cohort gets the city practice's event, as its record is a city practice's today.

## Anti-goals

- A note, medicine or report that treats the patient as having atrial fibrillation before the diagnosis.
- A note that quotes a result the feed does not hold, or an ECG "report" in the feed: a GP's ECG has none.
- A direct anticoagulant started below its kidney limit or at a dose the label does not give that patient that day,
  or taken with an antiplatelet.
- A change to any patient who is not drawn: their records stay byte-identical for the same seed.

## Approaches

**A. A course of its own, one route at a time (recommended).** As for diabetes and kidney disease: the draw already
taken says who is diagnosed in the history and when, and a new module plays the days of the event. Three steps, each
its own pull request: **F1, the GP finds it** (this design in full); **F2, a hospital finds it** (sent home from the
emergency department, admitted for it, found during another admission, or sent in by the GP that day); **F3,
paroxysmal atrial fibrillation and the cardiologist**. F1 comes first because it needs no new kind of document, and
it builds what the others share: the readers that follow the date, the score, the medicines, the pulse.

**B. Add atrial fibrillation to `may_begin_in_history`.** One line. But the general draw starts a condition's
medicines on a day between the onset and the as-of date, not at the diagnosis, and there is no ECG, test or note: the
date moves and nothing describes the event.

**C. Every route in one build.** The hospital's routes need an adult's emergency department summary (only children
have one), a new reason for admission and a second admission for some patients, with shares that are not published.
Too much to judge on one set of examples.

## Ruled by the maintainer (2026-12-29)

The ten questions under "The questions, as put" below were answered on 2026-12-29. The quotations are the
maintainer's; "my reading" marks what I took from them. What an item here leaves "to rule", "to confirm" or "to
choose" was answered later that day: "The open points, ruled", below.

1. **Not England's rates yet**: "try and find Australia's rates". Found in part. A second search (the research
   note, section 8) reached no Australian table; the maintainer then supplied the one that exists, Briffa 2016:
   first-ever admissions with atrial fibrillation in Western Australia, per 1,000 people a year without it, 1.46
   at 35 to 64, 8.88 at 65 to 74 and 22.08 at 75 to 84 in 2007 to 2010; men 4.79, women 2.92. That is 1.3 to 1.4
   times England's table at each age band (my calculation; the note also corrects my first comparison, which said
   "within about 15%"). It is not by age and sex at once, stops at 84 and counts hospitals only. **To rule:
   England's table times 1.35**, which is Western Australia's level with England's split by sex and its finer
   ages: men / women 0.14 / 0.08 at 18 to 29, 0.41 / 0.14 at 30 to 39, 1.12 / 0.43 at 40 to 54, 4.32 / 2.05 at 55
   to 64, 11.6 / 7.1 at 65 to 74, 24.3 / 18.5 at 75 to 84, 33.5 / 27.4 at 85 and over. The last fits the one
   Australian figure for that age: women in Western Australia's hospital records, about 29 at 85 to 92 and 24
   at 77 to 84 (Abbas 2020, read in full since: the maintainer supplied it; read off its chart).

2. **Accepted for now, with a direction for every diagnosis**: "Eventually we'll need to adapt a more realistic
   distribution for all diagnoses (probability of onset for each year of life, when drawn is when the diagnosis
   starts). Perhaps we should start that already now, since retrofitting will be even more work." The ways to do it
   are under "The age at onset, for every diagnosis" below, **to choose**.

3. **Accepted**: "Not out of line: I do not have exact figures, but sounds realistic from what I see". The GP 0.30,
   the emergency department 0.15, admitted for it 0.15, during another admission 0.40; the GP's route first.

4. **Accepted**: "looks about right".

5. **A coagulation profile is added where an anticoagulant is considered**: "when considering anticoagulation, I
   would usually add a coagulation profile too". **To confirm: the profile is PT, INR, APTT and fibrinogen**
   (Queensland Health's definition, the care note's section 9.5; New South Wales lists PT and APTT before a direct
   anticoagulant), asked for with the liver function, where the score is 1 or more. PT, APTT and fibrinogen are new
   to the feed; no Australian reference interval could be opened (the RCPA Manual refused), so the intervals are
   found when F1 is built, or asked for. **No Holter**: "Holter only needed when considering a rare one off self
   limiting episode, eg after ethanol excess in people who usually do not drink much alcohol". No such
   episode is drawn (paroxysmal atrial fibrillation is step F3), so no patient of F1 has one. The rest of the
   question stands as recommended (my reading: nothing in it was objected to), the echocardiogram for everyone
   included. Whether an anaemia holds the anticoagulant back was not answered; by ruling 6 it counts through the
   bleeding score: a haemoglobin under its interval is one point (HAS-BLED's "predisposition" includes anaemia).

6. **The stroke risk is weighed against the bleeding risk in everybody**: "balance CHA2DS2 risk against HASBLED in
   everybody. Of those, where thromboembolic risk outweighs bleeding risk, much less for < 1: go in line with the
   Australian guidelines". My reading, **to confirm**:
   - **Both scores are counted for every new patient and written in the note** of the visit that decides. HAS-BLED
     from what a record holds: a systolic pressure over 160, a creatinine of 200 or more or dialysis, a haemoglobin
     under its interval, an age over 65, and an antiplatelet or NSAID that will go on. The INR item is 0 at a
     start. A stroke, a past bleed, alcohol and liver disease are 0, because no adult of the cohort has any on
     record (`docs/cohort.md` will say so).
   - **Where the bleeding score outweighs the stroke score, no anticoagulant is started**, and the note says the
     bleeding risk outweighs the benefit. The authors of HAS-BLED state the rule so (Pisters 2010, read in full
     since: the maintainer supplied it): at a CHADS2 of 2 or more, when HAS-BLED exceeds CHADS2; at a CHADS2 of 1,
     when HAS-BLED exceeds 2. In their survey it would have refused 38 of 1,613 anticoagulated patients (2.4%).
     CHADS2 is the older stroke score, never higher than CHA2DS2-VA. **Three forms, to choose**, with the share of
     this cohort's new patients each refuses (`af_pisters.py`, a scratch script): (a) as published, against CHADS2,
     0.8%; (b) HAS-BLED higher than CHA2DS2-VA at a score of 1 or more, as I first put it, 0.2%; (c) the published
     thresholds with CHA2DS2-VA in place of CHADS2, nobody. *Recommended: (b)*, a **judgement**: one stroke score
     in the note, the guideline's, compared as the ruling says; it is stricter than the paper at a score of 1,
     where it refuses at a HAS-BLED of 2. Whichever is chosen, fewer than 1 new patient in 100 is refused on it,
     for want of the items that drive a real score, so the ruling shows mostly as two scores in every note.
   - **Otherwise the guideline, and the shares, now beside what Australian general practice measured** (Bezabhe
     2021, read in full since: the maintainer supplied it; the care note, 9.7). Of 63,212 newly diagnosed in 2009
     to 2019, an anticoagulant was started in 32.0% at low stroke risk, 56.7% at moderate and 69.4% at high
     (CHA2DS2-VASc; the paper does not state its cut-offs); in 64.6% of all, rising from 44.8% in 2009 to 74.9% in
     2018. As put after the ruling: **none at 0; 0.2 at 1 in place of 0.45; 0.85 at 2 or more**. The 0.2 is far
     under measured practice at the middle risk, and none at 0 is under the 32% (which I read mostly as cover for
     a cardioversion; no source says so). **To rule: did "much less for < 1" mean a score of 0** (then the
     guideline stands at 1, "consider", and 0.45 to 0.57 is what practice does) **or a score of 1** (then 0.2
     stands, as the maintainer's judgement against measured practice)?
   - **From 85 fewer start, which the design did not have**: 54.4%, against 72.9% at 65 to 74 and 73.4% at 75 to 84
     (adjusted odds 0.58 against under 65); with dementia 52.8% (adjusted odds 0.55). **To rule: a lower share
     from 85 and with dementia, or 0.85 for all.** Following the paper would give 0.85 x 54.4 / 73.4 = 0.63 from 85
     (my calculation); I propose no figure unasked.
   - **The bleeding category did not change the share started** in those practices: 64.6%, 65.7% and 63.6% at a
     low, medium and high ORBIT score (adjusted for stroke risk and age, a low score raised the odds 1.87 times).
     So a rule that refuses on a score is the maintainer's judgement, not a description of practice.
   - **When**: the median was 6 days, the interquartile range 0 to 212: of those who start, a quarter start on the
     day and a quarter later than seven months. The design starts everyone at the visit for the results, 4 to 8
     days on (question 6); a late start would be a second deciding visit, which is not designed.
   - Measured on today's cohort (`af_bleed.py`, a scratch script; the patients a new diagnosis falls on): HAS-BLED
     is 0 in 17%, 1 in 75%, 2 in 7% and 3 in 1% (the survey behind the score: 26%, 42%, 24%, 6%, and 2% higher),
     for want of a stroke, a past bleed, alcohol and liver disease on record. With 0.2 at a score of 1, 67% of new
     patients start one, where 71% did with 0.45 (74.9% of new patients did in 2018, 72.2% in early 2019).
   - **This departs from the guidelines' wording, on the maintainer's judgement**: Australia's (2018) says bleeding
     scores should not be used to avoid anticoagulation, and Europe's (2024) does not recommend using them to
     decide on a start. Net benefit by score was negative only at a stroke score of 0 (the care note, 9.3).

7. **Accepted**: "OK - initial loading depending on indication". My reading: atrial fibrillation has no loading dose,
   so every start is at the maintenance dose of the question; a loading dose belongs to other indications (venous
   thromboembolism), which no patient of the cohort is treated for. To be checked against each product information
   when F1 is built. The choice of drug (question 7) fits what general practice started in 2018: apixaban 48.2%,
   rivaroxaban 33.3%, dabigatran 9.9%, warfarin 8.6%, and at an eGFR under 30 apixaban 43.5% and warfarin 37.7%
   (Bezabhe 2021, of 6,125 and 239 patients; the care note, 9.7).

8. **Accepted**: "These are usual starting doses already". Metoprolol tartrate 25 mg twice daily, diltiazem
   controlled release 180 mg daily with asthma, digoxin 62.5 micrograms daily added to a beta blocker already taken;
   from a rate of 90.

9. **Accepted as the routine, with an exception**: "Routinely yes - there are special high risk cases where
   antiplatelet needs to continue, with gastric protection eg PPI". The exception is the patient with a recent
   stent or acute coronary syndrome: aspirin for up to a month, clopidogrel with the direct anticoagulant to 12
   months (6 at a high bleeding risk), then the anticoagulant alone, and "In people receiving triple therapy, a
   proton pump inhibitor is recommended" (Australian guideline for acute coronary syndromes, 2025; the care note,
   9.6). No adult of the cohort has a stent or an acute coronary syndrome with a date, so in F1 every antiplatelet
   stops; the exception is built with the first such event, and recorded here so that it is.

10. **Accepted**: "Yes". The review, the yearly kidney function, the pulse of later notes and the example notes.

### The age at onset, for every diagnosis (to choose)

Today an adult's condition begins at a day drawn evenly between the first day of the history and 25 years before
the as-of date (`simulate.py`), whatever the condition and the patient's age; a condition with a course (type 2
diabetes, kidney disease) adds a formula of its own for the chance that it begins in the history. Ruling 2 asks for
a chance of onset for each year of life. Three ways:

**Onset A. A life lived forward.** Every adult starts at 18 with no condition; each year of life has a chance of each
diagnosis, by age and sex, and the year it is drawn is the year of the diagnosis. Who has what then follows from the
rates: prevalence is no longer a parameter. It needs a yearly rate for all sixteen conditions that gives back the
ABS prevalences the cohort is calibrated to, the links between conditions as rates (kidney disease is likelier with
diabetes), and deaths (people with a condition die sooner, so fewer have it than the rates alone add up to). Who
has what changes for every adult of every cohort.

**Onset B. The same rates, read backwards (recommended).** Who has a condition on the as-of date stays as drawn, from
the calibrated prevalence. The age at the diagnosis is drawn from the yearly rates, given that the patient has it by
today's age: the chance it began by age *a* is C(*a*) / C(today's age), where C is the chance of a diagnosis by an
age, added up from the yearly rates. A condition that shortens life has a term for deaths as well: a patient
diagnosed *t* years ago is less often still alive, by a yearly rate of deaths above those of others of that age (none
for most conditions). For one condition that gives the ages A gives, and nobody gains or loses a condition. The
rates are the published ones by age and sex where there are any (atrial fibrillation, type 2 diabetes), else fitted
to the prevalence by age, as `cohort/onset_fit.py` fits the children's. A diagnosis that falls in the history is
played by the condition's course where it has one, and is moved before the history where it has none, as today.
Two steps: **with F1, the function and atrial fibrillation alone**, so nobody without it
changes; **then a step of its own for the other fifteen conditions**, which moves the onset, and with it the day
each medicine began, for every adult with a chronic condition, so the pinned tests and the examples are redrawn
once.

**Onset C. As designed.** The diabetes design's formula for each course, the even draw for everything else. Nothing
to build now; the work of changing over grows with each course added.

Measured for atrial fibrillation (20,000 resident adults, seed 4; `af_curve.py` and `af_wa.py`, scratch scripts): C
gives 192 of the 518 adults a diagnosis within the three years (37%), and 91% to 95% of those aged 55 to 64. B
without a term for deaths gives 116 (22%), which is too few: in Western Australia 42% to 48% of the people living
with a hospital record of atrial fibrillation were first admitted with it in the last three years (an upper bound;
my calculation from Briffa 2016), because 16.6% die within a year of a first admission and 27.1% within three. B
with deaths at 0.05 a year gives 165 (32%), at 0.07 183 (35%), at 0.09 200 (39%). At 0.07 it is 40% at 55 to 64 and
at 65 to 74, 37% at 75 to 84 and 25% from 85: the artefact of question 2 goes, and the count stays near C's, about
33 in a default cohort and 10 by the GP's route. Under B only the shape of the rates matters, not their level, so
ruling 1 then decides little; who has atrial fibrillation, and so #162, is untouched.

Against the ages of 63,212 patients newly diagnosed in Australian general practice (Bezabhe 2021: under 65 23.9%,
65 to 74 27.7%, 75 to 84 30.6%, 85 and over 17.8%; mean 72.4; 53.7% men), measured with `af_bezabhe.py`: the rates
on the cohort's residents without atrial fibrillation give 16.4%, 26.9%, 37.6% and 19.1% (mean 74.9; 55.7% men); B
with deaths at 0.07 gives 12.8%, 29.4%, 45.9% and 11.9% (mean 73.9; 51.0% men). So B's new patients bunch at 75 to
84 and are too few from 85 and under 65. The cause is the prevalence table, which B must follow: one figure from 75
(14.9% of men, 12.2% of women) and one at 45 to 64 (1.0%, 0.5%). Australian women reach 11% by 81 to 86 and 25%
by 89 to 94 (Abbas 2020). Finer prevalence bands would mend it and are not part of this design (#162); the
paper's practices also served a younger population than the cohort's, by how much not measured.

*Recommended: B, its first step with F1, with deaths at 0.07 a year for atrial fibrillation* (a judgement, to rule:
Western Australia's 27.1% dead in three years, less the 5.7% the ABS death rates give those ages, over three
years; atrial fibrillation found by a GP is the healthier half, so it may be high). It is what ruling 2 describes,
for the price of one function; the second step is the retrofit the maintainer wants to keep small, and it stays one
step however many courses come first.

### What the rulings change in the design below

The design under "Design (step F1)" was put on 2026-12-28 and has been brought into line with both rounds: a
coagulation profile among the tests; HAS-BLED beside the stroke score, in the note and in the decision; the shares
as ruled; the day of the diagnosis from the rates read backwards (Onset B); three example notes added (E to G). No
change to the doses, the rate control, the stopped antiplatelet and NSAID or the review.

## The open points, ruled (2026-12-29, second round)

The six points left open above were answered the same day. The quotations are the maintainer's. Where an item above
says "to rule", "to confirm" or "to choose", this section is the answer, and "Design (step F1)" follows it.

1. **The rates are England's table times 1.35**: "yes".

2. **The age at onset is drawn from yearly rates, given that the patient has the condition (Onset B), with deaths
   at 0.07 a year for atrial fibrillation; atrial fibrillation first**: "yes". The other fifteen conditions follow
   in a step of their own.

3. **The coagulation profile is PT, INR, APTT and fibrinogen**: "yes - lab depends. In the hospital settings I work
   in it is usually the Queensland Health affiliated pathology, in private practice more often Symbion or Sullivan
   & Nicolaides". The cohort's laboratories are synthetic networks, so the three new tests need one printed source
   for their intervals (call 1 below).

4. **The bleeding score is weighed, as form (b), and refuses nobody by itself**: "b - but not as a blanket exclusion
   of anticoagulation. More a careful weighing of risks and benefits, taking the patient's risk profile into
   account. In my remote communities, risk of head injury is often very high (e.g. falling off horses) and
   patients then tend to side on opting out of anticoagulation. In more sheltered urban communities patients risk
   assessment is likely different". So both scores are in every deciding note; where HAS-BLED is higher than
   CHA2DS2-VA the note says the bleeding risk was weighed against the benefit, and fewer start (call 2). **In a
   remote community fewer start**, for the reason given. F1 gives a remote cohort the city practice's event
   (non-goals), so this is recorded for the remote step, with the one measured figure: 61.4% started in remote
   practices against 65.0% in major cities (Bezabhe 2021), a smaller gap than the maintainer describes, from few
   remote practices.

5. **"Much less" is at a score of 1**: "score of 1 or less (males), 2 or less for females. The most recent edition
   of the Australian Therapeutic Guidelines states that for males with a score of 1 and females with a score of 2,
   evidence of benefit for anticoagulation is less strong - should be considered but not blanket recommended".
   Those are scores with the point for female sex; without it (CHA2DS2-VA, the cohort's score and the 2018
   guideline's) both are a score of 1. So: none at 0; **0.2 at 1** (as put for "much less"; this design said 0.2
   would stand on this reading; measured practice is 56.7%); 0.85 at 2 or more. Therapeutic Guidelines is the
   maintainer's citation; I could not open it (a subscription).

6. **Fewer start from 85, and fewer still with dementia**: "Fewer - 85+ with dementia falls more into the
   'rationalising anticoagulants in palliative care' cluster where the recommendation is much less strong - also
   because their bleeding risk (fractures, head injuries) is much higher". From 85 the share is lower (call 3). No
   adult of the cohort has dementia on record, so that part is recorded for when one does (measured: 52.8% started,
   adjusted odds 0.55; Bezabhe 2021), as the exception after a stent is (ruling 9).

### Calls made in bringing the design into line (to correct)

Each rests on a figure read in a source; none is drawn from memory. They are the maintainer's to change.

1. **The intervals of the three new tests are Pathology Queensland's for adults, as two Queensland Clinical
   Guidelines print them**: PT 9 to 13 seconds and APTT 25 to 38 seconds (Primary postpartum haemorrhage,
   MN24.1-V13-R29, Table 31); fibrinogen 1.7 to 4.5 g/L (Hypertension and pregnancy, MN26.13-V10-R31, printed there
   for pregnancy at any gestation). The INR keeps the cohort's 0.9 to 1.3 (Queensland prints 0.9 to 1.2). SA
   Pathology prints PT 12 to 16, APTT 24 to 38 and fibrinogen 1.5 to 4.0 for adults (PUB-0816 v5): a PT in seconds
   depends on the reagent. Sullivan Nicolaides' list refused the connection; QML's was not found (the care note,
   9.8).
2. **Where HAS-BLED is higher than CHA2DS2-VA, the odds of starting are multiplied by 0.53.** The one measured
   figure: adjusted odds of starting of 1.87 at a low against a high bleeding category in Australian general
   practice (Bezabhe 2021), turned over. That category is ORBIT's, not HAS-BLED's: a judgement. It makes 0.2 into
   0.12 and 0.85 into 0.75, and touches fewer than 1 new patient in 100.
3. **From 85 the share is 0.63 in place of 0.85**: 54.4% started from 85 against 73.4% at 75 to 84 (Bezabhe 2021),
   so 0.85 x 54.4 / 73.4.
4. **HAS-BLED counts what stays after what can be corrected is corrected** (the 2018 guideline: reversible factors
   "should be identified and corrected"): a systolic pressure over 160, a creatinine of 200 or more or dialysis, a
   haemoglobin under its interval, an age over 65; 1 each. An antiplatelet or a regular NSAID counts nothing,
   because it stops the day an anticoagulant starts (ruling 9), and the INR item is 0 at a start. So the score is
   0 to 4 here, and the note names its items.
5. **The reason the note gives where none is started follows from the record, without a draw**, the first of
   these that applies: HAS-BLED is the higher, so the bleeding risk weighs against it; from 85, the risk of
   bleeding with a fall, weighed with the patient; a score of 1, so the benefit is less certain; otherwise the
   patient prefers not to start. Examples E to G below. Nothing in a record says a patient falls or rides, so the
   note does not.
6. **A patient with heart failure and no beta blocker gets, for the rate, the beta blocker the cohort gives heart
   failure** (bisoprolol, carvedilol, metoprolol succinate or nebivolol, at its lowest strength), not metoprolol
   tartrate: `[prescribing.indicated.heart_failure]` allows no other, and a test holds it. Ruling 8's metoprolol
   tartrate is for everyone else without asthma.
7. **The rate at the ECG is drawn from the quartiles in "What the sources give"**: a median of 86 (72 to 110) with
   symptoms and 80 (70 to 95) without (GARFIELD-AF), as the cohort draws from quartiles elsewhere, and kept at 110
   or under, because a faster rate goes to hospital (F2).

## The questions, as put (2026-12-28)

Each is one statement with what I recommended. Where a share is a judgement it says so. The answers are above.

1. **England's rates stand in for Australia's.** *Recommended: the table above, and below 40 a judgement: men 0.1 a
   year per 1,000 at 18 to 29 and 0.3 at 30 to 39, women 0.06 and 0.1* (German insurance rates, scaled by how far
   they run above England's at 40 to 54). The other choices are Rotterdam (1990s, study ECGs) or the judged table of
   2026-11-28 in `record_gaps.md`, which these replace.

2. **At 55 to 64 nearly everyone with atrial fibrillation is newly diagnosed** (91% to 95%, against 30% to 44% from
   65), because the cohort has one prevalence from 45 to 64 while the rate quadruples at 55 (#162). The same holds
   for the few under 45 from about 30 on, where the prevalence is 0.1%. The number of new diagnoses at those ages is
   right; long-standing patients are too few. *Recommended: accept it for this step*, and split the prevalence bands
   as a step of its own: that changes who has atrial fibrillation, and so many records.

3. **Where it is found, and in what order to build.** No Australian split exists. *Recommended (a judgement from
   England and Alberta): the GP finds it and keeps the patient, 0.30; the emergency department, sent home, 0.15;
   admitted for it 0.15; found during an admission for something else 0.40. Build the GP's route first, then the
   hospital's.* A patient the GP sends in the same day is inside the hospital's two 0.15. So F1 gives about 10
   patients in a default cohort their diagnosis; the other 25 keep an onset before the history until F2. The
   research note judges it otherwise (0.35, 0.25, 0.35, and 0.04 at a stroke); mine keeps England's 12.9% admitted
   for it and Alberta's 29% for the GP. You know the emergency department's share better than these sources: is
   0.15 sent home and 0.15 admitted near what you see?

4. **How the GP finds it, and whom the GP keeps.** *Recommended: 0.4 have no symptoms*, and the pulse is found
   irregular at a visit for something else (a blood pressure check, a script); *0.6 come with palpitations,
   breathlessness on exertion, tiredness or dizziness*, in GARFIELD's proportions. *The ECG is done in the practice
   that day and written in the note*, with the rate; there is no ECG report. The 0.4 is weak: my calculation from
   GARFIELD gives 0.37, its offices are mostly cardiologists', and the research note judges 0.30 of all new patients.
   **The GP keeps a patient who is well with a rate of 110 or under**: a faster rate, signs of heart failure,
   syncope or chest pain go to hospital that day, and belong to F2. Heart failure on record, without signs that day,
   stays. **A patient under 65 with symptoms is referred to a cardiologist for rhythm control** (the guideline
   favours it for the young and symptomatic) *and waits for F3*: about one in eleven of the GP's patients.

5. **The tests.** *Recommended: at the diagnosis a full blood count, EUC and thyroid function, and liver function
   where the score is 1 or more* (the apixaban product information asks for it), each left out if done in the 90 days
   before, as at a new diagnosis of diabetes; *and an echocardiogram for everyone* who has not had one in 24 months
   (Medicare pays one in 24), *its report 2 to 6 weeks later* (a judgement). The guideline says everyone; how many
   get one was not found. *No Holter*, though the AJGP review lists one as routine: the ECG has made the diagnosis.
   *A result outside its interval (a TSH, a haemoglobin, an ALT) is named in the note of the results and repeated in
   6 weeks; it does not hold up the anticoagulant* (a judgement; an eGFR under a limit changes the choice, question
   7). Do you ask for an echocardiogram and a Holter for every new patient, and would an anaemia hold you back?

6. **Who starts an anticoagulant, and when.** *Recommended: none at a score of 0; 0.45 at 1; 0.85 at 2 or more;
   started at the visit for the results, 4 to 8 days after the diagnosis* (at the diagnosis where no test was owed).
   The 0.85 is the top of four small Australian figures (75% to 85%); the 0.45 is a judgement (42.0% of all patients
   at moderate risk had one in 2018); the days are from a median of 6, read in an abstract. In practice a quarter of
   patients at a score of 0 start one too; I read most of that as cover for a cardioversion (no source says so),
   which comes with F3. On the scores of the patients this falls on, 71% start one; 72.2% of new patients did in
   2019. Three in four of those at a score of 1 have no risk factor the PBS lists (65 to 74 alone, or coronary
   disease alone), so theirs is a private script: should fewer of them start? Where none starts, the note says
   "discussed, not started" at 1 and that the patient declined at 2 or more (a judgement: the published reasons are
   the GP's weighing of risk, refusal, age, dementia, frailty and falls, without shares), and an antiplatelet goes on.

7. **Which one, at what dose.** *Recommended: the cohort's own PBS shares of the three direct anticoagulants
   (apixaban 0.63, rivaroxaban 0.32, dabigatran 0.05, from the supply of 2025 to 2026); warfarin only where the eGFR
   allows none of them. At the label's dose, not the lowest strength*: apixaban 5 mg twice daily, rivaroxaban 20 mg
   daily, dabigatran 150 mg twice daily; the lower dose only by rule: apixaban 2.5 mg at 80 or over with a
   creatinine of 133 or more (the cohort records no weight for an adult); rivaroxaban 15 mg at an eGFR of 30 to 49;
   dabigatran 110 mg from 75 or at an eGFR of 30 to 50. *No rivaroxaban below 30 at a start*: the 2018 guideline
   forbids it there, Australian Prescriber 2025 allows it to 15 (the cohort's limit), and no source read gives a
   dose. Rivaroxaban's doses are from the guideline; its product information was not opened. The limit is judged on
   the day of the start. This is the exception to "start low" (2026-12-18): the lowest strength of each is its
   reduced dose, which under-treats. The PBS item is recorded where the patient meets the restriction (hypertension,
   diabetes, heart failure or 75 and over), and left off where they do not.

8. **Rate control.** *Recommended: started at the diagnosis when the rate is 90 or more. For a patient on no beta
   blocker: metoprolol tartrate 25 mg twice daily (half a 50 mg tablet); with asthma, diltiazem controlled release
   180 mg daily (its lowest such strength; new to the cohort). For a patient who takes a beta blocker already (half
   of them do, for something else), or has asthma with heart failure: digoxin 62.5 micrograms daily added.* Below
   90, none: the guideline's target is under 110. The guideline's text has digoxin as an addition and its table as a
   first choice. The 90 and all three doses are judgements: no source that could be opened gives a starting dose for
   atrial fibrillation. What do you start, and at what dose?

9. **An antiplatelet stops the day the anticoagulant starts** (the cohort's rule already, from the guideline: none
   with it in stable coronary disease). **A regular NSAID stops that day too**, which is new; the pain review that
   follows a stopped NSAID is ruled (2026-12-18). *Recommended.*

10. **After the diagnosis.** *Recommended: a review when the echocardiogram is back, or at 4 to 6 weeks where none
    was asked for (rate, how the medicines are tolerated, the report quoted), then the reviews the patient has anyway;
    kidney function yearly on a direct anticoagulant, twice a year at an eGFR of 30 to 50* (the guideline). The pulse
    in every later note is irregular, near the rate of the diagnosis, and about 15 a minute lower once rate control
    has begun (a judgement). And **do the example notes below read as a GP's?**

### Example notes

Written by hand for this design, not drawn; the section names are those of today's notes. What is fixed is the order
and the facts. The wording is yours to change.

**A. No symptoms, found at a blood pressure check** (72, high blood pressure; score 2)

> S: Attends for a blood pressure check. No palpitations, breathlessness, chest pain or dizziness.
>
> O: BP 142/86. Pulse 84, irregularly irregular. Chest clear, no ankle oedema.
> ECG (in practice): atrial fibrillation, ventricular rate 84, no acute ST changes.
>
> A/P:
> - New atrial fibrillation, well, rate under 90: no medicine for the rate.
> - CHA2DS2-VA 2 (age 65 to 74, hypertension): an anticoagulant is recommended. Discussed; to decide with the
>   results.
> - FBC, EUC, TFT, LFT and coagulation profile requested. Echocardiogram requested.
> - Review with results in one week; to attend at once with chest pain, breathlessness or a faint.

**B. The results, a week later**

> S: Attends for results. Remains well.
>
> Results: haemoglobin 139 g/L, creatinine 88 umol/L (eGFR 74), TSH 1.9 mIU/L, ALT 24 U/L, PT 11 s, INR 1.0,
> APTT 31 s, fibrinogen 3.1 g/L.
>
> O: BP 138/84. Pulse 80, irregularly irregular.
>
> A/P:
> - Atrial fibrillation, CHA2DS2-VA 2 (age 65 to 74, hypertension), HAS-BLED 1 (age over 65): start apixaban 5 mg
>   twice daily. Bleeding advice given.
> - Echocardiogram booked. Review when it is back.

**C. Symptoms, asthma, a score of 1** (68, asthma)

> S: Three weeks of palpitations and tiredness. No chest pain, no faint.
>
> O: BP 128/78. Pulse 104, irregularly irregular. Chest clear, no ankle oedema.
> ECG (in practice): atrial fibrillation, ventricular rate 104, no acute ST changes.
>
> A/P:
> - New atrial fibrillation with symptoms.
> - Start diltiazem controlled release 180 mg daily for the rate (asthma: no beta blocker).
> - CHA2DS2-VA 1 (age 65 to 74): an anticoagulant may be considered; the benefit is less certain at this score.
>   Discussed; to decide with the results.
> - FBC, EUC, TFT, LFT and coagulation profile requested. Echocardiogram requested.
> - Review with results in one week.

**D. The review with the echocardiogram**

> S: Palpitations have settled. Tolerating diltiazem.
>
> Results: echocardiogram of 14 May 2025: left ventricular ejection fraction 60%, left atrium mildly dilated, no
> significant valve disease.
>
> O: BP 126/76. Pulse 88, irregularly irregular.
>
> A/P:
> - Atrial fibrillation, rate controlled. Continue diltiazem.
> - Alcohol and exercise discussed.

**E. The results for C: none started at a score of 1** (added with the second round; four in five at this score)

> A/P:
> - Atrial fibrillation, CHA2DS2-VA 1 (age 65 to 74), HAS-BLED 1 (age over 65): the benefit of an anticoagulant is
>   less certain at this score. Risks and benefit discussed; not started.
> - Echocardiogram booked. Review when it is back.

**F. None started from 85** (88, high blood pressure; score 3)

> A/P:
> - Atrial fibrillation, CHA2DS2-VA 3 (age 75 or over, hypertension), HAS-BLED 1 (age over 65): an anticoagulant is
>   recommended on the score. The risk of bleeding with a fall was weighed with the patient; not started.

**G. The bleeding score higher than the stroke score** (68; haemoglobin 108 g/L)

> A/P:
> - Atrial fibrillation, CHA2DS2-VA 1 (age 65 to 74), HAS-BLED 2 (age over 65, haemoglobin 108 g/L): the bleeding
>   risk weighs against an anticoagulant at this score; not started.

## Design (step F1)

### Who, and when (`cohort/onset_age.py`, new; `simulate.py`; `[onset.atrial_fibrillation]` in `cohort.toml`)

Who has atrial fibrillation stays as drawn. The age at which it began is drawn from the yearly rates, given that the
patient has it today (Onset B). Each year of life *a*, from 18 to today's age, has the weight

    rate(sex, a) x exp(-(the rates of the years before a, added up)) x exp(-excess deaths x (today's age - a))

and the onset falls in a year in proportion to its weight, evenly within the year. `onset_age.py` holds this as pure
functions of a rate table, a yearly rate of excess deaths, the sex and the age, written for any condition; only
atrial fibrillation calls it in F1. The table is England's times 1.35, per 1,000 a year: `ages` [18, 30, 40, 55, 65,
75, 85], `male` [0.14, 0.41, 1.12, 4.32, 11.6, 24.3, 33.5], `female` [0.08, 0.14, 0.43, 2.05, 7.1, 18.5, 27.4]; with
`excess_deaths = 0.07`, `gp_share = 0.30` and the course's values. The curve is cut at 25 years before the as-of
date, the limit of today's draw, so that nothing that relies on that limit changes (my call).

The draw already taken for the onset (`place` in `draw_patient`) is read off the curve, so no draw is added and nobody
without atrial fibrillation moves. With *p* the curve's share inside the history: a `place` below *p* x `gp_share` is
a diagnosis by the GP in the history, on the day the curve gives for `place` / (*p* x `gp_share`) of its part inside
the history; any other `place` is an onset before the history, read the same way off the curve's part before it. (An
onset inside the history that a hospital finds is F2's; until then it is placed before the history. Where the curve
has no part before the history, as for a patient of 18 to 20, such an onset keeps the day today's draw gives it.)
Every adult with atrial fibrillation so gets another day of onset, and with it other days for the medicines drawn for
it; nobody else changes. The patient keeps atrial fibrillation in `has`, so heart failure, drawn twice as often with
it, is drawn as before. A remote practice's `[rates.onset]` is not merged for it (non-goals). A patient under 65 drawn
with symptoms keeps an onset before the history (ruling 4), and a patient is not drawn for both this and a glomerular
disease (rare; the builder orders the two as diabetes does).

`simulate.py` has 495 lines. The branch and the call go in the new module behind one function each; if they do not
fit, the file is split first by a verbatim move, in a commit of its own.

### The course (`cohort/fibrillation_course.py`, new; `Baseline.fibrillation`)

`draw` takes every draw of the patient's event from a stream of its own (`"fibrillation onset"`): symptoms, the rate
at the ECG (110 or under), the anticoagulant's share and drug, the days. `played` is a pure function from the record,
the draw and the end of the history to the days of the event, on a stream `"fibrillation course"`:

1. **The diagnosis**: a GP visit of its own on the drawn day. With symptoms the reason is the leading symptom;
   without, a visit for something else. The condition row's `onset` is this day. The score is read off the record on
   this day (`score(record, day)`: heart failure 1, hypertension 1, diabetes 1, coronary disease 1, age 65 to 74 1,
   75 or over 2) and written in the note with its items. Rate control starts here (ruling 8, calls 6 and 7).
2. **The tests**: one collection requested at that visit (ruling 5), of the tests not done in the 90 days before:
   a full blood count, EUC and thyroid function, and at a score of 1 or more liver function and a coagulation
   profile. The profile is a new panel of PT, INR, APTT and fibrinogen; PT, APTT and fibrinogen are new analytes
   (call 1), drawn as the cohort draws any analyte no condition moves, and their codes are looked up as the other
   analytes' were, not written from memory.
3. **The echocardiogram**, 14 to 42 days later, from the heart clinic already registered. `scans.echocardiogram` is
   a heart failure report throughout (its indication, left ventricle, valves and conclusion), so this is a second
   form of it for atrial fibrillation without heart failure: a normal left ventricle (an ejection fraction drawn at
   55% to 65%), a left atrium mildly or moderately dilated, no significant valve disease. Its wording is judged on
   the drawn examples. A patient with heart failure has the report they have today. *Ruled 2027-01-01*: everyone has
   one, however recent the last, and it looks for an atrial thrombus.
4. **The results visit**, 4 to 8 days after the diagnosis: the note quotes the results as printed and names any
   outside its interval, and decides. A test of this collection outside its interval is asked for again 6 weeks later,
   alone, and does not hold up the decision (question 5, accepted; *ruled 2027-01-01*: only a clear abnormality). Both scores are counted here and written with
   their items: the stroke score again, and HAS-BLED (`bleeding_score(record, day)`, call 4) from the results this
   note quotes, or the last on record where none was owed, and from the last blood pressure recorded up to this day,
   which is the one this note prints if it prints one. An anticoagulant is started with the chance: none at a score of
   0; 0.2 at 1; 0.85 at 2 or more, 0.63 from 85 (call 3); and where HAS-BLED is higher than the score, those odds
   times 0.53 (call 2). Where one starts, an antiplatelet and an NSAID stop (ruling 9). Where none starts, the note
   gives the reason (call 5) and an antiplatelet goes on. Where no test was owed there is no such visit, and the
   decision is made at the diagnosis.
5. **The review**, within two weeks of the echocardiogram's report, or 4 to 6 weeks after the diagnosis without one.
6. **Kidney function afterwards** (ruling 10): about yearly on a direct anticoagulant, and about every 6 months where
   the eGFR at the start was 30 to 50 (worded so on 2027-01-01; it was "at least yearly"). The builder shortens that patient's monitoring interval; nothing else is
   added.

A step past the end of the history is left out, with everything after it: a patient diagnosed in the last week has
the note, the request and no anticoagulant yet.

The course is played after `kidney_onset.beside`. It reads the record and adds to it; its collections do not move a
result the other courses read, and a test holds that. One medicine does: a regular NSAID that stops lowers every later
creatinine (`[effects.creatinine_relative]`). Where that patient's kidney disease is also found in the history, the
kidney course is played again after this one, as `kidney_onset.beside` does after diabetes. The patient is `stepped`
in `monitoring._episodes`, so each collection is measured from a stream of its own day and panel: without that, a new
medicine with tests would move every result the patient has. A patient whose diabetes or kidney disease is also found
in the history has all the courses.

### The medicines

For a drawn patient atrial fibrillation is taken out of the general draw (`unfound` in `draw_patient`), as diabetes
is, so that no anticoagulant, beta blocker or digoxin is drawn for it on an arbitrary day. The course starts its
medicines through `advice._started_on_advice`. Its anticoagulant is not dosed by `_dosed(..., lowest=True)` but by a
rule of its own (`label_dose`, a pure function of the drug, the age, the creatinine and the eGFR on that day: the
result the deciding note quotes). *Ruled 2026-12-30*: the eGFR of the end of the history, which every other medicine
started in a history must allow, has no say; the drug is changed when a result falls below its limit. A patient who
takes a beta blocker for another condition keeps it and gets no second one. The medicine list shows metoprolol as its
50 mg tablet with the direction "half a tablet twice daily". Diltiazem is new: its class, UNII and dosing go in
`cohort.toml`, and its PBS items in `cohort_calibration.toml`, which is made from supply data; how they get there is
the builder's to find.

The treatment targets (`[treatment_targets.atrial_fibrillation]`: an anticoagulant 0.60, a beta blocker 0.50, digoxin
0.10 on the last day) are held by tests. One patient with atrial fibrillation in nine is treated by this course, at
about 0.71, so the anticoagulant's share rises by about a point. It is measured after the build and reported, not
refitted without a ruling. (The 0.71 was the first design's; with 0.2 at a score of 1 and 0.63 from 85 it is
nearer two in three.)

### What must follow the date

| Where | Today | Change |
|---|---|---|
| `notes.py`, the yearly review's pulse | "irregularly irregular" if the patient has it at all (`record.has`) | from the diagnosis (`active_on`) |
| `scans.echocardiogram`: rhythm, left atrium, diastolic function | the same | the same; a heart failure echocardiogram before the diagnosis is in sinus rhythm |
| The pulse rate in `notes.py`, `onset_notes.py` and `kidney_notes.py` | 72 (SD 9) for everyone | for a drawn patient, from the course from the diagnosis on (ruling 10); the draw is still taken, so nothing after it moves |
| `medicines._medicines` | atrial fibrillation's medicines from any day after the onset | none for a drawn patient; the course starts them |
| `admissions._not_before_diagnosis` | runs before a course adds the row | a test holds that nothing of the course predates the diagnosis |
| The anticoagulant and antiplatelet rule | acts only when both are drawn together | the course stops the antiplatelet |
| Problem list, database, exports, the INR collections | already follow the date or the medicine | none; tests hold them |

### Tests, first

- `onset_age`: the weights on hand-made tables (one rate, no deaths: the textbook curve; deaths shift the onset
  later); the ages drawn for many patients follow the weights; nobody's onset is more than 25 years back, or
  earlier than today's draw allows.
- The share of patients with atrial fibrillation who are diagnosed in the history is the curve's share inside the
  history times the GP's share, and under 65 times the share without symptoms as well (0.4), within 3 standard
  errors, by age band.
- Nobody has an irregular pulse, an anticoagulant started for it or a problem-list line before the diagnosis.
- Every result a note quotes is in the feed as printed; the echocardiogram the review quotes is in the feed.
- `score` and `bleeding_score` on hand-made records; nobody at 0 starts an anticoagulant; the shares at 1, at 2 or
  more and from 85 are the parameters', and lower where the bleeding score is the higher. Every deciding note names
  both scores and their items, and where none starts, the reason call 5 gives.
- The coagulation profile is requested at a score of 1 or more and at no other; its four results are in the feed as
  the note quotes them.
- `label_dose`: every row of the rule; no direct anticoagulant started below its kidney limit; warfarin only then.
- Nobody takes an antiplatelet with the anticoagulant from the day it starts; nobody with asthma starts a beta
  blocker; nobody gets a second beta blocker; nobody with a rate under 90 starts a medicine for it.
- A PBS item only where the restriction is met.
- An event cut by the as-of date leaves what came before it and nothing after.
- Every patient without atrial fibrillation is byte-identical to `main`. Every patient with it has another day of
  onset; the pinned 120 adults who have it are named, and their pins are redrawn once.

### Files

New: `cohort/onset_age.py`, `cohort/fibrillation_course.py`, `cohort/fibrillation_notes.py` (notes `-NOTE-AFn`) and
their tests. Touched: `simulate.py` (a branch and a call), `analytes.py` and `panels.py` (three analytes and the
profile; `analytes.py` has 479 lines), `monitoring.py` (the course's collection, `stepped`), `notes.py`,
`onset_notes.py`, `kidney_notes.py` and `scans.py` (the date, the pulse, the second form of the report),
`cohort.toml`, `cohort_calibration.toml`. No column changes: the database format stays 11. The feed gains no new kind
of report, but it gains reports for these patients, so ReportTriage's check is run before the merge. The same seed
gives another record to the drawn patients only.

## After this step

- **F2, a hospital finds it**: needs an adult's emergency department summary, admission for atrial fibrillation as a
  reason, a second diagnosis on the summary of another admission, and the GP's visit that files what the hospital
  started. A patient sent home without an indicated anticoagulant is the case a reader of summaries most needs to
  catch. (*Corrected 2027-01-01*: this said Hobart found 43% of them; that study left out newly found atrial
  fibrillation. The research is in `adult_onsets_atrial_fibrillation_hospital.md`.)
- **F3, paroxysmal atrial fibrillation and the cardiologist**: a normal ECG at the visit, a Holter report (a new kind
  of report in the feed), the referral and the letter, flecainide or sotalol, a cardioversion.
- Then heart failure and ischaemic heart disease, each with a design of its own.

## As built: F1

Built on 2026-12-29 and 30 by `docs/superpowers/plans/2026-12-29-adult-onset-atrial-fibrillation-f1.md`. Measured on
resident adults (`chronic_share` and `child_share` 0) with `out/review/adult_af_onset_measure.py`: 20,000 of seed 4,
the cohort the design was measured on, and 100,000 of seeds 4 to 8. Three figures come from scripts of their own, not
from that one: the shares of `main`, the 27.3 beta blockers expected and the days between kidney tests. Nothing was
fitted again.

| | Seed 4 | Seeds 4 to 8 | Designed or published |
|---|---|---|---|
| With atrial fibrillation on the last day | 518 | 2,623 | 518, seed 4 |
| The curve's share within the three years, by every route | 183 (35%) | 932 (36%) | 183 (35%), seed 4 |
| **Found by the GP in the history** | **41 (7.9%)** | **237 (9.0%)** | about a tenth |
| Expected of the GP: 0.30 of the curve's share, less those under 65 with symptoms | 50 | 255 | |
| Under 65; 65 to 74; 75 to 84; 85 and over | 5%, 44%, 41%, 10% | 8%, 41%, 41%, 11% | 24%, 28%, 31%, 18% in general practice (Bezabhe 2021); 13%, 29%, 46%, 12% by this design's Onset B |
| Mean age; men | 74.0; 59% | 73.8; 54% | 72.4; 53.7% (Bezabhe 2021) |
| No symptoms | 19 of 41 | 102 of 237 (43%) | 0.4, before those under 65 with symptoms are left out |
| Rate at the ECG, quartiles; 90 or more | 67, 78, 88; 8 | 68, 78, 91; 62 (26%) | |
| Started at a score of 0 | 0 of 2 | 0 of 16 | none |
| Started at 1 | 0 of 5 | 7 of 43 (16%) | 0.2 |
| Started at 2 or more, under 85 | 25 of 30 (83%) | 126 of 150 (84%) | 0.85 |
| Started at 2 or more, from 85 | 4 of 4 | 19 of 25 (76%) | 0.63 |
| Started, of all decided | 29 of 41 (71%) | 152 of 234 (65%) | nearer two in three |
| HAS-BLED higher than the stroke score | 1 of 41 | 4 of 234 | fewer than 1 in 100 |
| Days to the decision, median (quartiles) | 6 (5 to 7) | 6 (5 to 7) | 4 to 8; median 6 (Bezabhe 2021) |
| Apixaban 5 mg; 2.5 mg | 20; 1 | 98; 1 | |
| Rivaroxaban 20 mg; 15 mg | 5; 2 | 41; 5 | |
| Dabigatran 150 mg; 110 mg | none | 1; 1 | |
| Warfarin | 1 | 5 | only where the kidneys allow no other |
| A medicine for the rate | 8: metoprolol tartrate 5, digoxin 2, diltiazem 1 | 62: metoprolol tartrate 44, digoxin 10, diltiazem 7, nebivolol 1 | |
| Already on a beta blocker | 3 of 41 | 20 of 237 (8%) | 51%: see below |
| A test repeated at six weeks (since 2027-01-01) | 5 of 41 | 40 of 237 (17%); it was 95 | |
| Stopped at the start: antiplatelet; NSAID, each with its pain management review | 4; 0 | 14; 5 | |

The shares on the last day among everyone with atrial fibrillation, beside `[treatment_targets.atrial_fibrillation]`;
in brackets `main` before this step, at the same seeds:

| | Target | Seed 4 | Seeds 4 to 8 | Those the GP found (237) |
|---|---|---|---|---|
| Anticoagulant | 0.60 | 59.1% (58.3%) | 60.0% (59.9%) | 64.1% |
| Beta blocker | 0.50 | 48.6% (50.2%) | 47.2% (48.6%) | 29.5% |
| Digoxin | 0.10 | 10.4% (10.4%) | 10.1% (10.8%) | 4.2% |

In a default cohort (30,000 patients, children among them, seed 4) the GP finds it in 80 of the 932 adults who have
it: about 8 in 3,000 patients, where the design expected about 10 (seeds 5 to 8: 344 in 120,000, so 8.6 in 3,000). The
examples are taken from another 100,000 adults, of the default chronic share (seeds 4 to 8), of whom it finds it in
355. For those whose atrial fibrillation began before the history, the median time since then is 7.5 years (seeds 4 to
8); drawn evenly it was 14.

**Where a figure is not the design's:**

- **Already on a beta blocker, 8% and not 51%.** The design's count took in the beta blockers drawn for the atrial
  fibrillation itself, which such a patient does not yet have. The 27 of the 237 who take one of their own on the last
  day are what others of 65 and over with the same conditions take (27.3 expected). So digoxin beside a beta blocker
  is rarer, and metoprolol tartrate commoner, than the design's words suggest.
- **The ages** bunch at 65 to 84, with too few from 85 and under 65. The design says why (one prevalence from 75 and
  one from 45 to 64, #162); leaving out those under 65 with symptoms takes a few more.
- **From 85, 19 of 25 started** where 0.63 gives 16. Among the 355 it is 25 of 36, where 0.63 gives 23: chance.
- **HAS-BLED is the higher in 4 of 234 (1.7%)**, and in 6 of 352 among the examples' patients, where the design has
  fewer than 1 in 100.

**Put right after the final review** (2026-12-30): "under 65" is the age on the day of the diagnosis. The code had
counted it from today's age, so that a patient of 64 with symptoms and 65 to 67 today was still found (10 of the
examples' 100,000 adults, who now have an onset before the history). And where an anticoagulant starts against a
HAS-BLED higher than CHA2DS2-VA the note says "The bleeding risk was weighed against the benefit.", as ruled ("The
open points, ruled", 4): 3 of the 355.

**Ruled while it was built** (2026-12-30):

- "a patient's history must match chronology. If a beta blocke is introduced for rate control at an earlier time, it
  may be changed to a different one (e.g. with more emphasis on heart failure rather than rate control), but not a
  second one added. The future must not inform the past - it must be the other way around." So the course's medicine
  for the rate stops on the day the record's own medicine of the class starts, with the reason "changed to <drug>", or
  "dose changed" where the drug is the same and the strength or the directions differ; an identical prescription runs
  on (`kidney_diagnosis.with_started`). It is rare: 2 changed and none with another dose among the 237.
- "Yes, accept the PBS DAte of supply terms and download as required": the terms of the PBS supply data, for
  diltiazem. The release of 2025-26 was fetched and only the medicines were computed again (the ABS sources were not
  fetched). All 33 tables of medicines came out as they were and one was added; the date at the head of the
  calibration file is unchanged.
- **The two questions put with the pull request and the first six of the examples' 25**, answered the same day and
  built (chapter 10 of the user guide has the words):
  - The anticoagulant goes by the kidneys of its day alone. At the first result below the drug's limit in
    `[prescribing.min_egfr]` the GP changes it, on the first free day after the report, for one that `label_dose`
    allows then, or for warfarin (`fibrillation_course.barred`, `_changed`), with a note of its own. A result that a
    stay in hospital still moves (`rendering.unsettled`) changes nothing. It is rare: 1 of the 152 who start one among
    the 237, and 2 of the 233 among the examples' 355, all from apixaban to warfarin.
  - Paracetamol starts at the pain management review whatever the record starts later, also in the kidney course. The
    later one takes over that day or is the same one running on (`kidney_diagnosis.with_started`).
  - No fibrinogen is below 1.0 g/L.
  - The review repeats the conclusion of the echocardiogram and acts on it (a cardiologist is asked for in 6 of the
    237 and 8 of the 355).
  - The yearly review and a course's note of the same day are one note, in every course (`one_consultation.py`).

**Ruled on the drawn examples on 2027-01-01, and built** (questions 7 to 25; chapter 10 of the user guide has the
words). The figures are of the examples' 355 patients:

- **Warfarin's first weeks** follow CARPA's schedule: the INR is tested daily for five days, twice weekly until stable,
  weekly for four weeks, then monthly (`[monitoring] warfarin_start_days`). It climbs evenly from the patient's own
  to its level over 14 days (`physiology.warfarin_since`). The strength of the tablet stays. This holds for everyone
  who begins warfarin in the history, so 3 of 8,000 adults (seed 4) without this course have other collections.
- **Only clear abnormalities are repeated** (`repeats.py`): a result further beyond its limit than 1.65 times the
  variation within one healthy person. Three exceptions: in known kidney disease the creatinine, urea and eGFR are
  left to the routine tests (a potassium or sodium past the margin is still repeated); without it every eGFR below 60
  is repeated; a short APTT and a low PT, INR, creatinine or urea never are. 54 have a test repeated, where 138 had.
  The note says what is done about each result: "to be repeated in six weeks", "Minor, not repeated", "Known kidney
  disease, followed with the routine tests".
- **Every new atrial fibrillation has an echocardiogram**, however recent the last one (18 had one in the 24 months
  before): "new onset of AF is a good reason for repeating". It looks for an atrial thrombus. The routine one of heart
  failure is left out within 24 months after it, and one that falls between the diagnosis and the course's own takes
  its place. This changes call 6 below.
- **No medicine for the rate** reads "no rate control required at this stage", or "no further rate control medication
  required at this stage" for a patient who takes one, which the note names.
- **Diltiazem** is "CR 180 mg" in the notes and on the medicine list.
- **Accepted as built**: the days between kidney tests, "rate controlled" under 110, the 14 days before the review,
  the share already on a beta blocker, nobody diagnosed under 18, "changed to" and "dose changed" without a note, and
  the other words of questions 21 to 25. Call 13 and the words of calls 8 and 10 are ruled with them.

The calls made in building these, to judge:

23. **The sentence on the thrombus**: "No atrial thrombus is seen; transthoracic images do not exclude one in the left
    atrial appendage." No adult has a thrombus there.
24. **The words where nothing is repeated**: "Outside the interval on 05/07/2024, minor, not repeated: APTT 23 s
    (low)."
25. **Stable after two weeks**: the twice-weekly tests always last two weeks, as the model's INR is in the range by
    then; nobody's takes longer. The even climb over 14 days is illustrative.
26. **What an earlier echocardiogram found is in the new one too**: the same left ventricle, valves, planted finding
    and conclusion; the rhythm, the diastolic function and the left atrium are the day's own. A stenosis would
    otherwise have vanished within weeks.

**The nine calls of the plan**, of which 6 and 7 are ruled, to judge on the drawn examples
(`out/review/adult_af_onset_examples.md`):

1. A year of life is a year before today: `age - k` lies k to k+1 years before the as-of date.
2. A patient under 65 drawn with symptoms has the onset read off the curve's part before the history, at the same
   quantile.
3. The blood is collected 1 to 3 days after the diagnosis; the results visit is 4 to 8 days after it, and not before
   the day after the report.
4. PT is the INR as printed times 11 seconds; APTT and fibrinogen vary around the middle of the interval, with a
   quarter of its width as the standard deviation. Illustrative.
5. The pulse of a later note is the ECG's rate, 15 lower from 14 days after a medicine for the rate starts, plus the
   distance of the usual draw from 72. *Ruled 2027-01-02*: a treated pulse can be over 110; until then it was a third
   of that distance, and no treated pulse was after the first two weeks.
6. No second echocardiogram with one on record in the 24 months before. *Ruled 2026-12-29, and changed 2027-01-01*: a
   new atrial fibrillation always has one. The repeat at a decompensation is heart failure's.
7. A patient who already takes digoxin gets no medicine for the rate. *Ruled 2026-12-29*; a second medicine is not
   built.
8. At a score of 0 the note says no anticoagulant is recommended at this score; where one is recommended and refused,
   "The patient prefers not to start one; not started."
9. The targets of `tests/test_treatment.py` leave out a patient whose atrial fibrillation the GP found in the history.

**The calls made while building**, to judge with them:

10. **The wordings "changed to {drug}" and "dose changed"** (`reason_changed`, `reason_dose_changed`), after the first
    ruling above.
11. **The course is an adult's.** The GP makes no diagnosis on a day the patient is under 18, by the true age or by
    the recorded birth date (the laboratory reports no eGFR before 18); such an onset is read as call 2 of the plan
    reads one. A kidney panel that reports no eGFR does not count as recent: the EUC is asked again.
12. **The anticoagulant of the course loses its code at `[coding] uncoded_medicines`**, as every medicine a history
    starts does (one more draw of the course's stream).
13. **The review is never before `pulse_fall_days` after a medicine for the rate started**, so that no note says "rate
    controlled" beside a pulse that has not fallen.
14. **The deciding visit avoids the days of the visits of the kidney and diabetes courses.**
15. **The `left_atrium` fact of an echocardiogram is written only from the diagnosis on**, as an exported fact must
    not tell the future; the review reads an earlier report's atrium from its text.
16. **Two test tolerances, not clinical values.** `tests/test_cohort.py` allows 0.04 or three standard errors,
    whichever is wider, for the uncoded share of a condition (0.04 was 1.2 standard errors at 151 rows).
    `tests/test_history.py` holds "no direct anticoagulant before its listing" on a hand-made record: the ruled onset
    curve leaves 1 to 3 adults in 4,000 on warfarin before 2013, where there were 8 to 11.
17. **Task 5 was built in two commits** (5a and 5b), where the plan shows one.
18. **The plan's constraint "no note names a fall risk" was worded too broadly**: example F of the approved design
    ("The risk of bleeding with a fall was weighed with the patient") is written word for word.
19. **The pain management review after an NSAID the course stops** (question 9, and the ruling of 2026-12-18) is the
    kidney course's, in its code (`kidney_diagnosis.pain_review`, `kidney_notes.pain_review_note`): 14 to 28 days
    after the stop (`[onset.ckd] pain_review_days`), with paracetamol started at it unless the patient takes some. The
    note's words are the kidney note's but for "when an anticoagulant started". It is announced where the NSAID stops,
    with the kidney note's sentence, also where the history ends before it. Where the review of the echocardiogram
    would fall on its day, that one moves to the next working day; its "Tolerating ..." does not name paracetamol.
20. **The change of the anticoagulant is made on one result**, not a repeated one, and the day after its report. The
    note says "Apixaban is not taken below an eGFR of 25. Stopped; start warfarin ...", and nothing of how the two
    overlap.
21. **What the review does about the echocardiogram**: "referred to cardiology for consideration of aortic valve
    intervention" and "to be discussed with the treating cardiologist today" (a thrombus) are what the reports
    recommend; "cardiology review requested" for a reduced ejection fraction is the session's own. A finding that the
    report has in its text and leaves out of its conclusion stays unremarked: it is there to test a reader.
22. **One note for one day** has the time, the title and the lists of the yearly review, the reading and the complaint
    of the course's visit, both results and both plans, the course's first.

**Known limits** (those to judge or to build are in #165):

- **The kidneys are tested about yearly on a direct anticoagulant**, not at least yearly (ruled 2027-01-01). The routine
  collections come at their interval times 0.8 to 1.2, as every adult's do: a year is 292 to 438 days, and the closer
  watch, 182 days, is 146 to 218. Of the 344 intervals between two kidney tests on one among the examples' 355, 38 are
  longer than 365 days (up to 431); of the 75 under the closer watch 2 are longer than 182 (up to 212).
- The dose of warfarin is not on record ("as directed by INR"), and no note says that an INR was acted on.
- The result of a repeated test is not commented on in a note of its own.
- The dose of an anticoagulant is not reduced when the kidneys fall less far than its limit (#123), nobody on
  rivaroxaban below an eGFR of 25 is sent to a specialist, and on dialysis its benefit is weighed by the two scores
  alone. An NSAID that a hospital stops and the patient goes on taking waits for F2.
- The kidney course reads its visit's blood pressure without the fall of a beta blocker this course started before it
  (none in 27,000 adults).
- **Diltiazem lowers no blood pressure**: its class, `rate_ccb`, is not among the classes of `[blood_pressure]`. All 7
  of the 355 who start it have a review, and in 4 the systolic pressure at it is higher than at the diagnosis.
- After a fast rate, "rate controlled" can stand beside a pulse of 100 to 109 (none of the 355; accepted 2027-01-01).
- The export's manifest gains the source of `rate_ccb`, so a whole export differs from `main` even where no patient
  does. Without atrial fibrillation only a few differ: those whose new kidney disease stops an NSAID (the paracetamol
  of its review) or meets the yearly review.
- The choice and dose of an anticoagulant, and the creatinine of HAS-BLED, can rest on a result that a stay in hospital
  still moves, though such a result changes no anticoagulant already taken. The note says nothing of it.
- Two courses can each write a note on one day, with a blood pressure of its own; only the yearly review is one with
  a course's note.
- The visit about the results is also about the routine tests of that collection, where they were taken together, and
  the yearly review is then not written, as in the other courses; the note does not quote every one of those results.
- A diagnosis that a stay in hospital would move to the last day of the history or past it is not made, and that
  patient has no atrial fibrillation.

**Put right by the review of the pull request** (2026-12-31), all of them rare: 1 of the 200,000 adults of the two
measurements has another record, so the figures above stand.

- A result below the drug's limit counts from its report, not its collection: one collected before the start and
  reported on that day or later was read by nobody.
- A beta blocker that the record starts later takes over from the course's diltiazem, as it does from its beta blocker.
- The yearly review is still written where the note that changes the anticoagulant rests on the last routine
  collection: that note states the kidney function alone.
- The kidney function at the end of the history is extrapolated and can be below 0. It then barred every drug from a
  start by a course, and with heart failure and a fast rate the note of the diagnosis could not be written, which
  ended the run. The same for the medicines a patient has from the start is older than this step (#166).
- The notes of two courses on the day of the yearly review are both kept whole in it.

**Checked against ReportTriage** (its `main`, c212ae2, 2026-12-31; format 11 still): its 9 database tests pass, and
its survey reads every message, none rejected, on 300 patients (seed 1) in both profiles and with identity noise
(1,038 messages each, one patient of this course) and on 3,000 (seed 4; 11,654 messages, seven such patients). It has
no concept for PT, APTT or fibrinogen, and no rule for them. The same runs were repeated after the rulings of
2027-01-01, against the same commit, with the same outcome (11,684 messages on 3,000 patients).
