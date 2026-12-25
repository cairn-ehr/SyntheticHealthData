# Synthetic health records without real patients: why we built an Australian generator, and how it works

23 December 2026 · Horst Herb · Draft for discussion

## Summary

SyntheticHealthData is an open-source generator of synthetic Australian general-practice records, built so that clinical software can be tested on realistic records that belong to no one.

- **Why.** Software that reads results, reports and letters is safety-critical, yet real records cannot be shared for testing. Existing synthetic data carries United States medicine or licences that bar reuse, and language models asked to write records invent facts.
- **What we did.** We simulate each patient from published Australian statistics, then render every result, report and letter from that one record. No real patient's record is used at any step.
- **What it produces.** Adults with sixteen common chronic conditions, medicines as prescribed in 2025, several years of pathology, imaging reports, specialist letters and discharge summaries. Type 2 diabetes and chronic kidney disease can be found during the history, with the visits and tests of a new diagnosis. Children with households, growth, immunisations, acute illnesses and hospital correspondence. Output is HL7 v2.4 in the Australian profile, JSON and a single database file.
- **A remote community, on request.** One option makes the cohort the clinic of a remote Aboriginal and Torres Strait Islander community. It takes the community’s Census population, the published rates of diabetes, high blood pressure and kidney disease for its Aboriginal and Torres Strait Islander adults, and children’s skin sores and post-streptococcal glomerulonephritis.
- **How we checked it.** The cohort reproduces published Australian figures for diabetes control, blood pressure control, childhood immunisation coverage and childhood overweight to within about five percentage points. An earlier miss on LDL cholesterol in diabetes was traced to a misread survey table and corrected.
- **Limits.** This is test data, not epidemiology and not clinical guidance. One clinician has reviewed its examples; no blinded evaluation against real records has been done. The remote option does not yet show how a remote clinic works, and no Aboriginal or Torres Strait Islander organisation has reviewed it.
- **Availability.** The code is free under the AGPL-3.0 licence. A 300-patient cohort takes a few seconds to generate.

## Why clinical software needs records that belong to no one

Clinical software should be tested on records that look real before it touches a real patient, and real records are the one thing its developers cannot freely have.

The stakes are familiar to any clinician who signs off results. A systematic review found that 6.8% to 62% of laboratory results and 1.0% to 35.7% of radiology results in ambulatory care were not followed up, with missed cancer diagnoses among the consequences; every included study was from the United States \[1\]. In 23 primary care practices there, patients were not told of 7.1% of abnormal results \[2\].

Software that sorts incoming reports by urgency, checks a new result against the medicines list, or summarises a discharge letter is meant to close those gaps. It can open new ones if it misreads a message, files it under the wrong patient, or misses a finding in the body of a report. Whether it does is an empirical question, and answering it takes test data with four properties:

- **It can be shared**: with a vendor, a university, a regulator or a conference audience.
- **The right answer is known**: what each document says is recorded as data, so a miss can be counted.
- **Hard cases come on demand**: the dangerous finding a GP sees once in a career appears often enough to test against.
- **It is the same every time**: a result can be reproduced and a fix confirmed.

Real records fail the first test, and de-identifying them does not fully rescue it. Free text and long histories are hard to strip of identity, access is slow to approve, and each data set stays inside the institution that holds it. Synthetic data made by training a statistical model on real records inherits the governance of its source, and a risk of re-identification remains \[3\].

We took the other route. Every record is built from published aggregate statistics, so there is no patient behind any of them and nothing to leak.

For health administrators the same properties serve procurement and commissioning. A known, shareable test set lets two products be compared on equal terms, and lets a site rehearse an interface before it goes live.

## What existing synthetic data could not do for Australia

Nothing we could download met the need: the medicine was American, the licence barred reuse, or the text was written by a model that made things up.

| Source | What it offers | Why it fell short |
| --- | --- | --- |
| Synthea, the leading open generator \[4\] | Simulated lifetimes in standard formats, free of privacy restrictions | Models United States care, codes medicines in a US vocabulary, and writes no report text |
| Australian data sets built with Synthea \[5\] | 100,000 patients with Queensland demographics | The clinical content stays American (see below) |
| Synthetic note collections, such as SynGP500 \[6\] | Realistic free text; SynGP500 holds 500 Australian GP notes | Non-commercial licences that cannot be combined with open-source software; single notes, not a patient's history |
| De-identified real collections | Real clinical language | Access by credential only, no redistribution, none Australian |
| Conformance examples from standards bodies | Valid messages and identifiers | Hand-written fixtures with no history and no narrative |
| Free text from a large language model | Fluent, varied prose | Invents facts and codes |

Three of these deserve a clinician's attention.

**The medicine is American.** In one published summary of an Australian Synthea cohort, 67% of patients with chronic kidney disease took lisinopril \[7\]. Lisinopril is outside the 50 most dispensed medicines on the Pharmaceutical Benefits Scheme (PBS), where perindopril ranks sixth. An Australian clinician sees the error at once, and software tuned on such data learns the wrong country.

**Outcomes are thin.** An independent validation of Synthea found it reliable for demographics and for services offered, and weak on what happens next. No synthetic patient had their blood pressure controlled after a diagnosis of hypertension, against about 70% of real patients \[8\].

**Language models invent.** Our own earlier note generator, which asked a model to write each note, produced "Lisinopril (PBS code: 73219)". The code is made up and in the wrong format.

The gap that mattered most was coherence between documents. Software that triages a potassium of 5.6 mmol/L needs to know the patient started spironolactone last week. Notes written one at a time cannot carry that; one shared patient record can.

## Design principles

Nine rules govern the generator, and each closes a failure we saw in existing data \[7\].

1. **One record, many documents.** Each patient has a single record of conditions, medicines, results and visits. Every report and letter is written from that record as it stood on the day, so documents cannot contradict each other.
2. **Australian sources and Australian norms.** Prevalence comes from the Australian Bureau of Statistics (ABS), drug choice from PBS dispensing, reference intervals from Australasian harmonisation. HbA1c is reported in both units, and well-controlled patients below 6.0% (42 mmol/mol) occur, as they do here.
3. **A stated year.** Treatment represents calendar year 2025. Older figures are carried forward to it by a stated method.
4. **Repeatable.** The same seed number gives the same cohort, byte for byte, on any computer. A larger cohort keeps every patient a smaller one had.
5. **No language model writes a fact.** A model may reword a finished document. A rewrite that changes a number or a name, or drops a medicine, allergy, problem or finding, is rejected.
6. **The generator does not mark its own homework.** It never says how urgent a report is. That label must come from clinicians working independently of it.
7. **Marked synthetic.** Every message and file says it is synthetic, in ways software can check before accepting it.
8. **Licences decide what ships.** Reference data that may not be redistributed is never bundled, and each data set carries the notices its sources require.
9. **Every clinical number is accounted for.** Each value names its source or admits it has none.

The last rule gives each of several hundred clinical parameters one of five labels:

