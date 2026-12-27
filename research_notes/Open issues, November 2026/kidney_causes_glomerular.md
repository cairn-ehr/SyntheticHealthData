# Glomerular diseases other than post-streptococcal GN: how Australian general practice finds and manages them

Research note, 18 December 2026, for issue 120 (the causes of kidney disease: glomerulonephritis and APSGN). By a
research agent of a Claude Code session: web research only, each figure with its source and how it was read. What
the session made of it is in `docs/superpowers/specs/2026-12-18-kidney-causes-design.md`.

Research notes, 18 December 2026. Nothing is from memory unless marked "UNVERIFIED (recall)". "How verified" is one of:
**full text** (document downloaded and read; double quotes are exact), **abstract** (PubMed abstract only), **snippet**
(search-result text, page not opened), **not opened** (fetch refused, HTTP 403). Abstracts were retrieved from PubMed;
each carries its PMID and DOI in Sources. Text extracts are in the scratchpad folders `txt/` and `txt_gn/`, full texts
in `ft/`. Keys in square brackets refer to the Sources list at the end.

## 1. How a GP finds them (Australian guidance)

- The KHA handbook 5th edition gives **no numeric definition of "persistent" haematuria** and no red cell count. Its
  text: "Persistent haematuria, or haematuria found in conjunction with other indicators of kidney damage necessitates
  investigation." — [KHA5] p62 (full text)
- The 4th edition did define it: "Persistent invisible (microscopic) haematuria in the absence of albuminuria can be
  differentiated from transient haematuria if 2 out of 3 reagent strip tests are positive." and "Evaluate further if
  there is a result of 1+ or more." This sentence was dropped in 2024. — [KHA4] p72 (full text)
- **The two editions reverse on microscopy.** 2020: "Use dipsticks for haematuria rather than urine microscopy as
  dipsticks are more sensitive and accurate" and "Do not use urine microscopy to confirm a positive result." 2024: "If a
  dipstick is positive for haematuria, results should be confirmed by performing a urine analysis with microscopic
  evaluation of the urinary sediment of a freshly voided, clean-catch, midstream urine sample." — [KHA4] p72, [KHA5] p62
  (full text)
- "Urine microscopy can sometimes be used to determine the origin of the blood – glomerular versus non-glomerular."
  "Non-glomerular bleeding warrants urological investigation." "Glomerular bleeding should prompt a Kidney Health
  Check." "Visible (or macroscopic) haematuria must always be investigated." — [KHA5] p62 (full text)
- **Algorithm, persistent microscopic haematuria** ([KHA5] p63, full text): "Rule out infection. Action: Check urine
  microscopy and culture". If infection: "Manage urinary tract infection and retest". If none: "Is there associated
  albuminuria and / or reduced eGFR?" Yes: "Consider glomerular causes. Actions: consider underlying glomerulonephritis;
  urinary tract ultrasound; manage according to CKD clinical action plan; referral to nephrologist". No: "Consider
  urologic malignancy if risk factors* present. Actions: urine cytology x 3; urinary tract ultrasound; referral to
  urologist for consideration of cystoscopy". "* Risk factors: age >40; history of macroscopic haematuria; smoking;
  pelvic irradiation; exposure to occupational chemicals, dyes or cyclophosphamide." The 2020 list also had "male"
  ([KHA4] p73).
- Isolated haematuria: "Under the age of 40, isolated haematuria (haematuria without albuminuria, reduced GFR, or
  urinary tract malignancy) is usually due to an underlying glomerulonephritis with a low propensity for progression.
  Annual follow-up is recommended". "Persistent haematuria in the absence of albuminuria should be followed up annually
  with repeat testing for haematuria, albuminuria, eGFR and blood pressure monitoring as long as the haematuria
  persists." "Family members should also be screened for haematuria." — [KHA5] p62 (full text)
- Work-up tests. "Always indicated": "Urine microscopy for dysmorphic red cells, red cell casts" and KUB ultrasound "(at
  least once)". "Sometimes indicated", if "Signs of systemic disease (e.g., rash, arthritis, features of connective
  tissue disease, pulmonary symptoms or deteriorating kidney function) or the presence of glomerular haematuria. Prompt
  referral likely indicated": anti-GBM, ANCA, ANA, ENA, "Complement studies (C3/C4)", ESR. If risk factors: "HBV, HCV,
  HIV serology". If "Possible myeloma": "Serum, urine protein electrophoresis and FLC". — [KHA5] p20 (full text)
- **Referral to a nephrologist** ([KHA5] p73 to 74, full text): emergency if "rapidly declining eGFR (>15% over 3
  months) and/or signs of acute nephritis (oliguria, glomerular haematuria, acute hypertension and oedema)" (the p73 tip
  says ">5 mL/min/1.73m2 over 3 months": internal contradiction). Otherwise refer if "eGFR <30 mL/min/1.73m2";
  "Sustained decrease in eGFR of 25% or more within 12 months OR a sustained decrease in eGFR of 15 mL/min/1.73m2 per
  year"; "Persistent uACR ≥ 30 mg/mmol"; "Blood pressure difficult to treat despite ≥ 3 BP agents". Tests before
  referral: "uACR and urine microscopy for red cell morphology".
- **"Glomerular haematuria with macroalbuminuria" is not a referral criterion in either the 2020 or the 2024 text** (I
  searched both extracts for the phrase). It was a criterion in an earlier edition: UNVERIFIED (recall). In 2024,
  haematuria reaches the nephrologist through the p63 algorithm (haematuria plus albuminuria and/or reduced eGFR), and
  the handbook sets no nephrotic-range threshold. — [KHA5], [KHA4] (full text)
