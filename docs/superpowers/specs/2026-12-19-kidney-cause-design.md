# The cause of known kidney disease (part A of the kidney causes)

Status: **ruled on 2026-12-19 and 2026-12-20**; the cause (A1), its medicines (A2) and its dependence on age and sex
are built. Issue 120.

## Intent

Part A of `2026-12-18-kidney-causes-design.md`, whose rulings of 2026-12-19 settle who gets a cause (those with
kidney failure and those a nephrologist has seen) and that an immunosuppressive medicine which is prescribed is on
the medicine list. Today the nephrologist's letter makes its cause up from the problem list ("most likely related to
diabetes and hypertension", or "of uncertain cause"), and nobody has a glomerular or an inherited disease. After
this part such a patient has a cause, drawn at published shares, and the record agrees with it: the problem list,
the letter, the ultrasound, the medicines.

The research is in `research_notes/Open issues, November 2026/`: `kidney_causes.md` ("causes", with its section)
and `kidney_causes_immunosuppression.md` ("medicines"). Each figure there says how it was read.

## What the cohort holds today

- **Kidney failure** (`esrf`): every patient at G5, half of them on dialysis (`haemodialysis`). About 15 adults in a
  default cohort of 2,400. No patient has a transplant.
- **Seen by a nephrologist**: `documents.py` writes the letter once an eGFR is first below 30, which is also the
  handbook's criterion for referral. About 75 adults in a default cohort have such a letter.
- **The letter's cause** (`letters._nephrology_letter`): diabetes, hypertension, both, or uncertain, read off the
  problem list on the day.
- **The ultrasound** (`scans.renal_ultrasound`): small echogenic kidneys at G4 and G5, nothing else.
- **A medicine** is a class with drugs at PBS shares; no class is an immunosuppressant.

## What the research found

The cause of kidney failure (those starting dialysis or transplanted, Australia; "causes" 1) and of kidney disease
in a kidney clinic (CKD.QLD, nine Queensland public clinics, median eGFR 37; "causes" 3):

| Cause | Kidney failure, 2025 | The same, First Nations, 2020-24 | Kidney clinic |
|---|---:|---:|---:|
| Diabetic kidney disease | 36% | 69% | 24.6% |
| Glomerular disease | 19% | 11% | 12.2% |
| Hypertension or renovascular disease | 11% | 6% | 30.1% |
| Inherited (polycystic disease above all) | 8% | 2% | 5.4% |
| Tubulointerstitial (reflux nephropathy among them) | 6% | 3% | within "other" |
| Other and miscellaneous | 17% | 9% | 16.7% |
| Uncertain or not reported | 4% | 1% | 11.1% |

- Half of those starting dialysis have diabetes, and 45.4% of the clinic's patients. So of the patients *with*
  diabetes, the cause is diabetic in 72% (36 of 50) at kidney failure and 54% (24.6 of 45.4) in the clinic.
- **The glomerular diseases** among those starting dialysis in 2025: IgA nephropathy 33%, focal segmental
  glomerulosclerosis 22%, glomerulonephritis not further named 11%, ANCA vasculitis 9%, lupus nephritis 5%,
  membranous nephropathy 4%, the rest 16% between them. Three quarters had a biopsy.
- **Who is still on an immunosuppressant** more than five years after the biopsy ("medicines" 1.2, 2.2, 5.2; North
  American clinics): 11% with IgA nephropathy, 33% with focal segmental glomerulosclerosis, 25% with membranous
  nephropathy. In lupus nephritis most are still on a glucocorticoid and another agent at ten years. In ANCA
  vasculitis maintenance runs 18 months to 4 years and a glucocorticoid 40 months on average. No Australian figure.
- **What the PBS lists** ("medicines" 8.2, read on pbs.gov.au on 2026-12-19): prednisolone, azathioprine,
  mycophenolate, tacrolimus, ciclosporin and hydroxychloroquine are on the general schedule without restriction, so
  a GP can prescribe them and a pharmacy dispenses them. Rituximab is given in hospital and never dispensed.
