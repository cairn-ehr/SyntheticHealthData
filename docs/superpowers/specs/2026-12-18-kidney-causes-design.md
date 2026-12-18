# The causes of kidney disease: glomerulonephritis and APSGN

Status: **proposal, for the maintainer's rulings** (2026-12-18). Nothing is built. Issue 120.

## Intent

The cohort's chronic kidney disease is an eGFR below 60 and nothing more: no cause is drawn, the urine is never
active, and no patient has a glomerular disease. The maintainer, 2026-12-18:

> we will have to model disease processes that lead to renal failure, such as the various types of
> glomerulonephritis, and especially APSGN which is very common in all indigenous communities in Australia

A reader of results never meets what these diseases send to a practice: red cells and casts in a urine, a low C3, a
positive ANCA beside a rising creatinine, a biopsy report in a nephrologist's letter. This part gives the cohort the
diseases, and those results with them.

The research is in `research_notes/Open issues, November 2026/`: `kidney_causes.md` (the causes and their shares,
cited below as "causes" with its section), `kidney_causes_apsgn.md` ("APSGN") and `kidney_causes_glomerular.md`
("glomerular": how a GP finds the other glomerular diseases, and what follows). Each figure there says how it was
read; several are from an abstract only.

## What the cohort holds today

Measured on three default cohorts (3,000 patients each, seeds 1 to 3, `adult-onset-ckd-build` at 3f1acdd):

- **A cohort is one practice in one place.** Its suburb is drawn by the Census count, and its patients live there or
  nearby. Of 40 seeds, 17 practices are in New South Wales and 1 in the Northern Territory. There is no remoteness,
  and no option that places a practice.
- **Aboriginal and Torres Strait Islander status** is drawn by state and age: 106 of 7,222 adults (1.5%; all three
  practices happen to be in New South Wales) and, for the cohort of seed 1, 16 of 600 children.
- **Kidney disease**: 578 adults (8%). 52% have hypertension, 25% diabetes, 37% neither. In general practice the
  shares are 80%, 30% and 16% (MedicineInsight, 44,259 patients; causes, section 3): the cohort ties kidney disease
  to hypertension too loosely (lodged as issue 124).
- **The cause** appears once, in the nephrologist's letter (225 of the 578 have one), and is made up on the day:
  "most likely related to diabetes and hypertension" for a patient with those, else "of uncertain cause".
- **The urine report** (microscopy and culture) gives leucocytes, erythrocytes and epithelial cells. Erythrocytes are
  raised only with an infection. Casts are stated only in the urine of a new diagnosis, as "none seen". There is no
  dipstick, no red cell morphology, no complement, ASOT, anti-DNase B, ANA, ANCA or anti-GBM, and no biopsy report.
- **Children** have impetigo and tonsillitis (75 and 252 notes in seed 1), a children's ward with its discharge
  summary (967 summaries in the three cohorts), and parents who are patients of the same practice.

## What the research found

| Question | Figure | Source |
|---|---|---|
| Cause of kidney failure, new patients on dialysis or transplant, 2025 | diabetic 36%, glomerular 19%, hypertension or renovascular 11%, hereditary 8%, tubulointerstitial 6% | ANZDATA 49th Report (causes, 1) |
| The same, First Nations against others, 2020 to 2024 | diabetic 69% v 35%, glomerular 11% v 20%, hypertension 6% v 13%, hereditary 2% v 8% | ANZDATA 48th Report (causes, 1) |
| Glomerular disease by type, of those | IgA nephropathy 33%, FSGS 22%, vasculitis 9%, lupus 5%, membranous 4%, anti-GBM 2% | the same; the session's arithmetic |
| Cause in patients of renal clinics | renovascular or hypertension 30%, diabetic 25%, glomerulonephritis 12%, genetic 5%, uncertain 11% | CKD.QLD, 7,060 patients (causes, 3) |
| Cause of stage 3 kidney disease in general practice | **not published**: only the conditions beside it | causes, 3 |
| New biopsy-proven glomerular disease, adults, per 100,000 a year | 5.3 in all (IgA 1.41, FSGS 1.02, crescentic 0.73, lupus 0.69, membranous 0.65, ANCA 0.47); 12 at 45 and over | Queensland 2002 to 2011; New South Wales linked data (causes, 4) |
| APSGN, confirmed, per 100,000 a year, Northern Territory | Aboriginal children under 15: 124; Aboriginal adults 4.8; other children 6.6 | Chaturvedi 2018 (APSGN, 1) |
| APSGN elsewhere | First Nations children of the Torres Strait and Cape York 390; New South Wales under 20, all children, 2.2 | Cropp 2025; Muscatello 2001 (APSGN, 1) |
| Where the Territory's cases live | very remote 65%, remote 24%, outer regional 10% | NT Disease Control Bulletin 2025 (APSGN, 1) |
| What comes before it | skin sores 52% to 69%, sore throat 27% to 35%, scabies 12% to 14% | APSGN, 3 |
| How it shows | hypertension 79% to 86%, visible or moderate haematuria 77% to 95%, facial oedema 50% to 65%, low C3 92% | APSGN, 3 |
| Admitted to hospital | 76% to 92% of notified cases | APSGN, 3 |
| After it | C3, visible haematuria and blood pressure normal by 6 to 8 weeks; microscopic haematuria for up to 2 years | APSGN, 5 |
| Years later, one remote community | 1 in 5 of those aged 10 to 39 had had it; overt albuminuria 13% against 4% (odds ratio 6.1) | White 2001, Hoy 2012 (APSGN, 6) |
| Notifiable | Northern Territory (1991), Western Australia (2017), Queensland (2023); nowhere else | APSGN, 2 |