- AJGP 2021 (urologists): "Microscopic haematuria is most commonly defined as >3 red blood cells per high-power field on
  urinary microscopy." "Urine dipstick analysis is not sufficient to diagnose microscopic haematuria; however, it should
  prompt formal analysis with urinary microscopy." After a UTI, "repeat urine microscopy performed 6–12 weeks
  post-treatment". Imaging: "Either computerised tomography with intravenous pyelogram (CT IVP) or renal tract
  ultrasonography". "Urological referral is recommended for all patients with gross haematuria". Low risk (AUA 2020) is
  "age <50 years, never or <10 pack-year history smoker, <10 red blood cells per high-power field": repeat urinalysis
  within six months. "Nephrology referral may be indicated for patients with ... proteinuria, dysmorphic red blood cells
  or casts on urinary microscopy, as well as renal insufficiency or hypertension in those aged <40 years." Even then
  "initial referral to urological services from primary care is still appropriate in conjunction with nephrology
  referral." "only 30% of patients are found to have an identifiable cause". — [AJGP21] (full text)
- AJGP 2025 (nephrologists), Figure 2, painless microscopic haematuria: urine culture; if negative "3 repeat mid-stream
  urine samples"; if positive: "Quantify urine albumin–creatinine ratio; Urine phase contrast microscopy; Urine
  cytology; Screen for hypertension; Urea, electrolytes, creatinine". "Urine ACR >50 mg/mmol; >20% dysmorphic red cells;
  Significant hypertension; Impaired renal function" → "Likely glomerular cause, refer to nephrology". "minimal
  proteinuria; <20% dysmorphic red cells; Positive urine cytology; Age >40 years" → urology "for consideration of CT-IVP
  or cystoscopy". Referral "should be urgent if there are features of acute nephritis, such as rapid onset of oedema,
  severe hypertension, gross haematuria or rapid decline in kidney function." — [AJGP25] (full text). Note the ACR 50
  mg/mmol here against KHA's 30.

## 2. What an Australian laboratory reports on urine microscopy

- Alfred Health: "Cell count: >10 x 10^6/L white cells suggests infection; >10 x 10^6/L red blood cells indicates
  haematuria; presence of dysmorphic red cells indicates glomerular origin; Squamous epithelial cells indicate
  skin/mucosal contamination of the sample." "Red cell morphology must be specifically requested. Mark specimen urgent
  ... This test is only available between 0800 and 1700." Separate test "Urine Red Cell Morphology" (code URBCM): "only
  performed on samples less than 6 hours old." Dipstick is not done unless requested. — [ALF] (full text)
- Royal Melbourne Hospital: "Urine cell count reference range: red blood cells < 13x10^6/L; white blood cells <
  2x10^6/L". — [RMH] Urine M, C & S (full text). The white cell limit is as printed; it looks low. A clinician should
  not model from it.
- RCPA Manual, "MCS urine": more than 10 × 10^6/L red cells for haematuria, more than 40 × 10^6/L white cells for likely
  infection, more than 10 × 10^6/L squamous cells for contamination; dysmorphic red cells mark a glomerular source; red
  cell casts point to glomerulonephritis; method is phase microscopy without centrifugation. — [RCPA] (snippet; page not
  opened, HTTP 403)
- **No Australian laboratory source gave a percentage cut-off for "glomerular" red cells.** The only Australian figure
  is ">20% dysmorphic red cells" in [AJGP25] Figure 2 (full text). Overseas cut-offs in snippets range from 40% to 80%.
- So Australian reports count cells per litre (× 10^6/L), not per high-power field. The ">3 per HPF" in [AJGP21] is the
  American urology definition.
- KDIGO: "Routine evaluation of urine sediment for erythrocyte morphology and the presence of red cell casts and/or
  acanthocytes is indicated in all forms of glomerular disease." — [KDIGO21] PP 1.3.1 (full text)

## 3. Blood tests in the work-up, with Australian units and intervals

Which tests: the KHA list in section 1 ([KHA5] p20). Intervals below are one or two hospital laboratories each; they are
method-specific. MBS item numbers are as the handbooks print them.

| Test | Interval as printed | Source (all full text) |
|---|---|---|
| C3 | "0.76-1.87g/L"; "M: 0.82-1.85 g/L, F: 0.83-1.93 g/L" (MBS 71083) | [ALF]; [RMH] |
| C4 | "0.11—0.38 g/L"; "M: 0.15-0.53 g/L, F: 0.15-0.57 g/L" | [ALF]; [RMH] |
| Anti-dsDNA | "<7 IU/ml" (MBS 71099) | [RMH] |
| ANA | reference interval "NA" (reported as titre and pattern: UNVERIFIED (recall)); MBS 71097 | [RMH] |
| ANCA (immunofluorescence) | "NA"; MBS 71153; aliases pANCA, cANCA | [RMH]; [ALF] |
| MPO antibody | "<6 IU/ml" | [RMH] |
| PR3 antibody | listed as a test; no interval found | [ALF] |
| Anti-GBM | "<20 CU"; MBS 71153; sent to Monash Pathology by the Alfred, run weekly | [RMH]; [ALF] |
| Anti-PLA2R | "See report"; MBS 71119; sent to Monash Health Pathology, run fortnightly | [RMH]; [ALF] |
| IgG, IgA, IgM | "IgA: 0.6—4.6 g/L; IgG: 7.0—16.5g/L; IgM 0.4—2.7g/L" (MBS 71071) | [ALF] |
| Serum free light chains | kappa "3.3—19.4 mg/L", lambda "5.71—26.3 mg/L", ratio "0.26—1.65"; in renal failure "0.37–3.1" | [ALF] |
| Serum protein electrophoresis | "qualitative, interpretive report" (MBS 71057) | [ALF] |
| ENA | panel SS-A, SS-B, Scl-70, Jo-1, RNP, Sm; qualitative | [ALF] |
| Cryoglobulin | "Qualitative only"; collected and carried at 37°C | [ALF] |

