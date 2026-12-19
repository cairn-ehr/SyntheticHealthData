# Immunosuppression in long-standing glomerular disease with advanced CKD: research notes

Research note, 19 December 2026, for issue 120, part A (the cause of known kidney disease), after the maintainer
asked for background research into who is still on an immunosuppressant ("run some background research"). By a
research agent of a Claude Code session: web research only, each fact with its source and how it was read. Two
parts: (1) immunosuppression once kidney function is poor; (2) figures transcribed a second time from the five
source tables behind `[kidney_cause]` in `cohort.toml`. What the session made of it is in
`docs/superpowers/specs/2026-12-19-kidney-cause-design.md`.

## How to read these notes

- **[F]** read in the full text or the primary table. **[A]** abstract only. **[S]** search-result snippet only.
- **[F*]** full text read through a fetch tool that returns an extraction of the page, not the raw page. Two papers
  (Kauffmann 2021, Gaillard 2024). Where the extraction overlaps the abstract the numbers agree; spot-check before
  relying on a figure that appears only in the extraction.
- Journal articles were located through PubMed; each carries its DOI link.
- Arithmetic of mine is shown and labelled "derived".
- Short names for the guidelines:
  - **KDIGO-GD21**: KDIGO 2021 Glomerular Diseases.
    <https://kdigo.org/wp-content/uploads/2017/02/KDIGO-Glomerular-Diseases-Guideline-2021-English.pdf>
  - **KDIGO-GN12**: KDIGO 2012 Glomerulonephritis (superseded).
    <https://kdigo.org/wp-content/uploads/2017/02/KDIGO-2012-GN-Guideline-English.pdf>
  - **KDIGO-LN24**: KDIGO 2024 Lupus Nephritis.
    <https://kdigo.org/wp-content/uploads/2024/01/KDIGO-2024-Lupus-Nephritis-Guideline.pdf>
  - **KDIGO-AAV24**: KDIGO 2024 ANCA-Associated Vasculitis.
    <https://kdigo.org/wp-content/uploads/2024/02/KDIGO-2024-ANCA-Vasculitis-Guideline.pdf>
  - **KDIGO-IgAN25**: KDIGO 2025 IgA Nephropathy and IgA Vasculitis.
    <https://kdigo.org/wp-content/uploads/2025/09/KDIGO-2025-IgAN-IgAV-Guideline.pdf>
  - **KDIGO-MBD17**: KDIGO 2017 CKD Mineral and Bone Disorder update.
    <https://kdigo.org/wp-content/uploads/2017/02/2017-KDIGO-CKD-MBD-GL-Update.pdf>
  - **EULAR-LN19**: 2019 EULAR/ERA-EDTA lupus nephritis recommendations, accepted manuscript.
    <https://api.repository.cam.ac.uk/server/api/core/bitstreams/16e261c0-868a-423d-93b4-7f189482d315/content>
    (published as <https://doi.org/10.1136/annrheumdis-2020-216924>)
  - **ACR-LN24**: 2024 American College of Rheumatology lupus nephritis guideline, summary sheet.
    <https://assets.contentstack.io/v3/assets/bltee37abb6b278ab2c/blt4db6d0b451e88caf/lupus-nephritis-guideline-summary-2024.pdf>
  - **CARI25**: CARI Guidelines commentary on the KDIGO glomerular diseases guideline, Nephrology (Carlton) 2025.
    <https://doi.org/10.1111/nep.70119>
  - **KHA-5**: Kidney Health Australia, CKD Management in Primary Care, 5th edition (July 2024).
    <https://kidney.org.au/wp-content/uploads/2025/11/KHA-CKD-Handbook-5th-Ed-July2024.pdf>

---

# PART 1. Immunosuppression once kidney function is poor

## 1.0 What applies to every glomerular disease

- KDIGO-GD21, general principles, "Point of no return" [F]: "This concept has no precise definition but describes a
  situation in the natural history of a chronic glomerular disease where severe loss of kidney function (to an
  eGFR <20-30 ml/min per 1.73 m2) is accompanied by such extensive and irreversible kidney injury (primarily
  interstitial fibrosis and tubular atrophy, and/or bilateral renal atrophy) that any therapeutic strategy being
  tested cannot reasonably be expected to alter the natural history of progressive deterioration in kidney
  function (therapeutic futility)." It adds that "these subjects with reduced kidney function may be at higher
  risk of adverse effects of the therapies being tested", and that even where specific interventions are likely
  futile, therapies against non-kidney complications continue.
- KDIGO-GD21, cyclophosphamide [F]: dose "should be reduced (by >=30%) in patients with eGFR <30 ml/min per
  1.73 m2, and by 50% in patients on dialysis".
- KDIGO-GD21, calcineurin inhibitors [F]: "Susceptibility to CNI nephrotoxicity is also increased in patients with
  impaired kidney function."
- KDIGO-GD21 [F]: "Bisphosphonates (except in the presence of kidney failure) are used to minimize loss of bone
  density during prolonged treatment with glucocorticoids."
- CARI25 [F]: endorses the KDIGO chapters; no statement of its own on stopping immunosuppression at eGFR below 30
  or on dialysis. For the membranoproliferative pattern it repeats "supportive care is advised for people with
  sub-nephrotic proteinuria or eGFR < 30 mL/min/1.73 m2".
- **No registry was found that reports immunosuppressant use by CKD stage, or among dialysis patients by primary
  kidney disease** (ANZDATA, UK Renal Registry/RaDaR, DOPPS, CKD.QLD, CureGN searched through PubMed and the web).
  CureGN excludes kidney failure. ANZDATA publications on lupus, ANCA vasculitis and IgAN at kidney failure report
  survival only (see each disease). See Gaps.
- Nearest substitute, long-standing disease, not stratified by eGFR [F]: adults whose first biopsy was more than
  5 years earlier (n=256, one New York centre, CureGN entry criteria so no kidney failure). On no
  immunosuppression at the index visit: **IgAN 89%, membranous 75%, FSGS 67%, minimal change 33%**; that is, on an
  immunosuppressant: IgAN 11%, membranous 25%, FSGS 33% (derived, 100 minus each). "75% of patients ... had
  completed at least 1 course of immunosuppression"; "33% had tried at least 3 different rounds". The paper does
  not break treatment down by eGFR. Delbarba 2020, Kidney Int Rep. <https://doi.org/10.1016/j.ekir.2020.03.017>

## 1.1 Lupus nephritis

### a. Guidelines

- KDIGO-LN24 **Recommendation 10.2.1.1** [F]: "We recommend that patients with SLE, including those with lupus
  nephritis (LN), be treated with hydroxychloroquine or an equivalent antimalarial unless contraindicated (1C)."
  No exception is made for advanced CKD or dialysis; the dose is cut (section 1.6).
- KDIGO-LN24 **Practice Point 10.3.4.1** [F]: "Patients with LN who develop kidney failure may be treated with
  hemodialysis, peritoneal dialysis, or kidney transplantation; and kidney transplantation is preferred to
  long-term dialysis." Text beneath [F]: "Although lupus activity tends to decrease after kidney failure
  develops, patients can still flare, so periodic monitoring is required." KDIGO-LN24 gives **no practice point
  on continuing or stopping immunosuppression after kidney failure**.
- KDIGO-LN24 maintenance before kidney failure [F]: Rec 10.2.3.2.1 mycophenolic acid analogue for maintenance
  (1B); PP 10.2.3.2.1 azathioprine as the alternative; PP 10.2.3.2.2 "Glucocorticoids should be tapered to the
  lowest possible dose during maintenance, except when glucocorticoids are required for extrarenal lupus
  manifestations; discontinuation of glucocorticoids can be considered after patients have maintained a complete
  clinical renal response for >=12 months"; PP 10.2.3.2.4 total duration "should be >=36 months".
- EULAR-LN19 **statement 7.2** [F]: "Immunosuppression in end-stage kidney disease on dialysis should be guided by
  extra-renal manifestations." (level 2b/C, agreement 9.76). Text [F]: "Once on kidney replacement therapy, the
  disease usually follows a quiescent course and flares (renal and extra-renal) are less frequent but still can
  occur."
- EULAR-LN19 [F]: hydroxychloroquine "is recommended for all patients with LN" and "should be continued
  indefinitely".
- ACR-LN24 summary sheet [F]: "In people with LN on current dialysis or after kidney transplantation, we strongly
  recommend regular follow up with rheumatology." "Dosage of LN medications should be adjusted in people with
  decreased GFR at initiation of therapy and periodically." The summary sheet has no line on hydroxychloroquine
  after kidney failure; the full guideline text was not read.
- CARI25 [F]: maintenance "should last at least 36 months, with glucocorticoids being discontinued after 12 months
  of complete remission". Nothing on kidney failure.

### b. Share still treated

No Australian data. No study of CKD stage 4-5 not on dialysis. Dialysis data, United States and France:

- **US national registry (USRDS with Medicare Part D), incident kidney failure from lupus, 2006-2013** [F]:
  n=2654 with drug cover within 93 days; initial modality haemodialysis in about 90%, peritoneal dialysis about
  10%; median age about 40. At baseline: neither hydroxychloroquine (HCQ) nor corticosteroid (CS) 1076 (41%);
  HCQ alone 220 (8%); HCQ and CS 509 (19%); CS alone 849 (32%).
  - Derived: any HCQ (220+509)/2654 = 27.5% (paper: "only 28%"); any CS (509+849)/2654 = 51.2%.
  - Baseline mycophenolate, azathioprine, tacrolimus or ciclosporin [F, Table 1]: 62, 33, 130 and 181 in the four
    groups; derived (62+33+130+181)/2654 = 406/2654 = 15.3%. Text: "Among baseline HCQ- patients, 44% were
    prescribed CS and 13% were prescribed MMF or azathioprine".
  - Over follow-up (median 761 days): HCQ never prescribed 54%, continued to the end 25%, discontinued 21%.
    CS never 24%, continued to the end 39%, discontinued 37%. Among 1544 with 2 or more years of follow-up: 38%
    continued CS and 26% continued HCQ to the end.
  - Doses: HCQ median 400 mg (IQR 200, 400). Last CS dose median 10 mg/day (IQR 5, 20), prednisone equivalent,
    "showing that >50% were receiving CS doses of >10mg/day".
  - Caveats in the paper: private-insurance scripts not captured; no disease-activity data. The table header
    prints n=549 for the CS-alone group; the text and the row counts give 849.
  - Broder 2022, Arthritis Care Res. <https://doi.org/10.1002/acr.24728>
- **US registry, prevalent, fiscal 2011** [A]: 10,276 patients with SLE and kidney failure with Part D; 2048
  (19.9%) filled HCQ. Mean dose 321 mg/day; 200 mg in 37.5%, 400 mg in 56.7%. More likely with haemodialysis
  (OR 1.50) and rheumatologist care (OR 5.06); less likely in men and from age 45. The denominator is all kidney
  replacement patients in the registry file, so it may include transplant recipients (not stated in the abstract).
  Bethel 2016, J Investig Med. <https://doi.org/10.1136/jim-2016-000065>
- **France, national registry (REIN) linked to claims, dialysis started 2008-2011** [A, F*]: n=137, median age 42,
  haemodialysis 115 (83.9%), peritoneal dialysis 22 (16.1%). "Off-treatment" = 0-5 mg/day corticosteroid, with or
  without HCQ, and no immunosuppressant. Off-treatment: 67.7% at start, 76.0% at 12 months, 82.3% at 24 months,
  83.4% at 36 months, 80.3% at 48 months. Derived share on more than 5 mg/day prednisone or an immunosuppressant:
  32.3%, 24.0%, 17.7%, 16.6%, 19.7%. Among those on HCQ at the start, 61.5% took more than 5 mg/day prednisone
  (26.2% of those not on HCQ) and 44.2% an immunosuppressant (27.4%). The share on HCQ itself is not reported.
  (The results text prints 76.1% and 83.5% where the abstract and table print 76.0% and 83.4%.)
  Gaillard 2024, Rheumatology (Oxford). <https://doi.org/10.1093/rheumatology/kead293>
- **One New York centre, 59 patients followed before and after kidney failure** [F]: HCQ at onset of kidney
  failure 33/59 (56%); of those 21 continued and 12 stopped (6 for "inactive SLE", 1 retinopathy); 8 started
  after; "29/59 (49%) patients had an active HCQ prescription at the last post-ESRD visit". HCQ dose at the last
  visit: 200 mg daily 25/33 (76%), 400 mg daily 8/33 (24%). After kidney failure (Table 2, HCQ use N = 31, no HCQ use
  N = 28), corticosteroid use 28 (90%) and 20 (74% as printed; 20/28 is 71%); immunosuppressant (azathioprine,
  cyclophosphamide, mycophenolate, tacrolimus, belimumab, rituximab) 22 (71%) and 12 (43%). Derived:
  corticosteroid (28+20)/59 = 81%; immunosuppressant (22+12)/59 = 58%. These are ever-use over follow-up, not
  point prevalence. "For patients who received a kidney transplant, information was collected only before
  transplantation", so the figures describe the dialysis period. Median follow-up after kidney failure 32
  months. The text counts 29 on HCQ at the last visit; the table header says 31. Salgado Guerrero 2020, BMC Nephrol.
  <https://doi.org/10.1186/s12882-020-02083-2>
- **Same centre, earlier, 80 patients on kidney replacement (34 transplanted)** [F]: "All patients were on a daily
  dose of 10 mg or less of prednisone, with the most common daily dose being 5 mg." 36 on immunosuppressants, of
  whom 27 were transplant recipients. Derived for dialysis: (36-27)/(80-34) = 9/46 = 20%. Of those seen by a
  rheumatologist less than twice a year, 22% were on no medication and 22% on HCQ; of those seen more often, 5%
  and 55%. Prednisone alone or no medication carried higher mortality than immunosuppressant with or without
  prednisone (HR 6.1 and 13). Broder 2011, J Rheumatol. <https://doi.org/10.3899/jrheum.110571>
- **Rio de Janeiro, 57 patients with SLE on haemodialysis** [A]: "Eighteen SLE patients were under drug
  treatment" (derived 18/57 = 32%), where treatment meant "at least 20 mg/day of prednisone; and/or any dose of
  another activity-controlling drug". Lower prednisone doses are not counted. Ribeiro 2005, Am J Nephrol.
  <https://doi.org/10.1159/000089708>
- **New Zealand, national data linked to ANZDATA, 2005-2021** [A]: 210 patients with SLE and kidney failure;
  haemodialysis first in 137, peritoneal dialysis first in 68 (32.4%). No medicine data in the abstract. Lao 2024,
  J Clin Rheumatol. <https://doi.org/10.1097/RHU.0000000000002088>
- **ANZDATA, 1963-2012** [A]: 744 patients with lupus nephritis as primary disease; 5-year dialysis survival 69% in
  the 1998-2012 cohort; worse dialysis survival than other causes (adjusted HR 1.33). No medicine data. Zhang
  2016, Kidney Int. <https://doi.org/10.1016/j.kint.2016.02.014>

### c. Flares after kidney failure

- Systematic review and meta-analysis, 57 studies to 2023 [A]: "35.9% of patients with ESRD had at least one
  extrarenal flare after RRT"; peritoneal versus haemodialysis OR 1.05 (0.57-1.94); dialysis versus transplant
  OR 4.36. Daoud 2025, Arthritis Care Res. <https://doi.org/10.1002/acr.25507>
- France (above) [A, F*]: a "non-severe flare" was defined by starting more than 5 mg/day corticosteroid or an
  immunosuppressant without admission; "severe" by admission. At 12 months 51.6% had a non-severe and 11.6% a
  severe flare; at 72 months 81% and 19%. Flares "mainly during the first year".
- Korea, 121 patients on dialysis (96 haemodialysis, 25 peritoneal) [A]: 32 (26.4%) flared over a median 45
  months; haematological and constitutional features most common; treated with corticosteroid, 11 of 32 needing
  another immunosuppressant. Kim 2022, J Rheumatol. <https://doi.org/10.3899/jrheum.220101>
- New York centre (above) [F]: at the last visit "42/59 (71%) patients had one or more clinical or serological
  markers of lupus activity"; 11 of 25 with clinical activity before kidney failure still had it after.
- Systematic review of 24 studies [A]: 15 found a substantial fall in activity after kidney failure; 9 found
  activity similar to before, or present in at least half of patients. Mattos 2012, Clin Rheumatol.
  <https://doi.org/10.1007/s10067-012-1957-9>
- Netherlands, 55 dialysis patients [A]: after dialysis began "maximal extrarenal disease activity and use of
  medication decreased markedly, but event rates for specific nonrenal manifestations of lupus did not
  decrease". Nossent 1990, Am J Med. <https://doi.org/10.1016/0002-9343(90)90295-o>
- Japan, 14 haemodialysis patients [A]: 5 had 6 flares "under treatment with corticosteroids"; one flare 98 months
  after starting dialysis. Okano 2001, Intern Med. <https://doi.org/10.2169/internalmedicine.40.598>

## 1.2 ANCA-associated vasculitis

### a. Guidelines

- KDIGO-AAV24 **Practice Point 9.3.1.5** [F]: "Consider discontinuation of immunosuppressive therapy after 3 months
  in patients who remain on dialysis and who do not have any extrarenal manifestations of disease."
- KDIGO-AAV24, maintenance, considerations for implementation [F]: "Even in patients on kidney replacement therapy,
  extrarenal AAV can and does relapse, and a remission should be consolidated with maintenance therapy. In
  patients with kidney failure, anti-MPO positivity, and no extrarenal symptoms, long-term maintenance may not be
  necessary. The need for (and length of) maintenance treatment should in this situation be assessed at an
  individual level."
- KDIGO-AAV24 text [F]: "in patients with MPO-ANCA who are treated with dialysis and have no extrarenal
  manifestations of disease, despite thorough review including chest computed tomography (CT) scanning, the risks
  of maintenance therapy could outweigh the benefit."
- KDIGO-AAV24 **Rec 9.3.2.1** [F]: "We recommend maintenance therapy with either rituximab, or azathioprine and
  low-dose glucocorticoids after induction of remission (1C)." **PP 9.3.2.2** [F]: "The optimal duration of
  remission therapy is between 18 months and 4 years after induction of remission." **PP 9.3.2.4** [F]:
  "Methotrexate should not be used for patients with a GFR <60 ml/min per 1.73 m2." So a patient 5 to 25 years
  from diagnosis is past the recommended maintenance period unless relapsing.
- KDIGO-AAV24 Figure 10 [F]: cyclophosphamide "Reduce by 0.5 mg/kg/day for GFR <30" (oral) and "Reduce by 2.5
  mg/kg for GFR <30" (intravenous).
- KDIGO-AAV24 **PP 9.4.2.1** [F]: "Delay transplantation until patients are in complete clinical remission for
  >=6 months." Recurrence after transplantation "about 0.02-0.03 per patient-year".
- EULAR 2022 ANCA vasculitis update [S]: no numbered recommendation on dialysis; for renal-limited MPO-ANCA
  disease on dialysis the text is reported to say "some task force members do not routinely use maintenance
  therapy in these patients". Publisher page refused the fetch. <https://doi.org/10.1136/ard-2022-223764>
- Comparison of ACR 2021, EULAR 2022 and KDIGO [F]: only KDIGO carries the dialysis practice point; a trial
  (MASTER-ANCA, maintaining or stopping immunosuppression in ANCA vasculitis with kidney failure) is under way.
  Casal Moura 2023, Nephrol Dial Transplant. <https://doi.org/10.1093/ndt/gfad090>
- CARI25 [F]: endorses the KDIGO chapter; nothing further on dialysis.

### b. Share still treated

No Australian data on medicines. No study of CKD stage 4-5 not on dialysis.

- **France, national registry linked to claims, dialysis started 2008-2012** [A, F*]: n=229 (142 granulomatosis
  with polyangiitis, 87 microscopic polyangiitis); haemodialysis 218 (95%), peritoneal dialysis 11 (5%).
  "Remission off immunosuppression" = less than 7.5 mg/day prednisone, no other immunosuppressant, no
  cyclophosphamide or rituximab in 6 months, no relapse within 6 months. In remission off immunosuppression:
  **23% at dialysis start, 42% at 1 year, 53% at 3 years, 62% at 5 years** (microscopic polyangiitis 25, 50, 63,
  73%; granulomatosis with polyangiitis 22, 37, 47, 56%). Derived share still treated or recently relapsed: 77%,
  58%, 47%, 38%.
  - Treatment at dialysis start [F*, Table 1, n=229]: any 189 (83%); corticosteroid below 7.5 mg/day alone 29
    (13%); corticosteroid 7.5 mg/day or more alone 46 (20%); corticosteroid with intravenous therapy 65 (28%);
    corticosteroid with azathioprine 24 (11%); corticosteroid with mycophenolate 12 (5%); other 13 (6%).
  - The agents in use at 1, 3 and 5 years are not broken down.
  - Kauffmann 2021, Clin J Am Soc Nephrol. <https://doi.org/10.2215/CJN.03190321>
- **North Carolina inception cohort** [F]: 136 of 523 patients reached kidney failure; 93 had follow-up on
  dialysis and were analysed. 5 of the 14 relapses after
  kidney failure "occurred while the patients were on maintenance immunosuppressive therapy"; the share on
  maintenance is not given in the passages read. Authors: "immunosuppressive therapy should be restricted to
  patients with clinical evidence of active extrarenal manifestation of vasculitis." Lionaki 2009, Kidney Int.
  <https://doi.org/10.1038/ki.2009.218>
- **ANZDATA 1996-2010** [A]: of 36,884 patients starting kidney replacement, 228 had microscopic polyangiitis and
  221 granulomatosis with polyangiitis; dialysis survival comparable to other causes (HR 0.89 and 0.94). No
  medicine or relapse data. Tang 2013, Clin J Am Soc Nephrol. <https://doi.org/10.2215/CJN.08770812>
- Mycophenolate tolerance, 5 dialysis patients [A]: 4 developed severe anaemia, 1 leucopenia; "their daily dose
  did not exceed 1 g". Haubitz 2002, Clin Nephrol. <https://doi.org/10.5414/cnp57421>

### c. Relapse and infection after kidney failure

| Source | Relapse before dialysis | Relapse on dialysis | Mark |
|---|---|---|---|
| Lionaki 2009 (USA, n=93 analysed) | 0.20 per person-year | 0.08 per person-year | [F] |
| Lionaki 2009, PR3-ANCA | 0.34 | 0.11 | [F] |
| Lionaki 2009, MPO-ANCA | 0.06 | 0.04 | [F] |
| Weidanz 2007 (UK, n=46) | 0.13 per patient-year | 0.05 per patient-year | [A] |
| Kauffmann 2021 (France, n=141 paired) | 57 per 100 person-years | 7 per 100 person-years | [A, F*] |
| Hasegawa 2016 (Japan, MPO, n=89) | not given | 0.05 per person-year | [A] |
| Pope 2023 meta-analysis (22 studies, 952 adults) | not given | 6.22 per 100 person-years | [A] |

- Lionaki cites Weidanz as 0.40 before and 0.13 after; the Weidanz abstract itself gives 0.13 before and 0.05
  after. The abstract figures are used above.
- Kauffmann [F*]: cumulative incidence of relapse on dialysis 3% at 1 year, 8% at 3 years, 13% at 5 years; over
  follow-up 45% had a serious infection, 45% a cardiovascular event, 13% a relapse. Deaths: infection 35%,
  cardiovascular 26%, vasculitis flare 6% [A].
- Lionaki [F]: infections on dialysis 1.94 per person-year in those on immunosuppression versus 1.03 in those
  not on it (P < 0.0001).
- Weidanz [A]: "Eight of 9 patients who died of infection were receiving immunosuppressive therapy. No patient
  died of active disease." <https://doi.org/10.1053/j.ajkd.2007.04.018>
- Pope [A]: pooled severe infection rate 66.57 per 100 person-years; mortality 10.90 per 100 person-years.
  <https://doi.org/10.1016/j.semarthrit.2023.152189>
- French registry 2002-2011, 425 patients [A]: causes of death included "AAV relapse (2%)"; infectious mortality
  20% versus 8% in matched dialysis controls. Romeu 2014, QJM. <https://doi.org/10.1093/qjmed/hcu043>
- Hasegawa [A]: 21 relapses in 13 of 89 patients; mean time from dialysis start to relapse 65 months; lung
  involvement predicted relapse (HR 21.4). "Prolonged maintenance immunosuppressive therapy might be limited to
  patients with pulmonary involvement". <https://doi.org/10.3109/14397595.2015.1045255>
- Korea, 38 dialysis patients, 92% microscopic polyangiitis [A]: 12 relapsed, 9 with diffuse alveolar
  haemorrhage. Lee 2024, Clin Exp Rheumatol. <https://doi.org/10.55563/clinexprheumatol/4ft2u1>

## 1.3 IgA nephropathy

### a. Guidelines

- KDIGO-GD21 **Practice Point 2.3.1.3** [F]: "Clinical benefit of glucocorticoids in IgAN is not established and
  should be given with extreme caution or avoided entirely in situations listed in Figure 23". The figure is an
  image in the PDF; its footnote [F] reads: the TESTING study "included patients with eGFR 20-30 ml/min per
  1.73 m2, but only 26 patients in total had this range of kidney function" and analyses "did not distinguish
  patients with eGFR <30 ml/min per 1.73 m2".
- KDIGO-IgAN25 **Practice Point 1.4.3.3** [F]: "Factors that increase the risk of toxicity of systemic
  glucocorticoids:" first item "eGFR <30 ml/min per 1.73 m2".
- KDIGO-IgAN25 research recommendations [F]: thought must be given "to treating people with IgAN currently
  excluded from major trials (e.g., those with proteinuria <1 g/d or those with baseline eGFR <30 ml/min per
  1.73 m2)". The sparsentan trial required "an eGFR of >=30 ml/min per 1.73 m2" [F].
- Neither guideline has a statement on immunosuppression after dialysis starts. No indication exists: the
  treatment targets kidney inflammation only.
- CARI25 [F]: "For those with eGFR < 50 mL/min/1.73 m2, the risk of toxicity should be evaluated against
  benefits".

### b. Share still treated

- No figure found for IgAN at eGFR below 30 or on dialysis.
- Long-standing IgAN (more than 5 years from biopsy, no kidney failure) [F]: 89% on no immunosuppression
  (Delbarba 2020, section 1.0).
- Japan, newly biopsied IgAN with eGFR 15-59, 1981-2013 cohort [F]: 764 patients in the text (766 in the
  abstract); 131 (17.1%) were stage G4 (eGFR 15-29) at biopsy. "in G4 patients, 21% (n = 27), 23% (n = 30) and
  56% (n = 74) of patients received SP, OS and NS therapy" (steroid pulse, oral steroid, no steroid). Derived:
  (27+30)/131 = 44% of stage G4 patients were given a corticosteroid after biopsy. "Only 1.6% of subjects
  received immunosuppressive drugs other than corticosteroids." Pulse therapy was associated with better kidney
  survival when proteinuria was 1 g/gCr or more, "even in the CKD stage G4 patients". This is treatment at
  diagnosis in Japan, not the share of long-standing patients still treated. Tsunoda 2018, BMC Nephrol.
  <https://doi.org/10.1186/s12882-018-1019-x>
- ANZDATA 1971-2012 [A]: 3721 patients with kidney-limited IgAN on kidney replacement; better dialysis survival
  than other causes (HR 0.63). No medicine data. Zhang 2016, Nephrology (Carlton).
  <https://doi.org/10.1111/nep.12629>

## 1.4 Focal segmental glomerulosclerosis

### a. Guidelines

- KDIGO-GD21 **Practice Point 6.2.1.1** [F]: "Immunosuppression should not be used in adults with FSGS of
  undetermined cause (FSGS-UC), or" in secondary forms (sentence continues in the guideline).
- KDIGO-GD21 Figure 55 note [F]: calcineurin inhibitor dose is reduced "if serum creatinine increases but does
  not plateau or increases over 30% of baseline. If the serum creatinine level does not fall after dose reduction
  the CNI should be discontinued."
- KDIGO-GD21, steroid-resistant disease resistant to calcineurin inhibitors [F]: "additional treatment in this
  group of patients may be futile, and rather than conferring benefit, it may increase the risks of adverse
  events from immunosuppressive therapy."
- No KDIGO statement names an eGFR below which FSGS treatment stops, and none covers dialysis. The general
  "point of no return" text (section 1.0) applies.

### b. Share still treated

- No figure for eGFR below 30 or dialysis.
- Long-standing FSGS (more than 5 years from biopsy, no kidney failure) [F]: 67% on no immunosuppression
  (Delbarba 2020).
- CureGN data with a nephrologist survey [F]: "Lower eGFR associated with stopping IST by 12 months (< 0.001)".
  On a 0-10 importance scale, eGFR below 20 scored a median 9.0 as a reason never to start and 9.0 as a reason to
  stop at 12 months; eGFR below 30 scored 6.0 to 7.0 and 7.0. Blazius 2025, Kidney Med.
  <https://doi.org/10.1016/j.xkme.2025.100975>

## 1.5 Membranous nephropathy

### a. Guidelines

- KDIGO-GN12 **7.2.2** (superseded, but the only explicit threshold found) [F]: "Do not use immunosuppressive
  therapy in patients with a SCr persistently >3.5 mg/dl (>309 umol/l) (or an eGFR <30 ml/min per 1.73 m2) AND
  reduction of kidney size on ultrasound (e.g., <8 cm in length) OR those with concomitant severe or potentially
  life-threatening infections. (Not Graded)".
- KDIGO-GD21 does not repeat that statement. **PP 3.3.1** [F]: "Immunosuppressive therapy should be restricted to
  patients considered at risk for progressive kidney injury". Figure 31 note [F]: "There is insufficient evidence
  that rituximab used in standard doses prevents development of kidney failure. If eGFR falls below 50 ml/min per
  1.73 m2, the doses of cyclophosphamide should be halved."
- No statement on dialysis.

### b. Share still treated

- No figure for prevalent patients at eGFR below 30 or on dialysis.
- Long-standing membranous nephropathy (more than 5 years from biopsy, no kidney failure) [F]: 75% on no
  immunosuppression (Delbarba 2020).
- CureGN, newly biopsied adults [F]: eGFR below 30 at biopsy in 8 of those who started immunosuppression within
  6 months and 7 of those who did not; derived 8/15 = 53% treated. The authors class eGFR below 30 as "an
  apparent contraindication". O'Shaughnessy 2019, Kidney Int Rep. <https://doi.org/10.1016/j.ekir.2019.09.005>
- France and Belgium, 13 patients with PLA2R-positive disease and CKD stage 4-5 given 14 rituximab courses [F]:
  mean eGFR 18 (SD 7); 6 courses given at stage 5; regimen 2 weekly infusions of 375 mg/m2 or 2 infusions of 1 g
  two weeks apart. "Ten treatment courses led to an increase in estimated glomerular filtration rate and
  remission of nephrotic syndrome"; 4 were followed by haemodialysis within 1 year. Hanset 2020, Kidney Int Rep.
  <https://doi.org/10.1016/j.ekir.2019.12.006>

## 1.6 Doses in advanced kidney disease

### Hydroxychloroquine

- KDIGO-LN24 [F]: "The recommended starting dose of hydroxychloroquine is around 5 mg/kg/d". "In patients with
  eGFR <30 ml/min per 1.73 m2, the dose of hydroxychloroquine should be reduced by >=25%."
- EULAR-LN19 [F]: statement 4.9 "at a dose not to exceed 5 mg/kg/day and adjusted for the glomerular filtration
  rate"; text: "Dose adjustments (50% reduction) and yearly eye monitoring from onset are recommended for
  patients with GFR <30 ml/min."
- Australian Product Information, Plaquenil, revised 22 May 2026 [F]: maintenance "200 to 400 mg daily (but should
  not exceed 6 mg/kg per day)"; tablets are 200 mg. "Observed caution in patients with renal disease ... A
  reduction in dosage may be necessary." Exposure "would increase by 17-30% in patients with severe renal
  impairment". Eye testing "at 6 monthly intervals", and "at 3-4 monthly intervals" with "Significant renal
  impairment", dose above 6 mg/kg ideal body weight, the elderly, or "Duration of treatment exceeds 8 years".
  <https://www.medsinfo.com.au/api/documents/Plaquenil_PI?format=pdf>
