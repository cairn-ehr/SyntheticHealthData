# Atrial fibrillation found by a hospital (step F2)

Status: **approved** by the maintainer on 2027-01-01 ("I approve the design"), with the answers under "The questions,
answered", and **built on 2027-01-02, but for the remoteness area** ("As built: F2", at the end). Issue 20; the second
step of `2026-12-28-adult-onset-atrial-fibrillation-design.md` ("the F1 design"), whose step F1, the GP's route, is
built. The figures are in `research_notes/Open issues, November 2026/adult_onsets_atrial_fibrillation_hospital.md`
("research" below, with its section).

## Intent

A patient of 74 has had palpitations for a week. On Saturday the emergency department sends them home on metoprolol
and apixaban, and tells them to stop their meloxicam. Ten days later they see their GP, who has the summary, and finds
that they still take the meloxicam. No cohort holds any of this: today a new atrial fibrillation (AF) is always
found by the GP, and the patients whom a hospital would find have had it since before the history.

This step matters most to a reader of incoming documents: a hospital finds something new, and what is to be done about
it is the GP's to read in a summary, sometimes in the middle of a paragraph.

## Ruled by the maintainer (2027-01-01)

1. **Who finds a new AF** ("accepted"):

   | First found by | City practices | Elsewhere |
   |---|---|---|
   | The GP, who keeps the patient (step F1) | 0.45 | 0.60 |
   | The emergency department, sent home | 0.15 | 0.15 |
   | A hospital, admitted for the AF | 0.15 | 0.10 |
   | A hospital, during another admission | 0.25 | 0.15 |

   These replace the one set of 2026-12-29 (0.30, 0.15, 0.15, 0.40), so F1's `gp_share` changes too.
2. **The remoteness area of the Australian Bureau of Statistics (ABS) is added to the suburb list** ("a good idea").
3. **Reversal is a step of its own, F3, directly after this one** ("yes"): a transoesophageal echocardiogram (TOE)
   within days or an anticoagulant first, cardioversion, the return to sinus rhythm, for patients of GPs and hospitals
   alike. The shares put for it (a TOE for 0.40 of the suitable in cities, 0.20 elsewhere) are ruled with F3.
4. From before: AF may bring its own admission, in a limited number of cases; a hospital may stop an NSAID, the
   patient go on with it and the GP stop it again (2026-12-30); the scores, the shares who start an anticoagulant, the
   doses and the medicine for the rate are F1's.

## Goals

- Each of the three hospital routes happens, at the ruled shares, with its summary and what the GP does about it.
- The GP's part is F1's, reused: the tests still owed, the echocardiogram, the decision, the pain management review.
- Nothing shows the AF before the day the hospital finds it.

## Non-goals

- Cardioversion, a TOE, a cardiologist's letter, AF that comes and goes: F3. So every patient of this step stays in
  AF, and the onset of every one is uncertain or more than 48 hours back. Until F3 the summaries under-represent
  reversal.
- **Patients under 65.** They are the likeliest to be reversed (mean age 57 among those cardioverted in Brisbane;
  research, 2) and wait for F3, as F1's patients under 65 with symptoms do. They keep an onset before the history. They
  are 16% of new AF.
