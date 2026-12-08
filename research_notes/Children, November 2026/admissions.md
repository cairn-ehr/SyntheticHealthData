# Evidence for children's medical admissions from the emergency department: length of stay, ward care, discharge and the ward's discharge summary

Research date: 2026-12-08. Children aged 0 to 17 admitted from a public hospital emergency department (ED) under a
general (medical) paediatric team, and the discharge summary the ward sends their GP. Conditions in scope:
bronchiolitis, acute asthma, croup, pneumonia (including the infant sent in because pneumonia is not settling on oral
amoxicillin), gastroenteritis with dehydration, urinary tract infection (UTI), cellulitis, febrile seizure, fever
without a source at 29-89 days, and fever at 28 days or under. Injuries and abdominal pain are out of scope.

## How to read this file

- Companion to `emergency_department.md` in this folder, cited as "ED notes, section n". What that file already holds
  (Crilly et al. 2024 admission share by broad category, the RCH ED discharge criteria, the RCH "Febrile child"
  flowchart text) is cited, not repeated.
- **How read** column: `full text` = I read the guideline page or article itself in this session (RCH guideline pages
  were read through a fetch tool that returns the page text and, where the content is a flowchart image, the image
  was downloaded and viewed directly); `abstract` = I read only the PubMed abstract; `read as a search summary` = I
  read a web search's summary of the page, not the page; `derived` = my arithmetic on figures read from the cited
  sources. Every source was read on 2026-12-08.
- RCH = The Royal Children's Hospital Melbourne, Clinical Practice Guidelines,
  https://www.rch.org.au/clinicalguide/guideline_index/<name>/ (name given in each row). The RCH antimicrobial table
  is "Antimicrobial guidelines", https://www.rch.org.au/clinicalguide/guideline_index/antibiotics/, last updated
  "October 2026", read as full text (the table was downloaded and its cells extracted).
- Doses are copied exactly as printed. In the RCH antimicrobial table the figure in brackets after a dose is the
  maximum dose (the column heading reads "Initial antimicrobials (maximum dose)").
- **Not found** means no source could be reached or read in this session. A value beside it is marked
  **Suggested, judgement:** and gives its reasoning, for the maintainer to confirm.
- A list of everything **Not found** is at the end of the file.

## 1. Length of stay

No national length of stay by single diagnosis and age was read. The AIHW principal diagnosis and AR-DRG data cubes
(https://www.aihw.gov.au/reports/hospitals/principal-diagnosis-data-cubes/contents/summary, last updated 5 August
2026), which hold separations and patient days by diagnosis, age group and same-day status, are now published only as
embedded Tableau dashboards; no workbook could be downloaded and the dashboards were not opened in a browser in this
session (see "Not found"). The rows below are cohort studies.