- RANZCO screening guideline, approved May 2025 [F]: "Baseline examination within first year of use; and Annual
  screening after 5 years of use for patients with no risk factors". Section 5.4: "Patients with significant
  renal and/or hepatic impairment are recommended to have baseline screening followed by annual screening from
  treatment initiation." High-risk dose is "> 5 mg/kg real weight/day (revised from 6.5mg/kg/day)".
  <https://ranzco.edu/wp-content/uploads/2021/04/RANZCO-Guidelines-for-screening-for-HCQ-retinopathy-2025.pdf>
- KDIGO-LN24 quoting the UK Royal College of Ophthalmologists 2020 [F]: yearly monitoring "after 1 year of
  therapy in patients with additional risk factors (concomitant tamoxifen use; estimated glomerular filtration
  rate (eGFR) <60 ml/min per 1.73 m2; dose of hydroxychloroquine >5 mg/kg/d; use of chloroquine) or after 5 years
  of therapy otherwise".
- Practice in dialysis: New York centre, 200 mg daily in 76% and 400 mg daily in 24% of those on it [F]; US
  registry median 400 mg [F] and "many without the proper dose adjustments" [F]. Baltimore cohort protocol [F]:
  "In hemodialysis, the dose was 200mg after each session, in renal insufficiency it was 200mg/day", and "Renal
  failure dosing led to sub-optimum levels". Durcan 2015, J Rheumatol. <https://doi.org/10.3899/jrheum.150379>