| Label | Meaning | Example |
| --- | --- | --- |
| Cited | Read from a named publication or data set | Hypertension by age and sex, from the ABS National Health Survey 2022 |
| Derived | Computed from cited figures by a stated method | SGLT2 inhibitor use in 2025: a 2023 patient count carried forward by PBS supply |
| Calibrated | Tuned until the cohort reproduces a cited figure, and held there by a test | Untreated HbA1c, set so that 51% of patients with diabetes reach 7.0% (53 mmol/mol) or less |
| Judgement | A clinical value chosen where no figure was found | A GP starts an ACE inhibitor or ARB on a nephrologist's advice only if potassium is below 5.0 mmol/L |
| Knob | A setting for test data, not a claim about the world | 40% of actionable imaging findings are buried in the body of the report |

Judgements belong to a named clinician and are recorded with their date. No clinical value may be changed to make a test pass.

## How a patient is built

Each patient is simulated first as structured data, in a fixed order, and only then written out as the results, reports and letters a practice would hold.

![Every document is written from one simulated patient record: published statistics and dated clinical judgements feed one record per patient, from which results, reports, notes and an answer key are written](synthetic-health-records-figure-1.svg)

Published statistics and dated clinical judgements feed one record per patient. Every result, report and note is then written from that record, and the optional rewording step may not change a fact.

### The people

A cohort is the patients on the books of one or more general practices on a chosen day, each with a history of three years by default. Age and sex follow the people who saw a GP in 2025, from Medicare workforce data \[9\]. One patient in five is a child.

A practice's patients are sicker than the population. By default 80% of adults are drawn until they have a chronic condition; about 92% end up with at least one, and 1.8 on average. Practices are sized from national workforce figures and placed by population. Every practice, GP, nurse, laboratory and hospital is fictitious.

### Conditions and medicines

Adults carry sixteen of the chronic problems Australian GPs manage most often, from hypertension and type 2 diabetes to depression and osteoporosis. Each is drawn at its prevalence for the patient's sex and age band, from the ABS National Health Survey 2022 \[10\]. Chronic kidney disease follows measured kidney function in the National Health Measures Survey 2022–24 instead, because self-report misses most of it \[11\]. Conditions that travel together do so here: kidney disease is likelier with diabetes and hypertension.

A medicine is drawn in three steps: whether the patient takes a class, which drug of that class, and at what strength. Drug and strength follow PBS dispensing \[12\].

No source gives treatment shares for 2025, since Australian patient-level prescribing studies stop between 2016 and 2023. Each share therefore starts from the latest published figure and is carried forward by the change in PBS supply. Supply of SGLT2 inhibitors rose 2.28-fold between 2021 and 2025, and of GLP-1 receptor agonists 2.65-fold. The cohort ends with 32% of people with type 2 diabetes on the first and 22% on the second. Each share is an estimate for clinical review, good to about five points.

The record is imperfect on purpose. It holds medicines that were stopped and why, an allergy list, and diagnoses left uncoded at the rates found in Victorian general practice: 3% for type 2 diabetes, 37% for asthma \[13\].

### Results that follow the record

Each adult has one physiology, drawn once: a kidney function and its rate of decline, electrolytes, haemoglobin, lipids, HbA1c. A result is the patient's usual value that day, moved by their conditions and the medicines they were taking, plus the variation every test has.

Two things follow. Results agree with each other: creatinine and eGFR come from one kidney function, and the four lipid results add up. Results also follow the record: potassium rises after an ACE inhibitor is started and rises more with spironolactone, and HbA1c falls after a GLP-1 receptor agonist.

Testing follows practice. Kidney disease is monitored by Kidney Health Australia's action plans \[14\], and electrolytes are checked one to two weeks after a medicine that can disturb them. The synthetic laboratory reports as an Australian one does, with harmonised reference intervals \[15\], HbA1c in % and mmol/mol, and critical flags. Blood pressure falls by a published amount for each class of medicine taken \[16\].

Most effect sizes are plausible starting values, not calibrated ones. The section on checking says which have been tuned to Australian measurements.

### Diagnoses made during the history

Type 2 diabetes and chronic kidney disease can begin inside the three years, so the record shows a diagnosis being made and not only its aftermath.

**Type 2 diabetes.** About 1% of adults are diagnosed during the history (315 of 30,000 in one large draw), at the national rates of new diagnoses by age and sex for 2021 \[25\]. Four in ten are tested because of symptoms; for the rest the raised HbA1c arrives with a routine collection. The first raised HbA1c makes the diagnosis, by the reviewing clinician’s ruling, where national guidance advises a second test in a patient without symptoms.

A tenth of first raised results wait for the next routine collection before anyone acts. Some records therefore end with diabetes in the results and not on the problem list, which is the case results-management software exists to catch. After the diagnosis HbA1c is checked every three months for a year. Metformin starts within three months for 38% and within twelve for 48%, against 38.8% and 48.9% of 18,856 new cases in Australian general practice \[26\].

**Chronic kidney disease.** About 3% of adults have an eGFR that crosses 60 mL/min/1.73 m² during the history (365 of 12,000), at the rates of the AusDiab cohort by age and sex \[27\]. Results hover around the threshold, as real ones do. A first low result is followed up as Kidney Health Australia advises for 15% of patients, repeated once at three months for 40%, and left to the next routine collection for 45%; in Australian general practice 55% are repeated within six months \[28\].

The diagnosis needs two results below 60 at least three months apart \[14\], and over half of these patients reach it before the history ends. At that visit the GP requests urine microscopy, an albumin-to-creatinine ratio and a kidney ultrasound, and stops any NSAID. An ACE inhibitor or ARB may start at the lowest listed strength where albuminuria, potassium and blood pressure allow (high blood pressure on record or 130/80 and over at the visit, or a ratio above 30 mg/mmol; never with a systolic pressure under 100), and does for 40% of those patients, by the reviewing clinician's ruling on overseas figures. A pain review follows a stopped NSAID two to four weeks later.

Kidney disease is also found with a normal eGFR, by a urine albumin-to-creatinine ratio of 3 mg/mmol or more that lasts three months \[14\]. Everyone with diabetes has the ratio each year, and so do 15% of those with high blood pressure alone, by the reviewing clinician's ruling. In them the ratio is raised on one test in 13%, spread over age and sex as the national survey found albuminuria \[11\]. A first raised ratio is repeated at three months for 30%, against 30.3% within six months in Australian general practice \[28\], and otherwise waits for the next yearly test. Two raised ratios three months apart make the diagnosis, which one GP in ten passes over until the next raised result. About 1% of adults are diagnosed this way during the history (147 of 12,000), and a quarter of those whose ratio is raised when it begins have the diagnosis on record already.

**The cause of advanced kidney disease.** Patients with kidney failure or an eGFR below 30 now carry a cause. About one in seven has a named one: a glomerular disease, polycystic kidney disease or reflux nephropathy. The shares are those of the Australia and New Zealand Dialysis and Transplant Registry for patients on dialysis \[29\] and of Queensland’s public kidney clinics for the others \[30\], and a named cause is likelier the younger the patient \[31\].