- Anti-PLA2R ELISA cut-offs (negative below 14 RU/mL, borderline 14 to 19, positive 20 or more) come from North American
  laboratories only. One Australian study (Hill et al, Nephrology 2016) used 2 RU/mL. — (snippet)
- Anti-PLA2R accuracy: "sensitivity ... was 0.78, and specificity was 0.99". "A kidney biopsy is not required to confirm
  the diagnosis of membranous nephropathy (MN) in patients with nephrotic syndrome and a positive anti-PLA2R antibody
  test." — [KDIGO21] ch 3, PP 3.1.1 (full text)
- ANCA: "high-quality antigen-specific immunoassays are the preferred screening method for MPO- and PR3-ANCA". —
  [KDIGO-AAV24] (full text). Whether Australian laboratories screen by immunoassay or immunofluorescence: not found.
- Lupus surveillance panel: "Serum creatinine and eGFR; Urinalysis (dipstick and sediment); Spot protein–creatinine
  ratio (PCR); Serology (anti-dsDNA and complement)". — [KDIGO-LN24] Figure 1 (full text)
- Before immunosuppression: "Screen for tuberculosis (TB), hepatitis B virus (HBV), hepatitis C virus (HCV), human
  immunodeficiency virus (HIV)". — [KDIGO21] PP 1.8.2 (full text, truncated line)
- ASOT and anti-DNase B: not researched here (post-streptococcal work).

## 4. Each disease

Australian biopsy-proven incidence, per 100,000 person-years, as tabulated in the comparison table of [Agarwal26] (full
text):

| Disease | Victoria 1995 and 1997, all ages [Briganti01] | Queensland 2002–2011, adults [Jeg16] | NSW 45 and Up, age ≥45 |
|---|---|---|---|
| IgA nephropathy | 4.3 | 1.41 | 2.2 (1.5–3.2) |
| FSGS | 2.1 | 1.02 | 1.6 (1.0–2.5) |
| Membranous | 1.3 | 0.65 | 1.2 (0.6–1.9) |
| Minimal change | 0.6 | 0.29 | 0.08 |
| Lupus nephritis | 1.7 | 0.69 | 0.08 |
| ANCA vasculitis | 1.5 | 0.47 | 2.0 (1.2–2.8) |
| Anti-GBM | 0.1 | 0.08 | 0.3 |

- The Briganti column is "adjusted for comparison" by [Agarwal26]. Search snippets of the Briganti paper give 10.5 per
  100,000 for IgA disease in adults; the abstract has no figures and the paper was not opened (HTTP 403). The Queensland
  figures match the [Jeg16] abstract. **Unresolved: which Victorian figure (4.3 or 10.5) is the adult rate.**
- All glomerular disease, NSW adults ≥45: prevalence "89 (95% CI 76–103) per 100,000", incidence "12 (95% CI 10–14) per
  100,000 person-years-at-risk"; "67% male, mean age 65 years"; 40% of incident cases could not be subtyped. —
  [Agarwal26] (full text)
- Queensland adults: "average age at biopsy was 48 ± 17 years. Male preponderance was noted overall (∼60%), with lupus
  nephritis being the only individual GN with female predilection." "Nephrotic and nephritic syndromes comprised
  approximately 75% of all clinical indications that lead to GN diagnoses." Crescentic GN 0.73. — [Jeg16] (abstract)
- Victoria: commonest in adults "IgA disease, focal glomerulosclerosis, lupus nephritis and vasculitis". "A male
  predominance is seen for all glomerulonephritides, except lupus nephritis". "An increase in incidence of disease with
  age, particularly in males, is seen for vasculitis and focal glomerulosclerosis." — [Briganti01] (abstract)
- **IgA nephropathy.** Ranges "from asymptomatic microscopic haematuria to ... nephrotic syndrome or rapidly progressive
  glomerulonephritis"; "synpharyngitic haematuria ... following an episode of an upper respiratory tract infection";
  often found at a hypertension check. Suspect with "any combination of haematuria, hypertension, declining kidney
  function or persistent proteinuria, with or without oedema". In Australia in 2020, IgAN was 5% of new kidney failure
  and "30% of primary glomerulonephritis cases that led to kidney failure". "IgAN is more common and severe in
  individuals of Asian descent." — [AJGP25] (full text). UK registry: 77% White, "mean (SD) age at diagnosis (among
  adults) of 42 (14) years" — [Pitcher23] (full text). "Visible hematuria is more frequent in children than in adults" —
  [KDIGO-IgAN25] (full text).
- **Membranous nephropathy.** Presents as nephrotic syndrome; diagnosis can rest on anti-PLA2R without biopsy (section
  3). Typical age and sex: not found in a source I opened. Older adult, male predominance: UNVERIFIED (recall).
- **Minimal change and FSGS.** Minimal change "accounts for 10%–25% of adult NS"; "MCD in adults can be diagnosed only
  with a kidney biopsy." — [KDIGO21] ch 5 (full text). FSGS rises with age in men [Briganti01] (abstract).
- **Lupus nephritis.** "the reported lifetime incidence of lupus nephritis (LN) is 20%–60%" among people with SLE; "a
  high index of suspicion should be maintained for patients of Asian, African/Caribbean, and Hispanic descent";
  "proteinuria level of 500 mg/d is suggested as a threshold for further investigations". — [KDIGO-LN24] (full text)
- **ANCA vasculitis.** ACT and south-east NSW 1995–2004: "Annual incidence ... approximately 17/year per million adult
  population"; granulomatosis with polyangiitis 8.8 and 8.4, microscopic polyangiitis 2.3 and 5.0 per million per year;
  prevalence 95 then 148 per million; rural microscopic polyangiitis 13.9 against 1.6 in the city. — [Ormerod08]
  (abstract). Typical age: not found; older adults: UNVERIFIED (recall).