- Dialysis clearance [S]: a US antibiotic guide advises no change for haemodialysis or peritoneal dialysis because
  the drug is probably not removed. Not read.

### Mycophenolate

- KDIGO-LN24 PP 10.2.3.2.3 [F]: maintenance mycophenolate mofetil "approximately 750-1000 mg twice daily", and
  mycophenolic acid "approximately 540-720 mg twice daily". EULAR-LN19 4.10 [F]: "MMF/MPA (dose: 1 to 2 g/day)".
- Australian Product Information, CellCept, revised 7 October 2026 [F]: "In renal transplant patients with severe
  chronic renal impairment (GFR < 25 mL/min/1.73m2) outside of the immediate post-transplant period, doses of
  CellCept greater than 1 g administered twice a day should be avoided." Mycophenolic acid exposure "75% higher"
  in severe impairment. "Haemodialysis does not remove MPA or MPAG."
  <https://www.medsinfo.com.au/api/documents/CellCept_PI?format=pdf>
- Australian Product Information, Myfortic (mycophenolate sodium), revised 22 July 2026 [F]: "Patients with severe
  chronic renal impairment (glomerular filtration rate < 25 ml/min/1.73 m2) should be carefully monitored." No
  dose ceiling is stated. <https://www.medsinfo.com.au/api/documents/Myfortic_PI?format=pdf>