- **An SGLT2 inhibitor** is not subsidised for kidney disease in lupus nephritis, ANCA vasculitis, or anyone on an
  immunosuppressant for their kidneys ("medicines" 8.4).
- **Recording**: the RACGP's Standards ask a practice to record the medicines others prescribe ("medicines" 10).

Not found: a cause by age (only that glomerular and inherited disease dominate in the young, diabetic disease at 55
to 75 and renovascular disease after 65); who is still treated once the eGFR is below 30 or on dialysis; an
Australian share on any agent in a given year.

## Goals

- **Every adult with kidney failure, and every adult with an eGFR below 30, has a cause**, at the shares above.
- **The cause agrees with the record**: a diabetic cause only in a patient with diabetes, a hypertensive one only
  with hypertension.
- **A named disease is on the problem list**, with the year it was found: "IgA nephropathy" from the year of the
  biopsy, "Polycystic kidney disease", "Reflux nephropathy".
- **The letter and the ultrasound say the same**: the letter names the cause and the biopsy; the kidneys of
  polycystic disease are large and full of cysts, those of reflux nephropathy scarred and unequal.
- **An immunosuppressant that is prescribed is on the medicine list**, whoever supplies it, with what goes with it.

## Non-goals

- A cause for kidney disease with an eGFR of 30 or more (the kidney design's ruling 3).
- Red cells and casts in the urine, and the blood tests of a glomerular disease: part B.
- A glomerular disease found during the history, with its course of treatment: part D.
- **A kidney transplant.** Half of the non-Indigenous people living with kidney failure have one, and they are the
  immunosuppressed kidney patients a GP sees most. The cohort has none. A part of its own (issue 127).
- A dose that changes. A patient is on the maintenance dose throughout the history (as issue 123 for every adult).

## Anti-goals

- A cause the record contradicts: diabetic kidney disease without diabetes.
- An immunosuppressant on the list of a disease that is not treated with one.
- An SGLT2 inhibitor beside an immunosuppressant.
- Any other patient changed. The cause is drawn from a stream of its own.

## Approaches

**1. The letter only.** The drawn cause replaces the made-up one in the letter. Nothing else changes. Smallest; but
the ruling on immunosuppression then has nothing to act on, and the problem list contradicts the letter.

**2. The cause in the record** (proposed). The goals above: problem list, letter, ultrasound, medicines. No new
test and no new message, so ReportTriage's reading does not change; the database keeps format 10.

**3. The cause with its history.** As 2, and with the past written out: the biopsy report, the letters of the years
before, the course of treatment. Much of it lies before the history starts, where the cohort writes nothing for
any other condition. Set aside: part D writes this for a disease found *during* the history.

## To rule, and the rulings

1. **Who is on an immunosuppressant, and which?** These patients have long-standing disease and an eGFR below 30;
   the figures are for all patients more than five years after their biopsy. Proposed, as a judgement to correct:

   | Disease | On the list | Share |
   |---|---|---|
   | Lupus nephritis | hydroxychloroquine 200 mg daily | all |
   | | mycophenolate with prednisolone 5 mg daily | two thirds, and none on dialysis |
   | ANCA vasculitis | azathioprine with prednisolone 5 mg daily, or rituximab six-monthly at the hospital | one half if found in the last four years, and none on dialysis |
   | Focal segmental glomerulosclerosis | prednisolone | none below an eGFR of 30 |
   | Membranous nephropathy | rituximab, tacrolimus | none below an eGFR of 30 |
   | IgA nephropathy | prednisolone, a course of 6 to 9 months | none below an eGFR of 30 |

   The reasoning: once the eGFR is below 30 the damage is scarring, and treatment is stopped in the diseases
   confined to the kidney; lupus and vasculitis are diseases of the whole body and stay treated. That reasoning is
   the session's, not a source's. With it a default cohort has one patient on an immunosuppressant, or none.
2. **What goes with it?** Proposed: trimethoprim with sulfamethoxazole 160/800 mg three times a week while on
   azathioprine or mycophenolate with prednisolone, or within six months of rituximab; calcium and vitamin D with
   long-term prednisolone. No proton pump inhibitor added for it (no source gave one).
3. **Rituximab on the list.** It is infused in hospital every six months and never dispensed. Proposed: on the
   medicine list as "rituximab 500 mg intravenous infusion, six-monthly, renal unit", with no PBS item of the
   practice's, as the Standards ask for a medicine others give.
4. **A diabetic or hypertensive cause on the problem list?** The letter names it. Proposed: no new line ("Type 2
   diabetes" and "Chronic kidney disease" are there already); only a glomerular, inherited or reflux cause is a
   line of its own. Or "Diabetic kidney disease" as a line, if that is how the maintainer's lists read.
5. **Does the cause depend on age?** No source gives a figure. Proposed: no, until the drawn examples show whether
   an 85-year-old with polycystic disease and an eGFR of 25 reads wrongly; then a tilt of the maintainer's judging.

The maintainer ruled on 2026-12-19:

1. **Who is on an immunosuppressant, and which?** *Ruled:* "run some background research". That research is in
   (`kidney_causes_advanced.md`) and does not support the table above; what replaces it is under "A2, the
   medicines" below and awaits the maintainer's ruling. So the part is built in two: **A1, the cause** (problem
   list, letter, ultrasound), and **A2, its medicines**.
2. **What goes with it?** *Ruled as proposed:* "that's quite common". Trimethoprim with sulfamethoxazole, and calcium
   with vitamin D on long-term prednisolone; their doses at an eGFR below 30 are part of the research.
3. **Rituximab on the list.** *Ruled as proposed.*
4. **A diabetic or hypertensive cause on the problem list?** *Ruled as proposed:* the letter names it; no new line.
5. **Does the cause depend on age?** *Ruled as proposed:* no, until the drawn examples show otherwise. They did: on
   2026-12-20 the maintainer ruled that it follows published ages ("As built: the cause by age and sex", below).

The session's own calls, to correct if wrong:

- "Seen by a nephrologist" is an eGFR below 30 at any time in the history: the cohort's rule for the letter.
- A patient with kidney failure takes the registry's shares (the First Nations column for an Aboriginal or Torres
  Strait Islander patient); every other takes the clinic's, which has no such column.