- **Anti-GBM.** "Anti-GBM disease is more common in Caucasian patients." — [KDIGO21] ch 11 (full text)
- **Aboriginal and Torres Strait Islander people.** 643 biopsies reviewed: population-adjusted biopsy frequencies "16.9,
  6.6, and 1" for remote Aboriginal, Torres Strait Islander and non-remote Aboriginal people; "more often had heavy
  proteinuria and renal failure at biopsy"; "higher rates of segmental sclerosis, post-infectious glomerulonephritis,
  and mixed morphologies"; "diabetic changes were still present in fewer than half their biopsies"; glomerulomegaly and
  "predisposition to FSGS". — [Hoy12] (abstract). Lupus: "two to four times more likely to have systemic lupus
  erythematosus", "increased prevalence of lupus nephritis and increased rates of progression to end-stage kidney
  disease", mortality "up to six times higher" — [Eades24] (abstract). Top End NT: prevalence "1:1900", "62% with
  proteinuria > 0.5 g/day", "Five year survival rate was 60%" — [Anstey93] (abstract). "Asian Australians may be more
  affected by SLE" — [Nikpour14] (abstract). IgAN rates by Indigenous status: not found.

## 5. The kidney biopsy

- Population biopsy rates: Queensland adults "12.04 per hundred thousand people per year" (3697 native biopsies
  2002–2011, 2048 with GN) — [Jeg16] (abstract). Victoria 21.5 per 100,000 per year, men 23.0, women 19.6 — [Briganti01]
  (snippet).
- **Who gets biopsied** (182 Australasian nephrologists, share who would biopsy; normal kidney function): "Haematuria
  and proteinuria (> 1 g/day)" 83.4%; "Proteinuria (> 1 g/day), without haematuria and normotensive" 60.2%; "Isolated
  proteinuria > 3 g/day" 92.8%; **"Isolated haematuria and normotensive" 7.2%**. Acute GN with raised ANCA 95.6%. CKD
  with eGFR <30 and small kidneys 2.2%. Type 2 diabetes with nephrotic-range proteinuria 21.4%. — [Burke21] Table 5
  (full text). This is stated intent, not an observed biopsy rate among referrals.
- KDIGO: "a kidney biopsy should be considered in all adults with proteinuria ≥0.5 g/d (or equivalent) in whom IgAN is a
  possible diagnosis"; "IgAN can be diagnosed only with a kidney biopsy". — [KDIGO-IgAN25] PP 1.2.1 (full text)
- Yield in isolated haematuria (UK, 165 patients, normal BP, creatinine and no proteinuria): abnormal biopsy in "77/165
  (46.6%): IgA nephropathy (49), ... mesangial proliferative glomerulonephritis without IgA deposits (16), thin membrane
  nephropathy (7)". — [Topham94] (abstract)
- Report content: adequacy "usually is at least 8–10 glomeruli"; "Ideally, all kidney biopsies should be assessed by
  light microscopy, immune-histology, and electron microscopy" ("Immunofluorescence microscopy and/or
  immunoperoxidase"). — [KDIGO21] ch 1 (full text). IgAN: "determine the MEST-C (mesangial [M] and endocapillary [E]
  hypercellularity, segmental sclerosis [S], interstitial fibrosis/tubular atrophy [T], and crescents [C]) score
  according to the revised Oxford Classification" — [KDIGO-IgAN25] (full text). Lupus: Classes I to VI; treatment
  recommendations are keyed to "Class III or IV ... with or without a membranous component" and "pure Class V"; activity
  and chronicity indices are reported — [KDIGO-LN24] (full text). The class definitions themselves were not extracted.
- Local logistics: electron microscopy "Routine TAT ... is 3 - weeks" (as printed), run weekly; a scientist attends the
  biopsy to check for glomeruli. — [ALF] (full text)
- Complications (118,064 native biopsies): pain 4.3%, haematoma 11%, macroscopic haematuria 3.5%, transfusion 1.6%,
  intervention to stop bleeding 0.3%, death 0.06% (0.03% outpatient). — [Poggio20] (abstract). Earlier: macroscopic
  haematuria 3.5%, transfusion 0.9%. — [Corapi12] (abstract)
- Australian practice: "Accepted practice for low risk patients is a 6 to 8 h period of observation with same day
  discharge (1B)"; observation ranges "from 6 to 24 h". — [CARI19] summary PDF (full text)
- **How the result reaches the GP: no source found.** PBS text shows the GP record is expected to hold it: for
  mycophenolate in lupus nephritis, "The condition must be proven by biopsy" and "The name of the consulting
  nephrologist must be included in the patient medical records." — [PBS-6369F] (full text)

## 6. Treatment a GP will see

- **All glomerular disease.** "KDIGO suggests treating to an SBP target of <120 mm Hg". — [KDIGO21] ch 1 (full text).
  KHA's CKD target is below 130/80 mmHg ([KHA5] p52, from the earlier notes).