The nephrologist’s letter states the cause (“due to IgA nephropathy, biopsy-proven in 2007”) and the ultrasound shows polycystic or scarred kidneys. Whether a patient with kidney failure is on dialysis now depends on age, from 93% under 55 to 18% at 75 and over, as national linked data show for new kidney failure \[32\].

### Documents, and the hard cases planted in them

Every document quotes the results and medicines of the day it was written. The set covers the GP's chronic condition review, renal ultrasound, echocardiogram, chest and knee X-rays, CT of the lumbar spine, skin histology, urine culture, letters from cardiology, nephrology and endocrinology, and hospital discharge summaries. Each comes with an answer key: a list, as data, of the problems, medicines, results and findings it states.

The hard cases are deliberate:

- **Buried findings.** Between 4% and 10% of imaging reports, by type of study, carry an actionable finding unrelated to the request, such as an aortic aneurysm on a renal ultrasound. About 40% of these appear only in the body of the report, under a routine conclusion.
- **Decoys.** About 30% of reports carry alarming words with a benign meaning, such as "no intracardiac thrombus".
- **Buried requests.** About 30% of the actions a discharge summary asks of the GP sit in the clinical course, not the follow-up section.
- **Urgency that depends on the record.** A recently started medicine, or a creatinine that has moved from the patient's own baseline.

These rates are settings for test data, not estimates of how often such things happen.

The story continues after each document. An admission for acute kidney injury withholds the ACE inhibitor and metformin, the creatinine settles over the following weeks in the GP's results, and the GP restarts the medicines for 70% of patients. When an endocrinologist advises a new medicine, the GP starts it for 60%, and later results respond.

A local language model can then reword documents in freer clinical prose. It runs on the user's own computer, and codes never pass through it.

### Children

A child belongs to the household of an adult patient. Growth runs along the WHO standards to 24 months and the CDC charts after that, as Australian practice does \[17\]. Each child has every immunisation since birth under the National Immunisation Program schedule in force on the day the dose fell due, from 2008 to 2026. That includes the extra doses for Aboriginal and Torres Strait Islander children and the state meningococcal B programs.

Children bring acute illnesses at the rate of their age, with the GP's note, a short course of treatment where one is given, and the few tests those visits send, reported against the reference interval of the child's age. Some have asthma, eczema, food allergy, ADHD or type 1 diabetes. Hospital care reaches the record as it reaches a real GP: letters from the fracture clinic, the paediatrician and the diabetes team, and discharge summaries from the emergency department and the ward. A child with type 1 diabetes has the admission at which it was diagnosed, with ketoacidosis in about a third, and the diabetes team’s clinic visits that follow.

### Messages, identity and the synthetic mark

Results and letters are written as HL7 v2.4 messages under the Australian Diagnostics and Referral Messaging standard, the form in which a practice receives them \[18\]. Identifiers such as the Individual Healthcare Identifier and the Medicare number are valid in form.

On request the generator adds identity noise. Each laboratory, imaging practice, clinic and hospital then holds its own registration of the patient, with the misspelt names, former surnames, missing identifiers and duplicate records that linked Australian hospital data show \[19\]. The record states what differs from the truth, so patient-matching software can be scored.

Every message is marked synthetic in three places, and the database file carries a marker that reading software should check before it accepts the file.

### A cohort in numbers

A default cohort of 300 patients (seed 1, generated on 23 December 2026) holds 229 adults and 71 children in one practice. It has 6,195 visits, 1,002 immunisations, 1,019 laboratory and imaging messages, 61 letters and discharge summaries, and 1,047 documents in all. It took under three seconds to generate. A remote cohort of 600 patients, described in the next section, holds 378 adults and 222 children, 10,295 visits, 3,930 immunisations and 3,495 documents, and took under four seconds.

## A remote Aboriginal and Torres Strait Islander community clinic

One option, never the default, makes the cohort the single clinic of a remote Aboriginal and Torres Strait Islander community, because software tested only on city records has not been tested where the burden of disease is heaviest.

### Why a city cohort is not enough

A default cohort is one practice at national rates, wherever it stands. Aboriginal and Torres Strait Islander status changes two things in it: the PBS listing a medicine is written under, and the vaccines that are due. Real data cannot fill the gap either. A review of Australian general-practice data sets found none that captured substantial numbers of both mainstream practices and Aboriginal Community Controlled Health Organisations \[33\].

A remote clinic’s records differ in ways software must handle:

- **Diabetes is several times as common, and starts younger.** In 51 remote health centres of the Northern Territory, 28.6% of Aboriginal adults had diabetes in 2018–19, a burden the authors place among the highest in the world \[34\].
- **Kidney disease is more advanced.** In remote Territory clinics 22% of First Nations adults with an eGFR below 60 were at stage 4 or 5, before those on dialysis are counted \[35\], against 13% in a national general-practice data set \[36\].
- **Skin infection is an everyday childhood illness.** In four Western Desert clinics 72% of children under six presented at least once with a skin infection, and skin sores were three quarters of that burden \[37\]. A global review found the highest prevalence of impetigo among underprivileged children in marginalised communities of high-income countries \[38\].
- **Post-streptococcal kidney disease persists.** Acute post-streptococcal glomerulonephritis (APSGN) follows a streptococcal infection of the skin or throat and is now rare in Australian cities. In the Torres Strait and Cape York its rate in First Nations children under 15 was 390 per 100,000 person-years in 2022 to 2024, which the authors believe is the highest documented anywhere \[39\]. In the Northern Territory it was 124 per 100,000 in Aboriginal children under 15 \[40\].

The authors of the Queensland study put its figure down to the social determinants of health, among them childhood disadvantage and household crowding \[39\]. The rates in this section describe circumstances, not people.

### What the option changes

The option was built in three steps between 19 and 23 December 2026: the place and its people, four conditions of adults, then two of children. The urine albumin of its adults followed on 25 December.

