# 9. Sources

[Back to the guide](README.md)

Every source the generator rests on, grouped by what it is used for. Each entry says what was
taken from it. Where a figure was read only as an abstract or a search-result summary (because the
publisher's site refused automated access), that is said; such figures are weaker than those read
in full. The research notes give, for every figure, how it was read:

- [`reports/Australian synthetic clinical report sources.md`](../../../reports/Australian%20synthetic%20clinical%20report%20sources.md):
  the design research, with the licence of every source considered;
- [`research_notes/Australian synthetic clinical report sources/`](../../../research_notes/Australian%20synthetic%20clinical%20report%20sources/):
  its supporting notes (pathology, imaging and correspondence, GP chronic disease, terminology,
  generation methods, existing generators);
- [`research_notes/Open issues, November 2026/`](../../../research_notes/Open%20issues%2C%20November%202026/):
  demographics, conditions and treatment, identity, the HL7 ADRM, record gaps;
- [`research_notes/Children, November 2026/`](../../../research_notes/Children%2C%20November%202026/):
  population, families, growth, immunisation, the practice nurse, acute episodes, childhood
  conditions.

## Data sets the calibration reads

These are fetched with `shd-refdata` ([docs/refdata.md](../../refdata.md)), and the results are
committed in `cohort_calibration.toml` and `data/localities.csv`, so a cohort needs no download.

| Source | Licence | Used for |
|---|---|---|
| ABS, *National Health Survey 2022*, Table 3 (long-term conditions by age and sex) | CC BY 4.0 | Prevalence of thirteen conditions ([chapter 3](03-conditions.md)) |
| ABS, *National Health Measures Survey 2022–24*, Table 3 (chronic disease biomarkers), and Tables 14 and 15 (diabetes management) | CC BY 4.0 | CKD prevalence by measured eGFR; diabetes control targets ([chapter 5](05-pathology.md)) |
| ABS, *Census 2021*, table G01 by postal area | CC BY 4.0 | People by suburb |
| PBS and RPBS *Date of Supply* data, with the item-to-drug map (ATC5) | PBS terms; redistribution under a permission assumed pending written confirmation | Drug choice within a class, strengths, PBS items, the 2021–2025 supply trend ([chapter 4](04-medicines.md)) |

## Population, practices and people

- Department of Health, Disability and Ageing, *General Practice Workforce providing Primary Care
  services in Australia*, calendar years 2020 to 2025 (hwd.health.gov.au, read 2026-11-28): ages of
  patients, children's share and ages, patients per GP, GPs, women among GPs. Its licence is for
  personal or internal use; figures are cited, not redistributed.
- ABS, *Patient Experiences 2024–25*, Table 2.1: women among people who saw a GP.
- RACGP, *Health of the Nation 2025*: number of accredited practices.
- ABS, *National, state and territory population*, March 2026, Table 4: state shares.
- ABS, *Estimates of Aboriginal and Torres Strait Islander Australians*, 30 June 2021: status by
  state and age.
- Ford et al., *Aust N Z J Public Health* 2019: Indigenous status missing in general practice.
- Department of Social Services, *Benefit and Payment Recipient Demographics*, June 2025 quarter
  (CC BY 3.0 AU): concession cards.
- ABS, *Life expectancy 2022–2024*, Table 9: probability of death.
- ABS, *Estimates and characteristics of LGBTI+ populations in Australia* 2022: gender.
- Parsons et al., *BMJ Open* 2016: preferred names.
- Brown et al., *BMC Med Res Methodol* 2017: middle names; agreement between linked records.
- ABS, *Births* 2025; Wang et al., *BMC Pregnancy Childbirth* 2018: twins.
- ABS Census 2021: partners by sex and age (next of kin).
- BEACH 2015–16 (Bettering the Evaluation and Care of Health): encounters by age and sex;
  collection centres at practices.
- Morningstar analyst note, April 2024: laboratory market shares (weak).
- MBS GP services per patient, 2025; Productivity Commission, *Report on Government Services
  2026*: visits and telehealth share.
- Government of South Australia, *Popular Baby Names*, "Most popular Baby Names (1944-2013)",
  data.sa.gov.au (CC BY 4.0, read 2026-12-01): given names.
- US Census Bureau, *Frequently Occurring Surnames from the 2010 Census*, `Names_2010Census.csv`
  (public domain; taken from the Internet Archive's copy of 2020-12-24, as the Bureau's server
  refused a scripted download): surnames.

## Conditions

- ABS *National Health Survey 2022*, Tables 3 and 16.3; ABS *National Health Measures Survey
  2022–24*, Table 3.
- Ball et al., *Med J Aust* 2015;202:32–35, Box 1: modelled AF prevalence.
- Harrison et al., *PLoS One* 2017 (BEACH 2012–16): diagnosed depression, anxiety, reflux and back
  pain in general practice.
- González-Chica et al., *BMC Musculoskelet Disord* 2018: chronic back pain recorded in general
  practice.
- Daniels et al., *Ther Adv Gastroenterol* 2020: proton pump inhibitor use by age and sex.
- ABS *National Study of Mental Health and Wellbeing 2020–22*, Tables 8.3 and 17: anxiety with
  depression; antidepressant use.
- Emerging Risk Factors Collaboration, *Lancet* 2010; INTERHEART, *Lancet* 2004: risk factors for
  ischaemic heart disease.
- PBS post-market review of COPD medicines, 2017: asthma with COPD; COPD treatment in 2016.
- AusDiab (1999–2012): incidence of hypertension, and of an eGFR below 60 by age and sex.
- Kidney Health Australia, *Chronic Kidney Disease (CKD) Management in Primary Care*, 5th edition
  (2024): the diagnosis of kidney disease, its tests and its action plans. What a new kidney disease
  rests on, with how each source was read, is in `adult_onsets_ckd.md` and
  `adult_onsets_ckd_guidelines.md` in `research_notes/Open issues, November 2026/`; the main ones
  are Li et al. 2025, doi:10.1136/bmjopen-2024-096730 (repeats of a first low eGFR or raised uACR
  in general practice), Kitsos et al. 2019, doi:10.1177/2150132719833298 (kidney disease on
  record) and Wallace et al. 2025, doi:10.1016/j.lanwpc.2025.101541 (tests and medicines after
  it). Kidney disease by the urine albumin (`[onset.albuminuria]`) rests on `albuminuria.md` in the
  same folder: KDIGO's guideline of 2024 (the rule), the ABS National Health Measures Survey 2022–24
  (albuminuria by age and sex, and with a raised blood pressure), Li et al. 2025 (a first raised
  uACR: how many are repeated, how many are above 30), Jones et al. 2023,
  doi:10.1177/20552076231194948 (who has the kidney check in time) and Kitsos et al. 2019 (kidney
  disease on record). The ACE inhibitor or ARB at the diagnosis (`[onset.ckd]` `acei_arb_...`)
  rests on `acei_arb_normal_blood_pressure.md` and `acei_arb_use_in_diabetes.md` there: Kidney
  Health Australia's handbook (5th edition, page 53: none below 130/80), KDIGO's blood pressure
  guideline of 2021 (a systolic under 100 is "excessively low"), Qiao et al. 2020,
  doi:10.1161/HYPERTENSIONAHA.120.15956 (40.9% start one within six months of a raised uACR,
  Pennsylvania) and Créon et al. 2026, doi:10.1053/j.ajkd.2025.09.020 (27% to 45% within a year,
  Stockholm).
- AIHW, *Type 2 diabetes* (2021): new diagnoses by age and sex. The rest of what a new diabetes
  rests on, with how each source was read, is in
  `research_notes/Open issues, November 2026/adult_onsets_type_2_diabetes.md`; the main ones are
  Zheng et al. 2024, doi:10.1016/j.clinthera.2024.03.001 (metformin in general practice), the
  Australian Diabetes Society's HbA1c guidance of May 2023, English et al. 2015,
  doi:10.1007/s00125-015-3599-3, Kim et al. 2010, doi:10.2337/dc09-0836, and Ford et al. 2011,
  doi:10.1111/j.1753-0407.2010.00100.x (iron deficiency, anaemia and HbA1c), and for remission
  Riddle et al. 2021, doi:10.1007/s00125-021-05542-z, and Hocking et al. 2024, doi:10.2337/dc23-0781
  (DiRECT-Aus). The papers were found through PubMed and most read as abstracts.
- Atrial fibrillation found during the history rests on `adult_onsets_atrial_fibrillation.md` (who,
  and how it is found) and `adult_onsets_atrial_fibrillation_care.md` (the guideline, the PBS and
  Australian practice) in `research_notes/Open issues, November 2026/`, with how each source was
  read. The main ones are:
  - England's new diagnoses by age and sex: Mendonça et al., "Temporal trends in
    incidence of atrial fibrillation in primary care records: a population-based cohort study", *BMJ
    Open* 2020
    https://doi.org/10.1136/bmjopen-2020-042518
  - First admissions and deaths in Western Australia: Briffa et al., "Trends in incidence and
    prevalence of hospitalization for atrial fibrillation and associated mortality in Western
    Australia, 1995-2010", *Int J Cardiol* 2016
    https://doi.org/10.1016/j.ijcard.2016.01.196
  - Where it is first found: Wu et al., "Temporal trends and patterns in atrial fibrillation
    incidence: A population-based study of 3·4 million individuals", *Lancet Reg Health Eur* 2022
    https://doi.org/10.1016/j.lanepe.2022.100386
  - Symptoms and the rate: Gibbs et al., "Clinical Outcomes in Asymptomatic and Symptomatic Atrial
    Fibrillation Presentations in GARFIELD-AF: Implications for AF Screening", *Am J Med* 2021
    https://doi.org/10.1016/j.amjmed.2021.01.017
  - "National Heart Foundation of Australia and the Cardiac Society of Australia and New Zealand:
    Australian clinical guidelines for the diagnosis and management of atrial fibrillation 2018",
    *Heart Lung Circ* 2018
    https://doi.org/10.1016/j.hlc.2018.06.1043
  - Who starts an anticoagulant in general practice, and when: Bezabhe et al., "Factors influencing
    oral anticoagulant use in patients newly diagnosed with atrial fibrillation", *Eur J Clin
    Invest* 2021
    https://doi.org/10.1111/eci.13457
- Atrial fibrillation found by a hospital rests on `adult_onsets_atrial_fibrillation_hospital.md` in
  the same folder. Who finds it, by area, is the maintainer's judgement. The figures come from:
  - The rate on arrival: "Remoteness and emergency care pathways for ambulance-attended atrial
    fibrillation: a population-based linked cohort study" (Victoria)
    https://doi.org/10.1016/j.ijcha.2026.101997
    and "Rate Control Management of Atrial Fibrillation With Rapid Ventricular Response in the
    Emergency Department"
    https://doi.org/10.1016/j.cjca.2019.08.040
  - The length of an admission for it: AIHW, *Atrial fibrillation in Australia*, 2020
  - What sets it off during another admission: "Comparative thromboembolic risk in atrial
    fibrillation with and without a secondary precipitant: Danish nationwide cohort study"
    https://doi.org/10.1136/bmjopen-2018-028468
  - Painkillers stopped in hospital and taken again at home: "What happens to the medication
    regimens of older adults during and after an acute hospitalization?"
    https://doi.org/10.1097/PTS.0b013e318286f87d
  - How often a summary names it: "Critical illness associated new onset atrial fibrillation:
    subsequent atrial fibrillation diagnoses and other adverse outcomes" (Brisbane)
    https://doi.org/10.1093/europace/euac174
  - How a treated pulse varies between visits: "Increased Heart Rate Is Associated With Higher
    Mortality in Patients With Atrial Fibrillation (AF)" (ORBIT-AF)
    https://doi.org/10.1161/JAHA.115.002031
  - The mean treated pulse: the same, and "Effect of Digoxin vs Bisoprolol for Heart Rate Control in
    Atrial Fibrillation on Patient-Reported Quality of Life" (RATE-AF)
    https://doi.org/10.1001/jama.2020.23138
  - When the pulse is taken again after a change: bpac NZ, primary care guidance on atrial
    fibrillation, 2024, https://bpac.org.nz/2024/af.aspx
- KDIGO 2024: definition of CKD stage 5.
- ANZDATA Registry, *49th Annual Report* (2026), Chapter 1, Tables 1.11 and 1.12; *48th Annual
  Report* (2025), Chapter 10, Table 10.2; *44th Annual Report* (2021), Chapters 1 and 10, Tables
  1.10 and 10.2: the primary kidney disease of people starting dialysis or transplanted, for all
  and for Aboriginal and Torres Strait Islander patients, and the glomerular diseases among them.
- Hoy et al., *Nephrology (Carlton)* 2022;27:934, doi:10.1111/nep.14111 (the CKD.QLD registry):
  the primary renal diagnosis of adults in Queensland's public kidney clinics. How each was read
  is in `kidney_causes.md` in `research_notes/Open issues, November 2026/`.
- The cause by age and sex (`kidney_cause_age.md` there, with how each was read): Wang et al.,
  *PLoS One* 2024;19:e0300259, doi:10.1371/journal.pone.0300259, supplementary Tables S2 and S3
  (ANZDATA 1989 to 2021: the ages of adults starting dialysis or transplanted, by cause); Mahmood
  et al., *BMC Nephrol* 2017;18:372, doi:10.1186/s12882-017-0781-5, Figure 1 (one CKD.QLD
  clinic: cause by age, measured from the chart); O'Shaughnessy et al., *Clin J Am Soc Nephrol*
  2015;10:1170, doi:10.2215/CJN.11261114, Table 1 (United States: the age and sex of each
  glomerular disease at the start of dialysis); Wilson et al., *BMC Nephrol* 2019;20:417,
  doi:10.1186/s12882-019-1605-6, Table 1 (ANZDATA: all glomerulonephritis). For the ages of the
  whole group: ANZDATA *49th Annual Report*, Chapter 2, Table 2.7, and Jose et al., *Med J Aust*
  2022;216:140, doi:10.5694/mja2.51361.
- IgA nephropathy found in an adult (`data/glomerular.toml`; `kidney_causes_glomerular.md` there):
  Jegatheesan et al. 2016, doi:10.1111/nep.12559 (Queensland's kidney biopsies: the rate); Pitcher et
  al. 2023, doi:10.2215/CJN.0000000000000135 (the United Kingdom's registry: age, sex, the fall of the
  eGFR); Coppo et al. 2014, doi:10.1038/ki.2014.63 (VALIGA: eGFR, protein, blood pressure, Oxford
  score, treatment); doi:10.1159/000183673 (the first sign, 68 patients); KDIGO's guideline of 2025
  (treatment). The population by age: World Bank, 2024 (CC BY 4.0).
- ANCA-associated vasculitis found in an adult (`[anca]` there): doi:10.1111/imj.16127 (rural and
  regional Victoria: the rate and the ages); Walsh et al. 2020, doi:10.1056/NEJMoa1803537 (PEXIVAS:
  the share of men, the complaints, the antibodies, CRP and haemoglobin); KDIGO's guideline of 2024
  (rituximab, the reduced dose of prednisolone, the prophylaxis). The antibodies' intervals: Monash
  Pathology, 2024. Rituximab's UNII: GSRS, read on 2026-12-27.
- AIHW, *Chronic kidney disease: Australian facts* (web report, updated 27 May 2026), "Treatment of
  kidney failure", Figure 1 (linked ANZDATA and death records, 2021): new kidney failure with and
  without dialysis or a transplant, by age; the share of patients at stage 5 who are on dialysis.

- A remote practice (`data/remote.toml`): ABS, 2021 Census All persons QuickStats of 31 Urban
  Centres and Localities (people, status) and 2021 Census Aboriginal and/or Torres Strait Islander
  people QuickStats of their Indigenous Locations and Areas (origin); ABS, *Estimates of
  Aboriginal and Torres Strait Islander Australians*, 30 June 2021 (31 August 2023), Tables 3.1 and
  6.1 (ages and sex in Remote and Very Remote Australia); ABS, Australian Statistical Geography
  Standard Edition 3, allocation files for mesh blocks, Urban Centres and Localities, postal areas
  and the Indigenous structure. All CC BY 4.0.
- Disease in a remote community (`[rates]` of `data/remote.toml`): Hare et al., *BMJ Open*
  2022;12:e059716, doi:10.1136/bmjopen-2021-059716, Figures 3 and 4 (diabetes and new diabetes by
  age); Chen et al., *Intern Med J* 2025, doi:10.1111/imj.70062, Table 1 (stages of kidney disease);
  AIHW, IHW 229, supplementary Table S6.2 (treated kidney failure by remoteness, 2017); ABS,
  *National Aboriginal and Torres Strait Islander Health Survey 2022–23*, Tables 2.3 and 5.3 (high
  blood pressure, back problems), *Health Measures Survey 2022–24* (eGFR) and *National Health
  Survey 2022*, Table 3.3 (back problems by age).
- Albumin in the urine in a remote community (`[rates.albuminuria]` of `data/remote.toml`): Hayes et
  al., *Heart Lung Circ* 2025;34:1069, doi:10.1016/j.hlc.2025.06.1019 (raised in half of those with
  type 2 diabetes; its abstract only); ABS, *National Aboriginal and Torres Strait Islander Health
  Measures Survey 2022–24*, Tables 3.3 and 5.3 (albuminuria by age and by remoteness; read from the
  Internet Archive's copy); AIHW, *Aboriginal and Torres Strait Islander Health Performance
  Framework*, Tables D3.04.25 and D3.04.4 (health checks); AIHW, national Key Performance
  Indicators, PI18, Table S3.92 (a ratio recorded in 12 months for 54% of Very Remote services'
  clients with type 2 diabetes). How much of it is on record already: NT Health, *Prevalence of
  chronic diseases in the Northern Territory, 2019*, fact sheet, December 2022, Tables 2 and 5 (the
  Internet Archive's copy); Chen et al., *BMC Nephrol* 2022;23:320, doi:10.1186/s12882-022-02947-9;
  *Comparative Analysis of Chronic Kidney Disease Management and Digital Health Across Australia*,
  CKD Consortium Final Report, Menzies School of Health Research, February 2025. Compared with, and
  behind no parameter: Davis et al., *Rural Remote Health* 2015;15:2804 (the record of the Fitzroy
  Valley, 2011); Gador-Whyte et al., *Med J Aust* 2014;200(11) (a Central Australian community, 2010
  to 2011); Kitsos 2019 (terms for kidney disease in general practice).
- Skin sores in a remote community (`data/skin_sores.toml`): Hendrickx et al., *PLoS One* 2018,
  doi:10.1371/journal.pone.0203684 (visits under 6 years); Davis et al., *Rural Remote Health*
  2015;15:2804 (by age, as quoted by the Kimberley's situational analysis of 2021); Bowen et al.,
  *BMC Infect Dis* 2014, doi:10.1186/s12879-014-0727-5 (places, resistance) and *Lancet* 2014,
  doi:10.1016/S0140-6736(14)60841-2 (healing); Cuningham et al., *PeerJ* 2020,
  doi:10.7717/peerj.9409 (an audit of treatment); Queensland Health, *Primary Clinical Care
  Manual*, 12th edition (2025), pages 292 to 301 (doses).
- Post-streptococcal glomerulonephritis (`data/apsgn.toml`): Cropp et al., *Commun Dis Intell* 2025,
  doi:10.33321/cdi.2025.49.031 (rate, signs, results, admission, households traced); Bowen et al.,
  *PLoS One* 2015, doi:10.1371/journal.pone.0136789 (skin sores at any one time, for the household);
  Chaturvedi et al., *Am J Trop Med Hyg* 2018, doi:10.4269/ajtmh.18-0093 (rate, ages, admission);
  Hoy et al., *Kidney Int* 2012;81:1026, doi:10.1038/ki.2011.478 (urine albumin years later, by age
  and sex, and blood in the urine) and White et al., *Med J Aust* 2001;174:492,
  doi:10.5694/j.1326-5377.2001.tb143394.x (the same, blood pressure and kidney function); KDIGO's
  guideline on chronic kidney disease, *Kidney Int* 2024;105(4S), doi:10.1016/j.kint.2023.10.018
  (kidney disease by albuminuria, referral); the Kimberley's guideline on chronic kidney disease
  (April 2025: the yearly test); Chong et al., *J Paediatr Child Health* 2023, doi:10.1111/jpc.16386
  and Dowler et al., *Aust J Rural Health* 2020, doi:10.1111/ajr.12568 (abstracts: kidney injury,
  follow-up); doi:10.1007/s00467-023-06247-8 (Cape Town: frusemide, what is left at six weeks);
  doi:10.1186/s12887-026-07396-z (Egypt: potassium, haemoglobin); the guidelines of the Royal
  Children's Hospital Melbourne (2025), the Kimberley (2024) and the Northern Territory. Intervals:
  Monash Pathology WIN-QS-19 v13 (2024) for C3 and C4; RHDAustralia's guideline, ed. 3.3 (2025),
  Table 6.4 for ASOT and anti-DNase B.
- Canaway et al., *BMC Med Inform Decis Mak* 2024;24:155, doi:10.1186/s12911-024-02560-w: share of
  diagnoses held as free text in Victorian general practice.

## Treatment in 2025

- PBS Drug Utilisation Sub-Committee, analysis of semaglutide, June 2024.
- PBS utilisation analyses of heart failure medicines (May 2024) and antihypertensives (November
  2024); PBS DUSC, June 2016 (listing dates of the direct oral anticoagulants).
- Falster et al. 2026, doi:10.1002/bcp.70715: private GLP-1 receptor agonist use.
- Hamblin et al. 2024, PMID 39381086: insulin in type 2 diabetes (NDSS).
- Mnatzaganian et al. 2024, doi:10.1186/s12916-024-03698-0: statins in diabetes.
- Wallace et al. 2025, doi:10.1111/dom.16608 and doi:10.1016/j.lanwpc.2025.101541: ACE inhibitors,
  ARBs and statins in diabetes and CKD.
- Bezabhe et al. 2020, doi:10.3390/jcm9030783 (CKD), and 2021, doi:10.3389/fphar.2021.586370
  (anticoagulants in AF) and doi:10.1111/imj.15514 (digoxin and the antiarrhythmic drugs in AF); all
  MedicineInsight.
- Neuen et al. 2024, doi:10.1016/j.lanwpc.2023.100988; Wynter et al. 2026,
  doi:10.34067/KID.0000001323: SGLT2 inhibitors in CKD.
- The SHAPE study, *ESC Heart Fail* 2021, doi:10.1002/ehf2.13661: heart failure treatment.
- BEACH SAND abstracts 236 and 238 (2015).
- Lee et al., *Heart* 2019, PMID 31337667 (abstract only); Livori et al., *Heart Lung Circ* 2024,
  PMID 38964944; Chow et al., *Heart Asia* 2019, PMID 30728864: ischaemic heart disease.
- Reddel et al., *Med J Aust* 2026, doi:10.5694/mja2.70221: asthma inhalers.
- Jahan et al., *BMC Prim Care* 2022, PMID 36526976: antidepressants in depression.
- Miller et al., *Aust Fam Physician* 2015, PMID 26484482: reflux management.
- Bennell et al., *Lancet Reg Health West Pac* 2021, PMID 34527976: NSAIDs in osteoarthritis.
- Black-Tiong et al., *BMJ Open* 2021, PMID 33827841: long-term opioids.
- Schaffer et al., *BJGP Open* 2021, PMID 33172853: pregabalin.
- ABS *National Health Survey 2022*, Table 27.3: daily paracetamol.

## Smoking

- MedicineInsight, financial year 2022, 1.4 million adults (doi:10.1186/s12875-026-03369-4): status by age
  and sex, what is on record, and its ratios for four conditions.
- *National Aboriginal and Torres Strait Islander Health Survey 2018–19*, by the Health Performance
  Framework, table D2.15.4: smoking in remote areas by age.
- Impact of advice to quit, a survey of 2019–20 (doi:10.1017/S1463423625100273): how often smokers are
  advised at their practice.
- Talking About The Smokes, 2012–13, *Med J Aust* 2015 (doi:10.5694/mja15.00293 and
  doi:10.5694/mja15.00205): advice to and medicines of Aboriginal and Torres Strait Islander smokers.
- PBS Date of Supply, calendar 2025: varenicline, nicotine patches and bupropion. Gobarani et al.,
  *Addiction* 2022 (doi:10.1111/add.15949): how long varenicline is taken.

## Past medicines and allergies

- Talic et al., *Cardiovasc Drugs Ther* 2022: statin switching.
- Ofori-Asenso et al., *Adv Ther* 2019 (SGLT2 inhibitor persistence) and *Br J Clin Pharmacol*
  2019 (statin discontinuation).
- Yuson et al., *Intern Med J* 2022: self-reported drug allergy in South Australia.
- Foreman et al., *Pharmacol Res Perspect* 2020: adverse reactions in South Australia's hospital
  record.
- Trubiano et al., *Med J Aust* 2016: antibiotic allergy labels and reactions.
- Inglis et al. 2021: opioid reactions.
- RACGP *Standards for general practices*: allergy status recorded for at least 90%.

## Laboratory and physiology

- Koerbin et al., *Clin Chem Lab Med* 2019 (AACB): harmonised reference intervals; recommended
  urea intervals.
- AACB guideline for harmonised lipid reporting, 2018: decision limits.
- RCPA-AACB High-Risk Results Working Party, draft position statement, 28 August 2025: critical
  limits for sodium and potassium.
- SA Pathology, *Adult and Paediatric Reference Intervals* (PUB-0816 v5, 30 July 2026): the full
  blood count and urea by age, the haematology alert limits under 18, and no interval for a
  child's HbA1c. Tate et al., *Clin Biochem Rev* 2014;35:213-35, Table 2: the Australasian
  harmonised paediatric intervals for sodium, potassium and creatinine.
- Australasian Creatinine Consensus Working Group, Johnson et al., *Med J Aust* 2012;197:224–5:
  no eGFR in children.
- Kidney Health Australia, *CKD Management in Primary Care*, 5th edition, 2024: monitoring by
  action plan; albuminuria thresholds; order of ACE inhibitor or ARB and SGLT2 inhibitor.
- "The European Biological Variation Study (EuBIVAS): a summary report", *Clin Chem Lab Med*,
  https://doi.org/10.1515/cclm-2021-0370 (Table 2), and for the blood count "Systematic review and
  meta-analysis of within-subject and between-subject biological variation estimates of 20
  haematological parameters", *Clin Chem Lab Med*, https://doi.org/10.1515/cclm-2019-0658 (Table 2):
  the variation within one person, which decides what is repeated at a new atrial fibrillation.
- CARPA *Standard Treatment Manual*, 8th edition, "Warfarin", and "How to manage warfarin therapy",
  *Australian Prescriber* 2015 (PMID 26648615): the INR tests of the first weeks.
- CKD-EPI 2009 equation (without race coefficient); Friedewald and Sampson-NIH LDL equations;
  IFCC–NGSP HbA1c master equation.
- Garcia-Casal et al., Cochrane 2021, doi:10.1002/14651858.CD011817.pub2: ferritin threshold.
- Nowson et al., *Med J Aust* 2012;196:686–7, doi:10.5694/mja11.10301: vitamin D.
- Oesterling et al., *JAMA* 1993;270:860–4: age-related PSA limits (a US community).
- Empson et al., *Intern Med J* 2007; Walsh et al., *Med J Aust* 2016: thyroid testing.
- Gordon et al., *Med J Aust* 2020: vitamin D testing; ABS *Australian Health Survey: Biomedical
  Results for Nutrients* 2011–12: vitamin D deficiency.
- de Jager et al., *BMJ* 2010: metformin and vitamin B12.
- Kohar et al., *Cancer Epidemiol* 2023: PSA testing.
- Law, Morris and Wald, *BMJ* 2009: blood pressure lowering per class.
- May Measurement Month Australia 2017–2021 (Carnagarin et al.); Roseleur et al., *J Hypertens*
  2021 (MedicineInsight): blood pressure control.
- RCPA SPIA chemical pathology reference set, read on CSIRO's Ontoserver (2026-11-28): LOINC terms
  for HbA1c in mmol/mol and uACR.

## Structure of documents and messages

- HL7 Australia, *ADRM 2021.1* (Australian Diagnostics and Referral Messaging), read in full on
  2026-11-28 from HL7 Australia's wiki: every message.
- HL7 AU Base profiles (CC0): identifier check-digit algorithms.
- RANZCR reporting guidance and the National Lung Cancer Screening Program's structured CT
  template: imaging report structure (from the design research).
- Australian Digital Health Agency, specialist letter logical model: letter structure.
- RACGP *Standards for general practices*, criterion C7.1: the GP's record.
- MBS items 967 (GP Chronic Condition Management Plan, from 1 July 2025) and 732 (GP Management
  Plan, before it).
- BEACH 2015–16: imaging and urine culture order rates.

## Identity

- Randall et al., *BMC Med Inform Decis Mak* 2013; Brown et al. 2017: agreement between linked
  records.
- Just et al., *Perspect Health Inf Manag* 2016: fields that differ in duplicate records (US).
- The Febrl data generator: typing error mix.
- AIHW METeOR 287007: default dates of birth.
- Services Australia, Operational Blueprint 011-44110010: people with one name.
- ABS, June 2025: temporary visa holders.

## Children

- ABS, *Births, Australia, 2024*: parents' ages (medians read as a search summary).
- Longitudinal Study of Australian Children, Wave 1: the mother as primary carer.
- ABC News report of Victorian births 2005–2010 (search summary): children's family names.
- APNA workforce survey 2023 (You et al., *Nursing & Health Sciences* 2025, search summary):
  practice nurses.
- WHO Child Growth Standards (tables in `data/growth_who.csv`; distributed by the maintainer's
  ruling) and CDC 2000 growth charts (public domain); Royal Children's Hospital Melbourne, "The 10
  top things about growth charts", 2013.
- ABS, *Waist circumference and BMI*, 2022: overweight and obesity in children.
- Wright et al., *Arch Dis Child* 2006 (Gateshead Millennium Study): weight faltering; NICE NG75.
- Jansen et al., *PLoS ONE* 2013 (LSAC): late-onset overweight.
- WHO Multicentre Growth Reference Study: measurement error (search summary).
- National Immunisation Program schedules 2008–2026 (archived copies); NCIRS history tables and
  *Annual Immunisation Coverage Reports* 2021, 2024 and 2025; Victoria's vaccine history timeline;
  the Australian Immunisation Handbook; state health departments' meningococcal B programs.
- Beard et al., *Med J Aust* 2016: vaccination objection (search summary).
- BEACH papers on children's encounters: Bayram 2015, Biezen 2015, Charles 2004, Harrison 2011,
  Henschke 2014.
- RCH Melbourne clinical practice guidelines and Therapeutic Guidelines (as quoted in the
  research): doses of short courses.
- Leach 2021: otitis media in Aboriginal and Torres Strait Islander children (not yet used).
- A child's tests (part 3; each as read in `paediatric_reports.md`): RCH Melbourne's guidelines
  for urinary tract infection, community acquired pneumonia and distal radius fractures; Butler
  2015, Tosif 2012 and Boon 2021 (urine cultures and their contamination); Rakhra 2019, Craig 1998
  and Mehr 2004 (organisms); AURA 2023 (resistance of urinary *E. coli*); Williams 2013 and
  Ramgopal 2022 (chest films); Dowling 2009 (ankle films); Slaar 2012 and 2016, Snelling 2021 and
  2024 (wrist films); Verbakel 2016 and Ramgopal 2023 (white cells and CRP); Casalino et al.,
  *Arch Intern Med* 2009 (results not followed up; abstract); Holmes-Walker et al., *Intern Med J*
  2023 (ADDN: HbA1c measurements a year and levels by age).
- Australian Asthma Handbook: asthma medicines by age.
- HealthNuts and SchoolNuts (Melbourne): eczema and food allergy; MCRI's peanut study (news report,
  low confidence).
- AIHW and ABS NHS 2022: childhood asthma and allergic rhinitis.
- Wood et al., *Med J Aust* 2023: ADHD medicines and antidepressants dispensed to children, 2021.
- Bruno et al.: persistence of ADHD medicines.
- AIHW, *Diabetes: Australian facts* (National Diabetes Register, 2021), and the Register's
  incidence in 2000–11: type 1 diabetes in children. Australasian Diabetes Data Network (Sandy et
  al., *Diabetes Care* 2024) and Zimmermann et al., *Lancet Diabetes Endocrinol* 2025
  (abstracts): insulin pump use. ISPAD 2022 (search summary): diabetes clinic visits.
- Australian Immunisation Handbook, "Influenza" (30 September 2026): the conditions for which
  influenza vaccine is funded, and two doses in a first season under 9 years.
- Young Minds Matter (the second Australian Child and Adolescent Survey of Mental Health and
  Wellbeing): anxiety and depression at 12–17; the share who saw a GP.
- The emergency department's summaries (part 4c; each as read in `emergency_department.md`): AIHW,
  *Emergency department care 2024-25* (the dashboard's presentations by age and sex, and the
  injury tables); Crilly et al., *BMC Health Serv Res* 2024 (admission by kind of illness, arrivals
  after hours, referral by primary care); Buntsma et al., *Emerg Med Australas* 2017, reprinting
  PREDICT 2004 (age shares); Lim et al., *Emerg Med Australas* 2021 (children seen at children's
  hospitals); Freed, Turbitt et al. 2016 and Gafforini et al. 2016, *Emerg Med Australas* (a GP
  before the department, illness and injury); McNeil et al., *Emerg Med Australas* 2025 (advice
  before attending); RCH Melbourne clinical practice guidelines: Febrile child, Bronchiolitis,
  Croup, Community acquired pneumonia, Acute asthma, Gastroenteritis, Head injury, Lacerations,
  Abdominal pain; the Australasian Bronchiolitis Guideline, 2025 update; NSW Health PD2014_025
  (what a discharge summary contains); healthdirect (advice to parents).
- The ward's discharge summaries (part 4d; each as read in `admissions.md`): Crawford et al., *J
  Paediatr Child Health* 2025 (bronchiolitis stays and oxygen); Craig et al. (PREDICT), *BMJ Open
  Respir Res* 2022 (asthma's disposition and stays); Chin et al., *J Paediatr Child Health* 2002
  (croup admitted); FeBRILe3 (Mace et al., *J Paediatr Child Health* 2025 and *Hosp Pediatr* 2023
  and 2026: febrile infants under 3 months, what is found, stays); FIDO (Umana et al., *JAMA Netw
  Open* 2025: febrile infants of 28 days or under); Australian Commission on Safety and Quality in
  Health Care, *National guidelines for presentation of electronic discharge summaries* (September
  2025); the National Asthma Council's Australian Asthma Handbook (acute asthma in children); RCH
  Melbourne clinical practice guidelines: Bronchiolitis, Acute asthma, Croup, Community acquired
  pneumonia, Gastroenteritis, Dehydration, Nasogastric fluids, Urinary tract infection,
  Cellulitis, Febrile seizure, Febrile child, and its antimicrobial guidelines; the Australasian
  Bronchiolitis Guideline, 2025 update.
- The diabetes clinic (part 4e; each as read in `diabetes_care_routes.md` and
  `diabetes_screening.md`): Zurynski et al., *J Diabetes Res* 2026 (models of care, letters to the
  GP); the Australian Paediatric Society's submission to the House of Representatives inquiry into
  diabetes, 31 August 2023; Cameron et al., *J Paediatr Child Health* 2013 and Coppin et al., *J
  Paediatr Child Health* 2022 (who manages a child's diabetes); Holmes-Walker et al., *Intern Med
  J* 2023, and Phelan et al., *Med J Aust* 2017 (ADDN); AIHW, *Diabetes among young Australians*
  (2012) and *Diabetes: Australian facts*; McGee et al., *BMJ Open Diabetes Res Care* 2020
  (CareTrack Kids: the screen at diagnosis); the ISPAD Clinical Practice Consensus Guidelines 2022:
  Limbert et al. (ambulatory care and the screen's schedule), Bjornstad et al. (chapter 18,
  microvascular and macrovascular complications: the ACR and LDL thresholds) and
  Fröhlich-Reiterer et al. (chapter 19, other complications: coeliac and thyroid disease);
  Pham-Short et al., *Diabet Med* 2012 and *Pediatrics* 2015, and Craig et al., *Diabetes Care*
  2017 (coeliac disease); Downie et al., *Diabetes Care* 2011 (albuminuria); Rodrigues et al.,
  *Diabet Med* 2026 (LDL); SA Pathology, *Reference Intervals, Core Labs - MILLENNIUM*, PUB-0816
  v5, 30 July 2026 (TSH, free T4, lipids and ACR by age); PBS item 2174K (levothyroxine 50
  microgram, read 2026-12-09); RCH Melbourne's diabetes clinic and complications screening pages.
- The admission at the diagnosis of type 1 diabetes (part 5a; each as read in
  `diabetes_admission.md`): Bell et al., *Pediatr Diabetes* 2025 (New South Wales 2002 to 2019:
  ketoacidosis by age, days in hospital, intensive care); Rodrigues et al., *Aust J Gen Pract*
  2021;50:246-51 (Melbourne 2015-16: the GP visit before, the delay, the fingerprick glucose,
  severity); Atlas et al., *J Paediatr Child Health* 2020 (severity); Usher-Smith et al. 2015
  (the presenting symptoms); King et al. 2012 and Korula et al. 2025 (glucose and HbA1c at
  diagnosis); the ISPAD Clinical Practice Consensus Guidelines 2022 (the classes of ketoacidosis,
  glucagon) and RCH Melbourne's guidelines "Diabetes mellitus" and "Diabetic ketoacidosis" (July
  2025: admission, the classes, intensive care, insulin by severity, glucagon, the wait for a
  pump); PBS item 1449G (glucagon 1 mg, read on pbs.gov.au 2026-12-16); the GSRS record of
  glucagon (UNII 76LA80IG2G, read 2026-12-16).

## Terminology and codes

| Source | Used for | Access |
|---|---|---|
| WHO ICD-11 API (Foundation) | Every adult condition's entity, read 2026-11-28 and 29 | WHO's public API |
| Wikidata | ICD-11 entities of eczema, allergic rhinitis, food hypersensitivity, ADHD and type 1 diabetes | To be confirmed against WHO's API |
| FDA Global Substance Registration System (GSRS) | Each medicine's UNII, read 2026-11-28 and 29 | Public API |
| drugref | How a moiety is derived from a UNII, and which substances it admits | Its derivation, reproduced and tested against ReportTriage's seed |
| LOINC | Result codes only, no text | Release 2.83 checked locally |
| CSIRO Ontoserver | SNOMED CT-AU edition 20261130 (document types); RCPA SPIA value sets | Public FHIR server |
| UCUM | Units | Open |
| ReportTriage's seed terminology | Concept keys | The sibling project |

## Sources considered and not used

The design research also weighed, and set aside: Synthea and the two Australian data sets built
with it (US coding and prescribing), SynGP500, Asclepius and RXL-RADSet (CC BY-NC-SA, incompatible
with the AGPL), MIMIC and its derivatives (credentialed access), and existing HL7 v2 generators
(none knows the ADRM). See [chapter 1](01-principles-and-pipeline.md) and the design research.