- **IgAN** ([KDIGO-IgAN25], full text). "We recommend that all patients with IgAN be treated with an optimized maximally
  tolerated dose of either an ... ACEi or an ... ARB (1B)." Treat if "proteinuria ≥0.5 g/d (or equivalent) while on or
  off treatment". Goal: eGFR loss "<1 ml/min/yr for most adults", urine protein "maintained at a minimum of <0.5 g/d (or
  equivalent), and ideally at <0.3 g/d". "Control of blood pressure with a target of ≤120/70 mm Hg"; "dietary sodium
  restriction (<2 g/d)". "We suggest ... an SGLT2i (2B)." "We suggest treatment with a 9-month course of Nefecon ...
  (2B)." Where Nefecon is unavailable: "a reduced-dose systemic glucocorticoid regimen combined with antimicrobial
  prophylaxis (2B)", "Methylprednisolone (or equivalent) 0.4 mg/kg/d (maximum 32 mg/d) for 2 months followed by dose
  tapering by 4 mg/d each month for a total of 6–9 months"; "1 mg of methylprednisolone equals 1.25 mg of prednisone or
  prednisolone"; with Pneumocystis prophylaxis, gastro-protection and bone protection. "We suggest ... sparsentan (2B)",
  not with an ACE inhibitor or ARB. Units: 0.5 g/d corresponds to PCR 50 mg/mmol (the guideline writes "PCR 500–1000
  mg/g (50–100 mg/mmol)").
- Australian GP article: "RAAS blockade at a maximum tolerated dose is advised for all patients with proteinuria >0.5
  g/day regardless of hypertension"; BP "120–130/70 mmHg"; SGLT2 inhibitor; "Fish oil (poor evidence but low risk)";
  "all patients with IgAN should be regularly monitored by a nephrologist". — [AJGP25] (full text). Its PBS SGLT2
  wording (eGFR 25–75, uACR 22.6–565) is the old rule.
- **PBS SGLT2 inhibitor exclusion** (from the earlier notes, PBS items 13106T and 14092Q, full text there): "Patients
  with polycystic kidney disease, lupus nephritis or ANCA-associated vasculitis; patients requiring or with a recent
  history of cytotoxic or immunosuppressive therapy for kidney disease; and patients with an organ transplant are not
  eligible". So IgAN on supportive care qualifies; lupus nephritis, vasculitis and anyone on steroids for IgAN do not.
- Targeted-release budesonide and sparsentan in Australia: **no TGA or PBS listing found** in three searches. Status
  unknown, not "unavailable".
- **Membranous** ([KDIGO21] ch 3, full text): no immunosuppression if "proteinuria <3.5 g/d, serum albumin >30 g/l ...
  and eGFR >60"; otherwise "rituximab or cyclophosphamide and alternate month glucocorticoids for 6 months, or CNI-based
  therapy for ≥6 months (1B)".
- **Minimal change**: "high-dose oral glucocorticoids for initial treatment (1C)"; relapsing disease: "cyclophosphamide,
  rituximab, CNIs, or mycophenolic acid analogs". **FSGS**: high-dose glucocorticoids first (1D); steroid-resistant:
  "cyclosporine or tacrolimus ... for ≥6 months (1C)". — [KDIGO21] ch 5 and 6 (full text)
- **Lupus nephritis** ([KDIGO-LN24], full text): hydroxychloroquine for all (1C). Class III or IV: "glucocorticoids plus
  any one of": mycophenolic acid analogs; low-dose intravenous cyclophosphamide; belimumab with either; or mycophenolate
  with a calcineurin inhibitor (all 1B). Maintenance: mycophenolate (1B); azathioprine if pregnancy is planned. Complete
  response: "proteinuria <0.5 g/g (50 mg/mmol)" with stable kidney function "Within 6–12 mo". PBS: mycophenolate sodium
  180 mg, "Authority Required (STREAMLINED)" code 9809, "WHO Class III, IV or V lupus nephritis", Section 100 Highly
  Specialised Drugs, "Must be treated by a nephrologist or in consultation with a nephrologist" — [PBS-6369F] (full
  text). So it is hospital-initiated and may not sit on the GP's own script list.
- **ANCA vasculitis** ([KDIGO-AAV24], full text): "glucocorticoids in combination with rituximab or cyclophosphamide ...
  (1B)"; maintenance "either rituximab, or azathioprine and low-dose glucocorticoids (1C)"; do not wait for the biopsy
  if MPO or PR3 is positive and the patient is deteriorating. PBS avacopan 10 mg (14605Q), Authority Required, "severe
  granulomatosis with polyangiitis" or "severe microscopic polyangiitis", "not ... more than 12 months ... per
  induction" — [PBS-14605Q] (full text). Rituximab: unrestricted PBS benefit under Section 100 from 1 September 2022
  (snippet; Department of Health fact sheet not opened, HTTP 403; current item page not found).
- **Anti-GBM**: "cyclophosphamide and glucocorticoids plus plasmapheresis" (1C); "No maintenance therapy of anti-GBM
  disease is necessary." — [KDIGO21] ch 11 (full text)
- With immunosuppression: "Prophylactic trimethoprim–sulfamethoxazole (TMP-SMX) should be considered"; pneumococcal
  vaccine in nephrotic syndrome. — [KDIGO21] PP 1.8.1 and 1.8.4 (full text, lines truncated)
- **Monitoring frequency.** KHA red plan (macroalbuminuria at any eGFR): review "Every 1-3 months" with uACR, eGFR, UEC
  and full blood count; isolated haematuria: annually ([KHA5] p62, full text; p28 as read in the earlier notes). KDIGO
  gives no interval for adult IgAN that I found.

## 7. Prognosis figures for a simulation

- **IgAN, UK registry** (biopsy-proven, proteinuria >0.5 g/d or eGFR <60; 2299 adults): median follow-up 5.9 years; "50%
  of patients reached kidney failure or died"; "median ... kidney survival was 11.4 (10.5 to 12.5) years"; "mean age at
  kidney failure/death was 48 years". Kidney failure within 10 years: 30% with time-averaged proteinuria 0.44 to <0.88
  g/g, about 20% with <0.44 g/g. eGFR loss: control arms −4.7 and −5.0 mL/min/1.73 m² per year, dapagliflozin −3.5,
  methylprednisolone −2.5; 5-year kidney survival 0.87 with slope 0–2 and 0.54 with slope 8–10. "Asian versus White,
  hazard ratio 1.36 (1.12 to 1.64)". "each 10% decrease in time-averaged proteinuria ... hazard ratio ... 0.89". —
  [Pitcher23] (full text). This cohort excludes mild disease.
- IgAN, 1155 Chinese patients: "10-, 15-, and 20-year cumulative kidney survival rates ... were 83%, 74%, and 64%";
  proteinuria 0.5–1.0 g/d "9.1-fold", >1.0 g/d "46.5-fold" risk against <0.5 g/d. — [KDIGO-IgAN25] (full text).
  "Approximately one-third ... develop kidney failure within 20 years" — [AJGP25] (full text). Nefecon: 2-year eGFR
  benefit 5.05 mL/min/1.73 m² over placebo — [KDIGO-IgAN25] (full text, partly garbled line) and snippet.
- **Membranous**: spontaneous remission in "104 (32%)" of 328 nephrotic patients, at "14.7 +/- 11.4 months"; relapse
  5.7%. — [Polanco10] (abstract). KDIGO: "45% chance of spontaneous remission in patients with proteinuria >4 g/d after
  6 months of conservative therapy", 34% with >8 g/d; "likelihood of progression is 84% in patients with a documented
  20% decrease in eGFR within ... 24 months". — [KDIGO21] ch 3 (full text). Share reaching kidney failure at 10 years:
  not found.
- **Minimal change (adults)**: "over 80% of patients achieving remission" on glucocorticoids — [KDIGO21] ch 5 (full
  text). "More than one quarter of patients were steroid resistant. At least one relapse occurred in 73% of patients;
  28% were frequently relapsing"; acute kidney injury in 24 of 95; "Four patients progressed to ESRD". — [Waldman07]
  (abstract)
- **FSGS**: nephrotic patients "10-year kidney survival rates of 57% compared to 92% in those with lower degrees of
  proteinuria"; without remission "5- and 10-year kidney survival ... 60%–90% and 25%–56%"; "spontaneous remission rates
  are >20%" (stated loosely). — [KDIGO21] ch 6 (full text)
- **Lupus nephritis** (187 studies, 18,309 patients, developed countries): ESRD risk at 5 years 11% (10–12%); at 10 and
  15 years "17% (95% CI 16–18%) and 22% (95% CI 20–23%)"; Class IV 15-year risk 44% in the 2000s. — [Tek16] (full text).
  "10%–30% of patients with Class V LN progress to kidney failure" — [KDIGO-LN24] (full text).
- **ANCA vasculitis**: Irish national cohort, patient survival 94% at 1 year and 77% at 5; 18.4% reached kidney failure;
  renal survival 85% and 79% at 1 and 5 years; literature 20–40% kidney failure by 5 to 7 years. — PMC10213823 (snippet,
  not opened). Recurrence after kidney transplantation "about 0.02–0.03 per patient-year" — [KDIGO-AAV24] PP 9.4.2.1
  text (full text). Monash cohort (120 patients): outcome driven by presenting eGFR, "HR per 10-mL/min/1.73m² increase
  ... 0.63" — [Ford14] (abstract).
- **Anti-GBM**: "Recovery of kidney function is only about 5% in patients who have a high proportion of crescents
  (85%–100%) ..., oliguria, and/or advanced kidney failure requiring initiation of dialysis." — [KDIGO21] ch 11 (full
  text)