- A patient with diabetes has a diabetic cause in 72% (kidney failure) or 54% (clinic); the rest, and everyone
  without diabetes, take the other causes in proportion. A hypertensive cause is drawn only with hypertension.
- A glomerular cause is named for the three quarters who had a biopsy, by the registry's shares of type; the other
  quarter is "Glomerulonephritis" with no biopsy. The types outside the five named are "Glomerulonephritis" too.
- Inherited is polycystic kidney disease; tubulointerstitial is reflux nephropathy; "other" and "uncertain" read
  "of uncertain cause" in the letter, as now.
- The year a disease was found is drawn 5 to 25 years before the history starts; the registry gives no distribution.
- No SGLT2 inhibitor with lupus nephritis, ANCA vasculitis or an immunosuppressant.

## What a builder would need

- A module of its own (`kidney_cause.py`): `drawn(seed, record) -> Cause | None`, pure, from
  `stream(seed, "kidney cause", id)`. `simulate.py` is at 499 lines and takes one call at most.
- `[conditions.*]` entries for the six named diseases and the two structural ones, each with an ICD-11 entity read
  from WHO's API, and `[kidney_cause]` in `cohort.toml` with the shares and their tables.
- `[medicines.*]` classes for hydroxychloroquine, mycophenolate, azathioprine, prednisolone, trimethoprim with
  sulfamethoxazole, calcium with vitamin D, each with its UNII; `medicines._dosed` finds the PBS item.