| Finding with a verbatim quote | Setting and year | Source | How read | What it means for the generator | Confidence |
|---|---|---|---|---|---|
| Bronchiolitis, RSV-positive admissions under 2 years: "The median total length of stay (LOS) for RSV positive admissions was 46 h (IQR: 22-82 h). 9% of these children required an ICU admission"; "23.3% high flow oxygen; and 50.8% low flow oxygen"; "Approximately 50% of all RSV cases were aged 0-6 months" | Four Australian children's hospitals, 2021-22, 2,290 admissions | Crawford NW, Alafaci A, Clark JE, et al. "Study of Children Aged Under 2 Years Admitted With RSV at Four Australian Hospitals [2021-2022]". J Paediatr Child Health 2025;61(3):482-90. doi:10.1111/jpc.16769. PMID 39825756 | abstract (Europe PMC) | Bronchiolitis stay: median about 2 days; a quarter under 22 hours, a quarter over 82 hours; half have low-flow oxygen | High |
| Bronchiolitis, 0-24 months, one children's hospital: median length of stay "2.11 (1.54-2.97) days vs. 1.83 (1.17-2.71) days" before and after a rule to discharge "4 h post-cessation of oxygen therapy"; readmissions "0.6% vs. 1.4%" | Children's Hospital at Westmead, NSW, 2018 and 2019, 884 infants | Gilbert Y, Shrapnel J, Lau C. "Duration of monitoring after cessation of oxygen therapy in infants with bronchiolitis". J Paediatr Child Health 2023;59(11):1223-9. doi:10.1111/jpc.16485. PMID 37654081 | abstract | Median 1.8 days, interquartile range 1.2 to 2.7 days | High |
| Acute asthma or wheeze, 1 to 17 years, 18 ANZ EDs (8 children's, 10 mixed): hospital length of stay from ED arrival "median (IQR)": all "7.4 (3.7–19.6)" hours; with escalation of treatment "44.2 (27.3–64.2)"; without "6.7 (3.5–16.3)". "Children aged 1–5 years had longer LOS compared with older children (1–5 years LOS 8.2 hours, IQR 4.0 to 20.1 hours vs 6–17 years LOS 5.4 hours" | AU and NZ, Nov 2015 to Oct 2016, 14,029 children | Craig S, Powell CVE, Nixon GM, et al. (PREDICT). "Treatment patterns and frequency of key outcomes in acute severe asthma in children". BMJ Open Respir Res 2022;9(1):e001137. doi:10.1136/bmjresp-2021-001137. PMID 35301198. PMC8932260 | full text (Europe PMC XML) | Ward stay for asthma is not given by itself; children with escalated treatment (IV magnesium, high flow; 71% of them on a ward) stay a median 44 hours | High |
| Asthma: discharge on 3-hourly versus 4-hourly nebulised salbutamol, mean stay "48.94 (± 20.61) and 54.88 (± 32.59) hours" | Sydney children's hospital, 1999, 63 children | Stormon et al. "Outcome evaluation of early discharge of asthmatic children from hospital: a randomized control trial". J Qual Clin Pract 1999. doi:10.1046/j.1440-1762.1999.00305.x. PMID 10482323 | read as a search summary | Old; mean ward stay about 2 days in 1999 | Low |
| Croup, moderate or severe, 6 months to 10 years, one children's ED: after a clinical pathway with oral dexamethasone and an ED short-stay ward, "Significant reductions were reported in the length of stay (18.9 h compared with 5.2 h), hospital admission (52.9% compared with 18.0%) and intensive care admission (10.2% compared with 0.0%)" | Children's Hospital at Westmead, NSW, 2002, 267 children | Chin R, Browne GJ, Lam LT, McCaskill ME, Fasher B, Hort J. "Effectiveness of a croup clinical pathway in the management of children with croup presenting to an emergency department". J Paediatr Child Health 2002;38(4):382-7. doi:10.1046/j.1440-1754.2002.00011.x. PMID 12174001 | abstract | Croup stays are short; the length of stay of the admitted children is not given | Medium (old) |
| Croup: average stay at Princess Margaret Hospital, Perth fell from "1980-1989 average, 2.03 days" to "1994-1995 average, 1.1 days" after routine steroids | WA, 1980-95 | PubMed 8953950 ("Sixteen years of croup in a Western Australian teaching hospital: effects of routine steroid treatment") | read as a search summary | Admitted croup about 1 day | Low |
| Croup, children who had two doses of nebulised adrenaline in the ED: "Of these patients, half were discharged home and half admitted to hospital"; "Only 19% of patients admitted following two doses of nebulised adrenaline in the ED required further interventions"; 112 of 5,045 croup presentations had two doses | Tertiary children's ED, Australia, 2011-16 | Elder AE, Rao A. "Management and outcomes of patients presenting to the emergency department with croup". J Paediatr Child Health 2019;55(11):1323-8. doi:10.1111/jpc.14412. PMID 30779245 | abstract | Two adrenaline doses in 2.2% of croup presentations (derived 112/5,045); half of those admitted | High |
| Gastroenteritis with moderate dehydration, 6-72 months: standard nasogastric rehydration "over 24 hours in the hospital ward" versus rapid "over 4 hours in the ED"; "Discharge from the ED after RNR failed for 27 patients (22.7%), and another 9 (7.6%) were readmitted to the hospital within 24 hours" | Two Australian children's hospitals (RCH Melbourne lead), 2011, 254 children | Powell CVE, Priestley SJ, Young S, Heine RG. "Randomized clinical trial of rapid versus 24-hour rehydration for children with acute gastroenteritis". Pediatrics 2011;128(4):e771-8. doi:10.1542/peds.2010-2483. PMID 21949149 | abstract | Admitted gastroenteritis: about 24 hours (slow NG); rapid NG over 4 hours keeps most at home, but a quarter then need admission | High |
| Gastroenteritis, moderate dehydration, rapid IV or NG rehydration pathway at 20 mL/kg per h for 2 h: "the admission rate was 29 of 52 (55.8%) compared with the controls 26 of 27 (96.3%)"; "discharged in 8 h or less was 23 of 52 (44.2%)" | Children's Hospital at Westmead, 2003 | Phin SJ, McCaskill ME, Browne GJ, Lam LT. "Clinical pathway using rapid rehydration for children with gastroenteritis". J Paediatr Child Health 2003;39(5):343-8. doi:10.1046/j.1440-1754.2003.00155.x. PMID 12887663 | abstract | About half of moderately dehydrated children are admitted | Medium (old) |
| Ten infections (including pneumonia, cellulitis, UTI, pyelonephritis, sepsis, meningitis, appendicitis), under 18: "a per episode median length-of-stay of 3 bed-days"; "Pneumonia was the most prevalent coded infection (3.1% [n = 10 524] of all admissions)", "cellulitis (1.22%; n = 4126) and urinary tract infections (0.94%; n = 3193)"; "Eighty per cent of children (n = 22 529) were admitted to a non-paediatric hospital"; Indigenous children median "2 (IQR: 2,4)" versus "3 (IQR: 2,5)" | NSW, all hospitals, July 2016 to June 2019, 339,077 child admissions | McMullan BJ, Valentine JC, Hall L, et al. "Disease and economic burden of infections in hospitalised children in New South Wales, Australia". Aust Health Rev 2022;46(4):471-7. doi:10.1071/AH21360. PMID 35667892 | abstract | Admitted pneumonia, cellulitis and UTI: median about 3 bed-days (the per-infection figures are in the full text, not read); most children are admitted to non-children's hospitals | Medium |
| Febrile infants under 3 months admitted with fever without source: 38% home before 48 hours; 17% before 36 hours; 23% at 36 to under 48 hours | WA, 2019-21 | FeBRILe3 (section 3) | abstract | See section 3 | High |
| Readmission: "More than 50% of readmissions were identified as a 5-day readmission. Nearly all readmissions for croup and epiglottitis occurred by Day 5; those for acute bronchiolitis ... occurred by Day 15"; 30-day unplanned readmission "4070 discharges (3.03%)" | Perth children's hospital, 2010-14, 134,314 discharges | Zhou H, Della P, Roberts P, et al. "A 5-year retrospective cohort study of unplanned readmissions in an Australian tertiary paediatric hospital". Aust Health Rev 2019;43(6):662-71. doi:10.1071/AH18123. PMID 30369393 | abstract | Readmission within 30 days about 0.03 of discharges, half within 5 days | High |
| Cellulitis: IV ceftriaxone at home (Hospital in the Home) "is not inferior to treatment in hospital with intravenous flucloxacillin"; "The standard of care for the intravenous treatment of uncomplicated cellulitis in children should be home or outpatient care when feasible" | RCH Melbourne, 2015-17, 188 children 6 months to 18 years | Ibrahim LF, Hopper SM, Orsini F, Daley AJ, Babl FE, Bryant PA. "Efficacy and safety of intravenous ceftriaxone at home versus intravenous flucloxacillin in hospital for children with cellulitis (CHOICE)". Lancet Infect Dis 2019;19(5):477-86. doi:10.1016/S1473-3099(18)30729-1. PMID 30853250 | abstract | At a children's hospital with Hospital in the Home, many children with moderate cellulitis never stay on a ward; the stay is not in the abstract | High |

**Suggested, judgement** (stay for a child admitted to a ward from the ED, hours from ED arrival to discharge; for the
maintainer to confirm). Bronchiolitis and febrile infants rest on the cohort rows above; the rest are judgements built
on the guidelines in section 2 and the few figures above.

| Condition | Median stay | Share under 24 h | Upper tail | Basis |
|---|---|---|---|---|
| Bronchiolitis | 46 h | 0.25 | 0.25 over 82 h; 0.05 over 7 days | Crawford 2025 median and IQR; Gilbert 2023 median 1.8 days |
| Acute asthma (ward) | 30 h | 0.35 | 0.2 over 48 h (escalated cases median 44 h) | Craig 2022; RCH discharge at 3-hourly salbutamol; Stormon 1999 mean about 2 days |
| Croup | 16 h | 0.75 | 0.05 over 48 h | Chin 2002; Perth 1.1 days; RCH discharge once stridor-free at rest |
| Pneumonia | 2.5 days | 0.15 | 0.1 over 5 days | McMullan 2022 median 3 bed-days across infections; RCH re-evaluate at 24-48 h |
| Pneumonia not settling on oral amoxicillin (infant) | 3 days | 0.05 | 0.15 over 5 days | Section 4 judgement |
| Gastroenteritis with dehydration | 20 h | 0.6 | 0.05 over 72 h | Powell 2011 (24-hour NG rehydration); RCH rapid NG over 4 h |
| UTI, 3 months and over | 2 days | 0.2 | 0.1 over 4 days | IV gentamicin until improved and tolerating oral (RCH) |
| UTI, under 3 months | 3 days | 0 | 0.15 over 5 days (bacteraemic) | RCH admits all under 3 months for IV; neonatal page 3 days IV for uncomplicated UTI |
| Cellulitis | 2 days | 0.15 | 0.1 over 4 days; 0.3 sent home on Hospital in the Home ceftriaxone instead of a ward stay at children's hospitals | RCH "Consider waiting 48 hours to change management"; CHOICE |
| Febrile seizure | 16 h (overnight) | 0.85 | 0.02 over 48 h | RCH discharge once back to normal and the fever's cause is managed |
| Fever without source, 29-89 days | 40 h | 0.1 | 0.3 over 48 h (UTI found) | RCH 36-hour cultures; FeBRILe3 |
| Fever, 28 days or under | 44 h | 0 | 0.25 over 48 h (UTI, bacteraemia, meningitis) | Section 3 |

## 2. What the ward does and when it discharges

All rows: RCH guideline pages (see "How to read this file"), full text, read 2026-12-08, Australian (Victoria).

### 2.1 Bronchiolitis (RCH "Bronchiolitis", last updated "November 2023")

The ED discharge criteria and the Australasian Bronchiolitis Guideline 2025 Figure 2 ("Criteria for safe discharge
... from the emergency department and inpatient ward") are in ED notes, section 6.3; they apply on the ward as well.

| Finding with a verbatim quote | Setting and year | Source | How read | What it means for the generator | Confidence |
|---|---|---|---|---|---|
| Admission: risk factors "Gestational age <37 weeks, or chronological age at presentation <10 weeks"; "Consider hospital admission for these children, even if presenting early in illness with mild symptoms" | AU, 2023 | RCH "Bronchiolitis" | full text | Admitted infants are skewed young: under 10 weeks and preterm infants are admitted even when mild | High |
| Oxygen: "Nasal prong oxygen should only be instituted when oxygen saturations are persistently <90%"; "Target SpO2 is 90%"; "High flow nasal prong (HFNP) therapy should be reserved for failure of nasal prong supplemental oxygen"; "Trial off supplemental oxygen (nasal prong or HFNP) every 6 hours."; "Once no longer requiring supplemental oxygen for 2 hours, discontinue oxygen saturation monitoring." | AU, 2023 | RCH "Bronchiolitis" | full text | Ward story: low-flow oxygen if SpO2 under 90%, HFNP for some, trials off oxygen 6-hourly | High |
| Fluids: "When non-oral hydration is required, nasogastric (NG) hydration is the route of choice"; "bolus feeding is safe and should be commenced at two-thirds maintenance rate"; "IV hydration should be reserved for children in whom NG feeding is not possible."; "If IV fluid is used it should be isotonic with added glucose." | AU, 2023 | RCH "Bronchiolitis" | full text | NG feeds at two-thirds maintenance when feeding is poor; IV rarely | High |
| Discharge: "Infants can be discharged when SpO2 ≥90% and feeding is adequate"; "Infants <8 weeks of age are at increased risk of representation"; "Transfer to Hospital in the Home (HITH) on home oxygen can be considered after a period of observation in selected infants as per local policies". No GP follow-up is specified: "Parents should be educated about the illness, the expected progression and when and where to seek further advice" | AU, 2023 | RCH "Bronchiolitis" | full text | Summary states discharge when off oxygen and feeding; a GP review is not a guideline requirement (judgement below) | High |
| Transfer: "Child has oxygen requirement on HFNP with FiO2 >50%" | AU, 2023 | RCH "Bronchiolitis" | full text | Out of scope (intensive care) | High |

### 2.2 Acute asthma (RCH "Acute asthma", last updated "July 2023"; flowcharts 2 "Moderate" and 3 "Severe" viewed as images)

| Finding with a verbatim quote | Setting and year | Source | How read | What it means for the generator | Confidence |
|---|---|---|---|---|---|
| Admission threshold (moderate flowchart): "Continue salbutamol as required"; "<3 hourly - admit"; "≥3 hourly - discharge". After ipratropium without good response: "Continue 6 puffs (1-5 years) or 12 puffs (≥6 years) salbutamol MDI via spacer and mask 1-2 hourly PRN and admit" | AU, 2023 | RCH "Acute asthma", flowchart 2 | full text (image) | A child is admitted when salbutamol is still needed more often than 3-hourly | High |
| Severe flowchart: "Admit for asthma treatment"; "12 puffs salbutamol MDI via spacer and mask. If improving, reduce frequency." (6 puffs at 1-5 years); "8 puffs ipratropium bromide MDI via spacer and mask 4 hourly" (4 puffs at 1-5 years); IV steroid options "Methylprednisolone 1 mg/kg (max 60 mg) IV 6 hourly", "Hydrocortisone 4 mg/kg (max 100 mg) IV 6 hourly", "Dexamethasone 0.6 mg/kg (max 16 mg) IV 24-48 hourly"; second line "Magnesium sulphate 0.2 mmol/kg (max 8 mmol) IV administered over 20 min" | AU, 2023 | RCH "Acute asthma", flowchart 3 | full text (image) | Ward care: salbutamol by MDI and spacer weaned in frequency ("If improving, reduce frequency"); severe cases may have had IV magnesium in the ED | High |
| Oral steroid dosing box: "Prednisolone 1 mg/kg (max 50 mg) or Dexamethasone 0.3 mg/kg (max 16 mg)"; at discharge after a moderate attack: "Consider prednisolone 1 mg/kg daily for next 2 days" | AU, 2023 | RCH "Acute asthma", flowchart 2 | full text (image) | Prednisolone 1 mg/kg (max 50 mg) daily, 3 days in all (ED notes, section 6.6 has the same for the child sent home) | High |
| Discharge text: "All other children should be able to tolerate three hours without requiring salbutamol MDI"; "mild hypoxia (SpO2 90-94%) should not preclude discharge if child is clinically well"; "Adequate oral intake". Discharge with "Asthma Action Plan", education on "role of reliever and preventer therapy" and "inhaler technique", "Follow-up organised with long term care provider (GP, community asthma program or specialist)"; "Consider community asthma program" | AU, 2023 | RCH "Acute asthma" | full text | Ward discharge when salbutamol is 3-hourly or less; summary lists action plan, inhaler technique, GP follow-up | High |
| Timing of the GP follow-up; salbutamol weaning schedule after discharge | AU | RCH "Acute asthma" | full text | **Not found** on the RCH page (see section 6.3 and "Not found") | - |

### 2.3 Croup (RCH "Croup (Laryngotracheobronchitis)", last updated "September 2024")

| Finding with a verbatim quote | Setting and year | Source | How read | What it means for the generator | Confidence |
|---|---|---|---|---|---|
| No admission section. Consult: "Severe airway obstruction present"; transfer: "Child requiring repeated doses of nebulised adrenaline"; "Further doses of nebulised adrenaline can be given until senior clinician available to provide airway support"; "A period of observation of 3 hours is required after nebulised adrenaline to ensure no recurrence of symptoms"; "Consider a longer period of observation than 3 hours for a child who:" (list not captured) | AU, 2024 | RCH "Croup" | full text | Admitted croup = a child who needed adrenaline or whose stridor at rest persists after steroid | High |
| Discharge: "Children can be discharged home once stridor free at rest"; "Minimum of 3 hours observation post nebulised adrenaline (if this has been required)"; advice to "seek medical attention if recurrence of stridor at rest despite having received oral steroids". The page does not address a repeat steroid dose | AU, 2024 | RCH "Croup" | full text | Short stay; discharge once stridor-free at rest | High |

### 2.4 Community acquired pneumonia (RCH "Community acquired pneumonia", last updated "October 2023"; flowchart viewed as an image)

| Finding with a verbatim quote | Setting and year | Source | How read | What it means for the generator | Confidence |
|---|---|---|---|---|---|
| Admission: "Admission to hospital is required for children who require supplemental O2, hydration support with NG or IV fluids" "or moderate to severe work of breathing" | AU, 2023 | RCH "Community acquired pneumonia" | full text | Admitted pneumonia = oxygen, fluids or work of breathing | High |
| Antibiotic, admitted, not severe (flowchart): "Amoxicillin 30 mg/kg (max 1 g) oral TDS OR Benzylpenicillin 60 mg/kg (max 1.2 g) IV 6 hourly if unable to tolerate oral intake or vomiting"; "Re-evaluate child at 24-48 hours"; then "Amoxicillin 30 mg/kg (max 1 g) oral TDS for total duration 3-5 days. Longer may be required for complicated pneumonia". Text: "For non-severe pneumonia, high dose oral amoxicillin is recommended, even for inpatient use"; "High dose oral amoxicillin is as effective as IV benzylpenicillin" | AU, 2023 | RCH "Community acquired pneumonia", flowchart | full text (image) | Most admitted children stay on oral amoxicillin; IV benzylpenicillin only if vomiting or not drinking; total 3-5 days. Note the flowchart's benzylpenicillin maximum is "1.2 g", the antimicrobial table's is "2.4 g" (next row) | High |
| RCH antimicrobial table, "Moderate (inpatient)": "Amoxicillin 30 mg/kg (1 g) oral tds"; duration "5 days"; "Consider Benzylpenicillin 60 mg/kg (max 2.4 g) IV 6 H if unable to tolerate oral intake or vomiting". "Severe (≥2 of: severe respiratory distress, severe hypoxaemia or cyanosis, marked tachycardia, altered mental state OR empyema ie requiring ICU care)": "3rd gen cephalosporin", "10 days minimum" | AU, 2026 | RCH "Antimicrobial guidelines" | full text (data extracted) | Inpatient total 5 days (table) versus 3-5 days (flowchart); the two RCH pages differ on the benzylpenicillin maximum (2.4 g versus 1.2 g) | High |
| Severe (flowchart): "Ceftriaxone 50 mg/kg (max 2 g) IV daily"; consider "Vancomycin if MRSA suspected" and "Azithromycin 10 mg/kg (max 500 mg) IV daily if pneumonia progressing despite antimicrobial therapy"; "Most children with severe pneumonia require ICU" | AU, 2023 | RCH "Community acquired pneumonia", flowchart | full text (image) | Out of scope (intensive care) | High |
| Discharge: "Consider discharge when" "Child is maintaining adequate oxygenation and oral intake"; "Follow-up CXR is not required for those who have uncomplicated pneumonia or small parapneumonic effusion"; "Follow-up CXR is recommended after 6 weeks for:" "complicated pneumonia", "recurrent pneumonia involving the same lobe", "if initial suspicion of a chest mass, anatomical abnormality or foreign body" | AU, 2023 | RCH "Community acquired pneumonia" | full text | No follow-up X-ray after uncomplicated pneumonia; 6 weeks only for complicated or recurrent | High |

### 2.5 Gastroenteritis with dehydration (RCH "Gastroenteritis", "August 2025"; "Dehydration", "April 2026"; "Nasogastric fluids", "April 2026")

| Finding with a verbatim quote | Setting and year | Source | How read | What it means for the generator | Confidence |
|---|---|---|---|---|---|
| "If oral rehydration fails with ongoing risk of dehydration, rapid or slow NG rehydration may be appropriate."; "Failure to tolerate NG should lead to IV rehydration if clinically dehydrated"; "IV rehydration may be preferred in older children if NG is not tolerated or is not appropriate" | AU, 2025 | RCH "Gastroenteritis" | full text | Admitted child: NG rehydration first, IV if NG fails or older child | High |
| Rapid NG: "Use ORS at 10-25 mL/kg/hr for 4 hours" (example "10 kg = 100-250 mL/hr"); not for "age under 6 months" among others (as summarised by the fetch tool). Slow NG: "replace 5% fluid deficit over the first 6 hours" (example "10 kg = 85 mL/hr for 0-6 hrs"), then maintenance (example "10 kg = 55 mL/hr" for 7-24 h). "ORS should be used for rehydration in all children over 1 month of age."; "Weight should be taken at the start of treatment and then at least daily." | AU, 2026 | RCH "Nasogastric fluids" | full text | Rapid NG over 4 hours, then a feeding trial: many admissions are under 24 hours (judgement, section 1) | High (the exclusion list wording was paraphrased by the fetch tool) |
| "All children requiring IV fluids should have serum electrolytes and glucose checked before commencing the infusion" "(typically when the IV is placed) and again within 24 hours if IV therapy is to continue" | AU, 2025 | RCH "Gastroenteritis" | full text | IV-treated child: electrolytes and glucose on the summary | High |
| Discharge: "Vomiting reduced and tolerating adequate oral fluids"; "Tolerating oral intake and nil/mild dehydration."; "Diarrhoea may persist". Dehydration page: "Consider a review within 48 hours for young infants." | AU, 2025-26 | RCH "Gastroenteritis"; "Dehydration" | full text | GP review within 48 hours for young infants only | High |
| The IV fluid type and rates (RCH "Intravenous fluids" page) | - | - | - | **Not found** (not read) | - |

### 2.6 Urinary tract infection (RCH "Urinary tract infection", last updated "October 2025"; RCH antimicrobial table)

| Finding with a verbatim quote | Setting and year | Source | How read | What it means for the generator | Confidence |
|---|---|---|---|---|---|
| "Any child who is seriously unwell and infants <3 months should be admitted for initial IV antibiotics."; "Febrile and unwell infants <4 weeks of age: FBE, blood culture, LP (and admit for IV antibiotics)" | AU, 2025 | RCH "Urinary tract infection" | full text | Every UTI under 3 months is admitted for IV antibiotics | High |
| "Recommended empiric IV antibiotics: gentamicin"; check levels "if continuing gentamicin beyond 48 hours"; "consider switching to 3rd generation cephalosporin if prolonged IV antis required". Table: "Gentamicin Birth - 1 month: 5 mg/kg IV daily < 10 years: 7.5 mg/kg (320 mg) IV daily ≥10 years: 6 mg/kg (560 mg) IV daily" | AU, 2025-26 | RCH "Urinary tract infection"; antimicrobial table | full text | IV gentamicin once daily, usually 48 hours or less | High |
| "Switch to oral antibiotics when clinically improved and/or tolerating oral". Pyelonephritis oral: "<12 months Cefalexin 25 mg/kg (max 1 g) oral qid"; "≥12 months Cefalexin 45 mg/kg (max 1.5 g) oral tds". Cystitis: "Cefalexin 20 mg/kg (max 750 mg) oral tds" | AU, 2025 | RCH "Urinary tract infection" | full text | Discharge antibiotic: cefalexin, by age | High |
| Duration, guideline page: "3-5 day course for children with cystitis"; "7–10 day course for children with pyelonephritis". Antimicrobial table, under 3 months or sick: "5–7 days for UTI 7–10 days for pyelonephritis." | AU, 2025-26 | as above | full text | Febrile UTI admitted: 7-10 days in total | High |
| Imaging: "Most children do not require an ultrasound for a first UTI."; "Ultrasound during the acute stage of illness is recommended for all children with atypical UTI"; also "infants <6 months of age with recurrent UTI" "or those who have not had antenatal monitoring to exclude renal tract abnormalities"; "A non-urgent renal ultrasound should be arranged for children who have recurrent UTIs". "Routine antibiotic prophylaxis is not generally recommended." "Specialist follow-up should be arranged for children with recurrent UTI or known renal anomalies". DMSA and MCUG not mentioned; GP follow-up not mentioned | AU, 2025 | RCH "Urinary tract infection" | full text | No routine renal ultrasound after a first typical UTI, at any age; ultrasound in hospital only if atypical (judgement: a few per cent of admissions). Summary need not ask the GP for an ultrasound | High |
| Discharge: "Tolerating oral fluids and antibiotics" | AU, 2025 | RCH "Urinary tract infection" | full text | - | High |

### 2.7 Cellulitis (RCH "Cellulitis and other bacterial skin infections", last updated "August 2026")

| Finding with a verbatim quote | Setting and year | Source | How read | What it means for the generator | Confidence |
|---|---|---|---|---|---|
| IV for "Moderate cellulitis (eg ASSET score ≥4) or severe cellulitis."; mild cellulitis goes IV if "oral antibiotics not tolerated or no improvement after 48 hours." IV: "Cefazolin 50 mg/kg (max 2 g) IV 8 hourly" or "Ceftriaxone 50 mg/kg (max 2 g) IV daily (for hospital-in-the-home if available)"; "If rapidly progressive or suspected SSSS, consider adding IV clindamycin 10 mg/kg (max 600 mg) IV 6 hourly" | AU, 2026 | RCH "Cellulitis" | full text | Admitted cellulitis: IV cefazolin on the ward, or daily ceftriaxone through Hospital in the Home | High |
| "When improving, switch to oral antibiotics as per mild cellulitis"; features "do not usually improve significantly within 24 hours of treatment"; "Consider waiting 48 hours to change management". Oral "Cefalexin 20 mg/kg (max 750 mg) oral tds"; duration "5-10 days" (mild and moderate/severe alike). Discharge: "Able to tolerate oral antibiotics with improvement of symptoms" | AU, 2026 | RCH "Cellulitis" | full text | Usual IV 24-48 h then cefalexin to 5-10 days in total. The page's waterborne row prints "Cefalexin 20 mg/kg (max 750 g) oral tds": "750 g" is an evident misprint for 750 mg | High |
| Marking the border of the redness | - | RCH "Cellulitis" | full text | **Not found** on the page | - |

### 2.8 Febrile seizure (RCH "Febrile seizure", last updated "February 2026")

| Finding with a verbatim quote | Setting and year | Source | How read | What it means for the generator | Confidence |
|---|---|---|---|---|---|
| No admission criteria. Consult: "Complex febrile seizure" or "Concern for serious bacterial infection as cause of febrile seizure"; transfer: "Prolonged febrile seizure"; red flags include "prolonged postictal altered consciousness (>1 Hour)" | AU, 2026 | RCH "Febrile seizure" | full text | Admission for a febrile seizure is a judgement (complex seizure, slow recovery, focus unclear, parental anxiety, first seizure late at night) | High |
| "A simple febrile seizure does not require additional investigations beyond any required for investigation of the fever"; "Additional blood tests and neuroimaging are low yield"; complex: "Exclude provoked seizure: BGL, serum electrolytes", "Exclude seizure mimicker: ECG" | AU, 2026 | RCH "Febrile seizure" | full text | Simple seizure: no bloods; complex: glucose, electrolytes, ECG | High |
| Discharge: "Returned to normal neurological state following simple febrile seizure"; "Underlying illness has been assessed and managed appropriately"; education including "Seizure first aid" and a "Febrile seizure handout"; "If seizure >5 minutes, consider providing emergency medication management plan and parent midazolam training". Recurrence: "50% risk of recurrence in 1-year-old child"; "30% risk of recurrence in 2-year-old child". "Arrange follow-up if required for the underlying illness"; "Consider outpatient paediatric follow-up" for "Prolonged febrile seizure", "Family history of epilepsy", "Recurrent complex febrile seizures". GP not mentioned | AU, 2026 | RCH "Febrile seizure" | full text | Summary gives recurrence figures by age, seizure first aid; paediatric clinic only for the risk factors | High |

### 2.9 Fever without a source, 29 days to 3 months (RCH "Febrile child", last updated "October 2026")

ED work-up and the flowchart are in ED notes, section 6.1.

| Finding with a verbatim quote | Setting and year | Source | How read | What it means for the generator | Confidence |
|---|---|---|---|---|---|
| Infants under 3 months "may be discharged after observation if a source is identified, they remain clinically well,"; 29 days to 3 months: "well-appearing, investigations normal, reviewed by senior clinician, follow-up has been arranged within 24-48 hours with local GP, paediatric acute review, or virtual care clinic". "Studies in infants under 90 days have found that over 96% of blood cultures are positive within 36 hours" | AU, 2026 | RCH "Febrile child" | full text | Admitted infant 29-89 days: observed until cultures are negative at 24-36 hours (see section 3 for FeBRILe3), discharged with GP review in 24-48 hours | High |
| RCH antimicrobial table, "SEPSIS (UNDER 2 MONTHS OF AGE)", community-acquired: "Benzylpenicillin 60 mg/kg IV 12H (week 1 of life) 6H (week 2–4 of life) 4H ( > week 4 of life) and 3rd gen cephalosporin"; "Duration depends on culture results". Footnote 4: "Cefotaxime: 50 mg/kg (2 g) IV 12H (week 1 of life), 6-8H (week 2-4 of life), 6H (>week 4 of life)"; "Ceftriaxone: standard dose 50 mg/kg (2 g) IV daily"; "Where possible, ceftriaxone should be avoided in neonates < 41 weeks gestation, particularly if jaundiced or receiving calcium containing solutions, including TPN" | AU, 2026 | RCH "Antimicrobial guidelines" | full text (data extracted) | Empiric IV antibiotics for a febrile infant under 2 months: benzylpenicillin plus cefotaxime (ceftriaxone after the neonatal period) | High |
| "SEPSIS (OVER 2 MONTHS OF AGE)": "Sepsis with unknown CSF Meningitis not excluded": "3rd gen cephalosporin (high dose)", "Duration depends on culture results"; "Sepsis with normal CSF Meningitis excluded: clinically (and LP therefore not performed) or normal CSF": "Cefazolin 50 mg/kg (2 g) IV 8H and Gentamicin" (doses by age as in 2.6) | AU, 2026 | RCH "Antimicrobial guidelines" | full text (data extracted) | An infant of 61-89 days started on empiric antibiotics: ceftriaxone if no LP or abnormal CSF, cefazolin and gentamicin if CSF normal | High |

## 3. Fever in an infant of 28 days or under

| Finding with a verbatim quote | Setting and year | Source | How read | What it means for the generator | Confidence |
|---|---|---|---|---|---|
| 0-21 days: "Febrile neonates ≤21 days (corrected age): require a full septic work-up (FBE, CRP, blood, urine and CSF cultures ± CXR)" "and empiric IV antibiotics, regardless of clinical appearance or initial blood results"; urine "by suprapubic aspirate (SPA)"; "If the infant is clinically unwell or investigations are delayed, start antibiotics and aciclovir immediately." 22-28 days: "Febrile infants 22–28 days (corrected age): are slightly lower risk." "If well-appearing with low-risk inflammatory markers, they still require admission," "but lumbar puncture and empiric antibiotics may be deferred". (The flowchart thresholds for 22-28 days are quoted in ED notes, section 6.1.) | AU, 2026 | RCH "Febrile child", last updated "October 2026" | full text | 0-21 days: blood, urine (SPA), CSF, IV antibiotics in every infant. 22-28 days: bloods and urine; LP and antibiotics only if markers are raised or the infant is unwell | High |
| "Infants ≤28 days: All infants are admitted. For infants who were well appearing at presentation, consider discharge when the blood culture is negative at 36 hours. Studies in infants under 90 days have found that over 96% of blood cultures are positive within 36 hours" | AU, 2026 | RCH "Febrile child" | full text | Antibiotics stop and a well infant goes home at about 36 hours if cultures are negative: RCH uses 36, not 48, hours | High |
| Empiric antibiotics (RCH antimicrobial table, "SEPSIS (UNDER 2 MONTHS OF AGE)", community-acquired): "Benzylpenicillin 60 mg/kg IV 12H (week 1 of life) 6H (week 2–4 of life) 4H ( > week 4 of life) and 3rd gen cephalosporin"; cefotaxime "50 mg/kg (2 g) IV 12H (week 1 of life), 6-8H (week 2-4 of life), 6H (>week 4 of life)"; "Also consider disseminated HSV infection, particularly under 2 weeks of age". Meningitis under 2 months: same drugs with "3rd gen cephalosporin (high dose)"; "Gram-negative 3 weeks", "GBS/Listeria 2–3 weeks" | AU, 2026 | RCH "Antimicrobial guidelines", last updated "October 2026" | full text (data extracted) | An infant of 8-28 days: benzylpenicillin 60 mg/kg IV 6-hourly plus cefotaxime 50 mg/kg IV 6-8-hourly; aciclovir if HSV is possible. The febrile child page itself names no drugs and refers to "local antimicrobial susceptibility patterns" | High |
| RCH neonatal (NICU) guideline, late-onset sepsis "(>48 hours), meningitis not suspected or CSF normal": cefazolin and gentamicin; "Cease antibiotics after 36 hours if no growth on cultures." Directed therapy (fetch tool's reading of a table layout): GBS bacteraemia benzylpenicillin "7 days"; E. coli bacteraemia 3rd gen cephalosporin "10 days"; UTI "3 days IV, then 4 days oral"; bacteraemic UTI "7 days IV, then 3 days oral". Doses not printed | AU, January 2025 | RCH "Neonatal antimicrobial guidelines", https://www.rch.org.au/clinicalguide/guideline_index/Neonatal_antimicrobial_guidelines/ | full text | Durations for an infant with a proven infection: UTI about 7 days in total (3 IV), bacteraemia 7-10 days IV. This page is for neonatal intensive care, so it is a guide only for infants admitted from home | Medium |
| UTI page: "Febrile and unwell infants <4 weeks of age: FBE, blood culture, LP (and admit for IV antibiotics)"; gentamicin "Birth - 1 month: 5 mg/kg IV daily"; under 3 months or sick "5–7 days for UTI" | AU, 2025-26 | RCH "Urinary tract infection"; antimicrobial table | full text | Neonate with UTI: IV gentamicin then cefalexin to 5-7 days (pyelonephritis 7-10) | High |
| FeBRILe3, infants under 3 months admitted with fever without source, two Perth hospitals: "SBI was diagnosed in 159 infants (32%), including urinary tract infection (n = 140), bacteraemia (n = 18) and bacterial meningitis (n = 9)"; "median age 34 days"; "Seventy-one infants met low-risk criteria (14%)"; "Viruses were detected in 174 out of 406 tested infants (43%)" | WA, Aug 2019 to Dec 2021, 500 admitted infants | Mace AO, Ramsay J, Totterdell J, et al. "FeBRILe3: Risk-Stratification and Diagnosis of Serious Bacterial Infections in Febrile Infants Less Than 3 Months Old". J Paediatr Child Health 2025;61(6):894-904. doi:10.1111/jpc.70041. PMID 40151942 | abstract | Among ADMITTED febrile infants under 3 months: UTI 0.28, bacteraemia 0.036, meningitis 0.018 (derived: 140/500, 18/500, 9/500); no SBI 0.68. Not split at 28 days | High (Australian), but admitted infants only |
| Same cohort: "Discharge occurred before 48 hours for 192 infants (38%), including 52% deemed low-risk"; "20 readmissions were identified (4 per 100 infants" | WA, 2019-21 | Mace AO, Totterdell J, Martin AC, et al. "FeBRILe3: Safety Evaluation of Febrile Infant Guidelines Through Prospective Bayesian Monitoring". Hosp Pediatr 2023;13(9):865-75. doi:10.1542/hpeds.2023-007160. PMID 37609781 | abstract | Stay of a febrile infant under 3 months: 0.38 home before 48 hours; 0.62 at 48 hours or more (many with UTI) | High |
| Caregiver survey (298 of 500): "Fifty-one infants (17%) were discharged before 36 hours"; "Sixty-eight infants (23%) were discharged between 36 hours and less than 48 hours"; caregivers of low-risk infants sent home before 36 hours "missed fewer workdays (median 1.5 vs 2.5 days" | WA, 2019-21 | Mace AO, Ramsay J, Barnett J, et al. "FeBRILe3: Caregiver Satisfaction With Early Discharge of Febrile Infants Under 3 Months Old". Hosp Pediatr 2026;16(6):e429-37. doi:10.1542/hpeds.2025-008971. PMID 42156018 | abstract | Stay distribution: under 36 h 0.17; 36 to under 48 h 0.23; 48 h or more 0.60 (survey responders) | Medium |
| FIDO (UK and Ireland), infants 90 days or younger with fever 38 °C or more: "434 (23.8%) were aged 28 days or younger"; "IBI rates in febrile infants aged 28 days or younger, 29 to 60 days, and 61 to 90 days were 6.7%, 2.8%, and 2.7% respectively"; overall "62 (3.4%) with bacteremia and 9 (0.5%) with bacterial meningitis"; "The IBI rate decreased per week of age from 8.8% (1-7 days) to 3.8% (83-90 days)" | UK and Ireland EDs, July 2022 to August 2023, 1,821 infants | Umana E, Waterfield T, et al. "Prevalence of Invasive Bacterial Infection Among Febrile Infants Aged 61 to 90 Days". JAMA Netw Open 2025. doi:10.1001/jamanetworkopen.2025.7710. PMC12038498 | full text (Europe PMC XML) | Invasive bacterial infection (bacteraemia or meningitis) at 28 days or under: 0.067; at 29-60 days 0.028; at 61-90 days 0.027. UK, not Australian | Medium |
| Usual stay of a febrile neonate (28 days or under) in Australia | - | - | - | **Not found** as a figure. **Suggested, judgement:** no infection found: 36-48 hours (RCH 36-hour rule; FeBRILe3 0.40 home before 48 hours across all under 3 months); UTI: 3-4 days (IV gentamicin 48-72 h, then oral, per the neonatal and UTI pages); bacteraemia 7-10 days; meningitis 14-21 days | Low |
| **Suggested, judgement** for the infant of 28 days or under, from the rows above: no bacterial infection 0.75; UTI without bacteraemia 0.17; bacteraemia (with or without UTI) 0.06; meningitis 0.02. Reasoning: FeBRILe3's 32% SBI is for admitted infants under 3 months, most of them older than 28 days; FIDO puts invasive infection at 6.7% at 28 days or under, about 2.4 times the older infants' rate. UTI is the commonest SBI in both | - | - | derived | Judgement for the maintainer | Low |

## 4. The infant whose pneumonia is not settling on oral amoxicillin

| Finding with a verbatim quote | Setting and year | Source | How read | What it means for the generator | Confidence |
|---|---|---|---|---|---|
| Flowchart, admitted, not severe: "Has there been clinical improvement?" No: "Consider changing treatment +/- CXR if deteriorating"; "If deteriorating despite oral amoxicillin, consider changing to IV antibiotics (benzylpenicillin) or broadening IV antibiotics if severe pneumonia". IV dose: "Benzylpenicillin 60 mg/kg (max 1.2 g) IV 6 hourly" (antimicrobial table: "max 2.4 g") | AU, 2023 | RCH "Community acquired pneumonia", flowchart | full text (image) | Ward: IV benzylpenicillin 60 mg/kg 6-hourly; chest X-ray if not done or deteriorating | High |
| Text: "Recommended when severe or complicated pneumonia is suspected" (chest X-ray); "Consider repeating if the child deteriorates at any time or fails to clinically improve after 48-72 hours"; "Consider consultation with local paediatric team when" "Outpatient therapy fails"; atypical cover "may be considered in severe pneumonia not responding to treatment"; "Absent breath sounds and a dull percussion note suggest a pleural effusion" | AU, 2023 | RCH "Community acquired pneumonia" | full text | GP's infant who has not improved after 48-72 h of amoxicillin: chest X-ray in hospital; look for effusion | High |
| Step-down and total: "Amoxicillin 30 mg/kg (max 1 g) oral TDS for total duration 3-5 days. Longer may be required for complicated pneumonia"; inpatient table "5 days" | AU, 2023-26 | RCH flowchart; antimicrobial table | full text | After IV benzylpenicillin, oral amoxicillin to complete the course. The RCH total (3-5 days) is counted from the start; for an infant already on 2-3 days of amoxicillin at home the ward course is a judgement (below) | High |
| Follow-up X-ray: "Follow-up CXR is not required for those who have uncomplicated pneumonia or small parapneumonic effusion"; "Follow-up CXR is recommended after 6 weeks for:" "complicated pneumonia", "recurrent pneumonia involving the same lobe", "if initial suspicion of a chest mass, anatomical abnormality or foreign body" | AU, 2023 | RCH "Community acquired pneumonia" | full text | The summary asks the GP for no repeat X-ray unless complicated | High |
| Infants under 12 months specifically: the page gives none, except "For infants <1 month of age see Recognition of the seriously unwell neonate and young infant and Sepsis guidelines" | AU, 2023 | RCH "Community acquired pneumonia" | full text | No separate infant pathway at RCH | High |
| Bloods (FBE, CRP, blood culture) when oral treatment fails; management of an effusion or empyema; stay; the follow-up interval asked of the GP | - | - | - | **Not found** (the RCH effusion guideline was not read). **Suggested, judgement:** FBE, CRP and blood culture on admission; IV benzylpenicillin 24-48 hours until afebrile and feeding, then oral amoxicillin 30 mg/kg three times daily to 7 days in total counting the home doses (the RCH 3-5 days assumes response; a failure of first-line treatment is commonly given longer); stay 2-3 days; GP review in 2-3 days after discharge; no follow-up X-ray unless an effusion was found. A small effusion (0.05 of these infants) adds a day; an empyema is transferred and out of scope | Low |

## 5. Admission share by single diagnosis

The broad-category shares (Crilly et al. 2024: respiratory 47.2%, gastrointestinal 27.0%, infectious 15.6% admitted)
are in ED notes, sections 2 and 3.2. Single diagnoses found:

| Finding with a verbatim quote | Setting and year | Source | How read | What it means for the generator | Confidence |
|---|---|---|---|---|---|
| Asthma or wheeze, 1 to 17 years, ED disposition: "Home 5028 (35.8)"; "ED observation/short stay unit 5234 (37.3)"; "Admission to ward 3471 (24.7)"; "Admission to ICU in same hospital 160 (1.1)"; "Interhospital transfer 78 (0.6)"; "Left before treatment completed 51 (0.4)". Eight of the 18 hospitals "had pediatric-only EDs" | AU and NZ, 2015-16, 14,029 children | Craig et al. 2022 (section 1), Table 1 | full text | Asthma: ward or ICU or transfer 0.26; short-stay unit 0.37; home from the ED 0.36. If the short-stay unit counts as going home (as the generator's ED summaries do), asthma home is 0.73 | High |
| Croup, moderate or severe (stridor at rest), after the pathway: "hospital admission (52.9% compared with 18.0%)" | Westmead, 2002 | Chin et al. 2002 (section 1) | abstract | Admission among moderate or severe croup 0.18; among all croup (most mild) lower still | Medium |
| Croup with two adrenaline doses: 112 of 5,045 presentations; "half were discharged home and half admitted" | Australian children's ED, 2011-16 | Elder and Rao 2019 (section 1) | abstract | At least 0.011 of croup presentations admitted after two doses (derived 56/5,045); total croup admission not given | High |
| Gastroenteritis, moderate dehydration: admission "29 of 52 (55.8%)" with a rapid rehydration pathway | Westmead, 2003 | Phin et al. 2003 (section 1) | abstract | About half of moderately dehydrated children are admitted; the share of all gastroenteritis is lower | Medium |
| Gastroenteritis, rapid NG in the ED: "Discharge from the ED after RNR failed for 27 patients (22.7%)" | RCH and one other, 2011 | Powell et al. 2011 (section 1) | abstract | - | High |
| UTI under 3 months: "infants <3 months should be admitted for initial IV antibiotics" | AU, 2025 | RCH "Urinary tract infection" | full text | UTI under 3 months: admitted 1.0 | High |
| Fever, 28 days or under: "All infants are admitted." | AU, 2026 | RCH "Febrile child" | full text | Admitted 1.0 (already in ED notes, section 6.1) | High |
| Paediatric short-stay unit study: "Patients discharged from ED with a length of stay exceeding 4 h and those admitted non‐surgically for less than 2 nights were deemed PEMU suitable"; Table 1 gives an "Admission" figure for bronchiolitis "115.9", croup "7.3", asthma "40.4", seizure "23.6", gastroenteritis "30.4" per cent, defined as "“Inpatient Ward Admission” presentations/“PEMU suitable” presentations" | Canberra Hospital (mixed ED), May to August 2022, 8,340 child presentations | Bolic MS, Lew J, Richardson DB. "Scoping a paediatric emergency medicine unit". Emerg Med Australas 2025;37(2):e70033. doi:10.1111/1742-6723.70033. PMC11920930 | full text (Europe PMC XML) | Not usable as admission shares (the denominator is the short-stay-suitable group, so bronchiolitis exceeds 100%). It does show the ranking: bronchiolitis admits most, croup least | Low |
| Admission share for bronchiolitis, pneumonia, UTI over 3 months, cellulitis, febrile seizure and fever at 29-89 days among all ED presentations of that diagnosis | - | - | - | **Not found** | - |

**Suggested, judgement** (share of ED presentations of each diagnosis admitted to a ward, mixed and children's EDs
together; for the maintainer to confirm, compared with ed.toml's `home`):

| Presentation | Admitted (judgement) | ed.toml `home` (admitted = 1 - home) | Basis |
|---|---|---|---|
| Bronchiolitis | 0.40 (under 10 weeks 0.6) | 0.528 (0.47) | RCH admits under 10 weeks and preterm even when mild; Bolic ranks it highest; Crilly respiratory 47% |
| Acute asthma | 0.25 | 0.528 (0.47) | Craig 2022 ward plus ICU plus transfer 0.26 |
| Croup | 0.08 | 0.528 (0.47) | Chin 2002 0.18 of moderate or severe croup; most croup is mild |
| Pneumonia | 0.35 | 0.528 (0.47) | Admission if oxygen, fluids or work of breathing (RCH); no figure found |
| Gastroenteritis | 0.15 | 0.730 (0.27) | Phin 2003 0.56 of moderate dehydration; Crilly GI 27% includes other GI conditions |
| UTI, 3 months and over | 0.15 | 0.844 (0.16) | Infectious 15.6% (Crilly) |
| Cellulitis | 0.15 | 0.844 (0.16) | Moderate cellulitis goes IV; Hospital in the Home at some children's hospitals |
| Febrile seizure | 0.30 | 0.844 (0.16) | Bolic: seizures 23.6 on its measure; first seizures are often observed overnight (judgement) |
| Fever without source, 29-89 days | 0.5 | 0.5 (0.5) | RCH "Consider admission"; unchanged |

## 6. The admitted child's discharge summary

### 6.1 National content and layout standard (ACSQHC 2025)

Source: Australian Commission on Safety and Quality in Health Care. "National guidelines for presentation of electronic
discharge summaries". Sydney: ACSQHC; September 2025. ISBN 978-1-923353-22-0.
https://www.safetyandquality.gov.au/sites/default/files/resources/attachments/national-guidelines-for-presentation-of-electronic-discharge-summaries.pdf.
Full text (PDF downloaded, text extracted), read 2026-12-08. It replaces the 2017 "National Guidelines for On-Screen
Presentation of Discharge Summaries" (read as a search summary: "The Guidelines were first published in 2017 as the
National Guidelines for On-Screen Presentation of Discharge Summaries"). Figure 1 (the order of sections) is an image
that did not extract; the order below is the order of the sections in the text.

| Finding with a verbatim quote | What it means for the generator | Confidence |
|---|---|---|
| Sections in the order the text gives them: Header; Patient details; Author; Presentation details; Problems and diagnoses; Recommendations; Procedures; Clinical Summary; Allergies and adverse reactions; Medicines on discharge (with ceased medicines: "If no medicines have been ceased during the admission, include a statement to indicate this."); Alerts; Follow-up appointments; Information provided to the patient; Recipients; Selected investigation results (last: "Include selected investigations and associated results at the end of the discharge summary.") | The ward summary's section list and order | High |
| Presentation details: "Presentation date", "Discharge date", "Length of stay (at hospital)", "Ward/unit (the location from which the patient was discharged)", "Episode type (for example, emergency, medical, surgical, mental health)", "Senior clinician (the healthcare professional responsible for the patient's care at the time of discharge)", "Discharge destination." | Header table of the ward summary | High |
| Problems and diagnoses "in a table format": "Reason for presentation", "Principal diagnosis", "Secondary diagnoses", "Complications", "Past medical history" | - | High |
| Recommendations: "should be prominently visible to the receiving clinician and located near the top of the EDS"; "Display this in a table format and include the following information: Recommendation (and approximate timeframe for action if relevant)", "Name of the person to whom the recommendation is directed". Example rows end "For action by" "GP" or a named hospital doctor, e.g. "Pathology test results pending (liver function tests) – hospital team to follow up with patient." | The GP's actions go in a table near the top, each with a timeframe and "For action by: GP" or the hospital team | High |
| Clinical summary: "a curated and concise overview of the clinical problems, their treatment and their outcomes. Avoid 'copy and paste' of information from the progress notes"; "Formatting with bullet points, short sentences, and bold text to highlight key issues is preferred over paragraphs of text in a narrative form." | Hospital course as short bullets | High |
| Medicines on discharge "in a table format", minimum: "Medicine details (name, form strength, route of administration)", "Directions (dose amount, frequency and intended duration)", "Indication", "Status (for example, changed dose or directions, new, unchanged)", "Additional information." | Discharge medicine table with status "new" for the antibiotic or prednisolone | High |
| Follow-up appointments "in a table": "Include the date and time of the appointment if it has already been booked, or the recommended timing.", "Indicate the booking status.", "Name the healthcare provider", "State the location", contact details | - | High |
| Author: "the author details should correspond to the clinician with delegated authority to finalise and attest (or electronically signs) the EDS prior to transmission"; include "Author's name" and "Designation or job title" | Who writes it: the guideline names a role, not a grade. **Suggested, judgement:** a resident or registrar of the admitting paediatric team, with the consultant named as senior clinician | High for the quote; judgement for the grade |
| Pending results: "Indicate where an important result is still pending at the time of discharge. This should be reiterated in the 'Recommendations' section" | Culture results pending at discharge (urine, blood) appear twice | High |
| "The EDS alone is not a sufficient form of clinical handover"; "For clinical issues that require timely follow up, or for patients with complex problems, the EDS should be supplemented with another form of direct communication with the responsible primary care provider should be made (for example, a phone call)." | - | High |
| Timing: the guideline sets no deadline ("timely"). NSW GL2022_005: admitted summaries "within 48 hours of discharge" (ED notes, section 7) | Summary reaches the GP within 2 days | High |

### 6.2 What the summary asks of the GP, by condition (each guideline's own words)

| Condition | Guideline wording | Source (read 2026-12-08, full text) | Confidence |
|---|---|---|---|
| Acute asthma | Recheck "within 3 days with the child's usual GP" (the verb paraphrased by the fetch tool); "Comprehensive assessment in 2–4 weeks to reassess risk factors and review the treatment regimen"; "prednisone/prednisolone 1 mg/kg (maximum 50 mg) orally each morning for 3 days"; "Dispense only one course"; "instruct parents to administer salbutamol only as needed"; "'Weaning plans' are not recommended."; "Write an interim asthma action plan at discharge"; "At discharge, ensure that the child has appropriate asthma treatment that includes an adequate maintenance dose of ICS"; medium-dose ICS "with review scheduled for 2–3 months later" | National Asthma Council Australia, Australian Asthma Handbook, "Managing acute asthma in children 6–11 years in the ED", https://www.asthmahandbook.org.au/acute-asthma/children-6-11-years/managing-acute-asthma-in-children-6-11-years-in-ed (no version date on the page; footer "2026, NAC") | High |
| Acute asthma (RCH) | "Follow-up organised with long term care provider (GP, community asthma program or specialist)"; "Consider prednisolone 1 mg/kg daily for next 2 days"; Asthma Action Plan | RCH "Acute asthma" | High |
| Bronchiolitis | "Arrange local follow‐up where appropriate."; "Parents and/or caregivers are educated and provided with written information on possible deterioration and when to return for healthcare review." The guideline "does not include recommendations for bronchiolitis management in primary care or telehealth, or guidance for long‐term follow‐up of infants after discharge" | Australasian Bronchiolitis Guideline: 2025 Update. J Paediatr Child Health 2025. doi:10.1111/jpc.70144. PMID 40685806. PMC12397848 (full text, Europe PMC XML), recommendation 7 | High |
| Croup | Seek attention "if recurrence of stridor at rest despite having received oral steroids" | RCH "Croup" | High |
| Pneumonia | Outpatients: "medical review in 24–48 hrs"; follow-up X-ray only for complicated, recurrent same-lobe, or suspected mass or foreign body, "after 6 weeks" | RCH "Community acquired pneumonia" | High |
| Gastroenteritis | "Consider a review within 48 hours for young infants."; "Diarrhoea may persist" | RCH "Dehydration"; "Gastroenteritis" | High |
| UTI | Duration "7–10 day course for children with pyelonephritis"; "Most children do not require an ultrasound for a first UTI."; "A non-urgent renal ultrasound should be arranged for children who have recurrent UTIs"; "Specialist follow-up should be arranged for children with recurrent UTI or known renal anomalies"; GP not mentioned | RCH "Urinary tract infection" | High |
| Cellulitis | Cefalexin to "5-10 days"; consult if "No improvement or deterioration after 24-48 hours of therapy" | RCH "Cellulitis" | High |
| Febrile seizure | "Arrange follow-up if required for the underlying illness"; "Consider outpatient paediatric follow-up" for prolonged seizure, family history of epilepsy, recurrent complex seizures; recurrence "50%" at 1 year, "30%" at 2 years | RCH "Febrile seizure" | High |
| Fever, infant under 3 months | "follow-up has been arranged within 24-48 hours with local GP, paediatric acute review, or virtual care clinic" (29 days to 3 months) | RCH "Febrile child" | High |

**Suggested, judgement:** every ward summary has a Recommendations table; most rows are "For action by: GP". Typical
rows: asthma, GP review within 3 days and an asthma review in 2-4 weeks, preventer started; bronchiolitis, GP review
in 1-2 days only for infants under 8 weeks or discharged on the first day of feeding recovery (0.3), otherwise "return
if worse"; croup, none; pneumonia, GP review in 2-3 days, no X-ray; gastroenteritis, review in 48 hours for infants
under 12 months only; UTI, GP to see the final sensitivities and confirm the antibiotic, no ultrasound unless atypical;
cellulitis, GP review at 48 hours to confirm improvement on oral cefalexin; febrile seizure, none beyond the illness;
febrile infant, GP review in 24-48 hours and culture results to follow.

## 7. Where these findings differ from ed.toml

- `home` 0.528 for croup, asthma, bronchiolitis and pneumonia comes from Crilly's whole respiratory category (47.2%
  admitted). Single diagnoses differ widely: asthma ward, ICU or transfer 0.26 across 18 ANZ EDs (Craig 2022; 0.37
  more went to a short-stay unit), croup 0.18 of moderate or severe cases (Chin 2002). Croup and asthma `home` look
  too low; bronchiolitis may be about right.
- Asthma `follow_up` "Please review within a week" (ED notes, section 6.6, judgement): the Australian Asthma Handbook
  says to recheck "within 3 days with the child's usual GP", then a "Comprehensive assessment in 2–4 weeks". It also
  says prednisolone "for 3 days" (ed.toml: the ED dose plus 2 days, the same 3 days) and "'Weaning plans' are not
  recommended".
- UTI `continues.cefalexin` 20 mg/kg three times daily for 5 days with `febrile` 0.5: RCH gives that dose for cystitis
  ("3-5 day course"); for pyelonephritis (a febrile UTI) "≥12 months Cefalexin 45 mg/kg (max 1.5 g) oral tds",
  "<12 months Cefalexin 25 mg/kg (max 1 g) oral qid", for "7–10" days. A febrile child sent home with a UTI would get
  the higher dose and longer course.
- Pneumonia `continues.amoxicillin` 5 days: RCH flowchart says "3-5 days" for the child not admitted; the RCH table
  says "3-5 days" mild (outpatient) and "5 days" moderate (inpatient). Consistent.
- Bronchiolitis comment "GP review in 24 to 48 hours for half": neither RCH nor the 2025 Australasian guideline asks
  for routine GP review ("Arrange local follow‐up where appropriate"); a judgement, not contradicted.

## Not found

- National length of stay and same-day share by single diagnosis and age (AIHW principal diagnosis and AR-DRG data
  cubes are now Tableau dashboards; no workbook was found to download, and the dashboards were not opened in a
  browser). McMullan et al. 2022 has per-infection lengths of stay in its full text, which was not read.
- Ward length of stay for admitted asthma, croup, pneumonia, gastroenteritis, UTI, cellulitis and febrile seizure in
  Australia as single figures (section 1 gives judgements).
- Admission share among all ED presentations for bronchiolitis, croup, pneumonia, gastroenteritis, UTI over 3 months,
  cellulitis, febrile seizure and fever at 29-89 days (asthma only, from PREDICT; section 5 gives judgements).
- The share of serious bacterial infection, UTI, bacteraemia and meningitis at 28 days or under in an Australian
  cohort (FeBRILe3 gives under 3 months; the 28-day split comes from the UK FIDO study).
- The usual stay of a febrile neonate in Australia.
- RCH "Intravenous fluids" (rates and fluid for IV rehydration), the RCH effusion and empyema guideline, and the RCH
  "Recognition of the seriously unwell neonate" page: not read.
- What the ward does for an infant whose pneumonia is not settling on oral amoxicillin beyond the RCH flowchart (bloods,
  total days counting home doses, GP follow-up interval).
- A salbutamol weaning schedule after discharge: the Australian Asthma Handbook says "'Weaning plans' are not
  recommended"; RCH gives none. A Sydney ED audit reportedly gave weaning plans to 73% (Toufaili and Sarukkali 2026,
  J Paediatr Child Health, doi:10.1111/jpc.70446, read as a search summary only).
- Croup: a second steroid dose on the ward (RCH silent).
- Australian Digital Health Agency discharge summary section list: not read (the ACSQHC 2025 guideline aligns with
  "the Australian Core Data for Interoperability (AUCDI)" and the ADHA core information components; its own section
  list is in 6.1).
- Who writes the ward summary (grade of doctor): not stated in the guideline.
- Sydney Children's Hospitals Network and Children's Health Queensland guidelines: not read (RCH covered every
  condition).