- Tolerance on dialysis was poor above 1 g/day of mycophenolate mofetil in a 5-patient series (Haubitz 2002) [A].

### Azathioprine

- KDIGO-AAV24 Figure 14 [F]: "1.5-2 mg/kg/d at complete remission until 1 yr after diagnosis then decrease by 25
  mg every 3 mo"; or extended: 1.5-2 mg/kg/d for 18-24 months, "then decrease to a dose of 1 mg/kg/d until 4 yr
  after diagnosis, then taper by 25 mg every 3 mo". EULAR-LN19 4.10 [F]: "azathioprine (AZA; 2 mg/kg/day)".
- Australian Product Information, Thioprine 50 (azathioprine), revised 21 July 2026 [F]: maintenance "may range
  from less than 1 mg/kg/day, to 3 mg/kg/day". Renal and/or hepatic impairment: "it is recommended that the
  dosages used are at the lower end of the normal range and that haematological response is carefully monitored".
  Blood counts "weekly or more frequently if high dosage is used or if severe renal and/or hepatic disorder is
  present". <https://www.medsinfo.com.au/api/documents/Thioprine_50_PI?format=pdf>
- No mg/kg figure for dialysis was found in an open source.

### Prednisolone maintenance

- KDIGO-AAV24 Figure 14 [F]: with azathioprine, "Glucocorticoids should also be continued at 5-7.5 mg/d for 2 yr
  and then slowly reduced by 1 mg every 2 mo".