|  | Default cohort | Remote community | Rests on |
| --- | --- | --- | --- |
| Place | A suburb drawn by population | One of 31 communities, named by the user or drawn by the seed: 17 towns where at least half the residents are Aboriginal or Torres Strait Islander, and 14 discrete communities with a clinic and no hospital | ABS Census 2021 \[41\] |
| Aboriginal and Torres Strait Islander patients | 1% to 7% of adults outside the Northern Territory | The community’s own share, 60% to 99% of those with a stated status, with its own mix of Aboriginal and Torres Strait Islander origin | ABS Census 2021 \[41\] |
| Children | 20% of patients | 35% | ABS population estimates for remote areas \[42\] |
| Adults aged 18 to 44 | 42% of adults | 62% | ABS population estimates \[42\] |
| Type 2 diabetes at 18–44, 45–64, 65 and over | About 1%, 7%, 10% to 19% | 15%, 53%, 55% | Northern Territory clinic records \[34\] |
| New type 2 diabetes, per 1,000 people without it a year | Up to 6 | 3 at 18–19, rising to 37 at 50–69 | The same \[34\] |
| High blood pressure, same age bands | 2%, 16% to 19%, 34% to 47% | 5%, 36%, 45% | ABS health survey 2022–23 \[43\] |
| eGFR below 60, same age bands | National survey figures \[11\] | 2%, 13%, 24% | ABS health measures survey 2022–24 \[43\] |
| Stage of kidney disease: 3a, 3b, 4, 5 | 55%, 30%, 12%, 3% | 49%, 23%, 14%, 14% | Remote Territory clinics, with people on dialysis added \[35\] |
| Chronic low back pain on the problem list | National rate | 0.55 times the national rate where Very Remote | ABS surveys \[10, 43\] |
| Urine albumin raised on one test | 13% with high blood pressure alone | Half of those with diabetes; of all adults 16% at 18–34, 36% at 35–54 and 50% from 55 | Two Aboriginal health services \[56\]; ABS health measures survey 2022–24 \[43\], the figure by age for remote areas is arithmetic |
| A urine albumin for adults without kidney disease on record | Every year with diabetes, and for 15% of those with high blood pressure alone | With diabetes in about one year in two; without, in about one year in four, one in three from 55 | A ratio recorded in 12 months for 54% of remote services' clients with type 2 diabetes \[58\]; the rate of health checks \[57\] |
| Kidney disease by the urine albumin on record when the history begins | A quarter of those whose ratio is usually raised | 0.6 of those with diabetes, 0.2 of the others | The Northern Territory's records code 39% of the Aboriginal adults who have kidney disease \[59\], and 72% of those whose record shows it \[60\]; half of them have diabetes \[61\]. The two shares are the reviewing session's arithmetic |
| Children’s skin sores, visits a year | Impetigo at national rates | 0.78 under 5, 0.66 at 5–9, 0.54 at 10–17 | Western Desert clinics \[37\] |
| APSGN, cases per 100,000 children under 15 a year | None | 390 in Cape York and the Torres Strait, 155 elsewhere | Surveillance in Queensland and the Northern Territory \[39, 40\] |

The remote rates apply to the community’s Aboriginal and Torres Strait Islander adults. Everyone else keeps national rates, and so does every other condition. Surveys report asthma, arthritis, depression and anxiety a third to half as often in remote areas; the reviewing clinician, who worked for a decade in Cape York, the Kimberley and the Pilbara, judged that to be under-diagnosis and left them at national rates.

Back pain is the exception. Remote residents report it about half as often \[43\], and a study in one Central Australian community found that nearly half the adults had long-term spinal pain and did not commonly make it public \[44\]. No source gives how often an opioid is prescribed for it there, so the 8% used is a judgement, labelled as one.

### Children: skin sores and what can follow

An Aboriginal or Torres Strait Islander child in the community has infected skin sores at the rate at which remote clinics see them \[37\], in place of impetigo at national rates.

Treatment follows the reviewing clinician’s account of remote practice. Under 12, nine children in ten have one injection of benzathine benzylpenicillin and the rest oral trimethoprim with sulfamethoxazole; from 12, two in three have flucloxacillin. The injection and the oral course are the two arms of the trial that found the oral course no less effective in this setting \[45\], and an audit of 15 remote clinics found benzathine benzylpenicillin commonly given \[46\]. Doses are those of Queensland’s Primary Clinical Care Manual \[47\].

One sore in ten has not healed at review. It is swabbed and grows *Staphylococcus aureus* resistant to flucloxacillin, a share derived from the trial’s microbiology, where the organism was in two thirds of sores and methicillin resistance in 15% of children who carried it \[48\]. A few swab results are never answered and stay in the record to be found. Every note tells the family to return for a puffy face or dark urine.

Some weeks later a few of these children have APSGN. The record then holds, in order:

1. **The clinic note**: cola-coloured urine, swelling, the blood pressure, a dipstick with blood and protein, and the recent sores.
2. **The requests and their results**: complement C3 and C4, streptococcal antibodies, kidney function, urine microscopy with dysmorphic red cells, and a swab of the sores.
3. **What the clinic does**: penicillin, a call to the public health unit where the state requires one, and transfer to hospital for 76% of children in Queensland, 92% in the Northern Territory and 98% in Western Australia.
4. **The hospital’s discharge summary**, filed by the GP, who adds the diagnosis to the problem list.
5. **Follow-up by the state’s protocol**, which 57% of children complete, as in a Darwin series \[49\]. The child who stops coming is not marked: the record only ends.

Signs and results follow the published series: visible blood in the urine in 95%, high blood pressure in 86%, skin sores beforehand in 69%, and a median C3 of 0.22 g/L \[39\].

### What a remote cohort holds

A cohort of 600 patients for Aurukun (seed 1) has 222 children (37%). Of the 441 patients with a stated status, 425 are Aboriginal or Torres Strait Islander (96%; the Census share is 94%). Of 279 Aboriginal and Torres Strait Islander adults, 121 have type 2 diabetes (43%). That is above the 28.6% of the source because, as in every cohort, most adults are drawn until they have a chronic condition.

Across four cohorts of 600 (Aurukun, Kalumburu and two for Tennant Creek), children had 1,405 first visits for skin sores. By our own count that is 0.76 visits a year under 5, 0.74 at 5 to 9 and 0.48 at 10 to 17, against the 0.78, 0.66 and 0.54 that were set. Under 12, 90% of 1,107 first treatments were the injection. Two children had APSGN, one in each Tennant Creek cohort.

### What the option does not yet do

The option gives a clinic the right people and some of the right conditions. It does not yet give a remote clinic.

- **The record reads as a city general practice’s.** No remote area nurse or Aboriginal health practitioner writes a note. There is no point-of-care testing, no medicine supplied by the clinic without a prescription, no retrieval by air and no visiting specialist.
- **Conditions are missing.** Rheumatic fever and rheumatic heart disease follow the same streptococcus \[50\] and are absent, as are scabies, ear disease, anaemia and trachoma. Aboriginal infants in five remote communities had a median of 21 clinic presentations in their first year \[51\]; apart from skin sores, the cohort’s children attend at national rates.
- **Kidney disease is incomplete.** Of the household of a child with APSGN only the brothers and sisters who are patients are examined, and nothing is found in them. Albuminuria is as common as in a city but for adults who had APSGN as children, though the national survey finds it in about a quarter of remote adults \[43\]. Kidneys fail no faster than elsewhere.
- **One region’s figure can stand for another’s.** Diabetes rates from the Northern Territory are applied in Cape York and the Kimberley, and the parameter file says so. No clinic-record prevalence was found for Cape York, the Pilbara or far-west New South Wales.
- **Names are the national lists.**

The remote clinic as a whole, with its own staff, tests and retrievals, is planned as later work.

### Representing communities with care

The remote cohort holds no data about any person: its people are invented, its counts are published Census figures and its rates come from published studies. Three risks remain, and none is technical.