- **All glomerular disease, NSW, median 6 years**: adjusted hazard ratios for prevalent disease: death 2.18, kidney
  replacement therapy 31.3 (12.7–77.2), major cardiovascular events 2.17, venous thromboembolism 2.93, hospitalised
  infection 2.92. — [Agarwal26] (abstract)
- KDIGO surrogate: "A ≥40% decline in eGFR from baseline over a 2–3-year period". — [KDIGO21] PP 1.9.2 (full text)

## Gaps

- No current Australian definition of persistent haematuria (number of positive tests). Only the withdrawn 2020 "2 out
  of 3 reagent strip tests".
- No Australian laboratory percentage cut-off or report wording for glomerular red cells; no cast reporting format.
  Sullivan Nicolaides, Douglass Hanly Moir, Pathology Queensland, PathWest: nothing found. RCPA Manual: HTTP 403.
- Private-laboratory intervals for the antibody tests; PR3 cut-off; anti-PLA2R units in Australia; how ANA is reported.
- Whether the Victorian IgAN incidence is 4.3 or 10.5 per 100,000 (Briganti full text not opened).
- Typical age and sex at diagnosis for membranous nephropathy, minimal change, FSGS and ANCA vasculitis.
- Observed share of referred haematuria or proteinuria patients who are biopsied (only nephrologists' stated intent).
- Content and timing of the nephrologist's letter to the GP: no source.
- TGA and PBS status of targeted-release budesonide and sparsentan; current PBS rituximab item text.
- Membranous 10-year kidney failure share; primary source for ANCA vasculitis kidney failure and survival.
- Medicine Today articles on microscopic haematuria (December 2025) and IgAN (September 2024): HTTP 403, not opened.
- ISN/RPS class definitions and Oxford score cut-offs were not extracted, only named.
- Therapeutic Guidelines and the Australian Medicines Handbook: subscription, not opened.

## Sources

- [KHA5] Kidney Health Australia. CKD Management in Primary Care, 5th ed, 2024.
  https://kidney.org.au/wp-content/uploads/2025/11/KHA-CKD-Handbook-5th-Ed-July2024.pdf (local `txt/kha5_raw.txt`)
- [KHA4] Same, 4th ed, 2020.
  https://kidney.org.au/wp-content/uploads/2025/12/CKD-Management-in-Primary-Care_handbook_2020.1.pdf
- [AJGP21] O'Connor E, McVey A, Demkiw S, Lawrentschuk N, Murphy DG. Assessment and management of haematuria in the
  general practice setting. Aust J Gen Pract 2021 (July).
  https://www1.racgp.org.au/getattachment/0687156e-4fb2-4c6c-a48b-623a2ae03a09/Haematuria-in-the-general-practice-setting.aspx
- [AJGP25] Swaminathan S, Chacko B. From microscopic haematuria to kidney failure: the hidden progression of IgA
  nephropathy. Aust J Gen Pract 2025;54(10):711–15.
  https://www1.racgp.org.au/getattachment/325cac19-eb3a-44c8-8999-10b7afe86063/From-microscopic-haematuria-to-kidney-failure.aspx
- [ALF] Alfred Health Pathology Handbook, https://pathology.alfred.org.au/handbook/index?testid=N with N = 723 (urine
  MCS), 1073 (red cell morphology), 353 (C3), 354 (C4), 420, 402, 475, 318, 374, 544, 450, 477, 1154, 1007, 892.