Not found: a rate for Aboriginal and Torres Strait Islander children in cities and towns; a rate by remoteness (only
the shares of cases); the prevalence of a known glomerular disease; the cause of stage 3 kidney disease.

## What the figures mean for a cohort

The session's arithmetic, for a default cohort of 2,400 adults and 600 children over three years.

- **Acute APSGN is nearly absent.** A practice has 16 Aboriginal and Torres Strait Islander children (seed 1) to
  about 25 (4% of 600, the national share at their parents' age). At the Territory's rate, which is that of remote
  communities, that is 0.06 to 0.09 cases; the other 575 children add 0.04 to 0.11. About one default cohort in six
  to ten would hold one case.
- **It belongs to a remote community practice**, which the generator cannot make. There, 600 Aboriginal children
  would have 2 to 7 notified cases in three years, four or more times as many found only on a urine test, and one
  adult in five would have had it as a child.
- **A known glomerular disease** is rare but present: at the published rates, 0.4 to 0.9 new diagnoses per cohort,
  and (incidence times some 20 years, a guess) 2 to 6 adults who already have one.
- **A cause can be drawn where a source gives one**: for the 15 or so adults with kidney failure (ANZDATA: about 5
  diabetic, 3 glomerular, 2 hypertensive, 1 hereditary) and the 75 or so a nephrologist has seen (CKD.QLD). For
  stage 3 in general practice no source gives a cause.

## Goals

- **The kidney disease of a patient a nephrologist has seen has a cause**, drawn at published shares, and everything
  about that patient agrees with it: the problem list, the letter, the urine, the ultrasound.
- **A glomerular disease shows in the results**: red cells in the urine with their morphology and casts, albumin,
  and the blood tests of its work-up.
- **APSGN in a child is an event in the record**: the sores, the presentation, the urgent tests, the hospital, the
  penicillin, the contacts, the follow-up until the C3 is normal.
- **A glomerular disease can be found during an adult's history**: haematuria with albuminuria, the work-up, the
  referral, the biopsy, the letter, the treatment.

## Non-goals

- A remote community practice as a whole: its diabetes, kidney disease, rheumatic heart disease and scabies are not
  at national rates either. Ruling 1 asks how far to go.
- A cause for stage 3 kidney disease that no nephrologist has seen. The GP's record says what it says today.
- The immunosuppression a nephrologist gives, as medicines with doses and monitoring. The letter names it; ruling 6
  asks whether it joins the medicine list.
- Rheumatic fever and rheumatic heart disease, which share the streptococcus and the communities.

## Anti-goals

- A rate invented where none was published, passed off as a figure. A knob for test data is named as one.
- A disease on the problem list that nothing else in the record shows.
- A document that says a test was requested whose result never comes.

## Approaches

Five parts, each small enough to rule on and build by itself. The order is ruling 2.

**A. The cause of known kidney disease.** Each adult with kidney failure, or whom a nephrologist has seen, gets a
cause at ANZDATA's or CKD.QLD's shares, with the First Nations shares where they apply. A glomerular cause has its
biopsy in the past, named on the problem list ("IgA nephropathy, biopsy 2019"); polycystic disease has its
ultrasound and reflux nephropathy its scarring. The letter states the drawn cause. Reaches every cohort (about 75
patients); needs no new test.

**B. The results that show it.** Urine microscopy with red cell morphology and casts; a dipstick in the GP's note;
a panel of C3, C4, ASOT and anti-DNase B, and one of ANA, anti-dsDNA, ANCA and anti-GBM, with the units and
intervals of Australian laboratories (glomerular, sections 2 and 3). New analytes in the feed: ReportTriage must
know them. Needed by C and D; with A it makes the urine of a glomerular patient active.

**C. APSGN in a child.** Two to four weeks after sores, or one to two after a sore throat: puffy face, dark urine,
high blood pressure. The GP's note, the urgent tests (B), the admission and its summary, benzathine penicillin by
weight, the notification where there is one, the brothers and sisters who are patients examined, the weekly checks
and the review at 6 to 8 or 12 weeks. Whether any cohort has a case is ruling 1.

**D. A glomerular disease found in an adult.** IgA nephropathy as the common case and ANCA vasculitis as the urgent
one: haematuria with albuminuria on a routine urine, the work-up (B), the referral, the biopsy, the nephrologist's
letter, an ACE inhibitor or ARB (started low). Rare at published rates: most cohorts have none or one.

**E. APSGN years ago.** An adult's "post-streptococcal glomerulonephritis in childhood" on the problem list, and the
albuminuria that follows it more often. Only a remote practice has the patients (ruling 1).

Considered and set aside: one cause for every patient with kidney disease by ANZDATA's shares (they are the causes
of kidney failure, not of an eGFR of 52 at 78 years); planting glomerular disease at a share chosen for test data
without saying so.