- **Real names.** The 31 communities are real places, and the synthetic clinic is named for its community (“Aurukun Health Centre”). A generated record could be mistaken for the real health service’s, or a borrowed rate for a finding about that community.
- **Deficit.** A data set that shows a community only through diabetes, kidney disease and skin sores risks reducing it to them. The option exists so that software works for these clinics. It describes no community.
- **Governance.** Indigenous data sovereignty holds that Aboriginal and Torres Strait Islander peoples have the right to own and control data about them. A review of Australian practice sets out eight principles for acting on it, among them accountability to Aboriginal and Torres Strait Islander people \[52\]. Whether records invented from published aggregates fall under those principles is not for the developers to settle alone.

Precedent is thin. We found one Australian study that used generated records in Aboriginal health, to augment data from 293 Aboriginal mothers, and it called for broader community-governed validation \[53\].

So far this part rests on published sources and one clinician’s remote experience. No Aboriginal or Torres Strait Islander person or organisation has reviewed it. We regard review by Aboriginal community-controlled health organisations as the next step, ahead of any use beyond software testing, and a paper that reports this part should follow the CONSIDER statement for research involving Indigenous peoples \[54\].

## How we checked it

Where an Australian measurement exists, the cohort is tuned to reproduce it and an automated test holds it there. All twelve targets are met: the six diabetes goals to within about five percentage points, the other six to within about two.

| Measure | Published Australian figure | Synthetic cohort |
| --- | --- | --- |
| Known diabetes: HbA1c 7.0% (53 mmol/mol) or less | 50.9% | 52.6% |
| Known diabetes: total cholesterol below 4.0 mmol/L | 48.3% | 43.5% |
| Known diabetes, fasting: triglycerides below 2.0 mmol/L | 69.2% | 64.9% |
| Known diabetes: HDL 1.0 mmol/L or more | 80.6% | 81.5% |
| Known diabetes: no albuminuria | 63.2% | 64.6% |
| Known diabetes, fasting: LDL below 2.0 mmol/L | 45.2% | 49.7% |
| Treated hypertension: blood pressure below 140/90 mmHg | 53% to 55% | 54% to 56% |
| Fully immunised at 12 months | 90.5% | 92.1% to 92.6% |
| Fully immunised at 24 months | 88.4% | 89.5% to 89.8% |
| Fully immunised at 60 months | 92.5% | 91.9% |
| Aged 5 to 17: overweight or obese | 27.7% | 27.3% |
| Aged 5 to 17: obese | 8.3% | 8.1% |

Published figures: diabetes goals from the National Health Measures Survey 2022–24 \[11\], the LDL and triglyceride goals among people who had fasted; blood pressure from May Measurement Month Australia (treated participants) and MedicineInsight (diagnosed hypertension) \[20–22\]; immunisation from the Australian Immunisation Register for 2025 \[23\]; children's weight from the ABS \[24\]. Cohort figures: 806 patients with diabetes among 8,000 (seed 3); immunisation over three seeds; weight on 20,000 girls, at the CDC 85th and 95th centiles of body mass index.

**A miss, explained.** Until 23 December 2026 the cohort missed one target badly: 62% of synthetic patients with diabetes had an LDL below 2.0 mmol/L, against a survey figure of 29.3%. The survey figure had been read from the wrong table. That table counts the third of people who had not fasted as failing the LDL and triglyceride goals; among those who fasted, 45.2% and 69.2% meet them \[11\]. Chasing the wrong targets had left the cohort with triglycerides that were too high and an untreated LDL that was too low.

With the targets corrected, patients with diabetes who take no statin have a mean total cholesterol of 4.9 mmol/L and a mean LDL of 2.7 mmol/L. United States adults with diabetes on no cholesterol-lowering medicine had 5.0 and 3.0 \[55\]; no Australian figure was found. Two small gaps remain. An LDL below 1.2 mmol/L without a statin is a little too common, at 8% of those on none, and total cholesterol below 4.0 is five points short of the survey.

**Prevalence.** A test draws 20,000 patients of each sex at two ages and checks that every condition lands within 1.5 points of its ABS figure.

**The remote rates.** Tests hold them the same way. Twelve thousand draws at each of five ages must give each of the four adult conditions within 1.5 points or 6% of its target, and the stages of kidney disease within 2 points. Others check that only Aboriginal and Torres Strait Islander patients carry the remote rates, that skin-sore visits meet their rate, and that an episode of APSGN agrees from the clinic note to the filed discharge summary.

**Consistency.** About 1,200 automated test cases run on every change, and all passed on 23 December 2026. They confirm that the same seed gives the same cohort, that each document agrees with the record behind it, and that the calibrations above still hold.

**Clinical review.** A practising clinician reads generated examples of every new document type and rules on each clinical judgement. The rulings are published with their dates \[7\]. For the remote option the same clinician, who has worked in most of the communities listed, confirmed the hospital each one sends its patients to and judged that fourteen drawn patients read like people seen there.

**Use by real software.** The cohort is read end to end by ReportTriage, a separate report-triage program from the same group. That exercise found defects on both sides. The triage software misread a date of birth known only to the year. The generator was sending an eGFR for patients under 18, which Australian laboratories do not report. On an early cohort the triage software placed 2.7% of reports in its most urgent band on the value alone. That is of the same order as the roughly 3% it promoted on a real laboratory feed, a single comparison that needs repeating.

**Not yet done.** No blinded study has asked clinicians to tell these documents from real ones, and the cohort has not been compared with a real general-practice data set. Both are needed before stronger claims of realism.

## What the data is for, and what it is not for

The cohort is built to test software that reads general-practice records and incoming reports. It is not a substitute for real-world data.

| Use | What the cohort gives |
| --- | --- |
| Results management and report triage | Urgency that depends on the record, buried findings and decoys, each with an answer key |
| Interoperability and conformance | Messages in the Australian HL7 v2.4 profile, in a strict form and a form older systems accept |
| Patient matching and record linkage | Registrations that differ from the truth in known ways, so matches and mismatches can be counted |
| Decision support and clinical AI | Coherent multi-year records with known facts, reproducible to the byte |
| Training, demonstration and teaching | Realistic records that can be shown on a screen, handed to students or published |
| Procurement and commissioning | One shared test set on which competing products can be compared |
| Software for remote and Aboriginal community clinics | On request, a clinic with a remote community’s ages and burden of disease, and conditions a city cohort never shows |

Two cautions apply even to these uses. Urgency labels must come from clinicians working independently of the generator, or a test only measures agreement with the generator's author. And the hard cases are deliberately common, so a detection rate on this data is not a detection rate in practice.

The data should not be used:

- **For epidemiology.** It cannot estimate incidence, admission rates, medicine persistence or anything else it was not calibrated to.
- **To train a clinical prediction model for use on patients.** Such a model would learn the generator's assumptions, not medicine.
- **As clinical guidance.** The wording of its notes and letters is conservative and illustrative.
- **Alongside real patient data.** Its identifiers are valid in form, and none is reserved for synthetic use, so a number could by chance belong to a real person. The synthetic markers must stay with the data.
- **To describe a community.** The remote option borrows a community’s name and Census counts. Its patients are invented and several of its rates come from other regions, so nothing in it is a finding about that place.

