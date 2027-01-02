# 6. Documents, admissions and hard cases

[Back to the guide](README.md)

Every document is rendered from the patient's record as it stood on the day it was written, so it
quotes that day's results and medicines and cannot contradict the record. Each document has a
**facts sidecar**: the problems, medicines, results, plan and any planted finding it states, as
data. The sidecar is the ground truth for labelling and for checking a rewrite. No sidecar says
what priority band a report should have.

The code is `cohort/documents.py` (which documents a record calls for, and when), with the
renderers in `notes.py`, `letters.py`, `scans.py`, `reports.py` and `discharge.py`. The parameters
are in `[reports]`, `[admissions]` and `[advice]` of `cohort.toml`, and in
`data/imaging_findings.toml`. Children's documents are in [chapter 7](07-children.md).

## Which documents, and when

| Document | When | Content |
|---|---|---|
| GP progress note | A few days after the latest routine results | Chronic condition management review in S/O/Results/A-P form: problems, medicines with strength and dosing, BP and pulse, results (HbA1c as `7.6% (60 mmol/mol)`), and a plan per problem. It names the GP Chronic Condition Management Plan item 967 from 1 July 2025, and GP Management Plan item 732 before that. A patient with no chronic condition has a plain "Results review" with no item |
| GP's notes of a new type 2 diabetes | At the diagnosis and at remission, when it is found during the history ([chapter 3](03-conditions.md#type-2-diabetes-found-during-the-history)) | The diagnosis, with the HbA1c, haemoglobin and ferritin that it rests on, what is started and what is requested; remission |
| GP's notes of a new chronic kidney disease | At the diagnosis, when it is found during the history ([chapter 3](03-conditions.md#chronic-kidney-disease-found-during-the-history)), and 2 to 4 weeks later where an NSAID was stopped | The diagnosis, with the eGFRs and uACR it rests on, the tests requested, what is stopped and started and the action plan; the pain management review |
| Urine microscopy and culture | With the tests of a new chronic kidney disease (and now and then for symptoms: below) | For the new diagnosis the request asks for casts: none seen, no growth, and red cells only in some of those found by their albuminuria ([chapter 3](03-conditions.md#chronic-kidney-disease-found-during-the-history)) |
| Renal ultrasound | Early in the history, for CKD G3b and worse; 1 to 4 weeks after a diagnosis made during the history, when 0.8 read as normal | Kidney lengths, echogenicity, obstruction. Kidneys of 14 to 22 cm full of cysts with polycystic kidney disease on record; with reflux nephropathy, scarred kidneys, the smaller 6.5 to 8.0 cm and the other 1 to 2 cm longer (the lengths are judgements) |
| GP's notes of a new AF (`-NOTE-AF1` and on) | At the diagnosis, when the GP finds it during the history ([chapter 3](03-conditions.md#atrial-fibrillation-found-during-the-history)); on the day the GP sends the patient to hospital for it, and 3 to 10 days after a hospital that found it (up to 13 where those days are not free); 4 to 8 days later with the results; 2 to 4 weeks after an NSAID was stopped; at the review after the echocardiogram; when the kidneys no longer allow the anticoagulant; within two weeks of a pulse below 50, where no other visit is due. One on the day of the yearly review is on that note, as for every course (`cohort/one_consultation.py`) | The symptom or the irregular pulse, the ECG with its rate, a medicine for the rate, the tests; the results, with what is done about each one outside its interval, both scores with their items, the anticoagulant started or why not, what stops; the pain management review, as after a new CKD; the echocardiogram's conclusion and what is done about it, the pulse, what goes on; the eGFR and the new anticoagulant; what is done about a slow pulse |
| Echocardiogram | With heart failure, but not in the 24 months after one for a new AF; 2 to 6 weeks after a new AF, where it looks for an atrial thrombus and keeps what an earlier one found | LVEF (reduced or preserved), diastolic function, left atrium (dilated in AF). For a new AF without heart failure a form of its own: a normal left ventricle (LVEF 55 to 65%), a left atrium mildly or moderately dilated, no significant valve disease |
| Cardiology letter | 2–6 weeks after the echo | Diagnoses, medicines, investigations, an impression quoting the echo, recommendations |
| Nephrology letter | 1–2 months after eGFR first falls below 30 | The cause: the named one on the problem list ("due to IgA nephropathy, biopsy-proven in 2007"), or else read off it (diabetes, hypertension, uncertain). Recommendations that depend on the record (continue or consider an ACE inhibitor or ARB; suggest an SGLT2 inhibitor if not on one) |
| Nephrology letter for albuminuria (an adult of a remote community who had post-streptococcal glomerulonephritis as a child) | 4 to 10 weeks after the urine report and ultrasound, where the GP refers ([chapter 3](03-conditions.md#chronic-kidney-disease-found-during-the-history)) | KDIGO's stage; that the cause is uncertain, and what to consider; what the urine and the scan showed; an ACE inhibitor or ARB; an SGLT2 inhibitor where the PBS pays for one at that kidney function (an ACR of 22.6 mg/mmol or more, an eGFR up to 90, four weeks on an ACE inhibitor or ARB); when to refer again |
| GP's notes of an IgA nephropathy | The first visit, the visit about the results and the visit about the nephrologist's second letter ([chapter 3](03-conditions.md#a-glomerular-disease-found-during-the-history)) | Visible blood or a dipstick, the tests asked for; the results and the referral; the diagnosis, its stage, the ACE inhibitor or ARB and the action plan |
| Urine microscopy and ultrasound of an IgA nephropathy | 2 to 3 days after the collection; 2 to 7 after the first visit | Dysmorphic red cells, 50 to 500 x10^6/L, casts in 3 of 10, no growth; normal kidneys, with no solid lesion or obstruction planted |
| Nephrology letters of an IgA nephropathy | 4 to 10 weeks after the referral; 2 to 4 weeks after the biopsy; 3 to 5 months after the diagnosis. All by one nephrologist | A biopsy planned; its result with the Oxford score, KDIGO's stage and the advice; prednisolone, or an SGLT2 inhibitor. The biopsy has no report of its own (ruled) |
| GP's notes of an ANCA-associated vasculitis (`-NOTE-AAV1` to `4`) | The first visit, the visit about the creatinine, the visit after the discharge, the kidney review 90 days or more after the admission ([chapter 3](03-conditions.md#anca-associated-vasculitis)) | Weeks of tiredness and weight loss, the tests asked for; the results, "?ANCA vasculitis", to hospital, what is not to be taken; the disease on the problem list and the antibody; chronic kidney disease with its stage and action plan, or kidneys that recovered |
| Urine microscopy of an ANCA-associated vasculitis (`-AAVU-1`) | 2 to 3 days after the collection | Dysmorphic red cells, 50 to 500 x10^6/L, with casts; no growth |
| Discharge summary of an ANCA-associated vasculitis | The day of the discharge, 8 to 16 days after the admission | The first document to name the disease, by its antibody; the biopsy, methylprednisolone and rituximab; the creatinine at its highest and at the discharge; the medicines, new, withheld and ceased; three actions for the GP (EUC, FBC and CRP every 2 weeks; no live vaccines; no NSAIDs), some stated in the course only |
| Nephrology letters of an ANCA-associated vasculitis | 6 to 8 weeks and about 6 months after the discharge, by one nephrologist | What was restarted and what stays stopped; remission, the stage of chronic kidney disease where it is on record, how long the prednisolone runs. They stand in place of the letter for an eGFR below 30 |
| Endocrinology letter | 1–3 months after HbA1c first exceeds 64 mmol/mol (not for a result of the first 6 months after a new diagnosis) | Intensification, education, monitoring |
| Fracture clinic letter (a child) | After each clinic visit, until the fracture has healed (see [chapter 7](07-children.md#letters)) | The fracture, the clinic's X-ray, the cast, advice, the next visit or the discharge; to the GP who referred |
| Paediatrician's letter (a child with ADHD) | After each visit, from the assessment that diagnoses ADHD (see [chapter 7](07-children.md#the-paediatricians-adhd-letters-part-4b)) | Progress, weight and height, the medicine plan (start, increase, continue or stop), who writes the scripts, the next review; to the child's GP, who files a change with a note "Correspondence: paediatrician" and changes the medicine list |
| Discharge summary | On the day of discharge after an admission | Diagnoses, presenting complaint, clinical course, investigations, medicines with what changed, follow-up and GP actions |
| Chest X-ray | Six weeks after pneumonia (80%); once for half of patients with COPD | Lungs, pleura, heart size, bones; after pneumonia, resolution or not |
| Knee X-ray | Once for 40% of patients with osteoarthritis | Joint space, osteophytes, effusion, bones |
| CT lumbar spine | Once for a quarter of patients with chronic back pain | Alignment, discs, canal, bones, retroperitoneum |
| Skin histology | A few days after an excision: 1% of patients a year at 18–44, rising to 8% at 75+ | Specimen, clinical notes, macroscopic and microscopic description, diagnosis |
| Urine microscopy and culture | 2–3 days after collection: 12–18% of women and 3–10% of men a year | Microscopy, culture, and for an organism its susceptibilities |

**Status.** How often each study is done is a **knob** for test data. The imaging rates lean on
BEACH (imaging at 25 per 100 knee osteoarthritis problems, 13% of back-complaint contacts, chest
X-ray the commonest single test) and the culture rate on BEACH order rates; the excision rate was
not looked up. The clinical wording is conservative and illustrative.

The document shapes follow the public Australian structures the design research identified:
RANZCR reporting guidance for imaging, the Australian Digital Health Agency's specialist letter
model, RACGP Standards criterion C7.1 for the GP's record, and the MBS rules for GP chronic
condition management plans (see [chapter 9](09-sources.md#structure-of-documents-and-messages)).

Histology and culture reports come from the patient's laboratory and are text, as an imaging
report is: an organism and its susceptibilities are in the text and the facts, not in coded
results. Coding them would need SNOMED CT-AU, whose licence the cohort avoids.

## Planted findings: the harder triage cases

Imaging and histology reports carry findings unrelated to why the study was asked for, drawn
from `data/imaging_findings.toml`, which is for clinical review like the other parameter files.

| Study | Actionable | Decoy |
|---|---|---|
| Renal ultrasound | solid renal lesion (CT recommended), abdominal aortic aneurysm 5.0–6.4 cm, moderate hydronephrosis | simple cyst (Bosniak I), small stable angiomyolipoma, "no sonographic evidence of malignancy" |
| Echocardiogram | apical LV thrombus (only with reduced LVEF), severe aortic stenosis | trivial pericardial effusion, "no intracardiac thrombus", aortic sclerosis without stenosis |
| Chest X-ray | pulmonary nodule, bulky hilum, consolidation not resolved six weeks after pneumonia | calcified granuloma, old healed rib fractures, "no pulmonary mass or suspicious lesion" |
| Knee X-ray | aggressive-appearing lucent lesion of the distal femur, subchondral insufficiency fracture | chondrocalcinosis, enchondroma |
| CT lumbar spine | abdominal aortic aneurysm, indeterminate sclerotic vertebral lesion, partly imaged solid renal mass | vertebral haemangioma, Schmorl's nodes, "no destructive bone lesion … to suggest malignancy" |
| Skin histology | invasive melanoma where a benign lesion or carcinoma was expected; carcinoma at the excision margin | mildly dysplastic naevus with "no melanoma" |
| Urine culture | *E. coli* (one in four resistant to trimethoprim), *Klebsiella pneumoniae*, *Enterococcus faecalis*, an ESBL-producing *E. coli* susceptible only to nitrofurantoin | mixed growth suggesting contamination |

- About 10% of renal ultrasounds and skin histology reports, 8% of echocardiograms, chest X-rays
  and lumbar CTs, and 4% of knee X-rays carry an actionable finding. A third of urine cultures
  grow an organism (illustrative: Australian resistance rates were not looked up).
- About 40% of actionable findings are **buried**: stated in the findings only, under a routine
  conclusion. A finding that replaces the line a conclusion rests on is never buried: a melanoma
  is always in the diagnosis.
- About 30% of reports carry a **decoy**: wording a keyword search would flag ("lesion",
  "thrombus", "malignancy", "effusion") that is benign or a negative statement.
- A report never contradicts itself: a buried hydronephrosis takes out the "No obstruction." line.

These shares are **knobs for test data, not prevalence estimates**. The facts sidecar lists every
planted finding with its placement (`conclusion` or `findings_only`) and whether it is actionable
or a decoy.

## Hospital admissions and discharge summaries

A patient has at most one admission in the history drawn at **illustrative** yearly rates
(`[admissions]`, the table). One for a new AF, or the pneumonia at which it is found, can come
beside it, and never begins within 60 days after it.

| Admission | Who | What changes in the record |
|---|---|---|
| Acute decompensated heart failure | Heart failure | The first missing of a loop diuretic, an SGLT2 inhibitor (eGFR 20+) and an MRA (eGFR 30+) starts at discharge |
| Acute kidney injury from gastroenteritis | CKD not on dialysis, or 65+ on an ACE inhibitor, ARB or diuretic | ACE inhibitor or ARB, diuretics, MRA, metformin, SGLT2 inhibitor and sulfonylurea withheld; the GP restarts them 3–8 weeks after discharge for 70%, never for the rest; an NSAID is stopped for good |
| Community-acquired pneumonia | 65 and over | None; a short antibiotic course on discharge (doxycycline with a penicillin allergy) |

The changes are in the record, so later results, notes and letters follow them. An acute kidney
injury runs its course in the GP's results: the creatinine at discharge is 1.2–1.5 times the
patient's usual level and settles with a time constant of 10 days (illustrative), and for 60 days
after discharge a low eGFR does not stage CKD or prompt a nephrology letter. A heart failure
decompensation does the same, more gently. Recovery is always complete.

**The summary** is written by a resident medical officer for the consultant, as in an Australian
public hospital. Its **GP actions** (repeat EUC within a week; recommence withheld medicines once
creatinine is back to baseline; repeat chest X-ray in 6 weeks) are the triage-relevant part, and
about 30% of them are **buried** in the clinical course while the follow-up section asks only for
a GP review. The hospital's own results (NT-proBNP, weights, creatinine, potassium, CRP, white
cell count, CURB-65) are in the summary's text and facts, not in the feed.

**A new atrial fibrillation in hospital** (`cohort/fibrillation_summaries.py`; [chapter
3](03-conditions.md#atrial-fibrillation-found-during-the-history)) brings one of three: the
emergency department's summary of an adult sent home (`-ED-1`, laid out as a child's), a discharge
summary of an admission for it, or a few lines in the summary of another illness, in 0.45 of those
in the clinical course alone. The facts of all three have `new_condition`: how and when it was
found, the rate, whether the summary names it, whether the GP is asked for anything, and what
started and stopped.

**A child sent home from an emergency department** brings a discharge summary of its own (part
4c, [chapter 7](07-children.md#the-emergency-departments-summaries-part-4c)): written by an
emergency medicine registrar at departure, with no admission, it says what the department found
and did, any course started, and the follow-up asked of the GP. It travels as the adult summary
does (REF^I12, `cohort.sqlite`), and its facts carry `emergency` instead of `admission`, so the
readers of an admission pass it by.

**A child admitted from the department** brings the ward's discharge summary when they go home
(part 4d, [chapter 7](07-children.md#the-wards-discharge-summaries-part-4d)): written by a
paediatric resident for a named consultant, in the order of the Commission's 2025 guideline,
with its recommendations to the GP near the top. It travels as the adult summary does, and its
facts carry `ward` instead of `admission`, so the readers of an adult's admission pass it by
too.

## Specialist letters, and a GP who acts on them

Specialist letters and discharge summaries are sent as HL7 REF^I12, as a GP receives them through
secure messaging ([chapter 8](08-identity-and-messages.md)).

For 60% of an endocrinologist's letters that advise a medicine, and 40% of a nephrologist's, the
GP starts it two to six weeks later (`[advice]`, knobs):

- after the endocrinologist's letter, the first of a GLP-1 receptor agonist, an SGLT2 inhibitor
  and insulin that the patient does not take and may take;
- after the nephrologist's, an ACE inhibitor or ARB where the letter said to consider one "if
  albuminuric and potassium allows" and the results say both (uACR in category A2 or above, and
  potassium **below 5.0 mmol/L**, a level the maintainer confirmed on 2026-12-01); otherwise an
  SGLT2 inhibitor where the letter suggested one. Where both are advised, the ACE inhibitor or ARB
  comes first, as Kidney Health Australia puts it (an order the maintainer confirmed on
  2026-12-01). The ACE inhibitor or ARB starts at the lowest strength the PBS lists for it (ruled
  2026-12-18).

The medicine is in the record from that day, so the results after it follow it. Everything before
its first day is exactly as it would have been, and a test holds that. Every patient whose HbA1c
passes 64 mmol/mol is referred, which is more than happens; so about a quarter of diabetic
patients have a medicine started on advice. The cardiologist's advice to up-titrate is not acted
on, because a dose never changes.

## Rewording by a local model

`--narrate MODEL` asks a local model (any OpenAI-compatible server: oMLX, ollama and others) to
reword each document in freer clinical prose, told the patient's pronouns from their gender and
who signs the document (a child's letters and summaries by their specialty). A rewrite is
**rejected**, and the template text kept, if it:

- drops or adds any number, or changes a person's name;
- adds a character the template does not use (markdown, `µ`, `≥`, typographic spaces);
- drops a medicine, an allergy, a problem or a planted finding;
- in a discharge summary: drops the diagnosis up to a comma, semicolon or bracket (most have
  none, so all of it; a hyphen may be written as a space);
- in a nurse's note: parts a dose from its brand, dose number, batch or site, changes a dose
  number, drops or adds a centile, names a brand the note does not, drops a vaccine named as
  outstanding, or no longer says a dose is overdue or outstanding;
- in a child's acute note: changes a number, the problem or a medicine.

The document records whether the rewrite was kept. Codes never pass through the model. The design
research's rule is that a model may narrate state but never invent it.

## What a document never contains

- **A priority band.** No document or sidecar says how urgent it is.
- **A fact not in the record.** Every value, medicine and finding a document states is in its
  sidecar and in the record.
- **Real identifiers of real organisations.** Laboratories, practices, clinics and hospitals are
  synthetic, and their HPI-Os are derived from their names ([chapter 8](08-identity-and-messages.md)).
