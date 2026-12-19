# Medicines of an Australian adult with biopsy-proven glomerular disease: research notes

Research note, 19 December 2026, for issue 120 (the causes of kidney disease), after the maintainer's ruling that an
immunosuppressive medicine which is prescribed is on the medicine list. By a research agent of a Claude Code
session: web research only, each fact with its source and how it was read. What the session made of it is in
`docs/superpowers/specs/2026-12-19-kidney-cause-design.md`.

## How to read these notes

Every fact carries one of three marks.

- **[F]** read in full: I opened the primary document and read the passage (guideline PDF text or rendered figure,
  PubMed Central full text, pbs.gov.au page, handbook page).
- **[A]** abstract only: PubMed abstract read; full text not opened.
- **[S]** snippet only: seen in a web-search result summary; the page itself was not opened or refused the fetch.

PBS facts marked [F] were read on pbs.gov.au on 19 December 2026. Item codes come from the PBS medicine listing
pages; restriction wording comes from the restriction text the PBS item page loads.

Source keys used below:

- **KDIGO-GD21**: KDIGO 2021 Clinical Practice Guideline for the Management of Glomerular Diseases. Kidney Int
  2021;100(4S):S1-S276. <https://doi.org/10.1016/j.kint.2021.05.021>
- **KDIGO-IgAN25**: KDIGO 2025 Clinical Practice Guideline for the Management of IgAN and IgAV. Kidney Int
  2025;108(4S):S1-S71. <https://doi.org/10.1016/j.kint.2025.04.004>
- **KDIGO-LN24**: KDIGO 2024 Clinical Practice Guideline for the Management of Lupus Nephritis. Kidney Int
  2024;105(1S):S1-S69. <https://doi.org/10.1016/j.kint.2023.09.002>
- **KDIGO-AAV24**: KDIGO 2024 Clinical Practice Guideline for the Management of ANCA-Associated Vasculitis. Kidney
  Int 2024;105(3S):S71-S116. <https://doi.org/10.1016/j.kint.2023.10.008>
- **CARI25**: CARI Guidelines commentary on the KDIGO glomerular diseases guideline. Nephrology (Carlton)
  2025;30(9):e70119. <https://doi.org/10.1111/nep.70119> (PMC12439324)
- **PBS**: pbs.gov.au listing and item pages.
- **AIH**: Australian Immunisation Handbook, "Vaccination for people who are immunocompromised", section on
  secondary immunodeficiency due to medical therapies.
- **RACGP5**: RACGP Standards for general practices, 5th edition (PDF, read from a mirror; racgp.org.au refused the
  fetch).

Journal articles were located through PubMed and, where marked [F], read in PubMed Central. Each has its DOI link.

The guideline PDFs garble "≤" and "≥" in their text layer. Where a threshold mattered I checked it against the
rendered figure or the surrounding sentence. One place stays doubtful and is flagged in the lupus section.

---

## 1. IgA nephropathy (IgAN)

### 1.1 Recommended treatment

All from KDIGO-IgAN25 [F] unless marked.

- **Who is "at risk" and so considered for treatment beyond supportive care:** proteinuria >=0.5 g/day (or
  equivalent) while on or off treatment (Practice Point 1.4.1.1). The 2021 guideline used a higher bar: proteinuria
  >0.75-1 g/day despite at least 90 days of optimised supportive care (CARI25 [F]).
- **Treatment goal:** proteinuria <0.5 g/day, ideally <0.3 g/day; eGFR loss <1 mL/min/year (PP 1.4.2.1).
- **Everyone:** ACE inhibitor or ARB at optimised maximally tolerated dose (Recommendation 1.4.4.1, graded 1B),
  except with low blood pressure, bilateral renal artery stenosis or hyperkalaemia (PP 1.4.4.2). Blood pressure
  target <=120/70 mmHg. Dietary sodium <2 g/day, smoking and vaping cessation, weight control, endurance exercise,
  cardiovascular risk assessment (PP 1.4.2.2).
- **SGLT2 inhibitor:** suggested for patients at risk of progression (Rec 1.4.4.3, 2B). PP 1.4.4.4 notes
  uncertainty of value "especially in younger patients with IgAN and relatively preserved kidney function (eGFR
  >60)".
- **Sparsentan** (dual endothelin-angiotensin receptor antagonist): suggested (Rec 1.4.4.2, 2B); it replaces the
  ACEi/ARB and is never given with one (PP 1.4.4.3). Trial dose 400 mg once daily. Pregnancy testing before,
  during and one month after treatment.
- **Targeted-release budesonide (Nefecon; Tarpeyo/Kinpeygo):** a 9-month course suggested for patients at risk
  (Rec 1.4.3.1, 2B); trial dose 16 mg/day.
- **Systemic glucocorticoid, where Nefecon is not available** (the Australian situation, see section 8):
  reduced-dose regimen with antimicrobial prophylaxis (Rec 1.4.3.2, 2B). Regimen (PP 1.4.3.2): methylprednisolone
  0.4 mg/kg/day (max 32 mg/day) for 2 months, then taper by 4 mg/day each month, total 6-9 months. Stated
  conversion: 1 mg methylprednisolone = 1.25 mg prednisone or prednisolone; that is 0.5 mg/kg/day prednisolone,
  max 40 mg/day, falling 5 mg/day each month (my arithmetic). Given with Pneumocystis prophylaxis, hepatitis B
  antiviral prophylaxis in carriers, gastroprotection and bone protection "according to national guidelines".
- **Factors that raise glucocorticoid toxicity risk (argue against, PP 1.4.3.3):** eGFR <30, diabetes or
  prediabetes, obesity, latent infection (viral hepatitis, tuberculosis), active peptic ulcer, uncontrolled
  psychiatric illness, osteoporosis, cataracts.
- **Not recommended (Figure 4):** azathioprine, calcineurin inhibitors, rituximab, antiplatelets, anticoagulants,
  fish oil; cyclophosphamide only in rapidly progressive IgAN; mycophenolate (1.5-2 g/day) only in Chinese
  patients; hydroxychloroquine only in Chinese patients; tonsillectomy only in Japanese patients (PP 1.4.3.5).
- **Variants:** nephrotic syndrome with minimal-change features on biopsy is treated as minimal change disease (PP
  1.5.1). Rapidly progressive IgAN (>=50% eGFR fall in <=3 months) gets cyclophosphamide plus glucocorticoids as
  for ANCA vasculitis (PP 1.5.3).

