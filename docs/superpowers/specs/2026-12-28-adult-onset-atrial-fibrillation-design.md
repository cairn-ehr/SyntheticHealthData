# Adult onsets, part 3: atrial fibrillation diagnosed during the history

Status: **ruled in part** (2026-12-29; "Ruled by the maintainer"). Three points are still open there: the rates at
85 and over, how the age at onset is drawn (for every diagnosis), and the share started on an anticoagulant at a
score of 1. Nothing is built. Issue 20; the third of the five adult onsets, after type 2 diabetes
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
- A dose that changes: an adult's doses never do yet (#123). So a beta blocker is not raised, and an anticoagulant is
  not changed when the kidneys fall below its limit later in the history.
- The score counted again later: a patient who turns 65 or 75, or gains high blood pressure, after a diagnosis
  without an anticoagulant is not started on one (in practice 65% are, a median of 2 years late).
- Warfarin's first weeks (an INR daily for five days). Warfarin is started only where no direct anticoagulant is
  allowed (question 7), with the INR every 28 days it has today.
- Calcium and magnesium: the cohort measures neither. The ECG as data: it is a line of the note.
- The patients who have it already. Their anticoagulant ignores the score (#160) and many take a beta blocker the PBS
  keeps for heart failure (#161); both are older faults, lodged.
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
maintainer's; "my reading" marks what I took from them.

1. **Not England's rates yet**: "try and find Australia's rates". A second search (the research note, section 8)
   found no Australian table by age and sex in anything that could be opened; the one known to exist (Western
   Australia's first admissions, Briffa 2016) is behind a paywall. Australia's own figures check England's table
   instead: Western Australia's first-ever admissions, now read in full, are within about 15% of it in both sexes
   at 20 to 54 and at 55 to 84 (my calculation); ASPREE fits at 70 and over; and at 85 and over Australian women
   were newly found with atrial fibrillation at 30 to 50 per 1,000 a year where England has 20.3. **To rule:
   England's table from 40 to 84 and the judged rates below 40, as checked; at 85 and over Germany's claims rates,
   men 33 and women 30** (a judgement: the nearest published rates by sex to the bottom of the Australian range).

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
   - **Where HAS-BLED is higher than CHA2DS2-VA, no anticoagulant is started**, and the note says the bleeding risk
     outweighs the benefit. The comparison is the one the authors of HAS-BLED proposed against the older CHADS2
     (read through a paper that cites it), moved to the sexless score: a **judgement**.
   - **Otherwise the guideline: none at 0; at 1 far fewer than first put, 0.2 in place of 0.45** (a judgement, the
     maintainer's to set: "much less"); **at 2 or more 0.85**, as put, the rest declining.
   - Measured on today's cohort (`af_bleed.py`, a scratch script; the patients a new diagnosis falls on): HAS-BLED
     is 0 in 17%, 1 in 75%, 2 in 7% and 3 in 1%; it is higher than the stroke score in 1.4% at a score of 1 and in
     nobody at 2 or more. So the comparison changes little here, for want of the items that drive a real score,
     and the 0.2 does the work of "much less". With 0.2, 67% of new patients start one, where 71% did with 0.45
     (72.2% of new patients did in 2019).
   - **This departs from the guidelines' wording, on the maintainer's judgement**: Australia's (2018) says bleeding
     scores should not be used to avoid anticoagulation, and Europe's (2024) does not recommend using them to
     decide on a start. Net benefit by score was negative only at a stroke score of 0 (the care note, 9.3).

7. **Accepted**: "OK - initial loading depending on indication". My reading: atrial fibrillation has no loading dose,
   so every start is at the maintenance dose of the question; a loading dose belongs to other indications (venous
   thromboembolism), which no patient of the cohort is treated for. To be checked against each product information
   when F1 is built.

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
age, added up from the yearly rates. For one condition that gives the ages A gives, and nobody gains or loses a
condition. The rates are the published ones by age and sex where there are any (atrial fibrillation, type 2
diabetes), else fitted to the prevalence by age, as `cohort/onset_fit.py` fits the children's. A diagnosis that
falls in the history is played by the condition's course where it has one, and is moved before the history where
it has none, as today. Two steps: **with F1, the function and atrial fibrillation alone**, so nobody without it
changes; **then a step of its own for the other fifteen conditions**, which moves the onset, and with it the day
each medicine began, for every adult with a chronic condition, so the pinned tests and the examples are redrawn
once.

**Onset C. As designed.** The diabetes design's formula for each course, the even draw for everything else. Nothing
to build now; the work of changing over grows with each course added.

Measured for atrial fibrillation (20,000 resident adults, seed 4, England's rates; `af_curve.py`, a scratch
script): B gives 117 of the 518 adults a diagnosis within the three years (23%) where C gives 192 (37%). At 55 to 64
B gives 21% to 29% where C gives 91% to 95%, so the artefact of question 2 goes. B's count is lower than the rates
alone give because the cohort's prevalence is lower than the rates add up to: 2.6% of adults against 4.1%, a
quarter to a half of it at 55 to 64 (#162) and a half or less from 85 (the rates count no deaths). So B is right
about the ages and gives fewer new diagnoses: about 21 in a default cohort where C gives 35, and about 6 by the
GP's route where C gives 10. Splitting the prevalence bands (#162) brings the count back; a term for deaths (a
patient diagnosed long ago is less often still alive) would raise the recent share, and has a figure to start from:
6.5 deaths per 100 person-years after an acute admission for it in Australia and New Zealand (the research note,
section 8).

*Recommended: B, its first step with F1.* It is what ruling 2 describes, for the price of one function; the second
step is the retrofit the maintainer wants to keep small, and it stays one step however many courses come first.

### What the rulings change in the design below

The design under "Design (step F1)" is as put on 2026-12-28 and is brought into line once the three points above
are settled (the rates at 85 and over, the age at onset, the share at a score of 1): a coagulation profile among
the tests; HAS-BLED beside the stroke score, in the note and in the decision; 0.2 at a score of 1; the chance of a
diagnosis in the history from the rates read backwards, if Onset B is chosen; no change to the doses, the rate
control, the stopped antiplatelet and NSAID, the review or the example notes.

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
> - CHA2DS2-VA 2 (age 65 to 74, hypertension): an anticoagulant is recommended. Discussed; to start with the results.
> - FBC, EUC, TFT and LFT requested. Echocardiogram requested.
> - Review with results in one week; to attend at once with chest pain, breathlessness or a faint.

**B. The results, a week later**

> S: Attends for results. Remains well.
>
> Results: haemoglobin 139 g/L, creatinine 88 umol/L (eGFR 74), TSH 1.9 mIU/L, ALT 24 U/L.
>
> O: BP 138/84. Pulse 80, irregularly irregular.
>
> A/P:
> - Atrial fibrillation, CHA2DS2-VA 2: start apixaban 5 mg twice daily. Bleeding advice given.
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
> - CHA2DS2-VA 1 (age 65 to 74): an anticoagulant may be considered. Discussed; to decide with the results.
> - FBC, EUC, TFT and LFT requested. Echocardiogram requested.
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

## Design (step F1)

### Who, and when (`simulate.py`, `[onset.atrial_fibrillation]` in `cohort.toml`)

A patient who has atrial fibrillation is diagnosed in the history with the chance

    years of history x rate at risk(age, sex) x (1 - prevalence) / prevalence x the GP's share

by `adult_onset.chance`, as for diabetes; the share is applied after its cap at 1. The draw already taken for the
onset is mapped onto it (`place` in `draw_patient`), so no draw is added and nobody else moves. Below the chance, the
day falls evenly inside the history; above it, the onset stays before the history exactly as today. The patient keeps
atrial fibrillation in `has`, so heart failure, drawn twice as often with it, is drawn as before. The table has
`ages`, `male`, `female`, `gp_share` and the course's values. A remote practice's `[rates.onset]` is not merged for
it (non-goals). A patient under 65 drawn with symptoms keeps an onset before the history (ruling 4), and a patient is
not drawn for both this and a glomerular disease (rare; the builder orders the two as diabetes does).

`simulate.py` has 495 lines. The branch and the call go in the new module behind one function each; if they do not
fit, the file is split first by a verbatim move, in a commit of its own.

### The course (`cohort/fibrillation_course.py`, new; `Baseline.fibrillation`)

`draw` takes every draw of the patient's event from a stream of its own (`"fibrillation onset"`): symptoms, the rate
at the ECG (110 or under), the anticoagulant's share and drug, the days. `played` is a pure function from the record,
the draw and the end of the history to the days of the event, on a stream `"fibrillation course"`:

1. **The diagnosis**: a GP visit of its own on the drawn day. With symptoms the reason is the leading symptom;
   without, a visit for something else. The condition row's `onset` is this day. The score is read off the record on
   this day (`score(record, day)`: heart failure 1, hypertension 1, diabetes 1, coronary disease 1, age 65 to 74 1,
   75 or over 2) and written in the note. Rate control starts here (ruling 8).
2. **The tests**: one collection requested at that visit (ruling 5), of the tests not done in the 90 days before.
3. **The echocardiogram**, 14 to 42 days later, from the heart clinic already registered. `scans.echocardiogram` is
   a heart failure report throughout (its indication, left ventricle, valves and conclusion), so this is a second
   form of it for atrial fibrillation without heart failure: a normal left ventricle (an ejection fraction drawn at
   55% to 65%), a left atrium mildly or moderately dilated, no significant valve disease. Its wording is judged on
   the drawn examples. A patient with heart failure and none in 24 months has the report they have today.
4. **The results visit**, 4 to 8 days after the diagnosis: the note quotes the results as printed and names any
   outside its interval; the anticoagulant starts (rulings 6 and 7) and an antiplatelet and an NSAID stop (ruling 9).
   Where no test was owed there is no such visit, and the anticoagulant starts at the diagnosis.
5. **The review**, within two weeks of the echocardiogram's report, or 4 to 6 weeks after the diagnosis without one.

A step past the end of the history is left out, with everything after it: a patient diagnosed in the last week has
the note, the request and no anticoagulant yet.

The course is played after `kidney_onset.beside`. It reads the record and adds to it; its one collection and its
medicines do not move a result the other courses read, and a test holds that. The patient is `stepped` in
`monitoring._episodes`, so each collection is measured from a stream of its own day and panel: without that, a new
medicine with tests would move every result the patient has. A patient whose diabetes or kidney disease is also
found in the history has all the courses.

### The medicines

For a drawn patient atrial fibrillation is taken out of the general draw (`unfound` in `draw_patient`), as diabetes
is, so that no anticoagulant, beta blocker or digoxin is drawn for it on an arbitrary day. The course starts its
medicines through `advice._started_on_advice`. Its anticoagulant is not dosed by `_dosed(..., lowest=True)` but by a
rule of its own (`label_dose`, a pure function of the drug, the age, the creatinine and the eGFR on that day). A
patient who takes a beta blocker for another condition keeps it and gets no second one. The medicine list shows
metoprolol as its 50 mg tablet with the direction "half a tablet twice daily". Diltiazem is new: its class, UNII and
dosing go in `cohort.toml`, and its PBS items in `cohort_calibration.toml`, which is made from supply data; how they
get there is the builder's to find.

The treatment targets (`[treatment_targets.atrial_fibrillation]`: an anticoagulant 0.60, a beta blocker 0.50, digoxin
0.10 on the last day) are held by tests. One patient with atrial fibrillation in nine is treated by this course, at
about 0.71, so the anticoagulant's share rises by about a point. It is measured after the build and reported, not
refitted without a ruling.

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

- The share of patients with atrial fibrillation who are diagnosed in the history is the table's times the GP's
  share, within 3 standard errors, by age band.
- Nobody has an irregular pulse, an anticoagulant started for it or a problem-list line before the diagnosis.
- Every result a note quotes is in the feed as printed; the echocardiogram the review quotes is in the feed.
- `score` on hand-made records; nobody at 0 starts an anticoagulant; the shares at 1 and at 2 or more are the
  parameters'.
- `label_dose`: every row of the rule; no direct anticoagulant started below its kidney limit; warfarin only then.
- Nobody takes an antiplatelet with the anticoagulant from the day it starts; nobody with asthma starts a beta
  blocker; nobody gets a second beta blocker; nobody with a rate under 90 starts a medicine for it.
- A PBS item only where the restriction is met.
- An event cut by the as-of date leaves what came before it and nothing after.
- Every patient who is not drawn is byte-identical to `main`; the pinned 120 adults are named if one of them moves.

### Files

New: `cohort/fibrillation_course.py`, `cohort/fibrillation_notes.py` (notes `-NOTE-AFn`) and their tests. Touched:
`simulate.py` (a branch and a call), `monitoring.py` (the course's collection, `stepped`), `notes.py`,
`onset_notes.py`, `kidney_notes.py` and `scans.py` (the date, the pulse, the second form of the report),
`cohort.toml`, `cohort_calibration.toml`. No column changes: the database format stays 11. The feed gains no new kind
of report, but it gains reports for these patients, so ReportTriage's check is run before the merge. The same seed
gives another record to the drawn patients only.

## After this step

- **F2, a hospital finds it**: needs an adult's emergency department summary, admission for atrial fibrillation as a
  reason, a second diagnosis on the summary of another admission, and the GP's visit that files what the hospital
  started. Hobart found that 43% of patients admitted without an indicated anticoagulant left without one: the case a
  reader of summaries most needs to catch.
- **F3, paroxysmal atrial fibrillation and the cardiologist**: a normal ECG at the visit, a Holter report (a new kind
  of report in the feed), the referral and the letter, flecainide or sotalol, a cardioversion.
- Then heart failure and ischaemic heart disease, each with a design of its own.