- KDIGO-LN24 Figure 7 [F]: all three tapering schemes reach below 5 mg/day prednisone equivalent after week 25
  (reduced-dose scheme below 2.5 mg). EULAR-LN19 4.10 [F]: "low-dose prednisone (2.5-5 mg/day) when needed to
  control disease activity".
- KDIGO-IgAN25 PP 1.4.3.2 [F]: "1 mg of methylprednisolone equals 1.25 mg of prednisone or prednisolone".
- What is actually dispensed on dialysis for lupus (United States) [F]: last dose median 10 mg/day (IQR 5, 20).
  France [A]: about two-thirds on 0-5 mg/day at dialysis start.

### Trimethoprim-sulfamethoxazole

- Australian Product Information, Resprim, revised 29 April 2026 [F], table "Patients with reduced renal
  function" (one standard dose = 160 mg trimethoprim + 800 mg sulfamethoxazole):
  - creatinine clearance above 25 mL/min: "Dosage as for patients with normal kidney functions";
  - 15 to 25 mL/min: "1 standard dose every 12 hours for 3 days; later on 1 standard dose every 24 hours as long
    as allowed by control analyses";
  - below 15 mL/min: "RESPRIM should not be used". Contraindication: "severe renal insufficiency, characterised by
    creatinine clearance <15 mL/min".
  - The table is for treatment doses. The document gives no prophylaxis regimen.
  <https://www.medsinfo.com.au/api/documents/Resprim_PI?format=pdf>
- US label [S]: usual regimen above 30 mL/min, half at 15-30 mL/min, no use advised below 15 mL/min (wording
  from a search summary, not the label). Note the Australian band is 15-25, the US band 15-30.
- Hyperkalaemia, Resprim PI [F]: "caution should be used when trimethoprim/sulfamethoxazole is co-administered
  with other agents that increase serum potassium, such as angiotensin converting-enzyme inhibitors and
  angiotensin receptor blockers, potassium sparing diuretics and prednisolone". "Even treatment with recommended
  doses may cause hyperkalaemia when trimethoprim is administered to patients with underlying disorders of
  potassium metabolism, with renal insufficiency, or if drugs known to induce hyperkalaemia are given
  concomitantly." "Close monitoring of serum potassium and renal function is warranted".
- KHA-5 [F]: lists trimethoprim and sulfamethoxazole among medicines needing dose reduction or cessation in CKD.
- Prophylaxis on haemodialysis, Japan, 81 patients (17 with polyangiitis) [F]: standard = 6 or more
  single-strength (80/400 mg) tablets a week, low = fewer than 6. No Pneumocystis pneumonia in either group;
  discontinuation for adverse events 12.1% a year on the low dose versus 35.6%. Yamashita 2021, BMC Infect Dis.
  <https://doi.org/10.1186/s12879-021-06374-3>
- KDIGO-AAV24 [F]: low-dose prophylaxis "for the duration of the cyclophosphamide course or for 6 months following
  rituximab induction"; longer with repeated rituximab or structural lung disease. KDIGO-IgAN25 PP 1.4.3.2 [F]:
  with systemic glucocorticoid. Neither sets an end-date rule for a patient on 5 mg prednisolone alone.
- No Australian statement was found on a prophylactic dose at clearance below 15 mL/min or on dialysis.

### Calcium, vitamin D and bone