CARI25 [F] on Australia: for dapagliflozin, the trial evidence establishes "it as a standard of care in our
region", and it "is also approved by the Therapeutic Goods Administration for this indication and is subsidised by
the Pharmaceutical Benefits Scheme". Targeted-release budesonide and sparsentan "await approval and public subsidy
in our region". The International IgAN Prediction Tool "is not validated in the Aboriginal, Torres Strait
Islander, and Maori population".

### 1.2 Share treated

- **Australia, Hunter region NSW** [F]: 104 patients with biopsy-proven IgAN, biopsies 2000-2020 (259 of 363
  excluded for incomplete data); 10 (9.6%) Aboriginal; mean creatinine 161.9 micromol/L and mean proteinuria
  2.5 g/day at presentation; median follow-up 72 months. **Immunosuppression used: 21 (20.2%).** "The decision to
  use immunosuppression was at the discretion of the individual clinician and was generally based on the presence
  of crescents on biopsy, the degree of chronicity and, in certain cases, significant proteinuria." 26.9% reached
  kidney failure. Swaminathan 2025, Int J Nephrol. <https://doi.org/10.1155/ijne/9976879>
- **CureGN (USA, Canada, Italy, Poland)** [F]: adults with IgAN (n=333), treatment at or before enrolment (within
  5 years of biopsy): no immunosuppressive agent 44.1%; corticosteroids 53.2%; mycophenolate 10.8%;
  cyclophosphamide 4.5%; azathioprine 3.9%; RAAS blockade 88.6%. Selewski 2018, Kidney Int Rep.
  <https://doi.org/10.1016/j.ekir.2018.07.021>
- **Long-standing disease** [F]: on NO immunosuppression at the evaluation visit: 68% of CureGN IgAN patients
  (biopsy <5 years earlier) and 89% of a New York cohort biopsied >5 years earlier. Across that older cohort 75%
  had completed at least one course. Delbarba 2020, Kidney Int Rep. <https://doi.org/10.1016/j.ekir.2020.03.017>
- **NSW glomerular disease registry** [A]: 230 patients (IgAN 38%, membranous 17%); across all diagnoses
  corticosteroids 30.4%, cyclophosphamide 8.7%, rituximab 5.7%. Jeyaruban 2025, Intern Med J.
  <https://doi.org/10.1111/imj.70056>
- **Documented gap** [F]: a literature review (search to December 2021) found no published IgAN treatment-pattern
  data for Australia. Zaidi 2024, BMC Nephrol. <https://doi.org/10.1186/s12882-024-03555-5>

Reading: in the one Australian cohort one in five IgAN patients ever had immunosuppression; in North American
academic centres about half had. Of those biopsied more than five years ago about one in ten is on any
immunosuppressive medicine at a given visit. Courses run 6-9 months, so the medicine is rarely on a long-standing
list. No Australian figure for SGLT2 inhibitor uptake in IgAN was found.

---

## 2. Focal segmental glomerulosclerosis (FSGS)

### 2.1 Recommended treatment

All KDIGO-GD21 [F] (Chapter 6; Figures 54 and 55 read from the rendered pages). No later KDIGO update for adults.

- **No immunosuppression** for FSGS of undetermined cause or secondary FSGS (PP 6.2.1.1). These get supportive
  care: ACEi/ARB, blood pressure control (systolic target <120 mmHg), sodium restriction.
- **Primary FSGS (nephrotic syndrome):** high-dose oral glucocorticoid first line (Rec 6.2.2.1, 1D). Prednisone
  1 mg/kg/day (max 80 mg) or 2 mg/kg alternate days (max 120 mg). At least 4 weeks, to a maximum of 16 weeks or
  until complete remission. Then taper by 5 mg every 1-2 weeks; total duration at least 6 months.
- **Glucocorticoid contraindicated or not tolerated:** calcineurin inhibitor instead (doses as below).
- **Steroid-resistant primary FSGS:** ciclosporin or tacrolimus for at least 6 months (Rec 6.3.1.1, 1C).
  Ciclosporin 3-5 mg/kg/day in 2 doses (trough 100-175 ng/mL) or tacrolimus 0.05-0.1 mg/kg/day in 2 doses (trough
  5-10 ng/mL). If it works, continue at least 12 months, then taper over 6-12 months. Stop if eGFR falls below 30.
- **Relapse of steroid-sensitive FSGS:** as for relapsing minimal change disease (section 6).
- CARI25 [F]: genetic testing is readily available in Australia; KDIGO gives no recommendation for disease
  resistant to both steroid and calcineurin inhibitor.

### 2.2 Share treated

- **CureGN** [F] (adults and children together): 468 of 637 participants with at least 6 months of follow-up
  received immunosuppression (73%); 169 never did. First agent: glucocorticoid alone 65%; calcineurin inhibitor
  with or without glucocorticoid 11%. Never-treated patients were older (median 36 v 26.5 years) and had less
  proteinuria (2.3 v 5.7 g/g). RAAS inhibitor: 20% at biopsy, 53% one year later. Blazius 2025, Kidney Med.
  <https://doi.org/10.1016/j.xkme.2025.100975>
- **Long-standing disease** [F]: on NO immunosuppression at the visit: 53% (CureGN, <5 years) and 67% (>5 years).
  Delbarba 2020 (link above).
- **Far North Queensland** [A]: 98 adults with biopsy-proven FSGS, January 1997 to June 2014, median follow-up 4.3
  years; 34 (35%) Aboriginal or Torres Strait Islander. "Seventeen (59%) patients initially treated with
  immunosuppression experienced an improvement in renal function" - so about 29 of 98 (30%) were initially
  treated. **That count is my arithmetic from the abstract, not a stated figure.** Greenwood 2017, Nephrology.
  <https://doi.org/10.1111/nep.12816>

Reading: the CureGN figure mixes children (mostly steroid-treated) with adults. The Queensland abstract implies
under a third of adults were treated, which fits a case mix heavy in secondary FSGS. The full text is needed for
the exact count.

---

## 3. ANCA-associated vasculitis (AAV) with kidney involvement

### 3.1 Recommended treatment

All KDIGO-AAV24 [F] unless marked. CARI25 endorses the KDIGO chapter [F].