## Limitations

The generator is a model of Australian general practice in 2025, and it is wrong in ways we can list.

- **Treatment in 2025 is estimated, not measured.** The weakest shares are untreated hypertension, statins in high cholesterol, SGLT2 inhibitors in kidney disease, every class in ischaemic heart disease, and the mix of inhalers in COPD.
- **Most effects are illustrative.** How far a medicine moves a result, how often tests are repeated, and how often patients are admitted are plausible values, not calibrated ones.
- **Records are tidier than real ones.** Nearly every patient with hypertension has a blood pressure recorded in the last year, against 85% in real general-practice data.
- **The clinical course is simplified.** No adult’s dose is titrated. An adult has at most one admission, from three causes. Atrial fibrillation, heart failure and ischaemic heart disease never begin during the history, and apart from remission of newly found diabetes no adult condition resolves. A new diagnosis of diabetes or kidney disease brings no statin, and neither is ever first found in hospital.
- **The range of documents is narrow.** There is no MRI, mammography or cytology, and adults' specialist letters cover kidney disease, heart failure and poorly controlled diabetes only.
- **Some groups are poorly represented.** In a default cohort too few children are Aboriginal or Torres Strait Islander (2.9% against 6.5% to 7.0%). Names do not reflect Australia's mix of origins.
- **The remote option is partial and unreviewed.** It changes who the patients are and how often six conditions occur. The record still reads as a city practice’s, rheumatic heart disease and scabies are absent, and no Aboriginal or Torres Strait Islander organisation has reviewed it.
- **Kidney disease is thin on detail.** A named cause appears on the problem list, in the nephrologist’s letter and on the ultrasound, with no urine sediment or serology behind it. Nobody has a kidney transplant, and patients on dialysis are older than the registry’s.
- **It is general practice only.** Hospital care appears as what reaches the GP.
- **Some sources were read at second hand.** Where a figure was read only from an abstract or a summary, the documentation says so, and those figures are weaker.
- **The clinical review rests on one clinician.** Judgements have not been tested by a panel, and realism has not been assessed blind.

The full list, kept current with the code, is published with the generator \[7\].

## Conclusion

Realistic health records can be built from published statistics alone, with no patient behind them, provided the patient is simulated first and every document is written from that one record.

Three choices carried most of the weight. National sources replaced borrowed ones, so the medicine is recognisably Australian. Every clinical number is labelled as cited, derived, calibrated, judged or set for testing, so a reader knows what to trust. A clinician owns the judgements and signs them with a date.

We expect the method to travel. Another country would replace the parameter files and the messaging standard, not the approach.

The result is a test bench, not a portrait of Australian health. Its next steps are a blinded comparison with real documents and a richer clinical course: changing doses, repeated admissions and more kinds of report. For the remote option the next step is review by Aboriginal community-controlled health organisations, and after that the clinic itself: its staff, its tests and its retrievals.

### Availability