- KDIGO-LN24 [F]: "Calcium (optimal intake 1000-1200 mg/d) and vitamin D supplementation are recommended for
  patients with LN, as well as consideration for oral bisphosphonates according to individual risk assessment."
  Not qualified by CKD stage.
- KDIGO-MBD17 [F]:
  - **3.1.3**: "We suggest that vitamin D deficiency and insufficiency be corrected using treatment strategies
    recommended for the general population (2C)." (CKD G3a-G5D; so colecalciferol stays an option.)
  - **4.1.3**: "In adult patients with CKD G3a-G5D, we suggest avoiding hypercalcemia (2C)."
  - **4.1.6**: "we suggest restricting the dose of calcium-based phosphate binders (2B)."
  - **4.2.2**: "In adult patients with CKD G3a-G5 not on dialysis, we suggest that calcitriol and vitamin D
    analogs not be routinely used (2C). It is reasonable to reserve the use of calcitriol and vitamin D analogs
    for patients with CKD G4-G5 with severe and progressive hyperparathyroidism (Not Graded)."
  - **4.2.4**: "In patients with CKD G5D requiring PTH-lowering therapy, we suggest calcimimetics, calcitriol, or
    vitamin D analogs, or a combination".
  - **4.3.3**: in CKD G3a-G5D with CKD-MBD abnormalities and low bone density or fragility fracture, "treatment
    choices take into account the magnitude and reversibility of the biochemical abnormalities and the
    progression of CKD, with consideration of a bone biopsy (2D)."
- KHA-5 [F]: "In early CKD, vitamin D level may be monitored and replaced if deficient. With more advanced CKD,
  calcitriol is preferred in the presence of hypocalcaemia due to the inability of the kidney to hydroxylate 25
  vitamin D." "As CKD is associated with vascular calcification, care is required not to overload with calcium
  supplementation." "The management of CKD Bone Mineral Disorder (CKD-BMD) is complex and usually occurs via a
  nephrologist." Denosumab "should be discussed with a nephrologist prior to initiation".
- Australian Product Information, Rocaltrol (calcitriol), revised 22 March 2021 [F]: indicated "for the prevention
  of corticosteroid-induced osteoporosis in patients commencing oral steroid therapy". For uraemic
  osteodystrophy: "initial dose of Rocaltrol is 0.25 microgram/day"; "Most patients undergoing haemodialysis
  respond to dosages between 0.5 and 1 microgram daily."
  <https://www.medsinfo.com.au/api/documents/Rocaltrol_PI?format=pdf>
- American College of Rheumatology 2022 glucocorticoid osteoporosis guideline [S]: bisphosphonates not advised
  below eGFR 35; refer to exclude CKD mineral bone disorder. Not read. <https://doi.org/10.1002/art.42646>

### Rituximab

- KDIGO-AAV24 Figure 14 [F]: "1. 500 mg x 2 at complete remission, and 500 mg at mo 6, 12, and 18 thereafter
  (MAINRITSAN scheme) OR 2. 1000 mg infusion after induction of remission, and at mo 4, 8, 12, and 16 after the
  first infusion (RITAZAREM* scheme)".
- KDIGO-GD21 Figure 33 note, membranous relapse [F]: "1 or 2 infusions of 1 g rituximab each administered 2 weeks
  apart".
- New Zealand data sheet, MabThera, revised 1 February 2023 [F]: "No pharmacokinetic data are available in
  patients with hepatic or renal impairment." No renal dose adjustment is given.
  <https://www.medsafe.govt.nz/profs/datasheet/m/Mabtherainf.pdf> The Australian document was not obtained.
- Membranous series at eGFR about 18 used full doses (Hanset 2020) [F].

## 1.7 Peritoneal dialysis versus haemodialysis

- KDIGO-LN24 [F]: "There are no data to favor one form of dialysis over another in kidney failure due to LN."
- Lupus flares [A]: peritoneal versus haemodialysis OR 1.05 (0.57-1.94) (Daoud 2025). Earlier meta-analysis of 16
  studies [A]: flare, infection and mortality not significantly different; cardiovascular events more common on
  haemodialysis (RR 1.44). Swai 2020, BMC Nephrol. <https://doi.org/10.1186/s12882-020-01811-y>
- Lupus, New Zealand [A]: peritoneal dialysis first had lower mortality than haemodialysis first (adjusted HR
  0.60, 0.37-0.97) (Lao 2024).
- Lupus medicines by modality [F]: in the US registry peritoneal dialysis was the first modality in 17% of the
  HCQ-alone group against 8-11% of the other groups; no modality-specific dosing reported (Broder 2022). US
  prevalent data [A]: HCQ more likely filled on haemodialysis (OR 1.50) (Bethel 2016).
- Peritonitis on immunosuppression, one London unit, 1993 [A]: 39 immunosuppressed versus 146 other patients on
  continuous ambulatory peritoneal dialysis; more peritonitis, admissions and catheter removals; more
  Staphylococcus aureus and fungal infection. "Current immunosuppression or a recent history of immunosuppression
  appeared to be equally potent risk factors". Andrews 1996, Nephrol Dial Transplant (PMID 8671976; no DOI in
  PubMed). <https://pubmed.ncbi.nlm.nih.gov/8671976/>
- ANCA vasculitis [A]: 14 patients starting peritoneal dialysis, 6 withdrew with enteric peritonitis in the first
  8 weeks, linked to higher glucocorticoid dose and gut involvement. Liu 2018, Clin Nephrol.
  <https://doi.org/10.5414/CN109166> In a two-centre Chinese cohort (64 haemodialysis, 21 peritoneal) survival
  did not differ; infection was the main cause of death on peritoneal dialysis. Wu 2021, Front Med.
  <https://doi.org/10.3389/fmed.2021.775586> In France 5% of ANCA patients were on peritoneal dialysis [F*].
- Medicine removal: mycophenolic acid is not removed by haemodialysis [F, CellCept PI]; nothing read for
  peritoneal dialysis. The trimethoprim-sulfamethoxazole product information does not address peritoneal
  dialysis.
- Nothing found that changes hydroxychloroquine, azathioprine or prednisolone dosing by modality.

---

# PART 2. Figures transcribed from five source tables

## 2.1 ANZDATA 49th Annual Report (2026, data to 2025), Chapter 1

<https://assets.anzorrg.org.au/assets/common/01_Incidence_ANZDATA_2026AnnualReport_v1.0_161226.pdf> [F]

**Table 1.11 Primary Kidney Disease of New Patients, 2022-2025. Australia.**

| Primary Kidney Disease | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|
| Diabetic kidney disease | 1390 (40%) | 1273 (36%) | 1267 (36%) | 1211 (36%) |
| Glomerular disease | 625 (18%) | 673 (19%) | 682 (19%) | 625 (19%) |
| Hypertension / Renal vascular disease | 393 (11%) | 423 (12%) | 397 (11%) | 377 (11%) |
| Familial / hereditary kidney diseases | 247 (7%) | 262 (7%) | 292 (8%) | 254 (8%) |
| Tubulointerstitial disease | 269 (8%) | 268 (8%) | 254 (7%) | 207 (6%) |
| Other systemic diseases affecting the kidney | 85 (2%) | 82 (2%) | 78 (2%) | 85 (3%) |
| Miscellaneous kidney disorders | 426 (12%) | 476 (14%) | 511 (15%) | 485 (14%) |
| Not reported | 33 (1%) | 47 (1%) | 19 (1%) | 130 (4%) |
| Total | 3468 | 3504 | 3500 | 3374 |

Check: the 2025 rows sum to 3374.

**Table 1.12 Glomerular Disease (GN) as Primary Kidney Disease, 2025. Australia column (New Zealand alongside).**