- **Everyone with new-onset AAV gets induction:** glucocorticoids plus rituximab or cyclophosphamide (Rec 9.3.1.1,
  1B). Exception: consider stopping immunosuppression after 3 months in patients who remain on dialysis and have
  no extrarenal disease (PP 9.3.1.5).
- **Choice (Figure 7):** rituximab preferred in children and adolescents, premenopausal women and men concerned
  about fertility, frail older adults, where glucocorticoid-sparing matters, relapsing disease, PR3-ANCA disease.
  Cyclophosphamide preferred where rituximab is hard to access, or in severe disease (creatinine >354 micromol/L),
  where two IV pulses of cyclophosphamide with rituximab can be considered.
- **Doses (Figure 10):**
  - Oral cyclophosphamide 2 mg/kg/day for 3 months, up to 6 months for ongoing activity. Age 60: 1.5 mg/kg/day;
    age 70: 1.0 mg/kg/day; reduce by 0.5 mg/kg/day if GFR <30.
  - IV cyclophosphamide 15 mg/kg at weeks 0, 2, 4, 7, 10, 13 (and 16, 19, 21, 24 if required). Age 60:
    12.5 mg/kg; age 70: 10 mg/kg; reduce by 2.5 mg/kg if GFR <30.
  - Rituximab 375 mg/m2 weekly x 4, or 1 g at weeks 0 and 2.
  - Mycophenolate mofetil 2000 mg/day in divided doses (up to 3000 mg/day).
  - Avacopan 30 mg twice daily as an alternative to glucocorticoids, with rituximab or cyclophosphamide.
- **Prednisolone taper (Figure 9, the "reduced-corticosteroid dose" arm of the PEXIVAS trial), mg/day:**

| Week | <50 kg | 50-75 kg | >75 kg |
|---|---|---|---|
| 1 | 50 | 60 | 75 |
| 2 | 25 | 30 | 40 |
| 3-4 | 20 | 25 | 30 |
| 5-6 | 15 | 20 | 25 |
| 7-8 | 12.5 | 15 | 20 |
| 9-10 | 10 | 12.5 | 15 |
| 11-12 | 7.5 | 10 | 12.5 |
| 13-14 | 6 | 7.5 | 10 |
| 15-18 | 5 | 5 | 7.5 |
| 19-52 | 5 | 5 | 5 |
| >52 | local practice | local practice | local practice |

- **Maintenance (Rec 9.3.2.1, 1C; Figure 14):** rituximab, or azathioprine with low-dose glucocorticoid.
  - Rituximab 500 mg x 2 at complete remission, then 500 mg at months 6, 12 and 18 (MAINRITSAN scheme); or 1000 mg
    after induction and at months 4, 8, 12 and 16 (RITAZAREM scheme).
  - Azathioprine 1.5-2 mg/kg/day until 1 year after diagnosis, then decrease by 25 mg every 3 months.
  - Extended azathioprine: 1.5-2 mg/kg/day for 18-24 months, then 1 mg/kg/day until 4 years after diagnosis, then
    taper by 25 mg every 3 months; with it glucocorticoid 5-7.5 mg/day for 2 years, then reduce by 1 mg every
    2 months.
  - Mycophenolate mofetil 2000 mg/day for 2 years, or methotrexate (not if GFR <60), if azathioprine is not
    tolerated (PP 9.3.2.4).
- **Duration of maintenance:** "between 18 months and 4 years after induction of remission" (PP 9.3.2.2).
- **CARI25 [F]:** reduced corticosteroid dose, "tapering to 5 mg/day by 6 months with cyclophosphamide or
  withdrawing prednisolone by 6 months with rituximab". Avacopan "is now listed on the PBS for use in
  ANCA-vasculitis from October 2024".
- **Practice in Australia and New Zealand** [A]: survey with 55 responses. Plasma exchange was hard to access for
  44% of respondents, "more so in rural centres, and they also had difficulty accessing infusion centres". 93% of
  Australian clinicians reported easy access to rituximab. 42% prescribed a glucocorticoid regimen other than the
  PEXIVAS reduced dose. Chua 2024, Intern Med J. <https://doi.org/10.1111/imj.16340>

### 3.2 Share treated and still on treatment

- Essentially all receive induction (guideline recommendation [F]; no cohort denominator found).
- Seven-year follow-up of four European trials [A]: 296 patients with data; "mean length of glucocorticoid use
  being 40.4 months (S.D. 16.7)". Robson 2015, Rheumatology. <https://doi.org/10.1093/rheumatology/keu366>
- No Australian figure found for the share still on maintenance immunosuppression at 2, 5 or 10 years.

---

## 4. Lupus nephritis (LN)

### 4.1 Recommended treatment

All KDIGO-LN24 [F] unless marked.

- **Everyone with lupus, including LN:** hydroxychloroquine unless contraindicated (Rec 10.2.1.1, 1C). Starting
  dose "around 5 mg/kg/d"; 2-3 mg/kg/day may be too little; reduce by at least 25% when eGFR <30. Eye monitoring
  (citing the UK college): yearly from 1 year with tamoxifen, eGFR <60 or dose >5 mg/kg/day; otherwise from
  5 years.
- **Class I/II:** no kidney-directed immunosuppression with low-level proteinuria; treat extrarenal lupus. With
  nephrotic syndrome (lupus podocytopathy) treat as minimal change disease (Figure 4).
- **Class III/IV (with or without V), initial therapy (Rec 10.2.3.1.1, 1B):** glucocorticoids plus one of:
  1. mycophenolic acid analogue: mycophenolate mofetil 1.0-1.5 g twice daily or mycophenolate sodium 0.72-1.08 g
     twice daily, for at least 6 months;
  2. low-dose IV cyclophosphamide 500 mg every 2 weeks x 6; alternatives 0.5-1 g/m2 monthly x 6, or oral
     1.0-1.5 mg/kg/day (max 150 mg/day) for 2-6 months;
  3. belimumab (IV 10 mg/kg every 2 weeks x 3, then every 4 weeks, up to 2.5 years) with either of the above;
  4. mycophenolate plus a calcineurin inhibitor (voclosporin 23.7 mg twice daily; or tacrolimus, trough about
     5.5 ng/mL; up to 3 years) "when kidney function is not severely impaired".

  **Doubt:** the eGFR cut-off for option 4 is 45. Figure 5 reads "eGFR >45" for voclosporin; the recommendation
  line in the PDF text layer reads "≤45", which I take to be a garbled symbol. Check the printed guideline before
  coding this threshold.