- [RMH] Royal Melbourne Hospital Pathology Handbook, https://www.thermh.org.au/health-professionals/pathology-handbook/
  plus urine-m-c-s, complement-3, complement-4, dna-antibodies-ds, myeloperoxidase, glomerular-basement-membrane-ab,
  pla2r-ab, anti-neutrophil-cytoplasmic-antibodies, anti-nuclear-antibodies.
- [RCPA] RCPA Manual, MCS urine. https://www.rcpa.edu.au/Manuals/RCPA-Manual/Pathology-Tests/M/MCS-urine (not opened)
- [KDIGO21] KDIGO 2021 Clinical Practice Guideline for the Management of Glomerular Diseases. Kidney Int
  2021;100(4S):S1–S276. doi:10.1016/j.kint.2021.05.021.
  https://kdigo.org/wp-content/uploads/2017/02/KDIGO-Glomerular-Diseases-Guideline-2021-English.pdf
- [KDIGO-IgAN25] KDIGO 2025 guideline, IgA nephropathy and IgA vasculitis. Kidney Int 2025;108(4S):S1–S71.
  https://kdigo.org/wp-content/uploads/2025/09/KDIGO-2025-IgAN-IgAV-Guideline.pdf
- [KDIGO-LN24] KDIGO 2024 guideline, lupus nephritis.
  https://kdigo.org/wp-content/uploads/2024/01/KDIGO-2024-Lupus-Nephritis-Guideline.pdf
- [KDIGO-AAV24] KDIGO 2024 guideline, ANCA-associated vasculitis.
  https://kdigo.org/wp-content/uploads/2024/02/KDIGO-2024-ANCA-Vasculitis-Guideline.pdf
- [CARI19] MacGinley R et al. KHA-CARI guideline recommendations for renal biopsy. Nephrology 2019;24(12):1205–13.
  doi:10.1111/nep.13662. https://www.cariguidelines.org/wp-content/uploads/2020/07/Kidney-Biopsy-guideline-summary.pdf
- [Burke21] Burke JP et al. Kidney biopsy practice amongst Australasian nephrologists. BMC Nephrol 2021. PMC8390249.
  https://doi.org/10.1186/s12882-021-02505-9
- [Briganti01] Briganti EM et al. Nephrol Dial Transplant 2001;16:1364–7. PMID 11427626.
  https://doi.org/10.1093/ndt/16.7.1364
- [Jeg16] Jegatheesan D et al. Nephrology 2016;21:28–34. PMID 26154936. https://doi.org/10.1111/nep.12559
- [Hoy12] Hoy WE et al. Kidney Int 2012;82:1321–31. PMID 22932120. https://doi.org/10.1038/ki.2012.307
- [Agarwal26] Agarwal N et al. Kidney Dis 2026;12:346–61. PMID 41970646, PMC13065309. https://doi.org/10.1159/000550827
- [Pitcher23] Pitcher D et al. Clin J Am Soc Nephrol 2023;18:727–38. PMID 37055195, PMC10278810.
  https://doi.org/10.2215/CJN.0000000000000135
- [Ormerod08] Ormerod AS, Cook MC. Intern Med J 2008;38:816–23. PMID 18771432.
  https://doi.org/10.1111/j.1445-5994.2008.01672.x
- [Tek16] Tektonidou MG et al. Arthritis Rheumatol 2016;68:1432–41. PMID 26815601, PMC5071782.
  https://doi.org/10.1002/art.39594
- [Eades24] Eades LE et al. Lancet Rheumatol 2024;6:e713–26. PMID 38971169.
  https://doi.org/10.1016/S2665-9913(24)00095-X
- [Anstey93] Anstey NM et al. Aust N Z J Med 1993;23:646–51. PMID 8141691.
  https://doi.org/10.1111/j.1445-5994.1993.tb04720.x
- [Nikpour14] Nikpour M et al. Intern Med J 2014;44:1170–9. PMID 25169712. https://doi.org/10.1111/imj.12568
- [Poggio20] Poggio ED et al. Clin J Am Soc Nephrol 2020;15:1595–602. PMID 33060160.
  https://doi.org/10.2215/CJN.04710420
- [Corapi12] Corapi KM et al. Am J Kidney Dis 2012;60:62–73. PMID 22537423. https://doi.org/10.1053/j.ajkd.2012.02.330
- [Polanco10] Polanco N et al. J Am Soc Nephrol 2010;21:697–704. PMID 20110379. https://doi.org/10.1681/ASN.2009080861
- [Waldman07] Waldman M et al. Clin J Am Soc Nephrol 2007;2:445–53. PMID 17699450. https://doi.org/10.2215/CJN.03531006
- [Topham94] Topham PS et al. Q J Med 1994;87:329–35. PMID 8041865 (no DOI listed).
- [Ford14] Ford SL et al. Am J Kidney Dis 2014;63:227–35. PMID 24183110. https://doi.org/10.1053/j.ajkd.2013.08.025
- [PBS-6369F] https://www.pbs.gov.au/medicine/item/6369F ; [PBS-14605Q] https://www.pbs.gov.au/medicine/item/14605Q
  (item pages and restriction text read 18 December 2026).