- `letters._nephrology_letter` reads the cause from the record; `scans.renal_ultrasound` takes it.
- `note_plans.py` and `rendering.py` name the new conditions where they name the others.
- Tests first: the shares on 20,000 adults; no diabetic cause without diabetes; every other patient's digest
  unchanged; the pinned cohort of 120 moved only where a patient has a cause.
- Drawn examples in `out/review/` of each cause: problem list, letter, ultrasound, medicine list.

## A2, the medicines: what the research found, and the proposal (accepted 2026-12-20)

The research the maintainer asked for is `kidney_causes_advanced.md` ("advanced"). It does not support the table
proposed under ruling 1, which is withdrawn.

- **No Australian data on medicines, and none anywhere for an eGFR below 30 off dialysis.** What exists describes
  people on dialysis in the United States and France.
- **Lupus nephritis on dialysis** (United States, 2,654 people starting dialysis; advanced 1.1b): 27.5% on
  hydroxychloroquine and 51% on a corticosteroid at the start; 25% and 39% stay on them (last dose a median of
  10 mg of prednisone a day); 15% on mycophenolate, azathioprine or a calcineurin inhibitor. In France a third were
  on more than 5 mg of prednisone or an immunosuppressant at the start and a sixth after three years. One centre
  gave hydroxychloroquine as 200 mg daily to 76% and 400 mg to 24%. KDIGO has no rule for stopping; EULAR: on
  dialysis, immunosuppression "guided by extra-renal manifestations".
- **ANCA vasculitis on dialysis** (France, 229 people; advanced 1.2b): off treatment 23% at the start, 42% at one
  year, 53% at three, 62% at five. KDIGO 2024: consider stopping after three months on dialysis without disease
  outside the kidney. Maintenance runs 18 months to 4 years in any case, and the cohort's causes were found 5 to
  25 years ago.
- **IgA nephropathy, focal segmental glomerulosclerosis, membranous nephropathy**: guidelines avoid
  immunosuppression at an eGFR below 30 (advanced 1.3 to 1.5). The 11%, 33% and 25% still treated are of patients
  at every stage.
- **Doses at an eGFR below 30** (advanced 1.6): hydroxychloroquine cut by a quarter to a half (200 mg daily);
  trimethoprim with sulfamethoxazole one 160/800 mg tablet daily at a creatinine clearance of 15 to 25 and not
  below 15, with care for the potassium beside an ACE inhibitor or ARB; calcitriol, not calcium with
  colecalciferol, where the calcium is low.

So among the patients of A1 an immunosuppressant is rare. Proposed, as a judgement for the maintainer, who
accepted it on 2026-12-20 ("accepted"):

| Disease | On the medicine list | Share |
|---|---|---|
| Lupus nephritis, not on dialysis | hydroxychloroquine 200 mg daily | all (the guideline; no figure) |
| | prednisolone 5 mg daily | a half (no figure off dialysis; 39% to 51% on dialysis) |
| Lupus nephritis, on dialysis | hydroxychloroquine 200 mg daily | a quarter |
| | prednisolone 5 mg daily | two fifths |
| ANCA vasculitis, the kidney-limited diseases | none | found 5 to 25 years ago; avoided below an eGFR of 30 |

No mycophenolate or azathioprine (15% on dialysis in one registry, and no figure off it), so no prophylaxis with
them; no SGLT2 inhibitor with lupus nephritis. That is about one patient in a default cohort, a woman or a man
alike until the cause depends on sex. The immunosuppressed kidney patients a GP sees more often are those with a
transplant (issue 127) and those newly diagnosed (part D), where the ruling on the medicine list will bite.

## As built: A1, the cause (2026-12-19)