- **Glucocorticoid (Figure 7), oral prednisone equivalent per day** after IV methylprednisolone 0.25-0.5 g/day for
  up to 3 days. The reduced-dose scheme is the one the guideline puts forward when response is satisfactory (PP
  10.2.3.1.1).

| Week | High dose | Moderate dose | Reduced dose |
|---|---|---|---|
| 0-2 | 0.8-1.0 mg/kg (max 80 mg) | 0.6-0.7 mg/kg (max 50 mg) | 0.5-0.6 mg/kg (max 40 mg) |
| 3-4 | 0.6-0.7 mg/kg | 0.5-0.6 mg/kg | 0.3-0.4 mg/kg |
| 5-6 | 30 mg | 20 mg | 15 mg |
| 7-8 | 25 mg | 15 mg | 10 mg |
| 9-10 | 20 mg | 12.5 mg | 7.5 mg |
| 11-12 | 15 mg | 10 mg | 5 mg |
| 13-14 | 12.5 mg | 7.5 mg | 2.5 mg |
| 15-16 | 10 mg | 7.5 mg | 2.5 mg |
| 17-20 | 7.5 mg | 5 mg | 2.5 mg |
| 21-24 | 5 mg | <5 mg | 2.5 mg |
| >25 | <5 mg | <5 mg | <2.5 mg |

- **Maintenance (Rec 10.2.3.2.1, 1B):** mycophenolate mofetil about 750-1000 mg twice daily, or mycophenolate
  sodium about 540-720 mg twice daily (PP 10.2.3.2.3). Azathioprine 1.5-2 mg/kg/day if mycophenolate is not
  tolerated, not available, or pregnancy is being considered (PP 10.2.3.2.1). Otherwise tacrolimus (trough about
  4-6 ng/mL) or ciclosporin (about 50-100 ng/mL) (Figure 8). With low-dose glucocorticoid.
- **Duration:** initial plus maintenance immunosuppression at least 36 months (PP 10.2.3.2.4). Glucocorticoid
  stopping can be considered after a complete renal response held for at least 12 months (PP 10.2.3.2.2).
- **Pure class V:** low-level proteinuria: ACEi/ARB and hydroxychloroquine, no kidney-directed immunosuppression.
  Nephrotic-range: add glucocorticoid plus one other agent.
- **Inadequate response:** rituximab may be considered (PP 10.2.3.1.7).
- **Adjuncts (Figure 3):** Pneumocystis prophylaxis; recombinant zoster vaccine; calcium and vitamin D;
  bisphosphonate when appropriate; lifetime cyclophosphamide <36 g; low-dose aspirin in pregnancy.
- **Pregnancy:** glucocorticoids, hydroxychloroquine, azathioprine, tacrolimus and ciclosporin "are considered
  safe" (PP 10.3.2.3); avoid pregnancy while on potentially teratogenic drugs (PP 10.3.2.1).
- **Australia (CARI25 [F]):** "Belimumab and voclosporin are not available in Australia and New Zealand for lupus
  nephritis."

### 4.2 Share treated and still on treatment

- **Top End, Northern Territory** [F]: 23 patients with new proliferative LN or nephrotic class V; 20 had
  mycophenolate induction (15 of those 20 Indigenous). The other three, all Indigenous: one rituximab; one
  tacrolimus with azathioprine (pregnant); one prednisolone alone. None had cyclophosphamide upfront. Indigenous
  patients received less mycophenolate over 24 weeks (255.9 g v 374.6 g). Pulse methylprednisolone 8 of 20 (40%).
  Mean cumulative prednisolone 3735 mg in 24 weeks. 96% of 46 infection hospitalisations were in Indigenous
  patients, "in spite of the routine use of trimethoprim-sulfamethoxazole antimicrobial prophylaxis for
  melioidosis and Pneumocystis pneumonia in our centre". Xu 2022, BMC Nephrol.
  <https://doi.org/10.1186/s12882-022-02849-w>
- **Cairns, Far North Queensland, 1990-2013** [A]: 16 of 40 LN patients were Aboriginal or Torres Strait Islander;
  proliferative LN in 13 of 16. "Despite use of multiple immunosuppressive agents", remission 4 of 14 (28.5%),
  end-stage kidney disease 4 of 14, death 5 of 16. Nigam 2020, Intern Med J. <https://doi.org/10.1111/imj.14710>
- **Ten-year follow-up of the Euro-Lupus trial** [A] (n=90): "Most patients in both groups were still treated with
  glucocorticoids, other immunosuppressant agents and blood pressure lowering drugs." Houssiau 2010, Ann Rheum
  Dis. <https://doi.org/10.1136/ard.2008.102533>
- **US insurance claims** [F, abstract and results]: 5000 LN patients starting an immunosuppressant. Antimalarial
  use in the prior 12 months 60.0%. In the induction cohort 50.8% were still on oral corticosteroid at any dose
  at 12 months and 21.5% on a high dose (mean 7.5 mg/day or more). In the maintenance cohort oral corticosteroid
  use fell from 61.4% in month 1 to 44.1% at 24 months; 15.8% were on a high dose at 24 months. Hunnicutt 2023,
  Rheumatol Ther. <https://doi.org/10.1007/s40744-023-00577-7>

Reading: every patient with class III-V disease is treated; guideline duration is at least three years, and the
one long trial follow-up says most are still on glucocorticoid and another agent at ten years. No Australian figure
for the share on each agent in a given year, and none for hydroxychloroquine coverage.

---

## 5. Membranous nephropathy (MN)

### 5.1 Recommended treatment

All KDIGO-GD21 [F] (Chapter 3; Figures 31 and 32 read from rendered pages).

- **All patients with proteinuria:** optimal supportive care (ACEi/ARB, blood pressure, oedema control).
- **No immunosuppression** if proteinuria <3.5 g/day, albumin >30 g/L and eGFR >60 (PP 3.3.2); nor with nephrotic
  syndrome and normal eGFR unless a risk factor for progression or a serious complication is present (PP 3.3.3).