## Added 27 December 2026, for part D (a glomerular disease found in an adult)

By the session that wrote `docs/superpowers/specs/2026-12-27-glomerular-adult-design.md`. "Full text" and "abstract"
as above; the abstracts and papers were read through PubMed and PubMed Central.

### How often, read again

- **IgA nephropathy**: Queensland adults 1.41 per 100,000 a year ([Jeg16], abstract). [Agarwal26], Table 3 (full text)
  gives 2.2 (1.5 to 3.2) at 45 and over in New South Wales, from 29 people, and prints 4.3 for Victoria and 1.41 for
  Queensland beside it. Ten European countries together: 0.76, from national biopsy registries (Willey 2023, abstract,
  doi:10.1093/ndt/gfad082). [Briganti01] still not opened (HTTP 403): the 10.5 of the search snippets stays
  unresolved.
- **ANCA-associated vasculitis with a kidney biopsy, rural and regional Victoria, 2013 to 2021**: 28 people, 9.3 per
  million a year (6.2 to 13.5); **median age 68 (59 to 77)**; microscopic polyangiitis 17, granulomatosis with
  polyangiitis 11; 7 relapsed over a median of 3.3 years and 6 needed ongoing dialysis or a transplant (abstract,
  doi:10.1111/imj.16127). [Agarwal26] has 2.0 per 100,000 (1.2 to 2.8) at 45 and over, with or without the kidneys.
- **Already known**, 45 and over (full text, [Agarwal26], Table 1): 61 people with IgA nephropathy among about
  215,000, 28 per 100,000 (the session's division), and 15 with ANCA-associated vasculitis, 7 per 100,000. Of all 195
  with a known glomerular disease 68% had kidney disease at stage 3 or worse and 95% high blood pressure.

### How IgA nephropathy shows

- **Age and sex at diagnosis** ([Pitcher23], full text, Table 1): 2,299 adults, median 41 (31 to 52), 71% men. Their
  eGFR fell by a median of 2.4 a year (quartiles 0.6 and 5.7).
- **At the biopsy**, 1,147 Europeans of the whole spectrum, 15% of them children (Coppo 2014, VALIGA, full text, Table
  1, doi:10.1038/ki.2014.63): eGFR 73 (SD 30); protein 1.3 g a day (0.6 to 2.6), under 0.5 in 20% and 3 or more in
  21%; high blood pressure 65%; an ACE inhibitor or ARB already 39%. Later 86% had one and 43% oral corticosteroids.
  Most of that treatment is older than the trial of the reduced dose (TESTING, 2022).
- **The first sign**: 68 patients with protein in the urine, mean age 25: 46 (68%) with blood and protein found on a
  test, 17 (25%) with visible blood, 5 (7%) with nephrotic syndrome (abstract, 1986, doi:10.1159/000183673). At 65 and
  over, 151 Spaniards: 55% found on a test, 40% with acute kidney injury (35% with visible blood), 4% nephrotic (full
  abstract, doi:10.2215/CJN.13251118). No Australian figure found, and none for all adults together.

### How ANCA-associated vasculitis with kidney disease shows

- **PEXIVAS** (full text, Table 1, doi:10.1056/NEJMoa1803537), 704 people chosen for an eGFR under 50 or bleeding in
  the lungs, so sicker than all: age 63 (SD 14); 56% men; antibodies to MPO 59%, to PR3 41%; creatinine about 330
  umol/L (208 to 493); on dialysis 20%; CRP 45 mg/L (14 to 107); haemoglobin 95 g/L (84 to 105); lungs 42%, ear, nose
  and throat 28%, skin 11%, nerves 9%.
- **How long before the diagnosis**: a median of 153 days (90 to 366) from the first symptom for microscopic
  polyangiitis in one German rheumatology centre, shorter with kidney disease (abstract,
  doi:10.1007/s10067-026-08057-3).
- No unselected creatinine at presentation was found.

### Laboratory intervals

Monash Pathology, *Pathology Reference Interval Master List*, WIN-QS-19 version 13 (6 August 2024), read in the PDF:
anti-MPO under 3.5 IU/mL, anti-PR3 under 2.0 IU/mL, anti-GBM under 7 U/mL, ANA a titre under 160, anti-dsDNA under 10
IU/mL; the same for both sexes. The project's C3 and C4 intervals are from the same list. LOINC 2.83 has ACTIVE terms
for the three: 6969-0 (anti-MPO), 6968-2 (anti-PR3) and 49774-3 (anti-GBM), all units per volume in serum.

### Population, for the rates by age

World Bank, population of Australia in 2024 by five-year age group and sex (CC BY 4.0, indicators SP.POP.2024.MA and so
on, read through its API on 27 December 2026): 27,194,286 people, about 21,350,000 of them 18 or over, taking two fifths
of those aged 15 to 19. The ABS, whose table the project uses for children, had closed its website until 4 January 2027.

### Still not found

- The share of adults with IgA nephropathy whose first sign was visible blood, in Australia or at every age.
- Whether an Australian GP receives a copy of the kidney biopsy report.
- How long a referral for haematuria with albuminuria waits, and how long after it the biopsy is.
- The rate of IgA nephropathy in Aboriginal and Torres Strait Islander adults. One review calls it uncommon (Mestecky
  2023, abstract, doi:10.3389/fimmu.2023.1085922); [Hoy12] found other patterns in their biopsies.