`cohort/kidney_cause.py`, `[kidney_cause]` and eight `[conditions.*]` in `cohort.toml`, 13 tests in
`tests/test_kidney_cause.py`. Measured on 12,000 adults (seed 4): 391 are eligible (103 with kidney failure, 288
with an eGFR below 30 and none), and 87 have a named cause: IgA nephropathy 22, polycystic kidney disease 19,
chronic glomerulonephritis 17, focal segmental glomerulosclerosis 15, lupus nephritis 5, reflux nephropathy 4,
ANCA-associated vasculitis 3, membranous nephropathy 2. That is about 78 and 17 in a default cohort.

Where the build differs from the calls listed above, each time towards the source:

- **The source tables were read a second time** (`kidney_causes_advanced.md`, part 2), which changed two figures:
  1,701 of the registry's 3,374 new patients had diabetes (not "half"), so a diabetic cause with diabetes is 0.71,
  not 0.72; and ANCA-associated vasculitis is 53 of the 625 (8.5%), three of the 56 being ANCA-negative.
- **Only the named causes are drawn.** Hypertensive, other and uncertain causes are what is left, and the letter
  reads them off the problem list as before. So nothing new is stored: a named cause is a condition, and the
  database keeps format 10.
- **Polycystic disease and reflux nephropathy take their own rows** of the registry's last report with them (2020:
  5% and 2%), not the wider "inherited" (8%) and "tubulointerstitial" (6%) of 2025.
- **Reflux nephropathy is not drawn below kidney failure**: the clinic registry has no figure for it.
- **The glomerular diseases take the registry's shares as they stand** (IgA nephropathy 33%), and the 27% outside
  the five named are "Chronic glomerulonephritis". The five named are stated as biopsy-proven. A separate draw for
  "had a biopsy" would have cut IgA nephropathy to a quarter, which the table does not say.
- **The year found** is never after the kidney disease was recorded, nor before the 18th birthday unless the kidney
  disease was.
- **Kidney disease found during the history** (issue 20) has no named cause from before it.

Checked: on 5,000 adults (seed 11) and 3,000 patients with children (seed 13) only the patients with a named cause
differ from the commit before (51 and 28); of the 120 pinned adults one does (SHD000057, polycystic kidney disease).
ReportTriage (main 09d93f1) on 600 patients, seed 1: its 9 database tests pass, 2,096 messages read, none rejected.

What the examples show, for the maintainer (`out/review/kidney_cause_examples.md`): the patients' median age is 77,
because the cohort's advanced kidney disease is that of the old, where a registry's IgA nephropathy reaches kidney
failure at a mean of 48; and lupus nephritis is as likely in a man as in a woman. Both follow from ruling 5 as it
stands (no dependence on age, until the examples show otherwise).

## As built: A2, the medicines (2026-12-20)

`kidney_cause.medicines_for` and `[kidney_cause.medicines]`: the table above as it stands, each medicine an entry
of the medicine list from the day the cause was found, with its PBS item (1512N, 1917X; read at pbs.gov.au on
2026-12-20) and coded as other medicines are. Seven more tests. Measured on 12,000 adults (seed 4): of 5 patients
with lupus nephritis 4 take hydroxychloroquine and one of them prednisolone too.

- **The medicines are drawn after the history's results**, as the cause is, and act on none of them.
- **The PBS items of an SGLT2 inhibitor for kidney disease exclude polycystic kidney disease** as well as lupus
  nephritis and ANCA-associated vasculitis ("medicines" 8.4). The nephrologist's letter no longer suggests one to
  such a patient (`no_sglt2_inhibitor`); A1's letters did. A patient who already took one keeps it: with diabetes or
  heart failure it has another PBS item, and the few who took it for the kidneys alone are left as they are. The
  maintainer on 2026-12-22 (issue 132), asked whether such a patient takes one: "Happens on occasion, eg if heart
  failure the predominant factor in a patient's health - so yes, some will (rare)". Since the review of pull request
  130 the letter does not say "Continue the SGLT2 inhibitor for kidney protection" to them.
- **No class in `[medicines]`**: the two entries carry their own item and strength, as a child's medicines do,
  because the PBS calibration cannot be generated again without the PBS data, which this machine does not hold.