| Primary Kidney Disease | Australia | New Zealand |
|---|---|---|
| Adult nephrotic syndrome | 19 | 1 |
| Anti-Glomerular basement membrane (GBM) disease / Goodpasture's syndrome | 15 | 7 |
| Congenital nephrotic syndrome (CNS) | 7 | 1 |
| Congenital nephrotic syndrome (CNS) - focal segmental glomerulosclerosis (FSGS) | 7 | 1 |
| Essential mixed cryoglobulinaemia | 1 | 0 |
| Familial focal segmental glomerulosclerosis (FSGS) - autosomal dominant | 13 | 2 |
| Familial focal segmental glomerulosclerosis (FSGS) - autosomal recessive | 11 | 2 |
| Focal and segmental proliferative glomerulonephritis | 6 | 1 |
| Focal segmental glomerulosclerosis (FSGS) secondary to HIV | 0 | 1 |
| Focal segmental glomerulosclerosis (FSGS) secondary to obesity | 9 | 7 |
| Glomerulonephritis | 66 | 14 |
| Glomerulonephritis - secondary to systemic disease | 7 | 5 |
| Granulomatosis with polyangiitis | 2 | 3 |
| Henoch-Schönlein purpura / nephritis | 2 | 0 |
| Idiopathic rapidly progressive (crescentic) glomerulonephritis | 7 | 1 |
| IgA nephropathy | 204 | 46 |
| IgA nephropathy secondary to liver cirrhosis | 1 | 0 |
| Membranous nephropathy - drug induced | 4 | 0 |
| Membranous nephropathy - idiopathic | 18 | 4 |
| Membranous nephropathy - infection associated | 3 | 0 |
| Membranous nephropathy - malignancy associated | 1 | 0 |
| Mesangial proliferative glomerulonephritis | 13 | 6 |
| Mesangiocapillary glomerulonephritis type 1 | 11 | 3 |
| Mesangiocapillary glomerulonephritis type 2 (dense deposit disease) | 1 | 0 |
| Mesangiocapillary glomerulonephritis type 3 | 2 | 1 |
| Microscopic polyangiitis | 2 | 0 |
| Minimal change nephropathy | 6 | 0 |
| Nephrotic syndrome of childhood - steroid sensitive | 2 | 0 |
| Primary focal segmental glomerulosclerosis (FSGS) | 95 | 19 |
| Renal scleroderma / systemic sclerosis | 5 | 2 |
| Systemic lupus erythematosus / nephritis | 33 | 12 |
| Systemic vasculitis - ANCA negative | 3 | 3 |
| Systemic vasculitis - ANCA positive | 49 | 9 |
| Total | 625 | 151 |

Check: the Australia column sums to 625.

**Table 1.10 Diabetic Status of New Patients, 2025. Australia.** No 1571 (47%); Type 1 185 (5%); Type 2 1516
(45%); Not reported 102 (3%).

**Summary sentences** [F]:

- "Diabetic kidney disease is the most common cause of incident kidney failure treated with KRT in Australia (36%
  of incident KRT) and New Zealand (40% of incident KRT), followed by glomerular disease (19% and 20% of incident
  KRT in Australia and New Zealand, respectively), similar to prior years (Table 1.11)."
- "Three-quarters of those with kidney failure due to glomerular disease underwent a kidney biopsy; biopsy rate
  was less than 25% for all other disease groups, similar patterns were observed in Australia and New Zealand
  (Figures 1.11 and 1.12)."
- "Half of Australians commencing incident KRT and 56% of those in New Zealand have comorbid diabetes mellitus
  (Table 1.10)."

## 2.2 ANZDATA 44th Report (2021, data to 2020), Chapter 1

<https://assets.anzorrg.org.au/assets/common/c01_incidence_2020_ar_2021_chapter_v1.0_20211006_Final.pdf> [F]

**Table 1.10 Primary Kidney Disease of New Patients 2017-2020. Australia.**

| Primary kidney disease | 2017 | 2018 | 2019 | 2020 |
|---|---|---|---|---|
| Diabetic Kidney Disease | 1198 (38%) | 1200 (38%) | 1269 (39%) | 1244 (38%) |
| Glomerulonephritis | 540 (17%) | 524 (17%) | 560 (17%) | 573 (18%) |
| Hypertension | 397 (13%) | 401 (13%) | 402 (12%) | 377 (12%) |
| Polycystic Disease | 210 (7%) | 211 (7%) | 178 (5%) | 177 (5%) |
| Reflux Nephropathy | 70 (2%) | 56 (2%) | 59 (2%) | 53 (2%) |
| Other | 433 (14%) | 525 (17%) | 548 (17%) | 535 (16%) |
| Uncertain | 188 (6%) | 159 (5%) | 179 (5%) | 230 (7%) |
| Not reported | 78 (3%) | 90 (3%) | 60 (2%) | 70 (2%) |
| Total | 3114 | 3166 | 3255 | 3259 |

Check: the 2020 rows sum to 3259.

Same chapter, Table 1.11 Glomerulonephritis as Primary Kidney Disease 2020, Australia, selected rows [F]:
Mesangial proliferative (IgA+) 171; Primary focal sclerosing GN or focal glomerular sclerosis 80; Presumed GN (no
biopsy) 48; Focal sclerosing GN (including hyalinosis) 35; Focal and segmental proliferative GN 34; Membranous GN
33; GN other 30; S.L.E. 29; Familial GN (including Alports) 16; Scleroderma 14; Advanced GN (unclassified=end
stage) 12; Secondary focal sclerosing GN 11; Mesangial proliferative (IgA-) 11; Wegeners granulomatosis 8;
Goodpastures with linear IgG and lung haemorrhage 8; Henoch-Schonlein purpura 7; Mesangiocapillary GN (double
contour) 7; GN with systemic disease 5; Mesangial proliferative (no if studies) 5; Microscopic polyarteritis 4;
Mesangiocapillary GN (dense deposit disease) 3; Extra and intra capillary GN (rapidly progressive) 1;
Proliferative GN with linear IgG and no lung haemorrhage 1; Total 573.

## 2.3 ANZDATA 48th Report (2025, data to 2024), Chapter 10

<https://assets.anzorrg.org.au/assets/common/c10_first_nations_australians_2024_ar_2025_chapter_F_20251222.pdf> [F]

**Table 10.2 Primary Kidney Disease of New Patients Australia 2020-2024.**

| Primary Kidney Disease | First Nations | Non-Indigenous |
|---|---|---|
| Diabetic kidney disease | 1239 (69%) | 5169 (35%) |
| Glomerular disease | 194 (11%) | 2961 (20%) |
| Hypertension / Renal vascular disease | 114 (6%) | 1914 (13%) |
| Familial / hereditary kidney diseases | 33 (2%) | 1205 (8%) |
| Tubulointerstitial disease | 56 (3%) | 1241 (8%) |
| Other systemic diseases affecting the kidney | 12 (1%) | 416 (3%) |
| Miscellaneous kidney disorders | 142 (8%) | 1970 (13%) |
| Not reported | 14 (1%) | 80 (1%) |
| Total | 1804 | 14956 |

Check: both columns sum to their totals.

- The chapter notes [F]: "From 2022, primary kidney disease was collected according to the updated European Renal
  Association/European Dialysis and Transplantation Association categories, with primary diseases reported prior
  to 2022 mapped to these categories." Polycystic disease and reflux nephropathy therefore have no rows of their
  own in this table.
- **Comorbid diabetes at the start of kidney replacement therapy: no table or figure in this chapter.** The word
  "diabetes" appears only in the primary-disease text and table and in a general sentence on incidence. Tables
  10.1 to 10.9 cover incidence, primary disease, prevalence by modality, transplants, late referral, vascular
  access (two tables), patient flow and cause of death.

## 2.4 ANZDATA 44th Report (2021, data to 2020), Chapter 10

<https://assets.anzorrg.org.au/assets/common/c10_indigenous_2020_ar_2021_chapter_v1.0_20220224_Final.pdf> [F]

**Table 10.2 Primary Kidney Disease of New Patients Australia 2016-2020.**

| Primary Kidney Disease | Indigenous | Non-Indigenous |
|---|---|---|
| Diabetic Kidney Disease | 1176 (69%) | 4747 (35%) |
| Glomerulonephritis | 154 (9%) | 2552 (19%) |
| Hypertension | 108 (6%) | 1851 (14%) |
| Polycystic Disease | 8 (<1%) | 937 (7%) |
| Reflux Nephropathy | 21 (1%) | 276 (2%) |
| Other | 118 (7%) | 2304 (17%) |
| Uncertain | 80 (5%) | 803 (6%) |
| Not reported | 42 (2%) | 229 (2%) |
| Total | 1707 | 13699 |

