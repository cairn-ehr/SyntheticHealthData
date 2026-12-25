# Research behind the work on the open issues, November 2026

Research done on 28 November 2026 for issues 18, 19, 20, 25 and 27, by research agents of a
Claude Code session, each given a list of questions and told to cite its source and to say
how each figure was read (full text, data cube, abstract, or a search result only).

| File | For | Used so far |
|---|---|---|
| `hl7_adrm.md` | Issue 25: what the ADRM 2021.1 says on each open point | All of it: `docs/cohort.md`, under `feed.hl7` |
| `demographics.md` | Issue 27: who attends, practices, status, cards, deaths, places, names | Most of it: `[population]` and `[practice]` in `cohort.toml` |
| `conditions_and_treatment.md` | Issue 27: the conditions, medicines, pathology and imaging the cohort lacks | Most of it, on 29 November 2026: the ten further conditions, their medicines and treatment shares (sections 1 to 3 and 5), the added blood tests (6) and the imaging rates (7). Not used: ezetimibe, H2 antagonists, tricyclics, the first year after a coronary event, and routine pathology by condition (4) apart from TSH |
| `record_gaps.md` | Issue 20: allergies, stopped medicines, incidence, encounters, gender, next of kin | See `docs/cohort.md`. Section 5 (gender, preferred name, next of kin) and the hypertension incidence of section 3 were used on 29 November 2026 |
| `adult_onsets_type_2_diabetes.md` | Issue 20: type 2 diabetes newly diagnosed (added 2026-12-16): rates by age, how it is found, HbA1c at diagnosis, first treatment, first-year care | Design `docs/superpowers/specs/2026-12-16-adult-onset-diabetes-design.md`; built 2026-12-17 |
| `adult_onsets_ckd.md`, `adult_onsets_ckd_guidelines.md` | Issue 20: chronic kidney disease first found during the record (added 2026-12-17): incidence, follow-up of a first low eGFR, how often the diagnosis is recorded, stage and albuminuria when found, treatment, eGFR variation; and what Kidney Health Australia's handbook (5th edition), the PBS and the MBS say | Design `docs/superpowers/specs/2026-12-17-adult-onset-ckd-design.md`, a draft awaiting rulings; found on the way: #116, #117 |
| `albuminuria.md` | Issue 134: a raised urine albumin/creatinine ratio with a normal eGFR (added 2026-12-24): how common by age, sex, diabetes and blood pressure, whether it lasts, who is tested, what general practice does with a first raised one | Design `docs/superpowers/specs/2026-12-24-albuminuria-design.md`, ruled 2026-12-25; step K1 is built. Marked [A] where only an abstract was read |
| `acei_arb_normal_blood_pressure.md` | Issue 134: whether an ACE inhibitor or ARB starts for albuminuria at a normal blood pressure (added 2026-12-25): what KDIGO, Kidney Health Australia, the RACGP, NICE, the ADA and the Australian product information say, and the lowest pressure to start at | Ruled 2026-12-25: `[onset.ckd]` `acei_arb_from_pressure` and `acei_arb_not_below_systolic` |
| `acei_arb_use_in_diabetes.md` | Issue 134: how many people with type 2 diabetes take an ACE inhibitor or ARB, by albuminuria and blood pressure, and how many start one after a raised uACR (added 2026-12-25) | Ruled 2026-12-25: `[onset.ckd]` `acei_arb_started`. The share with recorded high blood pressure (61% to 67%) is not used yet: `comorbidity.md` |
| `comorbidity.md` | How much more often two chronic conditions come together than apart at the same age (added 2026-12-25): published prevalence ratios for the cohort's pairs, the number of conditions by age, and the cohort's own figures | Not used yet: awaiting a design and rulings |
| `kidney_causes.md`, `kidney_causes_apsgn.md`, `kidney_causes_glomerular.md` | Issue 120: the causes of kidney disease (added 2026-12-18): causes of kidney failure and their shares, biopsy-proven glomerular disease; APSGN in Aboriginal and Torres Strait Islander people (rates, definitions, what a clinic does, the course, later kidney disease); how a GP finds the other glomerular diseases, the tests, the biopsy, the treatment | Design `docs/superpowers/specs/2026-12-18-kidney-causes-design.md`, awaiting rulings. Several figures are from an abstract only: each note says which |
| `kidney_causes_immunosuppression.md` | Issue 120, part A (added 2026-12-19): the treatment of each glomerular disease (KDIGO, CARI), the share treated and still treated, what the PBS lists and who supplies it (read on pbs.gov.au, 2026-12-19), the medicines and tests that go with immunosuppression, recording a medicine others prescribe | Design `docs/superpowers/specs/2026-12-19-kidney-cause-design.md`, awaiting rulings. No Australian share for most diseases; facts marked [A] or [S] were read in an abstract or a search result only |
| `kidney_causes_advanced.md` | Issue 120, part A (added 2026-12-19): who is still on an immunosuppressant once the eGFR is below 30 or dialysis has started (guidelines, registries of lupus nephritis and ANCA vasculitis on dialysis), doses in advanced kidney disease, and a second reading of the five source tables behind `[kidney_cause]` | Design `docs/superpowers/specs/2026-12-19-kidney-cause-design.md`: the cause is built, its medicines await a ruling. No Australian data on medicines, and none for an eGFR below 30 off dialysis |
| `kidney_cause_age.md` | Issue 120, part A (added 2026-12-20): the cause of kidney disease by age and sex. Cause by age at the start of dialysis (ANZDATA 1989 to 2021; the UK registry), age and sex of each glomerular disease (a United States registry; ANZDATA papers), lupus nephritis by age band, the ages of people on dialysis and of those with an eGFR below 30, and a kidney clinic's causes by age measured from a chart | Built: `[kidney_cause.by_age]`, `glomerular_age`, `glomerular_male`. No Australian table crosses cause with age for patients not on dialysis but a chart; nothing gives the age of reflux nephropathy. Added for issue 129: AIHW's new kidney failure with and without dialysis or a transplant by age (2021), built as `[conditions.haemodialysis]` |
| `remote_practice.md` | Issue 120, ruling 1: a remote practice (added 2026-12-19): the share, origin and ages of Aboriginal and Torres Strait Islander people in remote communities; measured and recorded diabetes, kidney disease and blood pressure; kidney failure; rheumatic heart disease; children's skin, ears and clinic visits; how a remote clinic works | Design `docs/superpowers/specs/2026-12-19-remote-practice-design.md`, ruled on 2026-12-19; step R2 was ruled and built on 2026-12-22, its open questions researched that day (the note's last section: diabetes and its incidence by age, the stages of kidney disease, back pain). Figures marked [A] or [S] were read in an abstract or a search result only. Step R1 is built (`data/remote.toml`); its figures were read again at their source by the session (2026-12-20, the section before it) |
| `identity.md` | Issue 19: duplicates, errors in names and dates, missing identifiers | See `docs/cohort.md` |

They are working notes, kept because the parameters cite them. Where a note and
`docs/cohort.md` differ, `docs/cohort.md` says what was decided. Figures a note marks
"snippet only" were not read at their source and should be checked before they are relied on.

Two things found on 29 November 2026 that the notes do not say:

- drugref's gate was widened (its issue 26) to admit a chemical with an INN, a USAN or an
  RxNorm concept, so morphine, codeine and aspirin, which `record_gaps.md` and the pull
  request of 28 November left uncoded, have moieties. `cohort.toml`, `[unii]`, has them.
- Figures behind the added blood tests that are not in the notes were checked at their
  source that day: 23% of adults vitamin D deficient (ABS, Biomedical Results for
  Nutrients, 2011-12, read on abs.gov.au); PSA limits and its 3.2% rise a year (Oesterling
  et al. 1993), the ferritin threshold of 30 ug/L (Garcia-Casal et al. 2021), metformin and
  B12 (de Jager et al. 2010) and the vitamin D threshold (Nowson et al. 2012), each from
  its PubMed abstract. The share of women with a ferritin below 30 was not found and is
  illustrative.