- A hospital that never mentions the AF. No document could show it, and the GP would find it as in F1.
- A heart attack, a stroke, an operation or sepsis as the reason for the other admission (question 1).
- A share of its own for a remote community: a `--remote` cohort has the shares of "elsewhere" (#162 stays open).

## Anti-goals

- An anticoagulant started on a kidney function that is still moving after an acute kidney injury.
- A share of patients on an anticoagulant that rises because there are now two places to start one.
- A change to any patient without AF: their records stay byte-identical for the same seed.

## Approaches

**A. The hospital's stay goes on record first, then F1's course plays from the GP's visit after it (picked).** The
draw that says "found in the history" now says by whom as well. A small new module puts the visit or stay on record;
F1's steps follow, started by the visit after discharge instead of by the ECG. Most of the work is the documents.

**B. A course of its own for the hospital**, beside F1's. Cleaner to read alone, but it repeats the tests, the
decision, the change for the kidneys and the pain review, and every later ruling would have to be made twice.

**C. AF as one more reason in `admissions._admit`.** It is the smallest, but admissions are drawn by a yearly rate and
AF by age, so the ruled shares could not be met; and it has no emergency department visit.

The maintainer ruled A's two halves on 2027-01-01: AF may bring its own admission, and F2 covers those who stay in AF.

## What a cohort will hold

New AF per 3,000 patients over the three years of a default history, about 30 in all (**my calculation** from the
ruled shares; the hospital's are those of 65 and over):

| | City | Elsewhere | Today |
|---|---|---|---|
| Found by the GP (F1; all ages) | 14 | 18 | 9 |
| Sent home from the emergency department | 4 | 4 | 0 |
| Admitted for the AF | 4 | 3 | 0 |
| Found during another admission (question 1) | 4 | 2 | 0 |

**A default cohort of 3,000 has one practice**, so all of it is either a city's or not. Both kinds appear together only
in a larger cohort (10,000 patients have 3 practices, 30,000 have 9).

## The questions, answered (2027-01-01)

1. **"Agreed"**: as recommended.
2. **The hospital starts it for most of those who consent and whose stroke score is above the bleeding score; the others
   go back to the GP**: "In the hospitals I work in, the majority gets started on an anticoagulant for those patients
   who consent and thromboembolic risk score exceeds bleeding risk; other cases are usually referred back to the GP to
   discuss options and risks in more detail". So the 0.3 put for another admission is too low. My reading, to check:
   - "Consents" is F1's draw: the patients who get one in the end.
   - Where the stroke score (CHA2DS2-VA) is not above the bleeding score (HAS-BLED), the hospital never starts one. That
     is everybody of 65 to 74 with nothing else: one point each.
   - "The majority" is 0.6 in the emergency department and during another admission, and 0.8 when admitted for the AF.
   - A summary that reports no start asks the GP to discuss the options and the risks.
3. **The example documents**: not commented on; approved with the design.

### As put

1. **During which other admission?** The cohort has three reasons for an adult's admission: pneumonia, acute kidney
   injury and heart failure. Of 202 patients whose AF a hospital would find, 15 have any, so the course has to bring
   the admission as it brings the AF. Infection is behind 55% of new AF with a trigger (Denmark; research, 3); the
   rest is mostly operations and heart attacks, which the cohort does not have. *Recommended: 0.55 are admitted with
   pneumonia, or found at the admission they already have; the other 0.45 wait* (an onset before the history, as today)
   *until the cohort has operations and heart attacks.* That gives about 3 pneumonias with new AF per 3,000 in a city;
   the published 7.6% of pneumonia admissions would give 2.6 (1.5 to 4.5). The alternative is pneumonia for all of them,
   which meets your 0.25 and 0.15 in full but makes pneumonia the cause of nearly all.

2. **Of the patients who get an anticoagulant, how many had it started by the hospital?** Who gets one in the end stays
   as you ruled (0.85 at a score of 2 or more, 0.63 from 85, 0.2 at 1), which is about two in three. For the others of
   those who get one, the GP starts it. *Recommended, all judgements*:

   | | Of those who get one | So, of all patients on this route | Nearest figures, of all patients |
   |---|---|---|---|
   | Sent home from the emergency department | 0.6 | about 40% | 56% (US); 35% treated rightly (Adelaide) |
   | Admitted for the AF | 0.8 | about 55% | none found |
   | During another admission | 0.3 | about 20% | 21% after intensive care (Brisbane) |

3. **Do the example documents below read as a hospital's and a GP's?**

## Example documents

Written by hand for this design, not drawn. The layout is that of today's summaries. What is fixed is the order and the
facts; the wording is yours to change.

### 1. Sent home from the emergency department, anticoagulant started

```text
Emergency Department, Synthetic General Hospital VIC
Emergency department discharge summary
08/03/2025

Dr Alan Whitcombe
Brunswick Medical Centre

Re: Margaret Ellery, DOB 14/09/1950, age 74

Arrived 08/03/2025 10:15. Departed 16:30. Triage category 3.
Presenting problem: Palpitations on and off for a week; onset uncertain. No chest pain, no faint.
Examination: BP 138/84. Pulse 128, irregularly irregular. Chest clear, no ankle oedema.
Investigations: ECG: atrial fibrillation, ventricular rate 128, no acute ST changes. Haemoglobin 134 g/L, creatinine
76 umol/L (eGFR 67), potassium 4.1 mmol/L. Troponin not raised. Chest X-ray clear.
Treatment in the department: Metoprolol 25 mg orally. Ventricular rate 92 at discharge.
Diagnosis: New atrial fibrillation
Medicines: Started metoprolol tartrate 50 mg, half a tablet twice daily; apixaban 5 mg twice daily (CHA2DS2-VA 2: age
65 to 74, hypertension). Meloxicam stopped.
Usual medicines: perindopril 5 mg daily.
Allergies: no known allergies.
Advice: Return at once with chest pain, breathlessness, a faint or bleeding.
Follow-up: GP within 1 week. Please arrange thyroid function and an echocardiogram.

Dr Priya Raman
Emergency medicine registrar
```

### 2. The GP's visit after it: the meloxicam again

```text
Atrial fibrillation: after the emergency department
S: Sent home from the emergency department on 08/03/2025 with new atrial fibrillation. Palpitations have settled.
Tolerating metoprolol tartrate and apixaban. Still takes meloxicam, which the hospital stopped.
O: BP 132/80, HR 84 irregularly irregular. Chest clear, no ankle oedema.
A/P:
 - Atrial fibrillation, rate controlled. Continue metoprolol tartrate and apixaban. Bleeding advice given.
 - Meloxicam stopped: not with an anticoagulant.
 - TFT requested. Echocardiogram requested (left ventricular function, left atrial size, atrial thrombus).
 - Review when the echocardiogram is back.
```

F1's pain management review follows two to four weeks later, and the review with the echocardiogram as in F1.

### 3. Sent in by the GP the same day

```text
New diagnosis: atrial fibrillation
S: Attends with breathlessness on exertion. No chest pain, no faint.
O: BP 126/78, HR 134 irregularly irregular. Chest clear, no ankle oedema.
ECG (in practice): atrial fibrillation, ventricular rate 134, no acute ST changes.
A/P:
 - New atrial fibrillation with a fast rate: to the emergency department today, with this note and the ECG.
```

### 4. Admitted for the atrial fibrillation, anticoagulant left to the GP

```text
SYNTHETIC GENERAL HOSPITAL VIC
DISCHARGE SUMMARY
Patient: Douglas Hearn, DOB 02/05/1943
Admitted: 19/08/2025  Discharged: 22/08/2025  Length of stay: 3 days
Unit: Cardiology, under Dr Helen Marsh
GP: Dr Alan Whitcombe, Brunswick Medical Centre

Principal diagnosis: New atrial fibrillation with a rapid ventricular rate
Comorbidities:
 - Hypertension (since 2009)
 - Osteoarthritis (since 2014)

Presenting complaint: Two weeks of breathlessness on exertion; onset uncertain. Referred by the GP the same day with a
ventricular rate of 134 on the ECG.

Clinical course:
Admitted for rate control. Metoprolol was started, and the ventricular rate was 88 at discharge. The patient remained
in atrial fibrillation. An anticoagulant was discussed and not started in hospital. Please discuss the options and the
risks with the patient in more detail.

Investigations:
 - Haemoglobin 141 g/L. Creatinine 94 umol/L (eGFR 65), potassium 4.4 mmol/L.
 - TSH 2.1 mIU/L. ALT 22 U/L. PT 11 s, INR 1.0, APTT 30 s, fibrinogen 3.2 g/L. Troponin not raised.
 - Echocardiogram: normal left ventricular size and systolic function (LVEF 60%), mildly dilated left atrium. No
   atrial thrombus is seen; transthoracic images do not exclude one in the left atrial appendage.

Allergies and adverse reactions:
 - no known allergies

Medications on discharge:
 - amlodipine 5 mg daily
 - metoprolol tartrate 50 mg, half a tablet twice daily [NEW]
Medication changes:
 - NEW: metoprolol tartrate, for the rate in atrial fibrillation.

Follow-up:
 - GP review within 1 week of discharge.
```

The request to discuss it is in the clinical course alone here; in most summaries it is under "Follow-up".

### 5. The GP's visit after it, which decides

```text
Atrial fibrillation: after discharge
S: In hospital from 19/08/2025 to 22/08/2025 with new atrial fibrillation. Breathlessness on exertion has settled.
Tolerating metoprolol tartrate.
Results (hospital): haemoglobin 141 g/L, creatinine 94 umol/L (eGFR 65), TSH 2.1 mIU/L, ALT 22 U/L, PT 11 s, INR 1.0,
APTT 30 s, fibrinogen 3.2 g/L. Echocardiogram: normal left ventricular size and systolic function (LVEF 60%), mildly
dilated left atrium.
O: BP 134/76, HR 76 irregularly irregular.
A/P:
 - Atrial fibrillation, rate controlled. Continue metoprolol tartrate.
 - CHA2DS2-VA 3 (age 75 or over, hypertension), HAS-BLED 1 (age over 65): start apixaban 5 mg twice daily. Bleeding
   advice given.
```

### 6. Found during an admission for pneumonia, two ways

Named among the diagnoses (55%):

```text
Principal diagnosis: Community-acquired pneumonia, left lower lobe
Additional diagnosis: New atrial fibrillation
[...]
Clinical course:
Treated with intravenous benzylpenicillin and oral doxycycline, stepped down to oral amoxicillin once afebrile. Oxygen
was weaned to room air. New atrial fibrillation was found on day 2, ventricular rate 124; metoprolol was started. The
patient remained in atrial fibrillation at discharge, rate 84.
[...]
Follow-up:
 - GP review within 1 week of discharge.
 - Please arrange a repeat chest X-ray in 6 weeks to confirm resolution.
 - New atrial fibrillation: please arrange thyroid function and an echocardiogram. No anticoagulant was started: please
   discuss the options and the risks with the patient in more detail.
```

Only in the clinical course (45%):

```text
Principal diagnosis: Community-acquired pneumonia, left lower lobe
[...]
Clinical course:
Treated with intravenous benzylpenicillin and oral doxycycline, stepped down to oral amoxicillin once afebrile. Oxygen
was weaned to room air. Atrial fibrillation was noted on day 2, ventricular rate 124; metoprolol was started.
[...]
Follow-up:
 - GP review within 1 week of discharge.
 - Please arrange a repeat chest X-ray in 6 weeks to confirm resolution.
```

The second asks the GP for nothing: that is the trap.

### 7. The GP's visit after it, the same for both

```text
Atrial fibrillation: after discharge
S: In hospital from 03/06/2025 to 08/06/2025 with pneumonia. The discharge summary reports new atrial fibrillation on
day 2. No palpitations, breathlessness, chest pain or dizziness. Tolerating metoprolol tartrate.
O: BP 128/72, HR 82 irregularly irregular. Chest clear, no ankle oedema.
ECG (in practice): atrial fibrillation, ventricular rate 82, no acute ST changes.
A/P:
 - New atrial fibrillation, still present after the pneumonia. Rate controlled. Continue metoprolol tartrate.
 - CHA2DS2-VA 3 (age 75 or over, hypertension): an anticoagulant is recommended. Discussed; to decide with the results.
 - TFT, LFT and coagulation profile requested. Echocardiogram requested (left ventricular function, left atrial size,
   atrial thrombus).
 - Review with results in one week; to attend at once with chest pain, breathlessness or a faint.
```

F1's visit for the results follows and decides.

## Design

### Where: the remoteness area of a suburb

`data/localities.csv` gains a column `remoteness` with the ABS's five areas (Major Cities, Inner Regional, Outer
Regional, Remote, Very Remote; Australian Statistical Geography Standard, edition 3, 2021). A suburb takes the area in
which most people of its postal area live. `calibrate.py` writes it from an ABS file that links postal areas with
remoteness areas, a new source of `shd-refdata` (CC BY 4.0, as the ABS's others). "City" is Major Cities; the other four
are "elsewhere". A patient has the shares of the **practice's** suburb, as the ruling is about city GPs. A `--remote`
community is always elsewhere.

The ABS website and data services are offline until 9 am on 4 January 2027, so the file is not chosen or opened yet.
Its site lists correspondences and allocation files; if there is none from postal areas straight to remoteness areas,
it is made from the allocation files of both (mesh blocks, weighted by their people). The code of the routes can be
written before that, tested on a practice in a given area, but **nothing of this step is merged before the column
exists**: a real cohort would have no shares to use. The new function goes in a module of its own, as `calibrate.py`
has 498 lines.

No column of `cohort.sqlite` changes, so `FORMAT` stays 11. ReportTriage is told that an adult may now have an
emergency department summary.

### Who, when and by which route

`fibrillation_course.begins` reads whether a new AF falls in the history off a draw already taken (`place`). The part of
that draw inside the history is now cut in four by the shares, the GP's first, and each part gives the day as the GP's
does today. No draw is added there. For AF during another admission one draw, from the patient's own stream for the
event, then says whether it is among the 0.55 of question 1. These keep an onset before the history, settled here and
before any admission is drawn: the other 0.45, and a patient of any hospital route who is under 65 on that day.

### The visit or stay

Everything below is drawn from a stream of its own. **A stay is put on record in `record_past.with_past`**, straight
after the cohort's own admission is drawn and before the hospital's registration of the patient, so that a summary goes
out under the right registration, and the courses of diabetes and kidney disease read it as any other admission. **An
emergency visit has no entry of its own in the record** (a child's has none either: it is its summary). It is kept in
the course, whose days the other courses already avoid, and its summary is written with the course's documents. It too
makes the patient known to the hospital from that day.

| | Sent home from the department | Admitted for the AF | During another admission |
|---|---|---|---|
| Kept as | part of the course | an `Admission`, `atrial_fibrillation` | that `Admission` |
| Comes with | always a symptom, by F1's weights | the same | the other illness; found on day 1 to 3 of the stay |
| Arrival or finding rate | the curve below | the curve below | the curve below |
| Sent in by the GP that day | 0.3 in a city, 0.5 elsewhere | the same | never |
| Length | 4 to 8 hours | 1 to 5 nights | that admission's own |
| Hospital's tests | blood count, kidneys, troponin | those, and thyroid, liver, coagulation | blood count, kidneys |
| Echocardiogram | the GP asks for it | in hospital; its conclusion is in the summary | the GP asks for it |
| Started the anticoagulant, of those who get one and whose stroke score is above the bleeding score | 0.6 | 0.8 | 0.6 |

- **The rate on arrival** is log-normal with a median of 111 and quartiles of 98 and 125, fitted to two figures: 72% at
  100 or more (Victoria's ambulances) and a mean of 121.6 among those (Ottawa). The fit gives a spread of 16.3 among
  them, and Ottawa's was 17.4 (**my calculation**).
- **Sent in by the GP**: F1's GP keeps a patient at a rate of 110 or under. By F1's own curves 22% of those with
  symptoms and 8% of those without are faster. Beside the GP's 0.45 and 0.60 that is 0.09 and 0.12 of all new AF, so
  30% and 48% of those sent home or admitted for it (**my calculation**). Their rate is from the part of the curve over
  110, and the GP's note (example 3) is the day's visit. It starts nothing and asks for no tests.
- **The rate at discharge** is drawn from F1's curve, at most 110, and is never above the rate on arrival. Later notes
  lower it as F1's do. A medicine for the rate starts by F1's rule from the arrival rate, on the day of discharge. The
  12% who arrive under 90 (16% as built) get none; the summary of one who is admitted says "admitted for monitoring and
  investigation" in place of "for rate control".
- **The length of a stay for AF**: a mean of 2.4 bed-days with 37% on the same day (AIHW) leaves about 3 for the others.
- **The hospital's results** are the patient's own usual values of that day, measured as a laboratory would, and are in
  the summary only: none is a pathology report in the feed. A stay that moves the creatinine states it as it does now.
- **Another admission**: where the record already has one in the history, the AF is found at that one, whatever its
  reason, and that stay gives the day. Otherwise the course brings a pneumonia, which lasts as the others do.
- **Stays do not crowd**: a visit or stay of this step that would fall during another stay or within 60 days after it is
  moved to the first day after that. Where that is past the end of the history, the AF is found at that other stay.

### The anticoagulant: one draw for whether, one for where

F1's draw and shares decide whether the patient starts one. Where they do, and the stroke score is above the bleeding
score on the hospital's results, a second draw decides whether the hospital did it; if not, the GP does. So the share
treated stays F1's. The drug, dose and PBS item are F1's rules on the hospital's kidney result. A summary that reports a
start gives the stroke score with its items; one that leaves it to the GP gives no score (Victorian departments wrote
one down in 16% of patients before a project to improve it and 47% after).

**No anticoagulant is chosen on a kidney function that a stay still moves.** An acute kidney injury and a heart failure
admission both move the creatinine in this cohort. At those two the hospital never starts one, and its summary leaves
it to the GP. The GP asks for the kidney test 28 days after the discharge, with the other tests, and decides at the
visit for its result; by then at most 3% of the rise is left. (Your ruling of 2026-12-30: reassess when the creatinine
changes quickly.) F1's own patients stay as they are.

An antiplatelet and an NSAID stop the day an anticoagulant starts, as in F1. **Of NSAIDs the hospital stops, 0.88 are
still taken** when the GP sees the patient, and the GP stops them then (example 2). The figure is that of painkillers
stopped at discharge and taken again at home by day 3: one American hospital, 95 patients of 65 and over, 2007. On the
record the medicine runs until the GP's visit; the summary lists it as stopped.

### The GP's visit after it

3 to 10 days after the hospital (a judgement; the summary asks for one week), on a day free of other visits. Everybody
attends. It is F1's diagnosis visit in another form:

- It says what the hospital found and started, and what the patient still takes that was stopped. **The GP has always
  read the summary**, also where it mentions the AF only in the middle of a paragraph.
- After another admission the GP does an ECG, as such AF often passes; in this step it never has (example 7).
- It asks for the tests of F1 that the hospital did not do, by F1's 90-day rule, counting the hospital's. A coagulation
  profile and liver function are only asked for where an anticoagulant is still to be decided.
- It asks for the echocardiogram, but after an admission for the AF.
- **No anticoagulant yet and tests asked for**: F1's results visit follows and decides. **None asked for**: this visit
  decides (example 5). **Already started**: no results visit; the review with the echocardiogram reads the thyroid test.
- From there on everything is F1's: repeats, the pain management review, the review with the echocardiogram, the change
  when the kidneys fall, the closer watch on them, the pulse in later notes.

After an admission for the AF the visit quotes the hospital's echocardiogram, acts on it as F1's review does, and is the
review. No later routine echocardiogram of heart failure falls within 24 months, as in F1.

### The summaries

- **Emergency department**: the layout of the children's, written for an adult (example 1).
- **Admitted for the AF**: the layout of the adults' (example 4), written by the course, as the vasculitis admission's
  is. What it asks of the GP is in the clinical course alone in 0.3 of them, today's `buried_share`.
- **During another admission**: that reason's own summary with the AF added (example 6). In 0.55 it is among the
  diagnoses, and the follow-up asks the GP for the tests and the echocardiogram, and to discuss an anticoagulant where
  none started. In 0.45 it is only in the clinical course, and **nothing is asked of the GP**; an anticoagulant that the
  hospital started is then still on the medicine list and among the changes. In Brisbane new AF in intensive care was
  acknowledged at discharge from the unit in 54.5%.

Each carries its facts beside the text, as every document does: the route, the rate, where the AF is named, what was
started and stopped, and each request to the GP with its place. Where the AF is only in the clinical course and nothing
is asked, the facts say that too, as it is what a reader of results should not miss.

### Calls to check

Settled by me; yours to change. Those with a figure are explained above.

1. A hospital route is for patients of 65 and over, until F3.
2. The GP sends in 0.3 (city) and 0.5 (elsewhere) of those sent home or admitted for AF.
3. Triage category 3 for everyone; 4 to 8 hours in the department; 1 to 5 nights in hospital.
4. Every patient admitted for the AF has the echocardiogram in hospital, in the city and elsewhere.
5. The tests each kind of stay does, in the table.
6. The GP's visit 3 to 10 days later; nobody misses it, and the GP has always read the summary.
7. After an acute kidney injury or heart failure the GP waits 28 days for the kidney test that decides.
8. 0.88 go on taking the NSAID. An antiplatelet that the hospital stops stays stopped.
9. The AF is named among the diagnoses in 0.55 of the other admissions; in the rest nothing is asked of the GP.
10. No amiodarone and no digoxin loading in hospital: a medicine for the rate is F1's, by mouth.

### Left to the builder

- How the modules are cut. `fibrillation_course.py` (408 lines) and `fibrillation_notes.py` (451) are near the cap of
  500, so the stay and the summaries get new modules.
- How the 2 or 3 readers of `facts["admission"]` treat an adult's emergency summary (they skip a child's today).
- The order of the work, within the two limits above: nothing merges before the remoteness column exists, and the ABS
  site is offline until 4 January 2027.

### How it is checked

- The shares by route in a large drawn cohort, for a city practice and another, within counting error.
- The share on an anticoagulant by score, for F1's patients and these together: unchanged from F1's.
- No patient without AF changes: their records compared before and after for two seeds.
- Nobody has an irregular pulse, a medicine for AF or a problem-list line before the hospital's day.
- No anticoagulant from this step within 28 days after a stay that moves the creatinine, and no direct one below its
  limit or beside an antiplatelet.
- Every request in a summary's facts is in its text, in the place the facts say.
- Drawn examples of every route and branch in `out/review/`, for the maintainer.
- `docs/cohort.md`, the user guide (chapters 3, 9 and 10), the runbook, the code map, HANDOVER and ROADMAP follow.

## As built: F2 (2027-01-02)

Built to `docs/superpowers/plans/2027-01-01-atrial-fibrillation-hospital.md` on branch `atrial-fibrillation-f2`, Tasks 0
to 7. **Task 8, the remoteness area of each suburb, is not built**: the Bureau's site is offline until 4 January 2027.
Until then every practice has the shares of those outside the major cities, and this step is not merged. `FORMAT` stays
11. Of 6,000 patients (seeds 4 and 7) 187 changed, all with AF; nobody without it did.

### Measured

100,000 adults of a default cohort's kind (seeds 4 to 8, no children), once with every practice in a
city and once with none. New AF per 3,000 adults, with the 95% interval of the count:

| | City | Elsewhere |
|---|---|---|
| Found by the GP | 15.1 ± 1.3 | 20.7 ± 1.5 |
| Sent home from the emergency department | 5.1 ± 0.8 | 5.0 ± 0.8 |
| Admitted for the AF | 5.0 ± 0.8 | 3.3 ± 0.6 |
| Found during another admission | 4.1 ± 0.7 | 2.3 ± 0.5 |
| Of those sent home or admitted for it, sent in by the GP | 0.28 | 0.49 |

- **The GP's figures are above the table in "What a cohort will hold"** (14 and 18). The shares are right and that table
  was low: measured in the same way, the old share of 0.30 gives 10.6, where its column "Today" has 9.
- **Who gets an anticoagulant is as in F1**: at a score of 2 or more 0.87 of the GP's and 0.83 of the hospital's
  patients, from 85 0.69 and 0.68, at a score of 1 0.19 and 0.25, at 0 none. Each is within three standard errors.
- **Started by the hospital**, of those who get one and whose stroke score is the higher: 0.58 in the emergency
  department, 0.74 when admitted for it and 0.59 at a pneumonia (ruled 0.6, 0.8 and 0.6). During a stay for an acute
  kidney injury or heart failure it starts none.
- **The other admissions** were 196 for pneumonia, 14 for an acute kidney injury and 4 for heart failure; 0.57 of their
  summaries name the AF.

### To judge

**Two findings for the maintainer**, both ruled 2027-01-02.

- **A. The rate on arrival was faster than published. Ruled and built.** Of those sent home or admitted for it 0.80 in a
  city and 0.85 elsewhere were at 100 or more; the curve was fitted to 0.72 (Victoria's ambulances). The patients a GP
  sends in came from its part over 110 and the others from the whole curve, so the fast ones counted twice. Now the
  others' curve is moved down until all who come for it have 0.72 ("Likely close to reality, recommendation accepted"):
  a median of 105 in a city and 97 elsewhere. Measured as above: 0.72 and 0.70 at 100 or more, 0.16 and 0.17 under 90.
- **B. Nothing stopped a pulse at the bottom. Ruled and built** (`2027-01-02-slow-pulse-design.md`). Of the pulses in
  later notes 7% were below 50 and 2% below 40; the slowest was 20. 4% of patients had one below 40 in some note, and
  the note went on with the medicine for the rate, if one was taken, as "rate controlled". The rates at the ECG start at
  34 (4% of the GP's are below 50), as the curve fitted to GARFIELD-AF's quartiles has no lower end; they are as they
  were. The rate at discharge came off the same curve: 5% left the hospital below 50, the slowest at 34 on the
  metoprolol it started that day. Now nobody does who came with a faster one.

**On finding B**, as it was before that design:

- **The ruling**: "Pulse persistently below 50 would usually trigger clinical review and most likely reduction or
  cessation of rate limiting medication. Below 40, investigations would certainly start regarding causes beyond rate
  reducing medication - ?AV block. As a one off (first pulse below 50), at the very least the medication woudl be
  reviewed".
- **Most of the slow pulses are an error of the generator, not a finding in patients.** Of 2,812 outpatients with
  permanent AF 7.4% had a resting rate below 60 and 1.2% one of 110 or more ("Increased Heart Rate Is Associated With
  Higher Mortality in Patients With Atrial Fibrillation (AF)" <https://doi.org/10.1161/JAHA.115.002031>, abstract). Here
  17% are below 60. In a trial of bisoprolol and digoxin the treated rate was 75 and 77, with a standard deviation of 12
  ("Effect of Digoxin vs Bisoprolol for Heart Rate Control in Atrial Fibrillation on Patient-Reported Quality of Life"
  <https://doi.org/10.1001/jama.2020.23138>, abstract); here it is 17. A later pulse is the rate of one ECG plus the
  variation between visits, but one ECG has that variation in it already, so it is counted twice.
- **A trial outside the repository** (3,023 later pulses, seeds 4 to 8): with a usual rate below 75 brought halfway to
  75, 7.6% are below 60, 1.2% below 50 and 0.2% below 40, and 2.1% stay at 110 or more. Of 547 patients with a medicine
  for the rate 2.2% then have one pulse below 50, and none has two.
- **What is published on the response is little.** New Zealand's primary care guidance reviews a medicine for the rate
  after one to two weeks and refers a "symptomatic bradycardia which does not improve after reducing or withdrawing rate
  control medicines" (<https://bpac.org.nz/2024/af.aspx>). Of 92 patients with a second or third degree AV block on a
  beta blocker, verapamil or diltiazem it resolved in 41% once the medicine stopped, and was truly caused by it in 15%
  ("Drug-induced atrioventricular block: prognosis after discontinuation of the culprit drug"
  <https://doi.org/10.1016/j.jacc.2004.03.057>, abstract). No share of GPs who reduce or who stop was found.

**The calls of the plan**:

1. **The hospital's tests are what the patient's laboratory would have measured that day.** They are kept with the
   course, and only the summary and the GP's note state them.
2. **For another admission the day drawn is the day of admission**, and the AF is found 0 to 2 days later.
3. **A stay that is not over when the record ends is left out**, and the AF is not known yet (2 of 2,026 finds).
4. **A GP sends a patient in on a working day**: a drawn Sunday or public holiday moves to the next one.
5. **A beta blocker that a stay for heart failure starts is the medicine for the rate**: no digoxin beside it. *Accepted
   2027-01-02.*
6. **An admission the record already has counts only if the patient was 65 by then**; otherwise a pneumonia comes.
7. **Nobody arrives unidentified for an admission for AF**: they come with a symptom they describe.
8. *Turned down 2027-01-02* (no note over 110). A treated pulse now varies by a standard deviation of 9.
9. **The 28 days also hold where the kidney injury comes after the hospital's find** and before the GP's decision.
10. **At an acute kidney injury or heart failure the hospital adds no blood results**: that summary has its own.
11. **Requests that come with an AF named among the diagnoses are always under "Follow-up"**; `buried_share` applies to
    the request of an admission for AF.
12. **The NSAID that the GP stops** has the reason "not taken beside an anticoagulant".
13. **How long the symptom has lasted** is "a few days", "a week" or "two weeks", at equal chances.

**The calls made while building**:

14. **A later pulse falls by 15 only where the rate at discharge is 90 or more**, the rate the GP treats from. The
    design says "later notes lower it as F1's do", and every fall of F1's begins there. The rate at discharge has the
    medicine in it already, and a second fall took pulses down to 12.
15. **A clear abnormality among the hospital's own tests is repeated too**, six weeks after the GP's tests or visit.
16. **No routine kidney test follows an admission for AF** ("after hospital discharge"), as the design has the GP ask
    for nothing then.
17. **The anticoagulant is not changed for the kidneys before the GP's first visit after the hospital.**
18. **The GP's note after the hospital** names the hospital's results outside their interval and what is done about
    them, and announces the pain management review; the note of the results quotes the hospital's blood count and
    kidneys, "(hospital)".
19. **The hours**: the note that sends a patient in is written between 9 and 12, and nobody comes by themselves before 7
    or after 16, so that the hours in the department end on the same day. Evening arrivals are missing.
20. **An emergency summary and an admission's state every result outside its interval**, beside those always stated.
21. **"Admitted for monitoring and investigation"** also for a patient over 90 whose usual medicine for the rate went on
    and to whom none was added.
22. **The requests have no term of their own** (`within_days` is None): the summary gives only the GP's visit in 1 week.
23. **An anticoagulant the hospital started stands with its score in the clinical course also where the AF is not among
    the diagnoses.** That makes the hidden mention a little easier to see.
24. **"No anticoagulant was started while the kidney function settles" is part of the request**, so a summary that does
    not name the AF does not say why none was started, nor the rate at discharge.
25. **The hospital's creatinine and potassium are observations of the record, on the day tested**; its other results are
    in the summary's facts alone. Other kinds of observation would change a check of `cohort.sqlite`.
26. **A patient sent in on the very day of the yearly review** has one note of both, which `emergency.answers` does not
    name (about one in 100,000 adults).
27. **During a pneumonia the hospital's white cells are left out of the results the AF adds.** They were the patient's
    usual ones, beside the raised count of the same summary.
28. **The summary of an admission for AF states the rate on arrival** ("Ventricular rate on arrival 130."), also of a
    patient no GP sent in; the examples show only one who was.

**Known limits**, found by the review of the whole branch:

- A yearly review, a routine blood collection or a note of another course can fall on the day of the hospital or during
  the stay, as with every admission of an adult, and then shows the irregular pulse (#173).
- The note after the hospital and a yearly review of the same day are one note, which can give two blood counts.
- "Treatment in the department" names the medicine as one dose, also diltiazem CR and digoxin, beside the rate at
  discharge.

The drawn examples are in `out/review/adult_atrial_fibrillation_hospital_examples.md`, one patient for each of eleven
situations. They "appear realistic" (ruled 2027-01-02), also one medicine in the department: "One off medication in ED
and leaving decision on regular medication to GP is not that unusual". A patient who gets that dose and no regular
medicine is not built, as no share was found.