- **Risk-based (Figure 31; Rec 3.3.1, 1B):** low risk: wait and see. Moderate: wait and see, or rituximab, or
  calcineurin inhibitor with or without glucocorticoid. High: rituximab, or cyclophosphamide with glucocorticoid,
  or calcineurin inhibitor with rituximab. Very high: cyclophosphamide with glucocorticoid.
- **Regimens (Figure 32):**
  - Cyclical: methylprednisolone 1 g IV x 3 at the start of months 1, 3, 5; prednisone 0.5 mg/kg/day in months
    1, 3, 5; cyclophosphamide 2.5 mg/kg/day in months 2, 4, 6.
  - Continuous: cyclophosphamide 1.5 mg/kg/day for 6 months with glucocorticoid.
  - Rituximab 1 g IV twice, 2 weeks apart; or 375 mg/m2 weekly x 1-4.
  - Tacrolimus 0.05-0.1 mg/kg/day, trough 3-8 ng/mL, 12 months.
  - Ciclosporin 3.5 mg/kg/day, trough 125-225 ng/mL. With either, prednisone 10 mg/day. "After 4 months,
    withdrawal if no response; after 12 months, consider tapering."
- **Spontaneous remission:** 45% with proteinuria >4 g/day after 6 months of conservative therapy; 34% with
  >8 g/day.
- **Cumulative cyclophosphamide** must not exceed 36 g; the authors "usually limit the cumulative dose to 25 g";
  maximum 10 g in patients who wish to conceive.
- **Prophylactic anticoagulation** by serum albumin: <25 g/L (bromocresol green assay) or <20 g/L (bromocresol
  purple); warfarin, or low-molecular-weight heparin with aspirin (CARI25 [F]).
- **Monitoring:** anti-PLA2R antibody 6 months after starting therapy (PP 3.3.4).
- **Australia (CARI25 [F]):** "No Medicare item number available to support subsidy of Anti-PLA2R antibodies
  testing in Australia."

### 5.2 Share treated

- **CureGN** [F]: of 324 treatment-naive adults, 244 (75%) started immunosuppression at some time over a median
  33 months; 55% within 6 months of biopsy; 25% never. First line among the treated: calcineurin inhibitor 40%,
  glucocorticoid alone 20%, cyclophosphamide 16%, rituximab 15%, mycophenolate 4%. 118 (48%) went on to a second
  line after a median 5 months. O'Shaughnessy 2019, Kidney Int Rep. <https://doi.org/10.1016/j.ekir.2019.09.005>
- **Long-standing disease** [F]: on NO immunosuppression at the visit: 58% (CureGN, <5 years), 75% (>5 years).
  Delbarba 2020 (link above).

No Australian figure found. The CureGN first-line mix predates the 2021 guideline, which puts rituximab first.

---

## 6. Minimal change disease (MCD) in adults

All KDIGO-GD21 [F] (Chapter 5; Figure 45 read from the rendered page). CARI25 endorses [F].

- **Initial:** prednisone or prednisolone 1 mg/kg/day (max 80 mg) or 2 mg/kg alternate days (max 120 mg), at least
  4 weeks, no longer than 16 weeks (PP 5.3.2); begin taper 2 weeks after complete remission (PP 5.3.3); taper
  over at least 24 weeks. Remission in 80-90%.
- **Frequently relapsing or steroid-dependent (Rec 5.3.1.1, 1C):** oral cyclophosphamide 2-2.5 mg/kg/day for 8-12
  weeks; or ciclosporin 3-5 mg/kg/day (level 150-200 ng/mL) or tacrolimus 0.05-0.1 mg/kg/day (level 4-7 ng/mL)
  for 1-2 years; or rituximab; or mycophenolate mofetil 1000 mg twice daily / mycophenolate sodium 720 mg twice
  daily.
- **No ACEi/ARB or statin** needed in steroid-responsive disease (CARI25 [F]).
- **Share on treatment** [F]: on NO immunosuppression at the visit: 25% (CureGN, <5 years), 33% (>5 years)
  (Delbarba 2020). "Only 45% of adults ever relapsed during a median observation period of 2.7 years" (201
  adult-onset patients). Chen 2023, Am J Kidney Dis. <https://doi.org/10.1053/j.ajkd.2022.11.012>

## 7. Anti-GBM disease

All KDIGO-GD21 [F] (Chapter 11; Figure 99 read from the rendered page). CARI25 endorses [F].

- Cyclophosphamide 2-3 mg/kg/day orally (2 mg/kg if over 55) for 2-3 months; prednisone 1 mg/kg/day reduced to
  20 mg/day by 6 weeks, about 6 months in total (PP 11.2.3); plasma exchange until antibody undetectable (PP
  11.2.2).
- Not treated (Rec 11.2.1, 1C): on dialysis at presentation with 100% crescents or >50% global
  glomerulosclerosis and no lung haemorrhage.
- **No maintenance therapy** (PP 11.2.4); relapse <5% (CARI25 [F]). Patients positive for both anti-GBM and ANCA
  get maintenance as for AAV (PP 11.2.5).
- So a patient a year or more past diagnosis has no immunosuppressive medicine on the list.

---

## 8. Australian availability and who supplies (task item 3)

### 8.1 How the PBS programs map to "who dispenses"

PBS Highly Specialised Drugs Program page [F]:

- Section 100 HSD medicines "have restrictions on where they can be prescribed and supplied". The patient must
  "attend a participating hospital and be a day admitted patient, a non-admitted patient or a patient on
  discharge" and "be under appropriate specialist medical care".
- "An eligible medical practitioner in a public or private hospital may prescribe HSDs." Community-based
  prescribing is allowed only for clozapine maintenance, HIV antiretrovirals, opioid dependence treatment,
  hepatitis B medicines, lanreotide and octreotide.
- "Private hospital prescriptions for HSDs can be dispensed by s94 approved private hospital authorities or by
  s90 approved pharmacists." (s90 = community pharmacy.) Public hospital HSD scripts are supplied by the hospital.
- Not more than two months' supply, up to 5 repeats.

General Schedule items are ordinary PBS scripts: any PBS prescriber, including a GP, and any community pharmacy,
subject to the restriction on the item.

### 8.2 PBS listings read on 19 December 2026 [F]

"Unrestricted" is the PBS site's "No restrictions". "Streamlined" is "Authority Required (STREAMLINED)".