Check: both columns sum to their totals.

## 2.5 Hoy WE et al. 2022, Nephrology (Carlton) 27:934 (CKD.QLD registry)

<https://doi.org/10.1111/nep.14111> PubMed Central full text PMC9828529 [F]. Figures are described from the text;
the bar charts themselves (Figures 2 to 5) were not readable as numbers.

- **n**: 7,060 adults with non-dialysis CKD from nine public renal practice sites, recruited from May 2011,
  followed to June 2018. (8,296 were recruited; one site was removed.)
- **Sex and age**: the abstract says "52% males, with a median age of 68 yr"; the results say "54.0% were males"
  and "Age at consent ranged from 18 to 100 years, with a median (IQR) of 69 (57-77) years". The paper is
  internally inconsistent on both.
- **Indigenous**: 457 (6.5%) by self-report.
- **Median eGFR at consent**: "37 (25-52) ml/min/1.73 m2" (median, IQR). "most of the subjects were at CKD stages
  3B and 4 at consent, while 7.6% were at stage 5". Abstract: "85% had CKD stages 3A to 5".
- **Primary renal diagnosis** (assigned by the nephrologist), with the range across sites:

| Category | Per cent | Range across sites |
|---|---|---|
| Renovascular disease / hypertension | 30.1% | 18.3%-50% |
| Diabetic nephropathy | 24.6% | 13.5%-32% |
| Glomerulonephritis | 12.2% | 2.1%-18.1% |
| Genetic renal disease | 5.4% | 3.2%-8.2% |
| "Other" | 16.7% | 10.7%-24.2% |
| Uncertain or unknown | 11.1% | 5.9%-14.1% |

  Sum 100.1 (rounding).
- **Within "other"**: "toxic (non-analgesic) kidney injury 5%, acute kidney injury 4%, single kidney (including
  renal transplant donors) 3%, analgesic nephropathy 3% and calculi 2%". The paper does not say whether these are
  per cent of the whole cohort or of "other"; they sum to 17, close to the 16.7% for "other", which suggests per
  cent of the whole cohort.
- **Reflux nephropathy and polycystic disease: no figure of their own.** Polycystic disease sits inside "genetic
  renal disease" (5.4%); reflux nephropathy is not named anywhere in the text.
- **Diabetes**: "45.4% were diabetic" (abstract); "Almost half of all patients had diabetes (mostly type 2)".
- **By age group** (Figure 3A, text only): "Genetic renal disease and glomerulonephritis constituted the majority
  of diagnoses in young adults, while proportions with diabetic renal disease were maximum between 55 and 75
  years, and the proportion with renal vascular disease increased with age to become the leading individual
  diagnosis beyond age 65 years". "there was almost 30 years difference in mean age at consent between those
  with GRD and RV disease". No percentages by age group are given in the text.
- **By CKD stage**: primary diagnosis by CKD stage is not reported. Figure 2C shows only that "older persons had
  progressively more advanced CKD".
- **Proteinuria at consent**: 20% none; 31.2% mild; 40.9% overt.
- **Obesity** (4 sites, n=4,481): 29.3% overweight, 51.7% obese.
- **Outcomes** over a median 3.4 years: 730 (10%) started kidney replacement at a median age of 61.9 years; 1,369
  (18.8%) died without it at a median age of 79.5 years. Table 1, rate of kidney replacement per 100 person-years
  by stage at enrolment: stage 1 0.2; stage 2 0.5; stage 3A 0.6; stage 3B 1.2; stage 4 5.1; stage 5 34.0; overall
  2.9. Death without kidney replacement: 0.6; 1.5; 2.9; 5.2; 10.0; 18.0; overall 5.5. Median eGFR within 2 weeks
  of starting dialysis was 8.
- **Indigenous patients**: median age at consent 61 (51.5-69.7) versus 69 (57.8-77.3); female 51.5%; diabetes
  "64.1% vs. 45.4%"; diabetic nephropathy "40.9% vs. 23%"; kidney replacement 5.8 versus 2.7 per 100 person-years;
  death without it 5.3 versus 5.5.

---

# Gaps

Looked for and not found:

1. **Any Australian figure** for the share of patients with lupus nephritis or ANCA vasculitis who are on
   hydroxychloroquine, prednisolone or an immunosuppressant once at eGFR below 30 or on dialysis. ANZDATA papers
   report survival only.
2. **CKD stage 4-5 not on dialysis**: no study of medicine use among long-standing patients for any of the five
   diseases. Every "share treated" figure above is from dialysis cohorts (lupus, vasculitis), from long-standing
   disease without kidney failure and not split by eGFR (IgAN, FSGS, membranous), or from treatment started at
   diagnosis with eGFR below 30 (IgAN in Japan 44%, membranous in CureGN 8 of 15).
3. **IgAN, FSGS and membranous nephropathy on dialysis**: no data on immunosuppressant use. No guideline gives an
   indication; the residual share is presumably near zero but that is an inference, not a finding.
4. **Registry tables of immunosuppressant use by CKD stage or by primary disease among dialysis patients** (UK
   Renal Registry/RaDaR, DOPPS, CKD.QLD, CureGN): none located.
5. **Which agents remain in use at 1, 3 and 5 years on dialysis** in ANCA vasculitis (the French paper gives only
   the composite "remission off immunosuppression"); and the share on hydroxychloroquine in the French lupus
   cohort.
6. **Lupus beyond 5 years on dialysis**: the French series stops at 48 months for treatment and 72 months for
   flares; the Brazilian abstract notes activity in 7 of 18 on dialysis for more than 5 years.
7. **EULAR 2022 ANCA vasculitis** text on dialysis: snippet only. **ACR 2024 lupus nephritis** full text: only the
   summary sheet read. **ACR 2022 glucocorticoid osteoporosis**: snippet only.
8. **Australian Medicines Handbook, Therapeutic Guidelines, Renal Drug Handbook**: paywalled; not used.
9. **Prophylactic trimethoprim-sulfamethoxazole dose** at creatinine clearance below 15 mL/min or on dialysis from
   an Australian source. The product information says not to use it below 15 mL/min and its table is for
   treatment doses.
10. **Azathioprine and prednisolone dose on dialysis** as a number: product information says only "lower end of
    the normal range" for azathioprine; nothing for prednisolone.
11. **Australian rituximab product information**: not obtained; the New Zealand data sheet was used.
12. **Hydroxychloroquine removal by haemodialysis or peritoneal dialysis**: snippet only.
13. **Peritoneal dialysis**: nothing that changes drug choice or dose; only peritonitis risk under
    immunosuppression (one 1993 unit, one small Chinese series).
14. **Comorbid diabetes among First Nations patients starting kidney replacement** (ANZDATA 48th, Chapter 10):
    no table.
15. **Hoy 2022**: primary diagnosis by age group is a bar chart without numbers in the text; by CKD stage not
    reported; reflux nephropathy and polycystic disease not separated.

Abstract-only or snippet-only facts are marked where they appear. The main ones: Bethel 2016, Kim 2022, Daoud
2025, Mattos 2012, Nossent 1990, Okano 2001, Ribeiro 2005, Weidanz 2007, Hasegawa 2016, Pope 2023, Romeu 2014, Lee
2024, Tang 2013, Zhang 2016 (both), Lao 2024, Haubitz 2002, Andrews 1996, Liu 2018, Wu 2021, Swai 2020 [A]; EULAR
2022 vasculitis, US trimethoprim-sulfamethoxazole label, ACR 2022 osteoporosis, hydroxychloroquine dialysis
clearance [S]; Kauffmann 2021 and Gaillard 2024 [F*].

Checks made on these notes: every quoted passage was matched by script against the downloaded source text or the
retrieved abstract (thirteen needed a manual look because the PDF renders the "at least" sign, a table cell or a
footnote mark differently); every abstract-only fact was re-read against a fresh PubMed abstract; Part 2 column
sums were recomputed. One line, the ACR summary link, is wider than 120 characters because the address cannot be
broken.