Checked: on 5,000 adults (seed 11) the only patients who differ from the commit before are 4 of the 5 with lupus
nephritis.

## As built: the cause by age and sex (2026-12-20)

The maintainer on the drawn examples: "median age seems wrong (too old) - please research and adjust. Lupus
nephritis should follow published age distribution too". This replaces ruling 5. The research is
`kidney_cause_age.md` ("ages"); the four tables that became parameters were read again at their source.

What the research found:

- **No Australian report crosses cause with age.** A paper on the registry does, the other way round (ages 1:
  ANZDATA 1989 to 2021, the ages within each cause), which gives the cause within each age by division. Of adults
  starting dialysis or transplanted at 20-39 a glomerular disease was the cause in 45%, at 40-59 in 26%, at 60-79
  in 18%, at 80 or more in 14%; polycystic kidney disease in 3%, 10%, 5% and 2%.
- **Not on dialysis**, one of CKD.QLD's clinics shows cause by age as pie charts with no numbers (ages 5). Measured
  by counting pixels, which gives the four percentages the text prints to within a point: glomerulonephritis 28%
  under 35, 13% at 55-64, 3.5% at 75-84; genetic renal disease 33%, 6% and 3%.
- **Each glomerular disease has its age and sex** at the start of dialysis (ages 2; United States, 84,301 adults):
  lupus nephritis a median of 39 (29-50) and 18% men; IgA nephropathy 44 (33-57), 68% men; focal segmental
  glomerulosclerosis 51 (38-65); membranous nephropathy 59 (47-71); vasculitis 66 (54-75). Australian figures agree
  where one exists.
- **How old the whole group is** (ages 4): people on dialysis in Australia a median of about 65; people with a first
  eGFR of 15 to 29 in Tasmania a median of 81. So the cohort's patients with an eGFR below 30 are rightly old (median
  78), and its dialysis patients are too old (median 80; issue 129; dialysis follows age since: "As built: dialysis by
  age").

What was built (`kidney_cause.table_for`, `glomerular_weights`; `[kidney_cause.by_age]`, `glomerular_age`,
`glomerular_male`):

- **Each share is multiplied by a factor of the patient's age band**: how much commoner the cause is at that age
  than at all ages, in the source with ages. The levels stay ANZDATA's of 2025 and CKD.QLD's. A diabetic cause has
  its factor too, since it sets what is left for the others.
- **Which glomerular disease** is weighted by how common the patient's age is for the disease and by the share of
  its patients who are of the patient's sex.
- **The registry of dialysis now describes the patients on dialysis only.** A patient at stage 5 who is not on
  dialysis takes the clinics' shares, as CKD.QLD's patients are those not on dialysis. A1 gave such a patient the
  registry's shares, which are of people who started dialysis or were transplanted.

Calls the session made, for the maintainer to overrule:

- **Sex is used for every glomerular disease**, not only lupus nephritis: the same table gives it, and the
  maintainer asked for age.
- **The ages of a disease's patients are read as a normal distribution** from the median and quartiles.
- **The patient's age when the history starts stands for the age at the start of dialysis**, which the registries
  give. A patient living with an eGFR of 25 at 70 is counted as the registry counts one starting dialysis at 70.
- **The clinic's factors are measured from a chart**, of one clinic's patients at every stage.
- **Aboriginal and Torres Strait Islander patients take the same factors**; no source separates them by age.
- **Reflux nephropathy keeps one share at every age**: no Australian source gives its age.

Measured on 12,000 adults (seed 4), before and after: 87 and 52 with a named cause (54 expected by the shares);
median age 78 and 66; 10 and 19 under 65. Of the 5 eligible patients under 45 all 5 have a named cause, of the 33
aged 45 to 64 14, of the 113 aged 65 to 74 19, of the 240 aged 75 or more 14. Lupus nephritis: 3 women aged 51, 58
and 67. So a default cohort has about 11 patients with a named cause where it had 17. Checked: on 5,000 adults
(seed 11) 49 patients differ from the commit before, every one of them a patient a cause is drawn for; of the 120
pinned adults one (SHD000057, a man of 66: IgA nephropathy where he had polycystic kidney disease).

**Why they are still older than a registry's patients.** The registries' ages are of people starting dialysis. The
cohort's patients are mostly living with an eGFR below 30 in general practice, nine in ten of them 65 or older, as in
the community. At each age the share with a named cause now follows the sources; there are few young patients to have
one. Two things would add them, each a part of its own: the ages of the cohort's dialysis patients (issue 129; built,
below) and kidney transplants (issue 127), which is where the young patients with these diseases are.