| Medicine | PBS program and restriction | Item codes | Dispensed by |
|---|---|---|---|
| Prednisolone 1, 5, 25 mg tablets | General, unrestricted, 4 repeats | 3152X, 1917X, 1916W | community pharmacy |
| Prednisone 1, 5, 25 mg tablets | General, unrestricted, 4 repeats | 1934T, 1935W, 1936X | community pharmacy |
| Azathioprine 25, 50 mg | General, unrestricted, 5 repeats | 2688L, 2687K | community pharmacy |
| Mycophenolate mofetil 250, 500 mg | General, **unrestricted**, 5 repeats | 8649F, 8650G | community pharmacy |
| Mycophenolate mofetil (HSD) | S100 HSD, streamlined: allograft only | 9501C, 9502D, 6208R, 6209T | hospital |
| Mycophenolate sodium 180, 360 mg | General, **unrestricted**, 5 repeats | 2150E, 2193K | community pharmacy |
| Mycophenolate sodium (HSD) | S100 HSD, streamlined: lupus nephritis | 9503E, 9504F, 6369F, 6370G | hospital |
| Tacrolimus 0.5, 1, 5 mg capsules | General, **unrestricted**, 3 repeats | 8646C, 8647D, 8648E | community pharmacy |
| Tacrolimus 1 mg modified release | General, **unrestricted**, 3 repeats | 5300Y | community pharmacy |
| Ciclosporin 10-100 mg capsules | General, **unrestricted**, 3 repeats | 8657P, 8658Q, 8659R, 8660T | community |
| Ciclosporin oral liquid | General, **unrestricted**, 3 repeats | 8661W | community pharmacy |
| Ciclosporin 100 mg (HSD) | S100 HSD, streamlined: nephrotic syndrome | 5636P, 6354K | hospital |
| Cyclophosphamide 50 mg tablets | General, Restricted Benefit, 2 repeats | 1266P | community pharmacy |
| Cyclophosphamide 2 g injection | Chemotherapy items, public/private hospital | 15520W, 15505C | hospital infusion |
| Rituximab 500 mg/50 mL | S100 HSD public/private, **unrestricted** | 13101M, 13095F | hospital infusion |
| Rituximab 100 mg/10 mL | S100 HSD public/private, **unrestricted** | 13088W, 13109Y | hospital infusion |
| Hydroxychloroquine 200 mg | General, unrestricted, 3 repeats | 1512N | community pharmacy |
| Trimethoprim-sulfamethoxazole DS | General, unrestricted, 10 tablets, 1 repeat | 2951H | community pharmacy |
| Trimethoprim-sulfamethoxazole DS | General, streamlined: PJP prophylaxis, 2 rpt | 10784N | community pharmacy |
| Dapagliflozin 10 mg | General, streamlined: chronic kidney disease | 13106T, 15257B | community pharmacy |
| Empagliflozin 10 mg | General, streamlined: chronic kidney disease | 14092Q, 15253T | community pharmacy |
| Avacopan 10 mg capsules | General, Authority Required: AAV induction | 14605Q | community pharmacy |
| Iptacopan 200 mg | General, Authority Required: PNH only | 15064W | community pharmacy |
| Anifrolumab 300 mg | S100 HSD, Authority Required: lupus | 14195D, 14189T | hospital |
| Finerenone | General, streamlined: CKD with type 2 diabetes | 13316W, 13335W | community pharmacy |

Notes to the table:

- In each HSD row the public-hospital codes come first and the private-hospital codes last. 15257B and 15253T are
  the 60-day-prescription versions of the SGLT2 inhibitor items (seen on pages saved on 17 December). Streamlined
  authority code for 13106T is 18624.
- Rituximab brands listed: Riximyo, Ruxience, Truxima [F]. The listing became unrestricted on 1 September 2022;
  before that it was limited to rheumatoid arthritis, GPA/MPA and blood cancers [S].
- Restriction wording read [F]:
  - **Cyclophosphamide tablets (1266P):** "Must be treated by a medical practitioner; OR ... by a nurse
    practitioner" in shared care and continuing existing therapy. So a GP may prescribe.
  - **Mycophenolate sodium HSD, lupus nephritis:** "The condition must be proven by biopsy. ... Must be treated by
    a nephrologist or in consultation with a nephrologist." The consulting nephrologist's name must be in the
    record.
  - **Ciclosporin HSD, nephrotic syndrome (streamlined code 6631):** failed, intolerant of or unsuitable for
    "steroids and cytostatic drugs", "must not have renal impairment", "Must be treated by a nephrologist".
  - **Avacopan (14605Q):** severe granulomatosis with polyangiitis or severe microscopic polyangiitis; active;
    organ- or life-threatening; with at least one other drug of a regimen in the Product Information; "must not
    receive more than 12 months of PBS-subsidised treatment with this drug per induction". No prescriber type is
    named.
- **Not on the PBS** (searched by generic and brand name on pbs.gov.au [F]):
  - Targeted-release budesonide (Tarpeyo/Kinpeygo): the only oral budesonide items are 3 mg capsules for Crohn
    disease (12915R) and orally disintegrating tablets for eosinophilic oesophagitis. TGA status not found.
  - Sparsentan (Filspari): PBS Medicine Status page [F]: considered by the PBAC on 4 November 2026; outcome not
    yet published at 1 December 2026; requested a General Schedule streamlined listing for IgAN with proteinuria
    >=1.0 g/day after at least 12 weeks of ACEi/ARB. TGA: under evaluation, application accepted March 2026 [S].
  - Belimumab (Benlysta): TGA registration extended to lupus nephritis 29 September 2022 [S]; PBAC did not
    recommend it for lupus in November 2019 and July 2020 [S].
  - Voclosporin (Lupkynis): no TGA or PBAC record found.
  - Iptacopan for C3 glomerulopathy: PBAC did not recommend, November 2025 [S]. Nothing found for IgAN.
  - Obinutuzumab for lupus nephritis: PBAC recommended an S100 HSD listing; not listed as at March 2026 [S].

### 8.3 Mycophenolate, tacrolimus, ciclosporin, rituximab: the "not subsidised" premise does not hold

The task brief expected mycophenolate and rituximab to be unsubsidised for glomerular disease. The schedule read
today says otherwise:

- Mycophenolate mofetil, mycophenolate sodium, tacrolimus and ciclosporin each have a General Schedule item whose
  restriction field reads "No restrictions" [F]. Such an item can be prescribed for any indication by any PBS
  prescriber, a GP included, and dispensed by a community pharmacy.