The code, the parameter files and the documentation are at [github.com/cairn-ehr/SyntheticHealthData](https://github.com/cairn-ehr/SyntheticHealthData) under the GNU Affero General Public License, version 3 or later. Generating a cohort needs no licensed reference data. Each generated data set lists the notices its sources require, among them the ABS under CC BY 4.0, the WHO and CDC growth charts, and LOINC codes.

### Before submission

- [ ] Choose the journal and article type, then cut to its word limit and abstract format.
- [ ] Add authors, affiliations and contributions.
- [ ] Ethics statement: no human participants and no patient data were used. Confirm what the journal requires.
- [ ] Funding and competing interests, including that the same group develops ReportTriage.
- [ ] Declare the use of AI tools in building the software and in drafting this paper.
- [ ] Obtain written permission to publish figures derived from PBS data. The project currently records it as assumed.
- [ ] Check the references marked † against the originals. They are taken from the project's documentation.
- [ ] Confirm the repository is public, and archive a release with a DOI.
- [ ] Seek review of the remote option by Aboriginal community-controlled health organisations, and decide with them whether real community names stay. Confirm the statement that no such review has happened yet.
- [ ] If the remote option is reported, complete the CONSIDER checklist \[54\] and the journal’s statement on Aboriginal and Torres Strait Islander involvement.
- [ ] Renumber the references in order of first citation. Numbers 25 to 55 were added on 23 December 2026 and are cited out of sequence.

## References

References 1 to 5, 8, 13, 16 and 19 to 22 were checked against PubMed on 9 December 2026, 26, 28, 30, 31, 33 to 40, 44 to 46 and 48 to 55 on 23 December 2026, 56 on 25 December 2026, and 60 on 26 December 2026. A PubMed check confirms the citation and what the abstract states; a figure taken from a paper’s tables or full text is as read in the project's research notes \[7\]. Those marked † are as cited in the project's documentation and have not been checked against the originals.

1. Callen JL, Westbrook JI, Georgiou A, Li J. Failure to follow-up test results for ambulatory patients: a systematic review. *J Gen Intern Med* 2012;27:1334–48. [doi:10.1007/s11606-011-1949-5](https://doi.org/10.1007/s11606-011-1949-5)
2. Casalino LP, Dunham D, Chin MH, et al. Frequency of failure to inform patients of clinically significant outpatient test results. *Arch Intern Med* 2009;169:1123–9. [doi:10.1001/archinternmed.2009.130](https://doi.org/10.1001/archinternmed.2009.130)
3. Giuffrè M, Shung DL. Harnessing the power of synthetic data in healthcare: innovation, application, and privacy. *NPJ Digit Med* 2023;6:186. [doi:10.1038/s41746-023-00927-3](https://doi.org/10.1038/s41746-023-00927-3)
4. Walonoski J, Kramer M, Nichols J, et al. Synthea: an approach, method, and software mechanism for generating synthetic patients and the synthetic electronic health care record. *J Am Med Inform Assoc* 2018;25:230–8. [doi:10.1093/jamia/ocx079](https://doi.org/10.1093/jamia/ocx079)
5. Diouf I, Grimes J, O'Brien MJ, et al. An approach for generating realistic Australian synthetic healthcare data. *Stud Health Technol Inform* 2024;310:820–4. [doi:10.3233/SHTI231079](https://doi.org/10.3233/SHTI231079)
6. † SynGP500, a synthetic collection of 500 Australian general practice notes. Preprint, arXiv:2512.15259. Authors and title to be completed.
7. SyntheticHealthData: generation guide, design research, rulings and limitations. [github.com/cairn-ehr/SyntheticHealthData](https://github.com/cairn-ehr/SyntheticHealthData). Read 9 and 23 December 2026 (commit a5147e9).
8. Chen J, Chun D, Patel M, Chiang E, James J. The validity of synthetic clinical data: a validation study of a leading synthetic data generator (Synthea) using clinical quality measures. *BMC Med Inform Decis Mak* 2019;19:44. [doi:10.1186/s12911-019-0793-0](https://doi.org/10.1186/s12911-019-0793-0)
9. † Department of Health, Disability and Ageing. General Practice Workforce providing Primary Care services in Australia, calendar years 2020 to 2025.
10. † Australian Bureau of Statistics. National Health Survey 2022.
11. † Australian Bureau of Statistics. National Health Measures Survey 2022–24.
12. † Department of Health, Disability and Ageing. PBS and RPBS Date of Supply data, July 2020 to June 2026.
13. Canaway R, Chidgey C, Hallinan CM, Capurro D, Boyle DI. Undercounting diagnoses in Australian general practice: a data quality study with implications for population health reporting. *BMC Med Inform Decis Mak* 2024;24:155. [doi:10.1186/s12911-024-02560-w](https://doi.org/10.1186/s12911-024-02560-w)
14. † Kidney Health Australia. Chronic Kidney Disease (CKD) Management in Primary Care, 5th edition. 2024.
15. † Koerbin G, et al. Harmonised reference intervals of the Australasian Association of Clinical Biochemists. *Clin Chem Lab Med* 2019. Title and pages to be completed.
16. Law MR, Morris JK, Wald NJ. Use of blood pressure lowering drugs in the prevention of cardiovascular disease: meta-analysis of 147 randomised trials in the context of expectations from prospective epidemiological studies. *BMJ* 2009;338:b1665. [doi:10.1136/bmj.b1665](https://doi.org/10.1136/bmj.b1665)
17. † World Health Organization. WHO Child Growth Standards. Centers for Disease Control and Prevention. CDC growth charts, 2000.
18. † HL7 Australia. Australian Diagnostics and Referral Messaging, ADRM 2021.1.
19. Randall SM, Ferrante AM, Boyd JH, Semmens JB. The effect of data cleaning on record linkage quality. *BMC Med Inform Decis Mak* 2013;13:64. [doi:10.1186/1472-6947-13-64](https://doi.org/10.1186/1472-6947-13-64)
20. Carnagarin R, Nolde JM, Yang J, et al. Stagnating rates of blood pressure control in Australia: insights from opportunistic screening of 10 046 participants of the May Measurement Month campaigns. *J Hypertens* 2023;41:632–7. [doi:10.1097/HJH.0000000000003379](https://doi.org/10.1097/HJH.0000000000003379)
21. Carnagarin R, Leigh J, Tan I, et al. May Measurement Month 2021: an analysis of blood pressure screening results from Australia. *Eur Heart J Suppl* 2024;26(Suppl 3):iii14–16. [doi:10.1093/eurheartjsupp/suae042](https://doi.org/10.1093/eurheartjsupp/suae042)
22. Roseleur J, Gonzalez-Chica DA, Bernardo CO, et al. Blood pressure control in Australian general practice: analysis using general practice records of 1.2 million patients from the MedicineInsight database. *J Hypertens* 2021;39:1134–42. [doi:10.1097/HJH.0000000000002785](https://doi.org/10.1097/HJH.0000000000002785)
23. † National Centre for Immunisation Research and Surveillance. Annual Immunisation Coverage Report 2025: Summary.
24. † Australian Bureau of Statistics. Waist circumference and BMI, 2022.
25. † Australian Institute of Health and Welfare. Diabetes: Australian facts. Type 2 diabetes: new diagnoses by age and sex, 2021.
26. Zheng M, Begum M, Bernardo CO, Stocks N, Gonzalez-Chica D. Comparing the effect of early versus delayed metformin treatment on glycaemic parameters among Australian adults with incident diabetes: evidence using a national general practice database. *Clin Ther* 2024;46:396–403. [doi:10.1016/j.clinthera.2024.03.001](https://doi.org/10.1016/j.clinthera.2024.03.001)
27. † Tanamas SK, Magliano DJ, Lynch B, et al. AusDiab 2012: the Australian Diabetes, Obesity and Lifestyle Study. Melbourne: Baker IDI Heart and Diabetes Institute; 2013.
28. Li AK, Kotwal S, Wallace H, et al. Patterns of follow-up testing of abnormal eGFR and UACR for the detection of chronic kidney disease in Australian primary care: analysis of a national general practice dataset. *BMJ Open* 2025;15:e096730. [doi:10.1136/bmjopen-2024-096730](https://doi.org/10.1136/bmjopen-2024-096730)
29. † ANZDATA Registry. 49th Annual Report. Adelaide: Australia and New Zealand Dialysis and Transplant Registry; 2026. With the 48th (2025) and 44th (2021) reports.
30. Hoy WE, Wang Z, Zhang J, et al. Chronic kidney disease in public renal practices in Queensland, Australia, 2011–2018. *Nephrology (Carlton)* 2022;27:934–44. [doi:10.1111/nep.14111](https://doi.org/10.1111/nep.14111)
31. Wang LS, Vangaveti V, Ng MSY, Mallett AJ. Characteristics and clinical outcomes of patients with kidney failure of unknown aetiology from ANZDATA registry. *PLoS One* 2024;19:e0300259. [doi:10.1371/journal.pone.0300259](https://doi.org/10.1371/journal.pone.0300259)
32. † Australian Institute of Health and Welfare. Chronic kidney disease: Australian facts. Treatment of kidney failure. Web report, updated 27 May 2026.
33. McBride Kelly L, Wong D, Timothy A. Measuring what counts in Aboriginal and Torres Strait Islander care: a review of general practice datasets available for assessing chronic disease care. *Aust J Prim Health* 2024;30:PY24017. [doi:10.1071/PY24017](https://doi.org/10.1071/PY24017) First author’s name as PubMed indexes it.
34. Hare MJL, Zhao Y, Guthridge S, et al. Prevalence and incidence of diabetes among Aboriginal people in remote communities of the Northern Territory, Australia: a retrospective, longitudinal data-linkage study. *BMJ Open* 2022;12:e059716. [doi:10.1136/bmjopen-2021-059716](https://doi.org/10.1136/bmjopen-2021-059716)
35. Chen W, Adegboye O, Gorham G, et al. Rapid chronic kidney disease progression in younger, First Nations patients in the Northern Territory. *Intern Med J* 2025;55:860–3. [doi:10.1111/imj.70062](https://doi.org/10.1111/imj.70062)
36. Jun M, Wick J, Neuen BL, et al. The prevalence of CKD in Australian primary care: analysis of a national general practice dataset. *Kidney Int Rep* 2024;9:312–22. [doi:10.1016/j.ekir.2023.11.022](https://doi.org/10.1016/j.ekir.2023.11.022)
37. Hendrickx D, Bowen AC, Marsh JA, Carapetis JR, Walker R. Ascertaining infectious disease burden through primary care clinic attendance among young Aboriginal children living in four remote communities in Western Australia. *PLoS One* 2018;13:e0203684. [doi:10.1371/journal.pone.0203684](https://doi.org/10.1371/journal.pone.0203684)
38. Bowen AC, Mahé A, Hay RJ, et al. The global epidemiology of impetigo: a systematic review of the population prevalence of impetigo and pyoderma. *PLoS One* 2015;10:e0136789. [doi:10.1371/journal.pone.0136789](https://doi.org/10.1371/journal.pone.0136789)
39. Cropp E, Taunton C, McDonald M, Lui-Gamia N, Nona D, Hempenstall A. Acute post-streptococcal glomerulonephritis (APSGN) in the Torres Strait and Cape York: surveillance insights pre- and post- mandatory notification. *Commun Dis Intell (2018)* 2025;49. [doi:10.33321/cdi.2025.49.031](https://doi.org/10.33321/cdi.2025.49.031)
40. Chaturvedi S, Boyd R, Krause V. Acute post-streptococcal glomerulonephritis in the Northern Territory of Australia: a review of data from 2009 to 2016 and comparison with the literature. *Am J Trop Med Hyg* 2018;99:1643–8. [doi:10.4269/ajtmh.18-0093](https://doi.org/10.4269/ajtmh.18-0093)
41. † Australian Bureau of Statistics. 2021 Census QuickStats, for 31 Urban Centres and Localities and their Indigenous Locations and Areas.
42. † Australian Bureau of Statistics. Estimates of Aboriginal and Torres Strait Islander Australians, 30 June 2021. Released 31 August 2023.
43. † Australian Bureau of Statistics. National Aboriginal and Torres Strait Islander Health Survey 2022–23, and National Aboriginal and Torres Strait Islander Health Measures Survey 2022–24.
44. Honeyman PT, Jacobs EA. Effects of culture on back pain in Australian aboriginals. *Spine (Phila Pa 1976)* 1996;21:841–3. [doi:10.1097/00007632-199604010-00013](https://doi.org/10.1097/00007632-199604010-00013)
45. Bowen AC, Tong SYC, Andrews RM, et al. Short-course oral co-trimoxazole versus intramuscular benzathine benzylpenicillin for impetigo in a highly endemic region: an open-label, randomised, controlled, non-inferiority trial. *Lancet* 2014;384:2132–40. [doi:10.1016/S0140-6736(14)60841-2](<https://doi.org/10.1016/S0140-6736(14)60841-2>)
46. Cuningham W, Anderson L, Bowen AC, et al. Antimicrobial stewardship in remote primary healthcare across northern Australia. *PeerJ* 2020;8:e9409. [doi:10.7717/peerj.9409](https://doi.org/10.7717/peerj.9409)
47. † Queensland Health. Primary Clinical Care Manual, 12th edition. 2025.
48. Bowen AC, Tong SYC, Chatfield MD, Carapetis JR. The microbiology of impetigo in indigenous children: associations between Streptococcus pyogenes, Staphylococcus aureus, scabies, and nasal carriage. *BMC Infect Dis* 2014;14:727. [doi:10.1186/s12879-014-0727-5](https://doi.org/10.1186/s12879-014-0727-5)
49. Chong HC, Hung TY, Hohls A, Francis JR, Chaturvedi S. Clinical characteristics of hospitalised children with acute post-streptococcal glomerulonephritis in the Top End of Australia. *J Paediatr Child Health* 2023;59:735–42. [doi:10.1111/jpc.16386](https://doi.org/10.1111/jpc.16386)
50. Ralph AP, Noonan S, Wade V, Currie BJ. The 2020 Australian guideline for prevention, diagnosis and management of acute rheumatic fever and rheumatic heart disease. *Med J Aust* 2021;214:220–7. [doi:10.5694/mja2.50851](https://doi.org/10.5694/mja2.50851)
51. Kearns T, Clucas D, Connors C, Currie BJ, Carapetis JR, Andrews RM. Clinic attendances during the first 12 months of life for Aboriginal children in five remote communities of northern Australia. *PLoS One* 2013;8:e58231. [doi:10.1371/journal.pone.0058231](https://doi.org/10.1371/journal.pone.0058231)
52. Trudgett S, Griffiths K, Farnbach S, Shakeshaft A. A framework for operationalising Aboriginal and Torres Strait Islander data sovereignty in Australia: results of a systematic literature review of published studies. *EClinicalMedicine* 2022;45:101302. [doi:10.1016/j.eclinm.2022.101302](https://doi.org/10.1016/j.eclinm.2022.101302)
53. Wang G, Bennamoun H, Kwok WH, et al. The world’s oldest living culture leads the way with interpretable generative AI: Aboriginal women shaping the future of perinatal mental health services. *PLOS Digit Health* 2026;5:e0001709. [doi:10.1371/journal.pdig.0001709](https://doi.org/10.1371/journal.pdig.0001709)
54. Huria T, Palmer SC, Pitama S, et al. Consolidated criteria for strengthening reporting of health research involving indigenous peoples: the CONSIDER statement. *BMC Med Res Methodol* 2019;19:173. [doi:10.1186/s12874-019-0815-8](https://doi.org/10.1186/s12874-019-0815-8)
55. Mercado CI, Gregg E, Gillespie C, Loustalot F. Trends in lipid profiles and descriptive characteristics of U.S. adults with and without diabetes and cholesterol-lowering medication use: National Health and Nutrition Examination Survey, 2003–2012, United States. *PLoS One* 2018;13:e0193756. [doi:10.1371/journal.pone.0193756](https://doi.org/10.1371/journal.pone.0193756)
56. Hayes AG, Pearson O, Marathe CS, Jesudason D. Diabetes and cardiometabolic care, pharmacotherapy, and patient outcomes in two regional Aboriginal primary care health centres: lessons to be learnt. *Heart Lung Circ* 2025;34:1069–77. [doi:10.1016/j.hlc.2025.06.1019](https://doi.org/10.1016/j.hlc.2025.06.1019)
57. † Australian Institute of Health and Welfare. Aboriginal and Torres Strait Islander Health Performance Framework, measure 3.04 Early detection and early treatment, data tables D3.04.4 and D3.04.25.
58. † Australian Institute of Health and Welfare. Aboriginal and Torres Strait Islander specific primary health care: results from the nKPI and OSR collections, June 2025, indicator PI18 Kidney function test recorded, Table S3.92.
59. Health Statistics and Informatics, NT Health. Prevalence of chronic diseases in the Northern Territory, 2019. Fact sheet. Darwin: Northern Territory Government; December 2022. Tables 2 and 5, read from the Internet Archive's copy of 15 June 2025.
60. Chen W, Abeyaratne A, Gorham G, et al. Development and validation of algorithms to identify patients with chronic kidney disease and related chronic diseases across the Northern Territory, Australia. *BMC Nephrol* 2022;23:320. [doi:10.1186/s12882-022-02947-9](https://doi.org/10.1186/s12882-022-02947-9)
61. CKD Consortium. Comparative analysis of chronic kidney disease management and digital health across Australia: final report. Darwin: Menzies School of Health Research; February 2025.