## As built: dialysis by age (2026-12-20)

The maintainer on the redrawn examples: "The redrawn examples look more realistic. Dialysis should depend on age"
(issue 129). Half of the patients at stage 5 when the history starts were on dialysis, at every age.

**Approaches.**

1. *Fit the share by age until the dialysis patients' ages match ANZDATA's Table 2.7* (what issue 129 proposed).
   Rejected: the cohort has too few patients at stage 5 under 65 for any share to do it (the share would pass 1),
   and a fitted share cites nothing.
2. *A published share by age (built).* AIHW's linked registry and death records give new kidney failure in 2021
   with and without dialysis or a transplant, per 100,000: under 55, 5.6 and 0.4; 55 to 64, 22.6 and 4.0; 65 to
   74, 36.7 and 13.1; 75 and over, 32.7 and 145.3. The treated shares are 0.93, 0.85, 0.74 and 0.18, and 0.50 over
   all ages (12.5 and 12.6), which is the flat share the cohort had.
3. *A kidney clinic's yearly rate of starting dialysis at stage 5* (Mahmood 2017, Table 2: 64.7% under 75, 10.6% at
   75 and over). A rate and not a share, one state's clinics, two bands. It agrees in direction and size.

**What was built**: `prevalence.dialysis_share` reads `[conditions.haemodialysis]` (`from_age`, `share_of_g5`) for
the patient's age; the draw is the one draw it was, so only a patient at stage 5 whose dialysis changes has another
record (6 of 5,000 adults at seed 11; 5 of 3,000 patients at seed 13; none of the 120 pinned).

**Measured.** On 400,000 draws of the conditions: the dialysis patients' median age is 69 (77 before); under 65,
30% (12% before; ANZDATA 49%); 65 to 74, 43% (25%; ANZDATA 25%); 75 and over, 27% (63%; ANZDATA 27%); 42% of
patients at stage 5 are on dialysis (50%); 1,222 adults per million are on dialysis (1,452), where the registry's
rates by age give 989 for the cohort's ages. On 12,000 adults (seed 4): 15 on dialysis with a median age of 72
(18, median 80).

**The session's calls, for the maintainer to judge.**

- **New cases stand for those living with stage 5.** The source counts people at the time their kidneys fail. Of
  those living with stage 5 the treated share is likely higher at every age, since a patient without dialysis dies
  sooner; no source found gives it.
- **The age is the patient's today**, not the age when the kidneys failed, so a patient of 76 who started at 72 is
  drawn at the share for 75 and over.
- **A transplant counts as dialysis**: the source's treated share includes it, and nobody in the cohort has one
  (issue 127).

**What is left** (issue 129 stays open for it): too few dialysis patients are under 65, because few of the
cohort's patients at stage 5 are (14%). The eGFR category does not depend on age (`[conditions.ckd] stages`,
illustrative), and nobody has a transplant.

## Risks


- **The table of ruling 1 is a judgement with thin support.** The shares of those still treated come from North
  American clinics and from all stages of disease.
- **Shares of those starting dialysis are applied to all with kidney failure**, most of whom are not on dialysis.
- **The clinic's shares are one state's**, and its clinics differed widely (diabetic 13.5% to 32%).
- **Few patients.** About ten adults in a default cohort have a glomerular cause; a test of a share needs 20,000.