- Rituximab is an unrestricted S100 HSD benefit [F]: a hospital specialist can prescribe it PBS-subsidised for
  membranous nephropathy, minimal change disease or lupus nephritis. It is infused at the hospital and never
  dispensed to the patient.
- I could not find the date or PBAC document for the general-schedule listings becoming unrestricted.
- Whether glomerular use is outside the TGA-approved indication was **not verified**: no Product Information was
  read. The HSD indications suggest ciclosporin (nephrotic syndrome) and mycophenolate sodium (lupus nephritis)
  are labelled for those uses; mycophenolate mofetil's HSD indications are transplant only.

Consequence for a GP record: every oral immunosuppressant here reaches the patient through a community pharmacy
on a script a GP is permitted to write or repeat. Who actually writes it (nephrologist or GP) is a practice
question; no data found.

### 8.4 SGLT2 inhibitors for proteinuric CKD: live PBS criteria [F]

Dapagliflozin 13106T and empagliflozin 14092Q share one restriction text:

- Chronic kidney disease present for at least 3 months, and eGFR 20-90 mL/min/1.73 m2, and either
  - eGFR 45-90 with urine albumin:creatinine ratio "at least 200 mg/g (22.6 mg/mmol)", or
  - eGFR 20-45 "with any level of urinary albumin to creatinine ratio".
- "Patient must be stabilised, for at least 4 weeks, on either: (i) an ACE inhibitor or (ii) an angiotensin II
  receptor antagonist, unless medically contraindicated".
- Stop before dialysis or transplant; no second SGLT2 inhibitor.
- **Exclusion that matters here:** "Patients with polycystic kidney disease, lupus nephritis or ANCA-associated
  vasculitis; patients requiring or with a recent history of cytotoxic or immunosuppressive therapy for kidney
  disease; and patients with an organ transplant are not eligible for treatment with this drug."

So under the PBS a patient with lupus nephritis or ANCA vasculitis, or anyone currently or recently on
immunosuppression for kidney disease, does not qualify for the CKD item. IgAN, FSGS or membranous nephropathy on
supportive care alone does qualify if the eGFR and albuminuria rules are met. "Recent" is not defined in the text.
Earlier search snippets described a narrower 2021 rule (eGFR 25-75, ratio 200-5000 mg/g) [S]; the text above
supersedes it.

---

## 9. Medicines and tests that accompany immunosuppression (task item 4)

### 9.1 Pneumocystis prophylaxis (trimethoprim-sulfamethoxazole)

- KDIGO-GD21 PP 1.8.4 [F]: prophylactic TMP-SMX "should be considered in patients receiving" high-dose prednisone
  or other immunosuppressive agents such as rituximab and cyclophosphamide. Figure 6 lists it under
  chemoprophylaxis.
- AAV (KDIGO-AAV24 text and CARI25) [F]: for the duration of the cyclophosphamide course, or for 6 months after
  rituximab induction; longer with repeated rituximab, structural lung disease, or ongoing immunosuppression or
  glucocorticoid.
- IgAN [F]: required with the reduced-dose glucocorticoid regimen (Rec 1.4.3.2).
- Lupus [F]: listed in Figure 3; the text cites a 41.9% adverse reaction rate to TMP-SMX in lupus.
- **Dose, Australian source** [F]: Australasian consensus guideline for patients with malignancy, Table 3: adult
  160/800 mg (one double-strength tablet) daily, or 80/400 mg (one single-strength tablet) daily, or 160/800 mg
  three times a week. "Prophylaxis should continue for at least 6 weeks after steroid cessation." Cooley 2014,
  Intern Med J 44(12b):1350-63. <https://doi.org/10.1111/imj.12599>
- **Trigger dose** [F, same paper]: prednisone at 20 mg/day or more for more than 14 days "is considered to be
  T-cell immunosuppressive". The sentence is written about children over 10 kg; no adult-specific sentence read.
- No Australian nephrology- or rheumatology-specific prophylaxis guideline was found.
- **Tropical north** [F]: the Darwin unit gives TMP-SMX routinely as combined melioidosis and Pneumocystis
  prophylaxis (Xu 2022). Dose and season rule are in that paper's reference 23, not read.

### 9.2 Gastro-protection

KDIGO-GD21 Figure 6 [F] lists H2 blockers or proton pump inhibitors under chemoprophylaxis. KDIGO-IgAN25 [F]
requires gastroprotection "according to national guidelines" with systemic glucocorticoid. Neither names an agent
or dose. No Australian statement found.

### 9.3 Bone protection

- KDIGO [F]: calcium and vitamin D; bisphosphonate "when appropriate" (KDIGO-LN24 Figure 3; KDIGO-GD21 Figure 6).
- RACGP and Healthy Bones Australia 2024 guideline [F]: prolonged glucocorticoid is "at least four months
  cumulative prednisone or equivalent prednisone dose ≥7.5 mg per day". "Antiresorptive therapy is recommended
  (and subsidised by the PBS) for primary fracture prevention in glucocorticoid-induced osteoporosis when the
  T-score is ≤-1.5."
- The PBS criterion as usually quoted (3 months or more at 7.5 mg/day or more, T-score -1.5 or lower) [S]; the
  live PBS wording was not read.

### 9.4 Vaccination

Australian Immunisation Handbook [F]:

- Live vaccines "are generally contraindicated during immunosuppressive therapy". Give them at least 4 weeks
  before treatment starts where feasible.
- After mycophenolate, calcineurin inhibitors, cyclophosphamide or azathioprine above 3 mg/kg/day: live vaccines
  at least 3 months after treatment ends. After rituximab: at least 6 months, with immune competence confirmed.
- Exceptions: hydroxychloroquine, complement inhibitors, and azathioprine at 3 mg/kg/day or less (on specialist
  advice).
- Corticosteroid at 20 mg/day or more (prednisolone equivalent) or for 14 days or more: live vaccines 4 weeks
  before, or at least 4 weeks after stopping, or once below 20 mg/day for at least a month.
- Non-live vaccines for immunocompromised adults: influenza yearly; one dose of 21vPCV at 18 or over if not
  already given; recombinant zoster from age 18; RSV one dose at 60 or over (can consider at 50-59); COVID-19.

Others:

- KDIGO-GD21 PP 1.8.1 [F]: pneumococcal vaccine, influenza vaccine for patient and household, Shingrix.
- CARI25 [F]: ATAGI recommends a third primary COVID-19 dose for people on more than 20 mg/day of corticosteroid
  for more than 14 days, mycophenolate, azathioprine, calcineurin inhibitors, cyclophosphamide or anti-CD20
  therapy.

### 9.5 Screening before immunosuppression

- Tuberculosis, hepatitis B, hepatitis C, HIV, syphilis (KDIGO-GD21 PP 1.8.2 [F]).
- **Strongyloides** in anyone who "once resided in endemic tropical environments" (PP 1.8.3 [F]); hyperinfection
  can follow "as little as a few days of glucocorticoid therapy", and empiric ivermectin is an option where
  screening is not possible (chapter 1 text [F]). CARI25 [F] names tuberculosis and strongyloides as the
  endemic-area screens. This applies directly to remote northern Australia.
- Hepatitis B antiviral prophylaxis in carriers given glucocorticoid (KDIGO-IgAN25 [F]).

### 9.6 Blood and urine tests

- **Mycophenolate** [F]: "full blood counts and liver function tests every 2 to 4 weeks for the first few months
  of treatment and then every 1 to 3 months after that"; the GP "will be informed about the monitoring schedule".
  Australian Rheumatology Association patient information sheet, 2024.
- **Azathioprine** [F]: TPMT enzyme test before starting; "usually started at 50mg to 100mg per day"; "maximum
  dose can be up to 250mg per day"; "regular blood tests as directed"; allopurinol raises azathioprine levels.
  ARA patient sheet. The test interval is not stated in the passages read.
- **Tacrolimus trough targets** [F]: FSGS 5-10 ng/mL; MCD 4-7; MN 3-8; lupus maintenance about 4-6 (KDIGO-GD21
  Figures 32, 45, 54; KDIGO-LN24 Figure 8).
- **Ciclosporin trough targets** [F]: FSGS 100-175 ng/mL; MCD 150-200; MN 125-225; lupus maintenance about 50-100
  (same figures).
- **Rituximab** [F]: IgG at baseline and every 6 months (KDIGO-AAV24; CARI25).
- **Hydroxychloroquine eye checks:** KDIGO-LN24 [F] as in section 4.1. RANZCO: examination in the first year,
  then yearly after 5 years, earlier with dose >5 mg/kg/day, renal impairment or tamoxifen [S].
- **Proteinuria** [F]: KDIGO-GD21 and CARI25 prefer a timed (24-hour) collection over a spot ratio.
- **Not found:** how often creatinine, full blood count, drug level and urine protein are checked in stable
  disease, in any Australian source; how often a calcineurin inhibitor level is taken.

---

## 10. Recording medicines prescribed by others (task item 5)

- RACGP5, Criterion QI2.1 [F]: Indicator B requires a current health summary with, where relevant, a "current
  medicines list". The text adds: "It is good practice to ask patients if they are taking any medicines not
  prescribed by the practice or if they are using complementary therapies, and to record this information in
  their patient health record." It lists, among other information the record may hold, "medicines the patient
  takes that were not prescribed or advised by the practice".
- RACGP5, Criterion QI2.2 [F]: "Practitioners also need to ask the patient about any medicines that were not
  prescribed or advised within the practice because of the potential for side effects and drug interactions. The
  confirmed list of the patient's current medication must be included in letters of referral, including those for
  hospital admissions." Indicator D: the clinical team ensures "that patients and other health providers to whom
  we refer receive an accurate and current medicines list".
- The Standards therefore expect medicines prescribed elsewhere to be asked about and recorded. They do not name
  hospital-only or infused medicines.
- Australian Commission on Safety and Quality in Health Care [S]: a best possible medication history covers
  prescription, over-the-counter and complementary medicines and is confirmed from two sources, the GP's record
  being one. This is hospital-facing guidance.
- A practice update from Advanced Pharmacy Australia and the RACGP, "Medication Management at Transitions of
  Care", ties reconciliation after discharge to QI2.1. I searched its text for infusions and Section 100 medicines
  and found nothing; I did not read it through.
- Nothing found from NPS MedicineWise on this question.

---

## 11. Gaps (task item 6)

Looked for and not found:

1. **Australian share-treated data** beyond one IgAN cohort (Hunter, 20.2%) and abstracts from Far North
   Queensland and NSW. Nothing for membranous nephropathy, minimal change disease or ANCA vasculitis.
2. **Share still on immunosuppression N years after diagnosis:** only one cross-section (under v over 5 years,
   four diseases, North America), one trial abstract for lupus (10 years, "most") and one for ANCA vasculitis
   (mean glucocorticoid duration 40.4 months). No year-by-year curves, nothing Australian.
3. **Hydroxychloroquine coverage in Australian lupus nephritis;** only a US claims figure (60%).
4. **SGLT2 inhibitor uptake** in Australian glomerular disease.
5. **Date and PBAC document** for the general-schedule listings of mycophenolate, tacrolimus and ciclosporin
   becoming unrestricted.
6. **TGA Product Information:** labelled indications were not read, so "off-label" is unverified for every
   medicine. TGA status of targeted-release budesonide and voclosporin not found.
7. **Therapeutic Guidelines (eTG) and the Australian Medicines Handbook:** paywalled; not used.
8. **Australian Prescriber:** no article on immunosuppression in glomerulonephritis located.
9. **Who writes the script** (nephrologist or GP), and how GPs record hospital-given rituximab: no data and no
   guidance.
10. **Proton pump inhibitor co-prescription:** guidelines say "gastroprotection" without agent or dose; no rates.
11. **Melioidosis prophylaxis** dose and season rule for immunosuppressed patients in the tropical north.
12. **KDIGO-LN24 eGFR threshold** for adding a calcineurin inhibitor: symbol ambiguous in the PDF text layer.
13. **Aboriginal and Torres Strait Islander patients:** lupus nephritis data from Darwin and Cairns only. Nothing
    on IgAN, membranous nephropathy or vasculitis treatment in remote communities. CARI25 [F] notes
    post-streptococcal glomerulonephritis "is more common among Aboriginal, Torres Strait Islander, Pasifika, and
    Maori Peoples than the global average"; that disease is not treated with immunosuppression.
14. **ANZDATA:** not checked whether it holds pre-dialysis immunosuppression data.