## To rule

1. **Where do APSGN cases come from?** At published rates a practice in a city has almost none.
   - (a) *A remote practice*: an option that places the practice in a remote community of the Northern Territory,
     the Kimberley or Cape York and the Torres Strait, with that community's share of Aboriginal and Torres Strait
     Islander patients and APSGN at its published rate (parts C and E). Everything else stays at national rates,
     which is wrong for such a community and would be said so.
   - (b) *Published rates wherever the practice is*, by status and state. True to the figures; most cohorts have no
     case. A knob multiplies the rate for test data.
   - (c) *Both.*

   Proposed: (c), the remote practice as an option and never by default. It is the only way a cohort shows what the
   maintainer described.
2. **The order.** Proposed: A, then B with C, then D, then E. Or APSGN first (B with C), if that matters most.
3. **Who gets a cause (part A)?** Proposed: those with kidney failure and those a nephrologist has seen, because
   those are the patients the two sources describe. Or every patient with kidney disease, with "uncertain" and
   "hypertensive" common, on shares that would be the maintainer's judgement.
4. **A glomerular disease with an eGFR of 60 or more.** Most IgA nephropathy is found there, by haematuria and
   albuminuria. The cohort has no kidney disease above 60. Proposed: part D brings it in as kidney disease stage 1
   or 2 by albuminuria, for those patients only; part A stays below 60.
5. **Which protocol for APSGN (part C)?** The Territory gives penicillin to every household contact aged 12 months
   to 14 years; the Kimberley only to those with sores. Proposed: the protocol of the practice's state, and in a
   state where it is not notifiable the child is sent to hospital and no contact is traced.
6. **Immunosuppression on the medicine list (part D)?** Proposed: named in the nephrologist's letter only, as
   "managed by the renal unit", until medicines given by a hospital are modelled.

After the rulings each part gets its own design, with drawn examples of every note and report for the maintainer to
judge before it is built.

## What a builder would need (parts A and B, in outline)

- `ConditionEntry` already carries a label and an ICD-11 entity: a glomerular disease is a condition of its own
  beside the kidney disease row, so no column changes (database format 10 stays).
- A cause is drawn once per patient from a stream of its own, so every other patient is what they were.
- `letters._nephrology_letter` states the drawn cause in place of the one it makes up.
- `reports.urine_culture` already takes `casts`; red cell morphology is one more sentence of the microscopy.
- New analytes need a LOINC code each (`hl7_codes.py`), an interval, and ReportTriage's check after the feed
  changes.

## Risks

- **The research has gaps** that bear on rulings 1 and 3: no rate outside remote communities, no prevalence of known
  glomerular disease. Each would be a judgement, marked as one.
- **Several figures were read from an abstract only** (Marshall 2011, Chong 2023, White 2001, Hoy 2012, the
  Queensland biopsy series). The notes say which; they are to be checked at the source before they become
  parameters.
- **A remote practice with national rates for everything else** misleads a reader who takes it for a model of such a
  community.
