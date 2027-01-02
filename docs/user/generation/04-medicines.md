# 4. Medicines, allergies and treatment in 2025

[Back to the guide](README.md)

Children's medicines are in [chapter 7](07-children.md). The parameters here are in
`[treatment]`, `[treatment_targets]`, `[treatment_groups]`, `[prescribing]`, `[dosing]`,
`[past_medicines]`, `[allergies]` and `[coding]` of `cohort.toml`, and in the `[medicines]`
section of `cohort_calibration.toml`; the code is `cohort/medicines.py` and `cohort/history.py`.

A medicine is drawn in three steps: **whether** the patient takes a class of medicine, **which
drug** of that class, and **which strength**, with its directions and codes.

## Whether a patient takes a class: treatment in 2025

`[treatment_targets]` gives, for each condition, the share of patients who take each class in
**calendar year 2025** (the maintainer's ruling of 2026-11-28, issue 24: "We aim at representing
2025 and extrapolate til then"). A test holds the cohort to these shares. The probabilities in
`[treatment]` were fitted to reach them and are lower than the shares, because a class is often
drawn for another condition the patient has.

### How the 2025 shares were reached

No source gives these shares for 2025: Australian patient-level prescribing data stop between
2016 and 2023, and the use of SGLT2 inhibitors, GLP-1 receptor agonists and heart failure
medicines changed a great deal since. So each share starts from the latest Australian patient
count or share and is carried forward by the change in PBS supply.

The tool `python -m synthetichealthdata.cohort.pbs_trend FOLDER` sums PBS months of supply by
class and calendar year from the PBS Date of Supply files (July 2020 to June 2026), counting a
60-day prescription as two months and a fixed-dose combination towards each ingredient's class:

| Months of supply, millions | 2021 | 2023 | 2025 | Change 2021 to 2025 |
|---|---|---|---|---|
| Metformin | 9.19 | 9.96 | 10.87 | ×1.18 |
| Sulfonylureas | 2.08 | 2.03 | 2.01 | ×0.97 |
| DPP-4 inhibitors | 4.04 | 4.20 | 4.26 | ×1.05 |
| SGLT2 inhibitors | 3.42 | 5.04 | 7.78 | ×2.28 |
| GLP-1 receptor agonists | 1.30 | 2.41 | 3.43 | ×2.65 |
| ACE inhibitors and ARBs | 38.88 | 40.81 | 42.64 | ×1.10 |
| Sacubitril with valsartan | 0.51 | 0.75 | 1.01 | ×1.98 |
| Mineralocorticoid antagonists | 0.84 | 1.01 | 1.29 | ×1.54 |
| Statins | 32.98 | 36.55 | 40.58 | ×1.23 |
| Direct oral anticoagulants | 6.20 | 7.27 | 8.37 | ×1.35 |
| Digoxin (prescriptions) | 0.31 | 0.30 | 0.28 | ×0.92 |

General-practice record studies (MedicineInsight) count only what one practice prescribed, and
read lower than PBS counts of the same year. Where both exist, the PBS count was used. **Every
share below is an estimate for clinical review, good to about 5 points.**

### The shares

| Condition | Class | 2025 | How it was reached |
|---|---|---|---|
| Type 2 diabetes | none | 14% | ABS NHS 2022: 13.7% took no action for their diabetes; BEACH 2015: 15.2% |
| | metformin | 68% | 1.14 million people in late 2023 (PBS DUSC, June 2024), carried forward and set a little lower because metformin is also supplied for other reasons. **Kept by the maintainer (2026-11-28)** until better statistics exist: their observation is that metformin use in general practice is falling slightly as semaglutide prescribing rises, often outside the PBS indication |
| | sulfonylurea | 14% | 0.24 million people (same source); supply flat |
| | DPP-4 inhibitor | 23% | 0.37 million people; supply up 1% |
| | SGLT2 inhibitor | 32% | 0.43 million people; supply up 37% by 2025, less the share on the heart failure and kidney listings taken to be for people without diabetes |
| | GLP-1 receptor agonist | 22% | 0.25 million people; PBS supply gives 19%, raised because nearly half of GLP-1 use is private (Falster et al. 2026) |
| | insulin | 16% | ABS NHS 2022: 24.0% of people with diabetes took insulin daily, less those with type 1 |
| | statin | 62% | 57.6% in WA general practice to January 2022 (Mnatzaganian et al. 2024); 60% in ANDA 2022 |
| | ACE inhibitor or ARB | 52% | 48.3% in MedicineInsight 2019 (Wallace et al. 2025) |
| Hypertension | none | 13% | A judgement between two bounds from ABS NHS 2022 linked to the PBS |
| | ACE inhibitor or ARB, calcium channel blocker, thiazide | 72%, 33%, 17% | Of people dispensed an antihypertensive in July 2023: 83%, 38%, 19% (PBS antihypertensive utilisation report, November 2024). Half of treated patients take one class, 35% two, 15% more |
| | beta blocker | 16% | A judgement below the 26% of those dispensed an antihypertensive for any reason |
| High cholesterol | statin | 70% | A judgement: no Australian figure was found |
| CKD (eGFR < 60) | ACE inhibitor or ARB | 60% | 55.3% in 2016 (Bezabhe et al. 2020); 65.2% over 2011–2020 (Wallace et al. 2025) |
| | statin | 52% | 46.1% in 2016; 54.4% over 2011–2020 (same sources) |
| | SGLT2 inhibitor | 16% | 4% in 2020–21, before the kidney listing (Neuen et al. 2024); 18.5% of hospital patients with eGFR below 45 in 2024–25 (Wynter et al. 2026) |
| Atrial fibrillation | anticoagulant | 60% | **The maintainer's ruling of 2026-11-28**, from 52.0% in Australian general practice in 2018 (Bezabhe et al. 2021, MedicineInsight), extrapolated; a straight-line trend gives 62% |
| | beta blocker | 50% | Rate or rhythm control fell from 72% to 60% over 2009–2018 while beta blockers rose (Bezabhe 2021) |
| | digoxin | 10% | 29% in 2009 and 15% in 2018 (same source); prescriptions down a further 8% to 2025 |
| Heart failure | ACE inhibitor, ARB or sacubitril with valsartan | 70% | SHAPE study (general practice 2013–2018), with sacubitril with valsartan a third of these from PBS data |
| | beta blocker | 50% | 34% on one indicated for heart failure (SHAPE), 50% on any (BEACH 2015). 65% where the ejection fraction is reduced, 35% where preserved: a judgement |
| | loop diuretic | 60% | 57% (SHAPE); 70% on any diuretic (BEACH 2015) |
| | mineralocorticoid antagonist | 25% | About 17% (SHAPE), supply up about 40% to 2025. 38% reduced, 12% preserved: a judgement |
| | SGLT2 inhibitor | 40% | 20% of people on PBS heart failure medicines in June 2023; supply on the heart failure listing about tripled by 2025 |
| Ischaemic heart disease | statin, beta blocker, ACE inhibitor or ARB | 78%, 50%, 65% | Assembled from Lee et al., *Heart* 2019 (abstract only) and Livori et al., *Heart Lung Circ* 2024. **The weakest of the further conditions** |
| | antiplatelet | 72% | An estimate: three quarters, less those who take an anticoagulant instead |
| | long-acting nitrate; glyceryl trinitrate | 10%; 30% | Derived from 2025 PBS supply over the adults reporting ischaemic heart disease |
| Asthma | reliever; corticosteroid with LABA; corticosteroid alone | 83%, 47%, 12% | Reddel et al., *Med J Aust* 2026 (5,427 adults in 2021) |
| COPD | no maintenance inhaler | 35% | PBS post-market review of COPD medicines, 2017 |
| | triple; corticosteroid with LABA; LABA with LAMA; LAMA alone | 25%, 20%, 10%, 10% | Derived from 2025 PBS supply over the adults reporting COPD |
| | reliever | 60% | A judgement |
| Depression | antidepressant | 60% | Between 69.5% of patients aged 40+ with recorded depression (Jahan et al. 2022) and 29.4% of people with any mental disorder (ABS NSMHW 2020–22); set so that depression and anxiety together account for the antidepressants supplied in 2025 |
| Anxiety | antidepressant | 51% | Derived as above |
| Reflux | proton pump inhibitor | 80% | 83.1 per 100 reflux problems managed (Miller et al., *Aust Fam Physician* 2015, BEACH) |
| Osteoarthritis; back pain | regular paracetamol | 25%; 16% | ABS NHS 2022, Table 27.3 |
| | NSAID | 20%; 15% | 20.5 per 100 knee osteoarthritis problems (Bennell et al. 2021); back pain a judgement |
| | opioid | 8%; 12% | 9.1% on long-term opioids (Black-Tiong et al., *BMJ Open* 2021); the split a judgement |
| | pregabalin | 3%; 11% | Derived from 2025 supply, 52% of users with a back problem (Schaffer et al. 2021); osteoarthritis a guess |
| Hypothyroidism | levothyroxine | 95% | By construction: the prevalence is that of treated hypothyroidism |
| Osteoporosis | denosumab, bisphosphonate or zoledronic acid | 55% | A judgement: osteopenia is mostly untreated |

Full references, with DOIs, are in [chapter 9](09-sources.md#treatment-in-2025), and every
figure for the further conditions, with how it was read, in
[`research_notes/Open issues, November 2026/conditions_and_treatment.md`](../../../research_notes/Open%20issues%2C%20November%202026/conditions_and_treatment.md).

### Rules that shape treatment

- **Diabetes by severity.** Second-line classes are commoner the higher the untreated HbA1c, and
  the mildest diabetes (untreated HbA1c below 50 mmol/mol) is managed by diet alone.
- **Never together.** A DPP-4 inhibitor and a GLP-1 receptor agonist; an antiplatelet and an
  anticoagulant (as in AF with stable coronary disease; the year after a stent is not modelled).
- **Kidney function limits** (`[prescribing.min_egfr]`, in mL/min/1.73 m²): metformin 30,
  GLP-1 receptor agonists 15, SGLT2 inhibitors 20, spironolactone and eplerenone 30, sacubitril
  with valsartan 30, apixaban 25, dabigatran 30, rivaroxaban 15, NSAIDs 30. No medicine is drawn
  below its limit, so AF with advanced kidney disease is anticoagulated with warfarin.
- **Diltiazem** is drawn for nobody but a patient with asthma whose new AF is fast
  ([below](#medicines-of-a-new-atrial-fibrillation)).
- **A deliberate exception** (`[prescribing.below_limit]`): a quarter of the patients for whom
  an SGLT2 inhibitor is drawn below its eGFR limit take it all the same (never on dialysis), a
  handful in a cohort of 2,000. This follows the maintainer's observation from the emergency
  department (2026-11-28) that SGLT2 inhibitors are prescribed in CKD even when the eGFR no
  longer allows them; how often is not known, so the 25% is a knob, not the maintainer's figure.
- **NSAIDs above an eGFR of 30** are not prevented, so NSAIDs with CKD, an ACE inhibitor or a
  diuretic occur, as they do. The progress note then says "NSAID use to be reviewed".
- **Heart failure.** Only the beta blockers indicated for it are drawn (bisoprolol, carvedilol,
  metoprolol succinate, nebivolol). Sacubitril with valsartan only with a reduced ejection
  fraction, as the PBS restricts it. Finerenone is not drawn.
- **Asthma** is never treated with a long-acting bronchodilator without a corticosteroid, and
  asthma with COPD is treated as its own group (`[treatment_groups]`).
- **Recently started.** 15% of medicines were started in the last 90 days, the "recently
  started medicine" that ReportTriage weighs.
- **Only prescribed medicines are in the record.** Paracetamol, ibuprofen, aspirin and
  salbutamol bought over the counter are not, nor are the proton pump inhibitors taken without
  recorded reflux (about a third of them: Miller et al. 2015).

## Which drug of a class

Within a class, the drug follows **PBS prescription shares for the latest complete financial
year, 2025–26**, from the PBS Date of Supply data (`shd-refdata fetch pbs-date-of-supply`). For
each class, prescriptions are summed by drug over the class's ATC codes in `cohort.toml`, and
drugs below 2% of the class are dropped. The financial year overlaps calendar 2025 by half; the
maintainer accepted the overlap on 2026-11-28. For example:

- ACE inhibitors and ARBs: perindopril 27%, telmisartan 18%, candesartan 18%, irbesartan 14%,
  ramipril 12%, olmesartan 7%, valsartan 3%;
- statins: rosuvastatin 58%, atorvastatin 38%, simvastatin 4%;
- anticoagulants: apixaban 57%, rivaroxaban 30%, warfarin 9%, dabigatran 4%;
- antidepressants: escitalopram 22%, sertraline 21%, mirtazapine 12%, venlafaxine 12%,
  fluoxetine 10%, desvenlafaxine 8%, duloxetine 7%, citalopram 5%, paroxetine 3%;
- proton pump inhibitors: pantoprazole 50%, esomeprazole 34%, rabeprazole 10%, omeprazole 6%.

**Two classes are not drawn by prescriptions,** because prescriptions mislead for them, and
`cohort.toml` lists their weights instead:

- **antiplatelets**: aspirin is mostly bought without a prescription, so aspirin 77% and
  clopidogrel 23% is an estimate; ticagrelor is not drawn, because it is taken with aspirin for a
  year and not alone;
- **bone medicines**: denosumab is two prescriptions a year and a weekly tablet thirteen, so
  shares are of people in 2025: denosumab 82%, risedronate 9%, alendronate 5%, zoledronic acid 4%.

Opioid shares are of prescriptions, so short courses weigh as much as regular use. This is
flagged for review.

**PBS permission.** PBS data is used under a permission the project assumes, on the
maintainer's instruction of 2026-11-27, while written confirmation is sought (the maintainer
held written permission to reuse PBS data for an earlier product). Until it arrives, every
cohort's manifest carries a caution saying so ([docs/refdata.md](../../refdata.md#permissions-beyond-the-licence)).

## Strength, directions and codes

- **Strength** is drawn from the drug's PBS prescription shares by form and strength in 2025–26: for
  example apixaban 5 mg 72% and 2.5 mg 28%; rosuvastatin 10 mg 38%, 20 mg 25%, 5 mg 24%, 40 mg 14%.
  Forms below 5% of a drug's prescriptions are left out. A strength is drawn by its share of
  prescriptions, not by what it is for, and **a dose is not adjusted to the patient**: the share on
  apixaban 2.5 mg is right for the cohort, but it is not given to those whose age, weight and
  creatinine call for it. The one exception is an anticoagulant started for an AF that the GP finds
  during the history: it has the label's dose ([below](#medicines-of-a-new-atrial-fibrillation)).
- **Directions** are in `[dosing]`: daily unless the drug says otherwise; an extended-release
  form is written "XR"; where a drug's forms are taken differently the directions follow the
  form (modified-release paracetamol three times a day, a glyceryl trinitrate patch daily).
- **Form** is worded as the PBS item words it. An injected medicine or a patch has no strength,
  because its PBS item gives the content of a pen or patch, not a dose or rate. A combination's
  strengths are rounded as it is prescribed (sacubitril with valsartan 49 mg/51 mg).
- **PBS item.** Each medicine carries the PBS item for its strength (`pbs_item`).
- **Drugref moiety.** Each single-substance medicine is coded with a drugref moiety: a UUIDv5 of
  its FDA UNII, derived as drugref derives it. UNIIs were read from FDA's substance register
  (GSRS) on 2026-11-28 and 29. A salt or ester is coded as its base, a prodrug as itself.
- **Left uncoded on purpose:** 5% of medicines (a knob: no figure for typed or imported
  medicines in Australian prescribing software was found), and every fixed-dose combination of
  two or more substances, because the coding the cohort targets carries one moiety per medicine.

## Past medicines

A record also holds medicines that were stopped or replaced, each with the day it stopped and,
where the record says, why. PBS data record no reason for stopping, so **every reason is a
judgement**. On 5,000 patients (seed 5) there are about 570 such entries, a third with no reason.

| What | Share | Evidence |
|---|---|---|
| ACE inhibitor stopped for cough, replaced by an ARB | 7% of patients now on an ARB | About 10% of people on an ACE inhibitor stop it for cough (4–19% in trials) |
| A statin changed for another | 28% of patients on a statin | Talic et al., *Cardiovasc Drugs Ther* 2022 (PBS 10% sample); muscle aches as the reason for a quarter is a judgement |
| Metformin stopped for diarrhoea or nausea | 11% of diabetic patients not on it | About 5% of those who start it (a UK review) |
| An SGLT2 inhibitor stopped | 18% of diabetic patients not on one | 28% stopped within 12 months (Ofori-Asenso et al., *Adv Ther* 2019, PBS data) |
| A calcium channel blocker stopped for ankle swelling | 3% of hypertensive patients not on one | About 6% on amlodipine (trials) |
| A statin stopped and not replaced | 40% of patients with dyslipidaemia and no statin | A judgement from 45% stopping within a year at 65 and over (Ofori-Asenso et al., *Br J Clin Pharmacol* 2019) |
| Warfarin before a direct oral anticoagulant | Every such medicine the record would start before its PBS listing | Listed for AF on 1 August 2013 (rivaroxaban) and 1 September 2013 (apixaban, dabigatran): PBS DUSC, June 2016 |

A replaced medicine ends the day its replacement starts, so results follow it: the check of
electrolytes after starting the ARB is in the feed. The medicines in this table are of the first six
conditions. Of the classes that only the further conditions have, three are ever stopped: a regular
NSAID, at a new kidney disease or a suspected glomerular disease, in hospital with an acute kidney
injury or a vasculitis of the kidneys, and when an anticoagulant starts for a new AF; an
antiplatelet, at that last start; and the paracetamol of a pain management review, where the record
later starts another, with "dose changed" or "changed to" as the reason.

## Medicines to stop smoking

Some adults on record as current smokers have one course of a medicine to stop during the history
(`[risk_factors.quitting]`; ruled 2026-12-25). It is on the medicine lists of the time, and changes
no result.

| What | Ordinary | Remote community | Evidence |
|---|---|---|---|
| Start one in a year | 8% of smokers | 17% | PBS supply in 2025 over the smokers who see a GP, with two supplies of patches a person (a judgement); Talking About The Smokes 2012–13 |
| Varenicline / nicotine patches / bupropion | 35 / 56 / 9% | 30 / 67 / 3% | The same |
| Stop after the first pack | varenicline 60%, patches 50% | the same | Gobarani et al., *Addiction* 2022; the patches' follow from the two supplies |

Below an eGFR of 30 patches are given instead of either tablet, and beside an antidepressant, an
opioid, insulin or a sulfonylurea instead of bupropion (a judgement). Nicotine replacement bought
without a prescription is not on record.

## Medicines of a new atrial fibrillation

For a patient whose AF the GP or a hospital finds during the history ([chapter
3](03-conditions.md#atrial-fibrillation-found-during-the-history); `[onset.atrial_fibrillation]`,
`cohort/fibrillation.py`; ruled 2026-12-29 and 2027-01-01). Of 452 patients of the GP 137 start a
medicine for the rate and 312 an anticoagulant; of 234 whom a hospital found 218 and 167, and the
hospital itself starts 88 of the anticoagulants. A hospital prescribes by the same table.

| Medicine | Directions | Who |
|---|---|---|
| Metoprolol tartrate 50 mg | half a tablet twice daily | A rate of 90 or more at the ECG, without asthma, heart failure or a beta blocker already |
| A beta blocker of heart failure | its lowest strength | The same, with heart failure |
| Diltiazem CR 180 mg, controlled release (PBS 1312C) | daily | The same, with asthma and no heart failure |
| Digoxin 62.5 micrograms | daily | The same, with a beta blocker already, or with both asthma and heart failure; nobody who takes digoxin already |
| Apixaban | 5 mg twice daily; 2.5 mg from 80 with a creatinine of 133 umol/L or more | By its share of the three on the PBS |
| Rivaroxaban | 20 mg daily; 15 mg below an eGFR of 50; not started below 30 | The same |
| Dabigatran | 150 mg twice daily; 110 mg from 75 or at an eGFR of 50 or less | The same |
| Warfarin | as directed by INR; the first weeks' tests are in [chapter 5](05-pathology.md) | Only where the kidneys allow none of the three |

**The kidneys of the day decide** (ruled 2026-12-30). At the first later result below the drug's
limit (an eGFR of 30 for dabigatran, 25 for apixaban, 15 for rivaroxaban) the GP changes it, the day
after the report, for one by the same table: "changed to warfarin". Below 25 only rivaroxaban is
within its label, and that with a specialist's review, so the GP's choice is warfarin. A result that
a stay in hospital still moves changes nothing.

The dose is the label's, not the lowest strength (ruled). The anticoagulant carries its PBS item
only where the restriction is met (age 75 or over, high blood pressure, diabetes or heart failure on
record); it is otherwise on the list without one. The day it starts an antiplatelet and an NSAID
stop ("stopped when an anticoagulant started"). An NSAID that a hospital stopped and the patient still
takes is stopped by the GP ("not taken beside an anticoagulant"). Paracetamol starts at the pain management review
that follows a stopped NSAID, where none is taken that day. One that the record starts later takes
over from it, also in a tablet with codeine: nobody has two (ruled 2026-12-30; the same after a new
CKD).

**One beta blocker at a time** (ruled 2026-12-30). Where the record starts a beta blocker of its own
later, for heart failure or high blood pressure say, the one started here stops that day: "changed
to carvedilol", or "dose changed" where it is the same drug in another strength. An identical
prescription runs on. It happens to about 1 in 100 of these patients.

## Medicines of IgA nephropathy

For a patient whose IgA nephropathy is found during the history ([chapter
3](03-conditions.md#a-glomerular-disease-found-during-the-history)). The ACE inhibitor or ARB is one of
those of the class, at its lowest strength. The nephrologist starts the rest on one day, for nine
months (`[iga.medicines]` in `data/glomerular.toml`; ruled 2026-12-27):

| Medicine | Directions | Who |
|---|---|---|
| Prednisolone 5 mg tablets (PBS 1917X) | 40 mg once daily for 2 months, then 5 mg less each month | 0.4 of those the rule allows |
| Trimethoprim 160 mg with sulfamethoxazole 800 mg (PBS 2951H) | one tablet three times a week | with prednisolone, unless the allergy list has sulfonamides |
| Calcium with colecalciferol | one tablet daily | with prednisolone |

The dose is KDIGO's reduced one, at 80 kg and over. The list has the prednisolone as one row with its
whole plan in the directions and no strength of its own. Nobody starts an SGLT2 inhibitor for the
kidneys with prednisolone or after it.

## Medicines of ANCA-associated vasculitis

For a patient whose vasculitis is found during the history ([chapter
3](03-conditions.md#anca-associated-vasculitis)). The hospital starts them, and the record has them
from the day of the discharge (`[anca.medicines]` in `data/glomerular.toml`; ruled 2026-12-27):

| Medicine | Directions | Until |
|---|---|---|
| Prednisolone 5 mg tablets (PBS 1917X) | the renal unit's reducing plan: 30 mg daily in week 2, down to 5 mg from week 15 | week 52; open in the record, with the end planned, where the history ends first |
| Rituximab, intravenous | six-monthly, renal unit; no PBS item of the practice's | the end of the history |
| Trimethoprim 160 mg with sulfamethoxazole 800 mg (PBS 2951H) | one tablet three times a week | the end of the history; none with an allergy to sulfonamides or an eGFR under 15 at the discharge |
| Calcium with colecalciferol | one tablet daily | the prednisolone stops |

The dose of prednisolone is KDIGO's reduced one for 50 to 75 kg, the weeks counted from the
methylprednisolone in hospital. Cyclophosphamide is not drawn.

**At the admission** an NSAID and an SGLT2 inhibitor stop for good ("stopped in hospital: vasculitis
of the kidneys"), and an ACE inhibitor or ARB, a diuretic and metformin are withheld ("withheld in
hospital: kidney function"). With the nephrologist's first letter each withheld medicine starts
again, the same one at the strength it had, if the latest eGFR is at or above the medicine's own
limit and, for an ACE inhibitor or ARB, the potassium is under 5.0; otherwise its reason becomes
"stopped: kidney function after vasculitis", and nothing of its class follows it. A medicine that
comes back stops on the day it was to stop anyway (changed for another of its class, say), and one
that was to stop before the letter does not come back. A medicine the record would have started from
the admission on is left out if it is an NSAID or an SGLT2 inhibitor, if it is of a withheld class
and would start before the first letter, or if the kidneys do not allow it.

## Allergies and adverse reactions

Each patient has an `allergy_status`: `recorded`, `none_known`, or `not_asked` (5%; the RACGP
Standards ask for at least 90% to be recorded). On 5,000 patients (seed 5), 21% have an entry,
1.5 each on average, and 8.2% have one for a penicillin. No general-practice study of allergy
records exists, so the overall rate is a judgement between two South Australian figures.

| What | Value | Evidence |
|---|---|---|
| Any entry, by age | 12%, 17%, 21%, 24%; ×1.3 for women, ×0.7 for men | Judgement between 22% of SA adults reporting a drug allergy (Yuson et al., *Intern Med J* 2022) and 15.6% with a reaction in SA's hospital record (Foreman et al., *Pharmacol Res Perspect* 2020) |
| Penicillins | a third of entries, 9% of patients | 9.3% of adults (Yuson 2022) |
| Opioids | 13% of entries | 22% of drug reactions in the hospital record, halved for general practice (a judgement) |
| Other antibiotics | cephalosporins 6%, sulfonamides 7%, macrolides 4%, tetracyclines 4% | Australian hospital antibiotic labels (Trubiano et al., *Med J Aust* 2016) |
| Foods and other | 19% and 6% | 21.8% of recorded reactions were not drugs (Foreman 2020); single foods, latex and contrast are judgements |
| Reaction recorded | antibiotics: not known 39%, rash 25%, … | Trubiano 2016, Box 3; opioids from Inglis et al. 2021 |
| Recorded as an "allergy" | 85%; penicillins 95%, opioids 65% | Foreman 2020 and Inglis et al.: a record often calls an intolerance an allergy |

Rules that keep the record consistent:

- A medicine stopped for an adverse effect is always on the list, documented the day it was
  stopped, and is not started again in hospital.
- An entry is never drawn against what the patient takes: no opioid entry for a patient on an
  opioid, no NSAID or aspirin entry for a patient on one. So the cohort does **not** yet test a
  reader's allergy check with a contraindicated prescription.
- The hospital's antibiotic for pneumonia respects the list: doxycycline, not amoxicillin, for a
  patient with a penicillin entry.
- An adult whose food allergy is recorded as anaphylaxis has one 300 microgram adrenaline device on
  the medicine list, from the day the entry was recorded (the maintainer, 2026-12-16, issue 105).

## Medicines that act on results

Medicines move results: an ACE inhibitor raises potassium, a statin lowers LDL, each
glucose-lowering class lowers HbA1c, antidepressants lower sodium a little and NSAIDs raise
creatinine a little. An effect builds over a medicine's first fortnight. The effects are in
[chapter 5](05-pathology.md#how-medicines-move-results). Medicines started after a hospital
admission or on a specialist's advice are described in [chapter 6](06-documents.md).
