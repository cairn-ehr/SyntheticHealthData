# 10. Rulings and open decisions

[Back to the guide](README.md)

Clinical judgements, and decisions about licences and the shape of the data, are the
maintainer's. This chapter lists every decision recorded in the repository, in date order, with
the issue it settled where there is one. Each is also recorded beside the parameter or code it
governs; the chapter it belongs to is linked.

A ruling is not a source: where a ruling sets a figure, the figure is the maintainer's
judgement, informed by the evidence given. Several rulings confirm judgements "as they stand",
which means the values in the file on that day; a later change to such a value needs the
maintainer again.

## Rulings

### 2026-11-27

| Ruling | Where it applies |
|---|---|
| **LOINC content is not distributed** (names, descriptions, tables) until LOINC's licence is clarified. LOINC **codes** may be used in synthetic records; the test names are the project's own. | [Ch. 5](05-pathology.md#reference-intervals-and-flags); [refdata.md](../../refdata.md#loinc) |
| **PBS permission is assumed** for the PBS Schedule and Date of Supply data, on the maintainer's instruction, pending written confirmation. The maintainer held written permission to reuse PBS data for an earlier product (EasyGP). Until it arrives, every cohort's manifest carries a caution. | [Ch. 4](04-medicines.md#which-drug-of-a-class); `refdata/permissions.toml` |
| **Australian, not US, clinical norms**: well-controlled diabetics below 42 mmol/mol are plausible in Australia, and an HbA1c floor at 42 was removed. HbA1c is shown in both % and mmol/mol. | [Ch. 5](05-pathology.md#diabetes) |

### 2026-11-28

| Ruling | Where it applies |
|---|---|
| **The cohort represents calendar year 2025** (issue 24): "We aim at representing 2025 and extrapolate til then." Older Australian figures are carried forward to 2025 by PBS supply. | [Ch. 4](04-medicines.md#whether-a-patient-takes-a-class-treatment-in-2025) |
| **Anticoagulation in atrial fibrillation is 60%**, extrapolated from 52.0% in 2018. | [Ch. 4](04-medicines.md#the-shares) |
| **Metformin at 68% stays** "for now until we have more precise statistics". The maintainer's observation: metformin use in general practice is falling slightly as semaglutide prescribing rises, often outside the PBS indication. | [Ch. 4](04-medicines.md#the-shares) |
| **Drug choice within a class follows the PBS financial year 2025–26**, which overlaps calendar 2025 by half. | [Ch. 4](04-medicines.md#which-drug-of-a-class) |
| **SGLT2 inhibitors are sometimes prescribed below their eGFR limit** in CKD (the maintainer's observation in the emergency department; how often is not known). Built as a knob of 25%, which is not the maintainer's figure. | [Ch. 4](04-medicines.md#rules-that-shape-treatment) |
| **CKD monitoring intervals** within Kidney Health Australia's ranges: 135 days for the orange plan and 60 days for the red. | [Ch. 5](05-pathology.md#which-tests-are-done-when-monitoring) |
| **INR on warfarin** prints no reference interval and is flagged only when critical (8.0 or more): laboratories often do not know the indication, so cannot give a therapeutic range. | [Ch. 5](05-pathology.md#how-results-behave) |
| **Critical limits for sodium and potassium** follow the RCPA-AACB alert thresholds (draft, August 2025). | [Ch. 5](05-pathology.md#reference-intervals-and-flags) |
| **The LDL gap in diabetes stays open**: the maintainer has no data that explains it either. (Explained on 2026-12-23, below.) | [Ch. 5](05-pathology.md#diabetes) |

### 2026-12-01

| Ruling | Where it applies |
|---|---|
| **`--hl7-profile strict` is the default** (issue 25, closed), and the compatible profile stays available. | [Ch. 8](08-identity-and-messages.md#hl7-messages) |
| **A synthetic cohort carrying the two SNOMED CT-AU document type codes may be shared**, provided it is synthetic and holds no real patient data. | [Ch. 8](08-identity-and-messages.md#how-the-standard-was-read) |
| **Potassium below 5.0 mmol/L** is the level below which the GP starts an ACE inhibitor or ARB on a nephrologist's advice. | [Ch. 6](06-documents.md#specialist-letters-and-a-gp-who-acts-on-them) |
| **An ACE inhibitor or ARB comes before an SGLT2 inhibitor** where a nephrologist advises both, as Kidney Health Australia puts it. | [Ch. 6](06-documents.md#specialist-letters-and-a-gp-who-acts-on-them) |
| **Stage 5 kidney disease** is on record for every patient at G5 at entry, and goes on record during the history once an eGFR below 15 has lasted 90 days (issue 41). | [Ch. 3](03-conditions.md#chronic-kidney-disease-and-stage-5) |
| **The name lists are replaced** by lists built from published counts of names, and `address_book.db` is removed (issue 42). | [Ch. 2](02-population-and-practices.md#names) |
| **The WHO growth standard tables may be distributed** with the repository: the maintainer clarified this use with WHO for an earlier project (GNUmed), and WHO's concern was with reproductions in print. | [Ch. 7](07-children.md#growth) |
| **The legacy note-generator scripts are retired** and removed (issue 28); `synthetichealthdata/pbs.py` and the `random_*` functions of `synthetichealthdata/medical.py` are kept for later use. | [refdata.md](../../refdata.md#pbs-codes-in-text-a-model-wrote) |

### 2026-12-02

| Ruling | Where it applies |
|---|---|
| **`address_book.db` stays in the git history**: `main` is not rewritten (issue 42). | [Ch. 2](02-population-and-practices.md#names) |
| **The two name sources, and leaving out mostly-Hispanic surnames** (`HISPANIC_BELOW`), are confirmed (issue 42). | [Ch. 2](02-population-and-practices.md#names) |
| **Stage 5 goes on record the working day after the confirming result**, and the results of an acute admission and the 60 days after it do not count (issue 41). | [Ch. 3](03-conditions.md#chronic-kidney-disease-and-stage-5) |
| **Nobody starts dialysis during the history**, confirmed as a judgement. | [Ch. 3](03-conditions.md#chronic-kidney-disease-and-stage-5) |
| **A person with only one name can be a parent**, and the one name is then the child's family name (issue 47). Where a parent has more names and the practice knows only one, the stand-in would be "son of" or "daughter of" that name (not needed yet). | [Ch. 7](07-children.md#a-childs-household) |
| **The identity-noise knobs are confirmed** as they stand. | [Ch. 8](08-identity-and-messages.md#identity-noise) |
| **The judgements for children in `children.toml` and in the immunisation model are confirmed** as they stand: nurses per GP, the share of girls, how often a child is measured, `parent_tries`, the spread of school doses and the holidays they avoid, the blend of the two growth charts, the ceiling of the weight z-score, and the hexavalent dose that stays outstanding. | [Ch. 7](07-children.md) |

### 2026-12-03

| Ruling | Where it applies |
|---|---|
| **No eGFR is reported before 18**, by the recorded date of birth (issue 57). | [Ch. 5](05-pathology.md#how-results-behave) |
| **Children's ADHD diagnosis follows what Australian records hold**: the share diagnosed is the share dispensed a stimulant in 2021 divided by the 0.75 judged treated. Replaced on 2026-12-05 (below). | [Ch. 7](07-children.md#adhd-anxiety-and-depression) |
| **Anxiety and depression in children are diagnosed from 15 only**, at the research's 15–17 figures times the 41.6% of adolescents with a disorder who saw a GP for it. | [Ch. 7](07-children.md#adhd-anxiety-and-depression) |
| **The second half of children's part 2b is split in two**: ADHD, anxiety and depression first; type 1 diabetes, severe asthma and influenza doses for at-risk children after. | [Ch. 7](07-children.md) |

### 2026-12-05

| Ruling | Where it applies |
|---|---|
| **Children's ADHD is calibrated to stimulant dispensing by age** (issue 63): the onset of each sex is fitted to the 2021 shares on a medicine at 0–6, 7–12 and 13–18, holding the 0.75 treated and the stopping; the share diagnosed is the fit's output. This replaces the ruling of 2026-12-03. | [Ch. 7](07-children.md#adhd-anxiety-and-depression) |
| **Severe asthma's medicines** (the Asthma Handbook's treatment level 3 under 12, its level 2 from 12): at 1–5 the inhaled steroid with montelukast (the steroid alone before 2); at 6–11 fluticasone propionate with salmeterol 50/25 micrograms, 2 puffs twice daily; from 12 budesonide with formoterol as maintenance and reliever. | [Ch. 7](07-children.md#long-term-conditions) |
| **A child's type 1 diabetes is treated with an insulin pump (insulin aspart) or with insulin glargine and insulin aspart**, drawn at diagnosis by age and kept; no dose is written. | [Ch. 7](07-children.md#type-1-diabetes) |
| **Type 1 diabetes keeps its true prevalence** (about one child in 3,000 patients); no knob raises it. | [Ch. 7](07-children.md#type-1-diabetes) |

### 2026-12-06

| Ruling | Where it applies |
|---|---|
| **A child's reference intervals**: SA Pathology's for the full blood count and urea, with its haematology alert limits; the Australasian harmonised paediatric intervals for sodium, potassium and creatinine. | [Ch. 5](05-pathology.md#reference-intervals-and-flags) |
| **A chest X-ray for pneumonia is rare**: radiation is avoided in children, and a film is for respiratory distress of unknown cause or an illness not responding to treatment; "perhaps one in 50 of uncomplicated pneumonia cases or less". | [Ch. 7](07-children.md#tests-and-their-reports) |
| **A GP should answer every result that needs action, without exception; some are missed regardless.** The share is not known to the maintainer: 0.07 is a knob. | [Ch. 7](07-children.md#tests-and-their-reports) |
| **A child's HbA1c is rare**, and stays so. The exception, type 2 diabetes in very obese children from 10 years, increasingly seen and especially among Aboriginal children, is a special case and is not drawn. | [Ch. 7](07-children.md#type-1-diabetes) |
| **A blood result at an alert limit is stated and not acted on**: accepted as built. | [Ch. 7](07-children.md#tests-and-their-reports) |
| **A buckle fracture belongs to younger children**: "16 seems a bit old"; most are of pre-school or at the most primary school age. The age distribution was researched, and a wrist film's fracture now follows the age. The weights are a judgement on Shah 2023's mean ages, which the maintainer confirmed the same day. | [Ch. 7](07-children.md#tests-and-their-reports) |
| **A consolidation starts an antibiotic even where the review finds the child better**: common practice. | [Ch. 7](07-children.md#tests-and-their-reports) |
| **A result that asks for no active management or change in management can be answered by phone.** Built: the GP who sent the test telephones, at first for nearly every such result; see the ruling on normal results below. | [Ch. 7](07-children.md#tests-and-their-reports) |
| **Limb injuries from 2 years: accepted. Under 5 a GP relies mostly on the carer's account**, and at 3 years a child can tell very little: the carer's history now runs to 5 years (it was 3). | [Ch. 7](07-children.md#acute-illnesses) |
| **The requester of a test is the one who requested it** (issue 73): the GP the child saw that day. The database format change (to 10) is approved. | [Ch. 7](07-children.md#tests-and-their-reports) |
| **The shares and the wording of a child's tests need examples** before they can be judged. Examples were drawn for the maintainer, and then the shares shown (see the last ruling of this day). | [Ch. 7](07-children.md#tests-and-their-reports) |
| **The wording of the telephone note is realistic.** | [Ch. 7](07-children.md#tests-and-their-reports) |
| **A negative culture does not stop the antibiotic**: "if the patient was symptomatic suggestive of UTI at the time of prescribing, we would not routinely stop the antibiotic based on a negative culture". As built. | [Ch. 7](07-children.md#tests-and-their-reports) |
| **Tablets are preferred to a liquid from 50 kg**: "as a rule, at least from a body weight of 50 kg onwards". A liquid for a 12-year-old who will not swallow tablets "can happen", as "a rarer exception". Built: capsules or tablets from 12 years or from 50 kg, and a tablet of trimethoprim with sulfamethoxazole. | [Ch. 7](07-children.md#acute-illnesses) |
| **A review that finds an illness not settling goes by its timing** (issue 54): "Not settling within 2 days - continue current approach and review in 1-2 days unless worsening (then stat review or ED). If > 2 days and not improving, review diagnosis and consider changing management (eg different antibiotic)". Built as the note's wording; a second review is not drawn and no antibiotic is changed yet. | [Ch. 7](07-children.md#acute-illnesses) |
| **An infant under 12 months whose pneumonia is not settling on its antibiotic is sent to hospital**; an older child continues it. | [Ch. 7](07-children.md#acute-illnesses) |
| **Most normal results are never told**, "unless they change management or patient anxious about them (eg histology of a punch biopsy of a possible malignancy turning out harmless)". About 1 in 20 is told by telephone, and an abnormal result that changes nothing is treated like a normal one. | [Ch. 7](07-children.md#tests-and-their-reports) |
| **The wording of the notes of a review that is not settling is OK.** | [Ch. 7](07-children.md#acute-illnesses) |
| **The shares of a child's tests are confirmed: "no change"** (how often each presentation is tested, what a urine culture and each X-ray find, the blood values by illness, the antibiotic shares of a urinary infection and of pneumonia, the 0.07 of results missed, the HbA1c's frequency, share and means, and the days to a report). **The wording too**: "the notes and reports resemble well what I often see in real life". | [Ch. 7](07-children.md#tests-and-their-reports) |

### 2026-12-07

| Ruling | Where it applies |
|---|---|
| **A child's letters, in any order**: every stream matters to some use of the data; "pick one and get started". The fracture clinic's came first. | [Ch. 7](07-children.md#letters) |
| **The fracture clinic writes after each visit** ("most do"), **and discharges after healing** ("at least QLD health and WACHS have it as policy, varies in NSW"); "Ankle usually discharged after healing in children". Built: the ankle discharged at 4 weeks, healed, and a return to sport over 2 weeks. | [Ch. 7](07-children.md#letters) |
| **The fracture clinic's letters are confirmed**, on the examples: "Very good - matches my own experience" (the ankle's discharge at 4 weeks, its return to sport over 2 weeks, and the wording). | [Ch. 7](07-children.md#letters) |
| **A specialist's letter changes the treatment, and the GP's note records it**: "Change the current medication according to the specialist report and include a GP note stating that the medication was changed according to the specialist report - because this is what a real health record would reflect in most cases. If a report suggests a medication without dose (uncommon, but does happen), I'd suggest the lowest recommended starting dose to begin with (which is what I usually do)." Built for the paediatrician's ADHD letters (4b); to apply to an adult's letters later. | [Ch. 7](07-children.md#the-paediatricians-adhd-letters-part-4b) |

### 2026-12-08

| Ruling | Where it applies |
|---|---|
| **A dose by weight has the adult dose as its ceiling**: "A per weight calculated paediatric dose usually has the full adult dose as the ceiling". Asked whether the ADHD stimulants should have a per-kg ceiling as well, under that cap: yes. Built: `max_mg_per_kg` of NSW Health's criteria for continuation prescribers (November 2026; methylphenidate 2, lisdexamfetamine 1, dexamfetamine 0.75 mg/kg a day), read as a ceiling on the settled step and a review's rise, the top step (the adult dose) above it. The acute illnesses' and atomoxetine's doses by weight were already capped so. | [Ch. 7](07-children.md#the-paediatricians-adhd-letters-part-4b) |
| **NSW's "in general ... not required" is a ceiling**, on the examples (0.65 of children on lisdexamfetamine settle on 20 mg): "for the purpose of our synthetic health data generation, probably yes". | [Ch. 7](07-children.md#the-paediatricians-adhd-letters-part-4b) |
| **Dexamfetamine stays capped at 20 mg a day**, below the PI's 40 mg, though 0.75 mg/kg now bounds a light child: asked whether to raise it, "not at this stage". | [Ch. 7](07-children.md#the-paediatricians-adhd-letters-part-4b) |
| **The emergency department's summaries: the design is approved** ("Design approved"), with the summaries drawn as a step after the record, on a stream of their own (its approach A). | [Ch. 7](07-children.md#the-emergency-departments-summaries-part-4c) |
| **A summary for every child the department sends home, whatever the route**: the GP receives the summaries of all a child's visits; the referrals are the subset the GP made. | [Ch. 7](07-children.md#the-emergency-departments-summaries-part-4c) |
| **Admission from the department is the next pull request (4d)**, with the ward's discharge summary; the infant whose pneumonia is not settling, whom the GP already refers to the department, is admitted, so the reply to that referral comes with 4d. | [Ch. 7](07-children.md#the-emergency-departments-summaries-part-4c) |
| **A medicine the department starts joins the medicine list, with a GP's filing note**, by the principle of 2026-12-07: "Correspondence: emergency department summary of ... Started ..., as advised. Medication list updated." on the next working day; a summary that starts nothing gets no note. | [Ch. 7](07-children.md#the-emergency-departments-summaries-part-4c) |
| **Admission from the department: the design is approved** ("approved"), the ward's summaries drawn as a step after the department's, on a stream of their own (its approach A); the admission rate was chosen on 2026-12-09 (B, below). | [Ch. 7](07-children.md#the-wards-discharge-summaries-part-4d) |
| **Medical admissions only** ("continue", on the builder's first option, medical admissions only): bronchiolitis, croup, asthma, pneumonia, gastroenteritis, urinary infection, cellulitis, febrile seizure, the febrile infant of 29 to 89 days, and the febrile infant of 28 days or under; injuries, fractures, head injury and abdominal pain are a later pull request. | [Ch. 7](07-children.md#the-wards-discharge-summaries-part-4d) |
| **The ward's examples, ruled on 2026-12-09**: the admission rate is **B** (ed.toml's `home` kept); "no need for the '1 day at home' floor. Discharge without continued medication possible" (a course the ward has given in full sends none home, and the advice says so); "discharges can happen at any time at the clinician's discretion" (no move of a night discharge to 10:00); "No age limit on prednisolone" (the ward's, as built), and in 4c's department "about half of the under 6's are discharged on 1-3 days of prednisolone" after a moderate attack (RCH's "Avoid" cautions against needless use; the even draw of 1 to 3 days a judgement); a febrile newborn on the day of birth "possible"; route 4 and the rare newborn courses built in the examples "acceptable". | [Ch. 7](07-children.md#the-wards-discharge-summaries-part-4d) |

### 2026-12-09

| Ruling | Where it applies |
|---|---|
| **The diabetes clinic: the design is approved** ("approved"): one course per child (visits, HbA1c, the complications screen) drawn on a stream of its own, and rendered by route as letters, laboratory reports copied to the GP, and GP notes (its approach 1). | [Ch. 7](07-children.md#type-1-diabetes) |
| **The letter states the HbA1c and the complications screen, abnormal results included** (content (b): "abnormal results of screening should be part"). Built: hypothyroidism starts levothyroxine, which the GP files with a note; a positive coeliac serology is referred for gastroscopy, with no condition added; a raised ACR or LDL is repeated with advice, with no ACE inhibitor or statin. | [Ch. 7](07-children.md#type-1-diabetes) |
| **The hospital and private routes now, the GP route later**: GP-managed care "is rare. Perhaps rare enough to leave it to specialists (hospital or private practice) for now". The builder's arithmetic, a judgement and not the maintainer's: the GP's 0.05 is shared out between the two in proportion (0.79 and 0.21). | [Ch. 7](07-children.md#type-1-diabetes) |
| **The diabetes clinic's examples**: "examples look realistic" (`out/review/diabetes_care_examples.md`, 114 children with type 1 diabetes, with the points the builder noticed). The values and wording shown stand. | [Ch. 7](07-children.md#type-1-diabetes) |
| **National shares**, not by state or remoteness, for now. | [Ch. 7](07-children.md#type-1-diabetes) |
| **Adult reference intervals until children's are found** ("adult reference intervals until we find paediatric ones"). Built: tTG-IgA and total IgA have the adult's at every age; TSH, free T4, the lipids and the ACR have SA Pathology's by age (PUB-0816 v5). | [Ch. 5](05-pathology.md#reference-intervals-and-flags), [Ch. 7](07-children.md#type-1-diabetes) |
| **Dexamfetamine's doses state their mg** (issue 88): the 5 mg of a line is the tablet, cut in half for some doses, and was read as the dose. Of two wordings shown, the one chosen states each dose's mg in brackets, as an acute course's capsules do: "dexamfetamine 5 mg 1 tablet (5 mg) in the morning and half a tablet (2.5 mg) at midday". The strength stays the tablet's. | [Ch. 7](07-children.md#the-paediatricians-adhd-letters-part-4b) |

### 2026-12-11

| Ruling | Where it applies |
|---|---|
| **A medicine the child is already taking** (issue 101): "usually continue, if residual symptoms late in the course, consider change". Built: no second course; the note continues the one that is running. Late is "Less than 2 days or 25% of the course left" (the same day), for the same illness, the day of the visit counted as left. The change is in the note's words only, as which medicine to change to is still to research (issue 54). | [Ch. 7](07-children.md#acute-illnesses) |
| **The examples of the ADHD letters, the department's and the ward's summaries** (parts 4b, 4c, 4d): "The example documents appeared realistic". The values and wording shown stand, but for the questions still listed below. | [Ch. 7](07-children.md#the-paediatricians-adhd-letters-part-4b) |
| **A child the GP sent who is still on the ward** (issue 96): the builder's reading confirmed ("yes, close", of issue 86, which asked it): the GP's own course stays open in the record until the summary comes. | [Ch. 7](07-children.md#the-wards-discharge-summaries-part-4d) |
| **A head injury has no age floor**: it "can happen at any age, for example non-accidental injuries". As built; none is drawn as non-accidental, and no summary raises the question. | [Ch. 7](07-children.md#the-emergency-departments-summaries-part-4c) |
| **The febrile infant is 29 to 90 days old**, as RCH says ("yes - 89 or 90" days "makes no difference really"); it was 29 to 89. | [Ch. 7](07-children.md#the-emergency-departments-summaries-part-4c) |
| **A urinary infection's cefalexin** (issue 84): "no change on Cefalexin dose if febrile": 20 mg/kg three times daily for 5 days, for a febrile child too. | [Ch. 7](07-children.md#the-emergency-departments-summaries-part-4c) |
| **A stop drawn a day or two after an ADHD diagnosis** (issue 80): "fine as is". The paediatrician's stop visit can come before the GP's note of the diagnosis. | [Ch. 7](07-children.md#the-paediatricians-adhd-letters-part-4b) |
| **When the GP reviews a child after asthma** (issue 84; the builder's proposal "Agreed", 2026-12-12): within 3 days for a child the department sends home on prednisolone, within a week for any other; "in severe cases, review always next day", which is the ward's severe attack (`escalated`), as the department sends none home. | [Ch. 7](07-children.md#the-emergency-departments-summaries-part-4c) |

### 2026-12-15

Each ruling was given on the research in `research_notes/Children, November 2026/medicine_questions.md`.

| Ruling | Where it applies |
|---|---|
| **A late review not improving changes the medicine** (issue 54): otitis media on amoxicillin is switched to amoxicillin with clavulanic acid 22.5 mg/kg (max 875 mg) twice daily for 5 days (RCH's flowchart); pneumonia from 12 months adds azithromycin 10 mg/kg (max 500 mg) once daily for 3 days (Children's Health Queensland). The other illnesses, for which no Australian source names a second medicine, keep the note's words. | [Ch. 7](07-children.md#acute-illnesses) |
| **Ondansetron at half the hospital's dose** (issue 54): "half of the officially 'recommended' dose will yield the expected effect"; "dosing up to 8 hourly prn for max 2 days (max 6 doses in total) at 2-4 mg, for which the script suffices". Built: half a wafer (2 mg) from 8 kg, one wafer (4 mg) from 30 kg, as many doses as the PBS pack of 4 wafers holds (6 of 2 mg, 4 of 4 mg). | [Ch. 7](07-children.md#acute-illnesses) |
| **The department's ondansetron is capped at 4 mg**: "In every ED I work in, I only give 8mg Ondansetron under exceptional circumstances - even in adults. 4mg usually suffices". RCH's 2 mg and 4 mg bands stay. | [Ch. 7](07-children.md#the-emergency-departments-summaries-part-4c) |
| **The examples of these rulings** (`out/review/medicine_questions_examples.md`): "Realistic as shown". | [Ch. 7](07-children.md#acute-illnesses) |
| **An adolescent's cefalexin** (issue 54): RCH's regimen stays, one 500 mg capsule three times daily. | [Ch. 7](07-children.md#acute-illnesses) |
| **Type 1 diabetes diagnosed under 2 is on a pump** (issue 68): glargine "has not been studied in children below 2 years" (Australian product information). | [Ch. 7](07-children.md#type-1-diabetes) |
| **A food allergy recorded as anaphylaxis always brings an adrenaline device** (issue 59), as ASCIA recommends; other reactions keep their shares. | [Ch. 7](07-children.md#long-term-conditions) |
| **Peanut allergy after 2016 is 0.84 times as common** (issue 59): 2.6% against 3.1% at 12 months (Soriano et al., JAMA 2022), in place of a news report's 31% fall; egg is unchanged (9.0% against 8.9%). | [Ch. 7](07-children.md#long-term-conditions) |

### 2026-12-16

Each ruling was given on the research in
`research_notes/Children, November 2026/diabetes_admission.md` and the design
`docs/superpowers/specs/2026-12-15-diabetes-admission-design.md` (children's pull request 5a).

| Ruling | Where it applies |
|---|---|
| **A child goes home from the diagnosis of type 1 diabetes on injections, and a pump comes later**: one drawn for a pump changes to it at a clinic visit 6 to 12 months after the diagnosis. It replaces the pump from the day of diagnosis chosen on 2026-12-05; a child diagnosed under 2 keeps the pump from diagnosis (2026-12-15). | [Ch. 7](07-children.md#type-1-diabetes) |
| **The GP first sees the child within a week of discharge** (issue 67): the note of the diagnosis is that visit's, drawn 2 to 7 days after the discharge, and it words each medicine "(started in hospital)". | [Ch. 7](07-children.md#type-1-diabetes) |
| **The HbA1c falls over 6 months** from the value at diagnosis to the child's own level. | [Ch. 7](07-children.md#type-1-diabetes) |
| **Glucagon is on the medicine list** of every child with type 1 diabetes, from the diagnosis. | [Ch. 7](07-children.md#type-1-diabetes) |
| **The examples of the admission at diagnosis** (`out/review/diabetes_admission_examples.md`): "They appear realistic." The triage categories, the days in hospital, the results and the wording stand as shown. | [Ch. 7](07-children.md#type-1-diabetes) |
| **Intensive care for every severe ketoacidosis and any under 2** (RCH's rule): "Intensive care admission matches reality where available"; in remote hospitals the child is managed in the emergency department until stabilised, "but that is the exception". The exception is not drawn (the cohort has no remoteness). | [Ch. 7](07-children.md#type-1-diabetes) |

Two rulings on open issues, the same day:

| Ruling | Where it applies |
|---|---|
| **The diabetes letter keeps ISPAD's cut-offs** for the urine albumin/creatinine ratio and LDL cholesterol (issue 90), though the copied report flags by the laboratory's interval of the age and sex: the two may disagree. The ratio is judged as printed (3.0 is raised), and an LDL is "above the target", not "raised". | [Ch. 7](07-children.md#type-1-diabetes) |
| **An adult with food anaphylaxis always has an adrenaline device**, 300 microgram (issue 105), as a child has one (issue 59). | [Ch. 4](04-medicines.md#allergies-and-adverse-reactions) |

### 2026-12-17

Type 2 diabetes found during an adult's history (issue 20). Each was given on the research in
`research_notes/Open issues, November 2026/adult_onsets_type_2_diabetes.md` and the design
`docs/superpowers/specs/2026-12-16-adult-onset-diabetes-design.md`, which quotes them. All apply in
[chapter 3](03-conditions.md#type-2-diabetes-found-during-the-history).

| Ruling | Note |
|---|---|
| **The first raised HbA1c makes the diagnosis**, with or without symptoms. Red cell causes are excluded in every such patient, and the diagnosis stands until four normal results in a row, each at least 3 months apart. | **Departs from the Australian Diabetes Society**, which asks for a second test on another day. The maintainer calls it "not standard Australian practice (yet)" and rests it on what HbA1c measures and on 17 years of running a practice. |
| **A tenth of first raised results is overlooked** until the next routine collection. | No Australian figure; two US clinics had 6% and 14% undiagnosed after a year. |
| **Metformin by the HbA1c at diagnosis**: by 3 and 12 months 0.20 and 0.30 under 7.0%, 0.55 and 0.70 at 7.0–7.9%, 0.85 and 0.90 from 8.0%. | The split is a judgement that meets the Australian totals. |
| **The first year's care is complete**, as for every condition. | |
| **The example notes "read OK"**: GPs are diverse "and have very variable documentation habits". | The notes as drawn are in `out/review/`, not yet judged. |
| **Normal is an HbA1c under 6.0% without medicine**, and the share who reach it is the published one, 0.05. | About 50% in the maintainer's own practice, "probably not representative". |
| **An abnormal red cell check does not hold up the diagnosis.** Anaemia makes HbA1c "falsely low" and "will not falsely elevate a HbA1c - so diagnosis can be made if HbA1c high". | Replaces, for the diagnosis, an earlier answer of the same day, that with red cell anomalies only the trend counts. Iron deficiency is the exception to the direction: it raises HbA1c, but by about 0.1 percentage points and with no more results of 6.5% or over (two US national surveys), so the ruling holds there too. |
| **Where HbA1c is unsuitable, a fasting glucose or a glucose tolerance test makes the diagnosis**: "the standard approach". | Not built: it is for an HbA1c that is *not* raised in a patient with anaemia, and only a raised one is ever measured before a diagnosis (issue 114). |
| **One medicine is started at a time**, the others staggered "based on priorities / urgency". | Holds for the new patients: none of 315 starts two on one day. For the statin and the blood pressure medicine of issue 113. |

Chronic kidney disease, the same day (issues 20 and 116; the research is `adult_onsets_ckd.md` and
`adult_onsets_ckd_guidelines.md` in the same folder, the design
`docs/superpowers/specs/2026-12-17-adult-onset-ckd-design.md`). But for the last row, all apply in
[chapter 3](03-conditions.md#chronic-kidney-disease-found-during-the-history):

| Ruling | Note |
|---|---|
| **The handbook's 5th edition makes the diagnosis** ("yes, the 5th edition's"): two eGFRs below 60 over 3 months. | The 4th edition asked for three. |
| **Most first low results are not followed up by the handbook**: 0.15 by the handbook, 0.40 one repeat at about 3 months, 0.45 nothing until the next routine collection; 0.1 of confirmed results are overlooked. "I have the impression that your suggestion sadly matches reality." | From Li et al. 2025: 55.0% of 220,841 first low results repeated within 6 months, a quarter of repeats within 17 days. |
| **AusDiab's rate of new cases** ("yes"). | The only Australian table by age and sex; it makes more than half of the cohort's stage 3a new in three years. |
| **The tests at the diagnosis include a midstream urine for microscopy, culture and sensitivities that asks for casts, and the ultrasound is mostly normal.** | With a full blood count and lipids, from the handbook's "always indicated" list. |
| **An NSAID is stopped at the diagnosis**: "most definitely stop NSAID". | |
| **Albuminuria is staged by the 5th edition of Kidney Health Australia's handbook**: "use the 5th's". A2 from 3.0 mg/mmol, A3 above 30, for men and women alike. | `cohort.toml` had the 4th edition's cut-offs by sex (2.5 and 3.5, 25 and 35) under a citation of the 5th. They decide the action plan's colour, and so the days between collections, and whether a GP starts an ACE inhibitor or ARB on a nephrologist's advice. The laboratory's flag keeps the ranges by sex. Applies in [chapter 5](05-pathology.md#which-tests-are-done-when-monitoring). |

### 2026-12-18

Chronic kidney disease found during an adult's history (issue 20), on the four points the design
still asked about. All apply in
[chapter 3](03-conditions.md#chronic-kidney-disease-found-during-the-history).

| Ruling | Note |
|---|---|
| **0.8 of the ultrasounds at the diagnosis read as normal**: "0.8 will do". | The rest read as the cohort's report of chronic kidney disease does. |
| **An ACE inhibitor or ARB starts at the diagnosis** where the uACR is A2 or above, the potassium is below 5.0 and the patient takes neither, with electrolytes checked 1 to 2 weeks later ("yes"). | The rule confirmed on 2026-12-01 for a nephrologist's advice, now applied by the GP. Amended on 2026-12-25 (below): only where the blood pressure allows it, and then in 0.4. |
| **A pain management review always follows a stopped NSAID**, "where alternatives and ongoing needs get explored". Nothing replaces the NSAID on the day. | Built as a visit 2 to 4 weeks later, at which paracetamol starts where none is taken: the interval, the paracetamol and the wording are the builder's, to be judged on drawn examples (`out/review/`). The same review follows an NSAID stopped for the anticoagulant of a new AF (2026-12-30). |
| **The diseases that lead to kidney failure are to be modelled**: "the various types of glomerulonephritis, and especially APSGN which is very common in all indigenous communities in Australia". | A part of its own (issue 120). Until then the urine at the diagnosis shows no casts, no red cells and no growth (since 2026-12-24 red cells in some remote adults who had APSGN as a child). |

On the build and its drawn examples, the same day. All apply in
[chapter 3](03-conditions.md#chronic-kidney-disease-found-during-the-history).

| Ruling | Note |
|---|---|
| **The notes are acceptable, with one addition**: "what seems to be missing in the notes re CKD is the advice on staying well hydrated as well as salt restricted diet". | The note of the diagnosis now gives that advice. |
| **A patient with heart failure** "should get their fluid restriction advice reinforced along with advice on how to recognize signs of dehydration (darker urine, dry mucosal membranes, reduced skin turgor), as well as the salt restriction emphasized". | Their note says that in place of the advice to stay well hydrated. |
| **Diabetes and kidney disease found in the same history are both managed**: "A patient whose diabetes is also found in the same history should have his CKD managed as well." | Built: each course is played until it has read what the other did. |
| **An ACE inhibitor or ARB starts low**: "ACEi and ARAs should be started at low doses - for Irbesartan no higher than 150 mg (typically 75 mg even)". | Built as the lowest strength the PBS lists for the drug (irbesartan 75 mg), a reading the maintainer confirmed ("Unless there is a very good reason, always starting with a low dose is good practice"), for one a GP starts during the history: at the diagnosis and on a nephrologist's advice. Not yet for one started in hospital, and no adult dose is titrated (issue 123). |
| **About 15% fewer adults with kidney disease on record is acceptable.** | About half of those whose eGFR crosses 60 are not diagnosed before the history ends. |
| **The widened tolerance of one test is acceptable.** | `OUTLIERS` in `tests/test_treatment.py`: a short-acting beta agonist with COPD at seed 11, a sampling outlier. The permission the project's rules require for it. |

### 2026-12-19

On the causes of kidney disease (issue 120): the six questions of
`docs/superpowers/specs/2026-12-18-kidney-causes-design.md`. Nothing is built yet; each part gets a design of its own.

| Ruling | Note |
|---|---|
| **A remote practice is an option**: "Having the option (as CLI flag for example) to choose a remote area / predominant aboriginal population would be most helpful. It will require research regarding frequency." | Acute post-streptococcal glomerulonephritis belongs to such a practice; at published rates a city practice has almost none. The maintainer adds that their own experience leans to Cape York, the Kimberley and the Pilbara, so the figures come from sources. A design of its own. |
| **The order of the parts does not matter**: "whatever suits the background research and coding workflow best". | Taken: a cause for known kidney disease first, the remote practice researched beside it. |
| **A cause is drawn for those with kidney failure and those a nephrologist has seen.** | The patients ANZDATA and CKD.QLD describe. No source gives a cause for stage 3 in general practice. |
| **A glomerular disease with an eGFR of 60 or more comes in with the part that finds one in an adult.** | As kidney disease stage 1 or 2 by albuminuria, for those patients only. |
| **Post-streptococcal glomerulonephritis is managed by the protocol of the practice's state**: "the practice's state protocol makes it most realistic". | Where it is not notifiable, the child is sent to hospital and no contact is traced. |
| **An immunosuppressive medicine is on the medicine list**: "if immunosuppressive medication is prescribed, it needs to be mentioned in the medication list". | Proposed otherwise (the nephrologist's letter only); ruled against. |

On a remote practice (`docs/superpowers/specs/2026-12-19-remote-practice-design.md`), the same day. Its
step R1, the place and its people, was built on 2026-12-20.

| Ruling | Note |
|---|---|
| **The place, its people, and what a source gives**; "eventually we'll need (3) too for modelling scenarios". | Approach 2 of the design, in three steps. The remote clinic as a whole (who writes the note, what is tested at the bedside, who is flown out) is a later part. |
| **Discrete communities too**, not only the towns with a hospital. | The hospital each community sends its patients to was put to the maintainer as a list and confirmed on 2026-12-20. It is not used yet. |
| **Asthma, arthritis, depression and anxiety stay at national rates**: "rates except for backpain are about the same as per national figures in my experience, as you suspect likely due to underdiagnosis". | Surveys report them a third to half as often in remote areas. Back pain is the exception: which way and how far is asked with the step that sets the frequencies. |
| **The ages are those of the community's residents.** | Children 35%. The share with a chronic condition stays the user's knob. |
| **Albuminuria with a normal eGFR is a part of its own**, after APSGN. | A quarter of remote adults have it. |
| **Dialysis is not changed now**; "some (eg on Mornington Island) opt for peritoneal dialysis with all associated complications". | For the part that models dialysis in a community. |

On the cause of known kidney disease (`docs/superpowers/specs/2026-12-19-kidney-cause-design.md`), the same day.

| Ruling | Note |
|---|---|
| **Who is on an immunosuppressant: research first** ("run some background research"). | The session's table stays a proposal. The cause is built first, its medicines after. |
| **Prophylaxis and bone protection go with it**: "that's quite common". | Trimethoprim with sulfamethoxazole; calcium and vitamin D with long-term prednisolone. |
| **Rituximab is on the medicine list** though a hospital gives it. | "Six-monthly, renal unit", with no PBS item of the practice's. |
| **A diabetic or hypertensive cause is named in the letter only.** | A glomerular, inherited or reflux cause is a line of the problem list. |
| **The cause does not depend on age**, until the drawn examples show otherwise. | No source gives a figure. |

### 2026-12-20

On the cause of known kidney disease and on a remote practice, after the research asked for and the drawn examples.

| Ruling | Note |
|---|---|
| **Of the named causes only lupus nephritis has an immunosuppressant on the medicine list** ("accepted"): hydroxychloroquine 200 mg daily for all not on dialysis and a quarter of those on it, prednisolone 5 mg daily for a half and two fifths. | The research (`kidney_causes_advanced.md`) found no Australian figure and none off dialysis; guidelines avoid immunosuppression below an eGFR of 30. No mycophenolate or azathioprine, so no prophylaxis. Built. |
| **The cause follows published ages**: "median age seems wrong (too old) - please research and adjust. Lupus nephritis should follow published age distribution too". | The examples had a median age of 77. Built from ANZDATA's ages by cause, one clinic's causes by age and a United States registry's age and sex for each glomerular disease (`kidney_cause_age.md`): median 66, a named cause for every eligible patient under 45 and one in seventeen at 75 or more. Still older than a registry's patients, because the cohort's patients with an eGFR below 30 are old, as the community's are; the cohort's dialysis patients are too old (issue 129). The sex of each glomerular disease is used too: the session's call. |
| **The hospitals of the discrete communities are as the session listed them**: "Balgo to Halls Creek is correct, so are the others (from personal experience, I have worked in most of these locations)". | The list is in `2026-12-19-remote-practice-design.md`. |
| **Back pain in a remote community is mentioned but rarely presented for**: people "accept backpain as a consequence of heavy physical work and age - they mention it, but rarely present for it, at least not as the main reason for presentation unless it is severe sciatica, related to trauma, or similar"; in suburban practice it "is often the main reason for presentation and seemingly a very common cause for opiate dependence". | "Personal impression from working in those areas, I do not know whether it is representative." For step R2: fewer with back pain on the problem list and fewer on an opioid for it; the shares are proposed then. |
| **Dialysis depends on age**: "The redrawn examples look more realistic. Dialysis should depend on age". | Built the same day (issue 129). The share of patients at stage 5 who are on dialysis is the share of new kidney failure that was treated with dialysis or a transplant at that age (AIHW, 2021): 0.93 under 55, 0.85 at 55 to 64, 0.74 at 65 to 74, 0.18 at 75 and over; 0.50 over all ages, the flat share before. The session's calls: new cases stand for those living with stage 5, and the age is the patient's today. The dialysis patients' median age is 69 where it was 77; the registry's is about 65. |

### 2026-12-22

On the review of pull request 130 (the remote practice and the kidney cause).

| Ruling | Note |
|---|---|
| **High blood pressure and kidney disease in a remote community take the corrected figures**: "apply the new (and seemingly more correct) figures". | For the Aboriginal and Torres Strait Islander adults of a remote practice, by age (18 to 44, 45 to 64, 65 and over): high blood pressure about 5%, 36% and 45%, kidney disease about 2%, 13% and 24%. Built with step R2 the same day. |
| **Kidney disease is more severe in a remote community**: "all I can say with certainty is that the kidney disease stages tend to be more severe in all remote communities I have worked in, compared to non-remote ones". | The sources agree: 22% at stage 4 or 5 in the Territory's remote clinics, before dialysis is counted, against 13% in general practice. Built with step R2: 49%, 23%, 14% and 14% at stages 3a, 3b, 4 and 5. |
| **Half of those over 45 in a remote community have diabetes**: "yes, about matches (indigenous communities with very high morbid obesity rates)". | 15%, 53% and 55% at 18 to 44, 45 to 64 and 65 and over, from the clinic records of the Northern Territory. Built (step R2), by decade of age and sex as the source prints it. |
| **71 of 1,000 remote adults have an eGFR below 60, 5 of them on dialysis**: "I see possibly a bit more, but biased view (I see only patients presenting to the clinics, not the whole population)". | Built as proposed: the figures are of a whole population. |
| **New diabetes in a remote community by age**: "yes". | 3 to 37 a year per 1,000 people without it. Built (step R2). |
| **Back pain in a remote community on 0.55 as many problem lists (0.9 where not Very Remote), and 8% of those on an opioid**: "we can use those figures for starters until we have more solid evidence based figures". | Built (step R2). No source gives the opioid share: to be replaced when one does. |
| **Cherbourg, Woorabinda, Wilcannia, Brewarrina, Goodooga and Meekatharra are communities of a remote practice too**: "Add the four towns, they qualify", and, of the last two, "yes, please add them". | Built the same day: 31 communities. |
| **Some patients take an SGLT2 inhibitor though the PBS excludes the cause of their kidney disease**: "Happens on occasion, eg if heart failure the predominant factor in a patient's health - so yes, some will (rare)". | As built (issue 132): the medicine stays, and the nephrologist's letter does not give the kidneys as the reason. |
| **A twin and a same-name relative share one Aboriginal and Torres Strait Islander status**, in an ordinary cohort too. | Built the same day (issue 131). |

### 2026-12-23

| Ruling | Note |
|---|---|
| **The drawn patients of a remote community read like people the maintainer would have seen**: "yes". | The 14 of `out/review/remote_disease_examples.md` (step R2). |
| **The untreated LDL in diabetes is corrected**: "yes". | Built the same day (issue 133). The cause was a target read from the wrong table of the survey, which counts people who had not fasted as not meeting the LDL and triglyceride goals. The cholesterol shift goes from -0.95 to -0.75 mmol/L and the triglyceride factor from 1.7 to 1.35. |
| **How skin sores are treated in a remote community**: "skin sores in juveniles are usually treated with intramuscular penicillin, in adolescents and adults more often with Flucloxacillin. A small number of resistant strains are usually treated with either cotrimoxazole or clindamycin". | Built the same day for children (issue 120, step R3; `data/skin_sores.toml`); adults have no visit for an acute illness. The session's shares: the design's "Skin sores, as ruled". The remote manuals give the injection or trimethoprim with sulfamethoxazole at every age; the ruling is followed. |
| **Acute post-streptococcal glomerulonephritis in a remote practice, as proposed**: "yes to all". | Built for the child who has it the same day (`data/apsgn.toml`), and for the household on 2026-12-23 (brothers and sisters who are patients; none in New South Wales, by the ruling of 2026-12-19 above); the adult who had it on 2026-12-24. Step R3's other questions: 390 cases a year per 100,000 First Nations children under 15 in Cape York and the Torres Strait and 155 elsewhere; penicillin for the household by each state's rule, and at 1 to 17 in Queensland, whose manual has none; weekly blood pressure and urine until a review at 6 to 8 weeks in Queensland as in the Kimberley, completed by 57% in every state; one adult in twenty had it as a child; the draft notes, and the shares by which skin sores are treated, read right. |
| **Kidney disease is documented by KDIGO** where the urine albumin stays raised and the eGFR is normal (2026-12-24): "Diabetes, hypertension, heart failure and glomerular diseases are the major chronic causes. The clinical pattern guides further testing rather than establishing the diagnosis by itself. Document CKD according to KDIGO". | Built the same day for the adults who had post-streptococcal glomerulonephritis as a child, the question it answers (`cohort/kidney_albuminuria.py`): two raised ratios three months apart, "CKD G2 A2 by KDIGO, cause not established", the possible causes named, ultrasound and urine microscopy asked for. For everyone else it stands for the part on albuminuria with a normal eGFR (#134). |
| **White 2001's shares of raised urine albumin are not for older adults** (2026-12-24): "No, needs some research". | Replaced by the counts of Hoy 2012 by age and sex up to 39 (the maintainer supplied the paper); from 40 on the shares of 30 to 39 (accepted the same day, below). |
| **Three points of the adult who had post-streptococcal glomerulonephritis as a child** (2026-12-24): "yes to all 3". | The shares of raised urine albumin from age 40 on stay those of 30 to 39. The urine at the diagnosis shows red cells in 13.0% of men and 18.8% of women (Hoy 2012). The GP refers to a nephrologist by KDIGO, who answers with a letter (`cohort/kidney_referral.py`): a ratio that stays above 70 mg/mmol, 30 or more with red cells, or an uncertain cause. The session reads "uncertain" as none of diabetes, high blood pressure and heart failure on the problem list, since every note says "cause not established". |

### 2026-12-25

| Ruling | Note |
|---|---|
| **Albuminuria with a normal eGFR: everyone who has a yearly urine albumin/creatinine ratio is followed by one rule** (the design's question 1, as proposed). | A first raised ratio is repeated or left, and kidney disease is recorded by KDIGO once it has stayed raised for 90 days. Every adult with diabetes and no kidney disease has other results for the same seed (issue 134; `docs/superpowers/specs/2026-12-24-albuminuria-design.md`). |
| **Of people with high blood pressure alone, 0.15 have a yearly ratio** (question 2, as proposed). | Near practice (about 13%), the same people every year. No Australian figure for high blood pressure alone was found. |
| **A first raised ratio is repeated at about three months in 0.30; 0.55 stays for the adults who had post-streptococcal glomerulonephritis as a child** (question 3). | Li 2025 counted 30.3% repeated within 6 months. The 0.55 for those adults is the maintainer's judgement: the design proposed 0.30 for them too. |
| **The diagnosis is passed over in 0.1 until the next raised ratio, but in none of the adults who had post-streptococcal glomerulonephritis as a child** (question 4). | The share ruled for a low eGFR. The exception is the maintainer's: the design proposed 0.1 for them too. |
| **Of those tested whose ratio is usually raised on the first day of the history, 0.25 have kidney disease on record already** (question 5, as proposed). | General practice's share at any stage (Kitsos 2019); none for stages 1 and 2 alone was found, and 0.25 is more likely too high than too low. |
| **The remote community's three figures** (question 6, as proposed, "all three"). | With diabetes 50% raised on one test (Hayes 2025); all adults 16% at 18 to 34, 36% at 35 to 54 and 50% from 55 (a judgement); those without diabetes or kidney disease tested in a year with a chance of 0.25, and 0.31 from 55. About one adult in five then has kidney disease found by the ratio within three years, and 48% of those with diabetes and no kidney disease. Built the same day (step K2; `[rates.albuminuria]` of `data/remote.toml`), every figure read again at its source: one adult in six is found by the ratio in three years (1,512 of 9,077), 36% of those with diabetes, with another 11% known when the history begins. Changed the next day (below): one in twelve found (740), 13% of those with diabetes, with another 27% known. |

### 2026-12-26

| Ruling | Note |
|---|---|
| **The remote community's kidney disease is to match what is published** (of step K2's calls): "Research the rate of kidney disease in remote adults a bit more and make the figures match accordingly." | As first built everyone with diabetes had a ratio every year, and the practice had kidney disease on record for 15% of its Aboriginal and Torres Strait Islander adults on the first day and 32% on the last. Now those with diabetes have a ratio at a chance of 0.54 a year (AIHW nKPI PI18: 53.5% and 54.2% of the regular clients with type 2 diabetes of Remote and Very Remote services in 12 months): 20% and 29%. What still did not match (35% of these adults have kidney disease where the Territory estimates 26.7%, and its records code 10%) was researched and ruled the same day (below). |
| **The share known when the history begins is to come from published figures** (of the same calls): "please research actual figures, I'd estimate them much higher". | 0.6 of those with diabetes whose ratio is usually raised and 0.2 of the others, in place of 0.25 and 0.06 (`[rates.albuminuria.known_at_start]` of `data/remote.toml`). A judgement of the session from three figures: 39% of the Aboriginal adults of the Northern Territory with kidney disease have it coded (NT Health 2022); 72% of those whose record shows it have a coded diagnosis (Chen 2022, a sample chosen for kidney disease); 49% of those with it have diabetes (CKD Consortium 2025). The other reading is 0.72 for everyone with diabetes. |
| **Three of step K2's calls are accepted**: no factor on the ratio below 1 ("acceptable"), a chance at each routine collection and not in each calendar year ("acceptable"), and that an uncertain cause refers everyone found with neither diabetes, high blood pressure nor heart failure ("reasonable"). | The design's "As built: K2", calls 2, 4 and 8. |
| **An ACE inhibitor or ARB starts at a new diagnosis of kidney disease only where the blood pressure allows it** ("Raised pressure, or A3"): with high blood pressure on record or 130/80 and over at the visit; with A3 at a normal pressure too; never with a systolic under 100. Everyone else starts none, and the note says why. | Amends the ruling of 2026-12-18, which started one whatever the pressure. Kidney Health Australia's algorithm (handbook, 5th edition, page 53) starts none below 130/80; KDIGO 2024 and NICE name no pressure; no trial tested A2 at a normal pressure, and the Australian product information does not cover it (`acei_arb_normal_blood_pressure.md`). The 100 is KDIGO 2021's "excessively low"; no document gives a figure for starting. |
| **Of those who may start, 0.4 do at that visit** ("0.4"). | As measured overseas: 40.9% within six months of a raised ratio in Pennsylvania, 27% to 45% within a year in Stockholm. No Australian figure was found (`acei_arb_use_in_diabetes.md`). For the rest the note records the raised ratio and starts no medicine. |
| **Adult risk factors: the nine recommendations of the design accepted** ("the 9 recommendations accepted"). | Smoking, height, weight, BMI and alcohol, drawn after the conditions and given them, city and remote (`docs/superpowers/specs/2026-12-25-adult-risk-factors-design.md`). Smoking is built (step S1); the others wait for ABS tables. |
| **Advice to stop smoking is not recorded at every visit, and medicines are often used**: "while recommended, not every visit will record smoking cessation advice, and medications (such as Varenicline or Nicotine replacement) are often used". | Amends the design's ruling 8, which had advice at every review and no medicine. Advice at 49% of reviews (65% remote); 8% of smokers a year start a medicine on prescription (17% remote). The figures are from surveys and PBS supply ([chapter 4](04-medicines.md#medicines-to-stop-smoking)); those for advice wait for the maintainer's look. |
| **8% of smokers a year start a medicine to stop on prescription, 17% in a remote community** ("Keep 8% and 17%"). | Kept as built. The 8% rests on two supplies of nicotine patches a person; the 17% is from a national survey of 2012–13. |
| **What a remote practice has on record of kidney disease stays as built**: "leave both as they are for the remote practice". | Asked for first: "more background research is needed to resolve the still not matching issues. I cannot answer those from personal experience alone, we need more statistics" (`albuminuria.md`, section 7). Much of the gap is the cohort's own surplus of chronic disease: drawn as residents (`--chronic-share 0`) 26% have kidney disease, not 35% (the Territory, towns included: 26.7%), and the practice has it on record for 14% on the first day and 21% on the last, not 20% and 29%, where the shared record of the Fitzroy Valley's communities had 17% and 19% at these ages (2011, Davis 2015) and that of a community with screening 29% (Gador-Whyte 2014). (When the maintainer ruled, the session had called this "a third of the gap"; against the Territory's 10% it is three fifths on the first day and two fifths on the last.) The two that stay: every usual eGFR under 60 when the history begins is on record, where general practice has a term for 16% at stage 3a to 65% at stage 5 (Kitsos 2019); and a raised ratio alone is on record for 38% of the residents who have it on the first day and 71% on the last (41% and 73% in a default cohort), where no remote clinic's figure was found. The first is the cohort's design in every practice, and for the whole cohort it is not ruled (issue 152). |

### 2026-12-27

| Ruling | Note |
|---|---|
| **A glomerular disease found in an adult comes at its published rate, with a multiplier on the command line**: "Published rates, plus a multiplier on the command line is a good idea, we go for that". | Issue 120, part D; built the same day for both (`--glomerular-disease N`): IgA nephropathy is step D1, ANCA-associated vasculitis step D2. At the published rates about one default cohort in six has a patient with new IgA nephropathy or ANCA-associated vasculitis, so a user who needs them to test a program raises the rate. The rates are in the next ruling. |
| **The eight recommendations of its design are accepted**, "at least until either of us can gather contradictory evidence". | `docs/superpowers/specs/2026-12-27-glomerular-adult-design.md`, "Ruled": IgA nephropathy at 1.41 per 100,000 adults a year and ANCA-associated vasculitis with kidney disease at 0.93 per 100,000; visible blood first in 1 of 4; the GP orders C3, C4, ANCA and anti-GBM before the referral; no biopsy report to the GP; corticosteroids for 0.4 of those with IgA nephropathy whose uACR stays above 70; an ACE inhibitor or ARB for 0.86 of those with IgA nephropathy, where 0.4 stays for any other new kidney disease; vasculitis to hospital the day the creatinine is known, its ANCA back days later; the draft notes. Evidence against any of them reopens it. |
| **Trimethoprim with sulfamethoxazole beside prednisolone is not left out by rule for a patient on warfarin or spironolactone**: "for each case pros and cons have to be weighed". | Only an allergy to sulfonamides leaves it out, as built. |
| **A uACR above 1,000 mg/mmol is acceptable in IgA nephropathy**: "I see those, and the rate does not seem out of ordinary". | About one usual ratio in forty; no cap. |
| **The wording where no ACE inhibitor or ARB, or no corticosteroid, is started reads right**, "as far as I could see". | The notes and letters of IgA nephropathy, judged on the drawn examples. |

### 2026-12-29

| Ruling | Note |
|---|---|
| **Atrial fibrillation diagnosed during the history: Australia's rates before England's**: "try and find Australia's rates". | Issue 20; `docs/superpowers/specs/2026-12-28-adult-onset-atrial-fibrillation-design.md`, "Ruled by the maintainer". A second search reached no Australian table; the maintainer then supplied the one that exists (Briffa 2016, Western Australia's first-ever admissions by three age bands, and by sex). Its rates run 1.3 to 1.4 times England's table at each band. What follows from that was ruled in the second round (below, the same day). |
| **The age at onset is to become a chance for each year of life, for every diagnosis**: "Eventually we'll need to adapt a more realistic distribution for all diagnoses (probability of onset for each year of life, when drawn is when the diagnosis starts). Perhaps we should start that already now, since retrofitting will be even more work." That nearly everyone with atrial fibrillation at 55 to 64 is newly diagnosed is accepted "for now". | The ways to do it are in the design, "The age at onset, for every diagnosis"; the choice was ruled in the second round (below, the same day). |
| **Where atrial fibrillation is first found is accepted**: the GP 0.30, the emergency department 0.15, admitted for it 0.15, during another admission 0.40, and the GP's route built first. "Not out of line: I do not have exact figures, but sounds realistic from what I see". | A judgement from England and Alberta; no Australian split exists. |
| **How the GP finds it is accepted**: "looks about right". | 0.4 without symptoms; the ECG in the practice that day, in the note; a rate over 110, signs of heart failure, syncope or chest pain go to hospital; a patient under 65 with symptoms waits for the cardiologist's step. |
| **A coagulation profile is asked for where an anticoagulant is considered**: "when considering anticoagulation, I would usually add a coagulation profile too". **A Holter only for a rare one-off episode that ends by itself**, "eg after ethanol excess in people who usually do not drink much alcohol". | No such episode is drawn yet, so no Holter in the GP's route. The echocardiogram for everyone and the other tests stand as put. What the profile holds was ruled in the second round (below, the same day). |
| **The stroke risk is weighed against the bleeding risk in everybody**: "balance CHA2DS2 risk against HASBLED in everybody. Of those, where thromboembolic risk outweighs bleeding risk, much less for < 1: go in line with the Australian guidelines". | Both scores are counted for every new patient. The Australian guideline (2018) says bleeding scores should not be used to avoid anticoagulation; the weighing is the maintainer's judgement. The rule and the share at a score of 1 were ruled in the second round (below, the same day). |
| **The anticoagulant and its dose are accepted**: "OK - initial loading depending on indication". | The cohort's PBS shares of the three direct anticoagulants; the label's dose, not the lowest strength; warfarin only where the eGFR allows none. Atrial fibrillation has no loading dose (the session's reading). |
| **Rate control is accepted**: "These are usual starting doses already". | From a rate of 90: metoprolol tartrate 25 mg twice daily; diltiazem controlled release 180 mg daily with asthma; digoxin 62.5 micrograms daily added to a beta blocker already taken. |
| **An antiplatelet and a regular NSAID stop when the anticoagulant starts, as the routine**: "Routinely yes - there are special high risk cases where antiplatelet needs to continue, with gastric protection eg PPI". | The exception is a recent stent or acute coronary syndrome (Australian guideline, 2025); no adult of the cohort has one with a date, so it is built with the first such event. |
| **The review after the diagnosis and the four example notes are accepted**: "Yes". | The design's question 10. |
| **The rates of new atrial fibrillation are England's table times 1.35**: "yes". | Second round, the same day (`docs/superpowers/specs/2026-12-28-adult-onset-atrial-fibrillation-design.md`, "The open points, ruled"). Western Australia's level at each of its three age bands (Briffa 2016), with England's split by sex and its finer ages. |
| **The age at onset is drawn from yearly rates, given that the patient has the condition, with a term for the deaths of a condition that shortens life; atrial fibrillation first, at 0.07 a year**: "yes". | Who has a condition stays as drawn. The other fifteen conditions follow in a step of their own, which moves the onset of every adult with a chronic condition once. |
| **The coagulation profile is PT, INR, APTT and fibrinogen; the laboratory varies**: "yes - lab depends. In the hospital settings I work in it is usually the Queensland Health affiliated pathology, in private practice more often Symbion or Sullivan & Nicolaides". | The intervals of the three new tests are a call of the session, owed (below). |
| **The bleeding score is weighed against the stroke score (HAS-BLED higher than CHA2DS2-VA) and refuses nobody by itself**: "b - but not as a blanket exclusion of anticoagulation. More a careful weighing of risks and benefits, taking the patient's risk profile into account. In my remote communities, risk of head injury is often very high (e.g. falling off horses) and patients then tend to side on opting out of anticoagulation. In more sheltered urban communities patients risk assessment is likely different". | Both scores in every deciding note; fewer start where the bleeding score is the higher. **Fewer start in a remote community**: recorded for the remote step, which the first step of the design leaves out. |
| **An anticoagulant is started far less often at a score of 1 (0.2) than at 2 or more (0.85); none at 0**: "score of 1 or less (males), 2 or less for females. The most recent edition of the Australian Therapeutic Guidelines states that for males with a score of 1 and females with a score of 2, evidence of benefit for anticoagulation is less strong - should be considered but not blanket recommended". | Those scores carry the point for female sex; without it (CHA2DS2-VA, the cohort's) both are 1. The 0.2 was put for "much less"; Australian general practice measured 56.7% at moderate risk (Bezabhe 2021), so this is the maintainer's judgement. Therapeutic Guidelines is the maintainer's citation; the session could not open it. |
| **Fewer start from 85, and fewer still with dementia**: "Fewer - 85+ with dementia falls more into the 'rationalising anticoagulants in palliative care' cluster where the recommendation is much less strong - also because their bleeding risk (fractures, head injuries) is much higher". | The share from 85 is a call of the session, owed (below). No adult of the cohort has dementia on record, so that part waits for the first who does. |
| **An echocardiogram is not repeated within 24 months unless it is needed** (a new atrial fibrillation is such a need: 2027-01-01): "echo is repeated more often as needed - for example, a decompensating heart failure without obvious reason, else the 24 months holds". | On the plan of the first step, the same day (`docs/superpowers/plans/2026-12-29-adult-onset-atrial-fibrillation-f1.md`, call 6). A patient newly found in atrial fibrillation with an echocardiogram on record in the 24 months before has no second one. The repeat at an unexplained decompensation of heart failure is not built: it belongs to heart failure, the next onset. |
| **Digoxin alone for the rate is accepted for now; more than one medicine for the rate is not unusual**: "Digoxin as monotherapy OK for now, but not unusual to require more than one drug for rate control". | The plan's call 7. A patient who already takes digoxin gets nothing more for the rate, and one who takes a beta blocker gets digoxin beside it. A second medicine added later because the rate stays fast is not built (the design's non-goals). |

### 2026-12-30

| Ruling | Note |
|---|---|
| **A history follows its chronology: one beta blocker is changed for another, never a second one added**: "a patient's history must match chronology. If a beta blocke is introduced for rate control at an earlier time, it may be changed to a different one (e.g. with more emphasis on heart failure rather than rate control), but not a second one added. The future must not inform the past - it must be the other way around." | Issue 20, while step F1 was built. The medicine the GP started for the rate stops on the day the record's own medicine of the class starts, "changed to" that drug, or "dose changed" where the drug is the same and the strength or directions differ; an identical prescription runs on (`kidney_diagnosis.with_started`). A beta blocker of the record takes over from the diltiazem started for the rate too (built 2026-12-31). The two wordings are a call of the session, owed (below). What the ruling means for the anticoagulant is two rows down. |
| **The terms of the PBS supply data are accepted, for diltiazem's items**: "Yes, accept the PBS DAte of supply terms and download as required". | The release of 2025-26 was fetched and the medicines alone computed again: the 33 tables there were came out identical, and one was added (`[medicines.rate_ccb]` of `cohort_calibration.toml`). The date at the head of that file is unchanged. |
| **The anticoagulant is chosen, and later changed, by the kidneys of the day**: the maintainer answered from the guidelines. In stable kidney disease with atrial fibrillation apixaban is an option at a clearance of 25 to 29; at 15 to 24 rivaroxaban alone is within its label, with a specialist's review; warfarin is the oral alternative. "Reassess before the next dose" when the creatinine changes quickly, as neither clearance nor eGFR is reliable then. On dialysis, weigh again whether an anticoagulant is of benefit. | On the question whether the kidney function of the start alone should decide. Built the same day (`fibrillation_course.barred`): no later eGFR informs the choice, the first result below the limit changes the drug, a result that a hospital stay still moves changes nothing. The eGFR stands for the clearance, as no adult has a weight. A GP starts no rivaroxaban below 30 without the specialist, so warfarin follows apixaban. The dose is not reduced later (#123), and the benefit on dialysis is weighed by the two scores alone. The guidance on a clot in the leg or lung waits: no patient has one. |
| **Paracetamol starts at the pain management review whatever the record starts later**: "yes"; "usually paracetamol would be started - and that record has to stay congruent with later records (either ceased or continued, but not prescribed twice)". | In the courses of atrial fibrillation and of chronic kidney disease (`kidney_diagnosis.with_started`): an identical later prescription is the same one running on; another strength, or paracetamol with codeine, takes over that day. |
| **An NSAID may be stopped twice**: its end "should make sense chronologically, though it is not unheard of that a hospital or clinic ceases it, the patient doesn't, and the GP on review ceases it again". | The review as built stands. The patient who goes on taking it waits for the hospital's route (step F2; issue 165). |
| **No fibrinogen below 1 g/L without a cause**: "without a cause, a GP would not expect such low fibrinogen but start investigating for causes, such as haemorrhage or liver failure. Below 1, withholding anticoagulation would be considered. At 0.6 without a credible cause found, urgent haematology referral would follow". | Built as a floor of 1.0 (`coagulation.LOWEST_FIBRINOGEN`), as no patient has a cause. With the first condition that is one, the GP's steps come too (issue 165). |
| **The review of a new atrial fibrillation repeats what the echocardiogram found and acts on it**: "Yes, the note should repeat the findings and action should be taken". | The report's conclusion, whole. A severe aortic stenosis is referred, as the report recommends; a thrombus is discussed with the cardiologist that day; for a reduced ejection fraction a cardiology review is requested, which is the session's call. |
| **The yearly review and another visit of the day are one consultation**: "Yearly review would include the review of the day, so only one consultation (unless the yearly review is handled by a different clinic)". | For every course (`one_consultation.py`): 3 days of 100,000 adults, two of them a new kidney disease. No other clinic writes a yearly review in a cohort. |

### 2027-01-02

| Ruling | Where it shows |
|---|---|
| **A treated pulse in atrial fibrillation can be over 110**: "a pulse can definitely exceed 110 in treated and rate controlled AF - just less probable than when not treated. That said, I do not know the risk ratio of that". | The pulse of a later note of a new atrial fibrillation varies by a standard deviation of 9, not 3 (ORBIT-AF: 9.7 within one patient, <https://doi.org/10.1161/JAHA.115.002031>). At 110 or over after the first two weeks of treatment: 0.8%, where it was none; 1.2% of that registry. |
| **The plan of step F2 is approved**, to be built in one session with a reviewer at the end. Its readings stand: who a hospital starts on an anticoagulant (0.6, 0.8 and 0.6), and no digoxin beside a beta blocker that the stay starts. | `docs/superpowers/plans/2027-01-01-atrial-fibrillation-hospital.md`. |
| **Of those who come to hospital for a new atrial fibrillation 72% have a rate of 100 or more**, with those a GP sends in: "Likely close to reality, recommendation accepted". | Built the same day. The curve is the one of 2027-01-01; the rates of those who come by themselves are lower, to leave room for the GP's. It was 0.80 in a city and 0.85 elsewhere. |
| **A slow pulse in atrial fibrillation has a consequence**: "Pulse persistently below 50 would usually trigger clinical review and most likely reduction or cessation of rate limiting medication. Below 40, investigations would certainly start regarding causes beyond rate reducing medication - ?AV block. As a one off (first pulse below 50), at the very least the medication woudl be reviewed". | Built the same day (`docs/superpowers/specs/2027-01-02-slow-pulse-design.md`, its four steps approved). Most slow pulses were an error and are gone: 1.0% of later ones are below 50, where it was 7%. |
| **A medicine for the rate at its starting dose stops where the pulse stays below 50**: "yes, most of us would stop it at that stage". A higher dose is reduced. | Built the same day. It needs two slow pulses in a row on a medicine: two patients in 250,000 adults. |
| **With heart failure the GP calls the cardiologist before the beta blocker is reduced**: "yes, absolutely. We often would just pick up the phone and briefly discuss options with the cardiologist there and then". | Built the same day, in the same step; the note says so. |
| **The drawn examples of a hospital's find "appear realistic"**, also one medicine in the emergency department: "One off medication in ED and leaving decision on regular medication to GP is not that unusual". | The summaries stay as they are. A patient who gets one dose there and no regular medicine is not built, as no share is known. |

### 2027-01-01

On questions 7 to 25 of the drawn examples of a new atrial fibrillation (issues 20 and 165), put in small groups.

| Ruling | Note |
|---|---|
| **Warfarin's first weeks are shown**: "Build CARPA's schedule". | The INR climbs from the patient's own to its range over one to two weeks; it is tested daily for five days, twice weekly until stable, weekly for four weeks, then monthly. The strength of the tablet stays. It holds for everyone who begins warfarin in the history ([chapter 5](05-pathology.md)). |
| **Only clear abnormalities are repeated**, by 1.65 times the variation within one person, with three exceptions. | Known kidney disease: creatinine, urea and eGFR are never repeated, a potassium or sodium past the margin is. No known kidney disease: every eGFR below 60 is repeated. A short APTT and a low PT, INR, creatinine or urea never are. The note says which results are repeated, which are minor and which belong to known kidney disease, in words the maintainer read and accepted ([chapter 3](03-conditions.md#atrial-fibrillation-found-during-the-history)). |
| **Every new atrial fibrillation has an echocardiogram**: "new onset of AF is a good reason for repeating (investyigatiing for atrial throbus)". | However recent the last one. It amends the ruling of 2026-12-29 on 24 months, which still holds for the routine one of heart failure after it. |
| **Where no medicine for the rate starts**: "no ate control required at this stage", or for a patient on digoxin, say, "no further rate control medication required at this stage". | "No rate control required at this stage"; the note names the medicine already taken: "rate under 90 on metoprolol tartrate: no further rate control medication required at this stage". |
| **Diltiazem is "CR 180 mg"** in the notes and on the medicine list. | The release form is part of the strength, as "XR" is for other medicines. |
| **The kidney tests on a direct anticoagulant stay as built**: about yearly, and about every six months from an eGFR of 30 to 50. | The design's "at least yearly" is worded so now. |
| **Atrial fibrillation may bring its own hospital admission "in a limited number of cases"**: "at least rural and remote GPs like myself will manage AF without hospital admission, and only refer for an echo (because in most cases a TOE will be required, not the TTE that many like myself can do themselves)". | Step F2, built 2027-01-02. The shares were ruled the same day, below. |
| **City GPs have more of it found and managed by hospitals**: "It is highly like that urban GPs will have more hospital based diagnosis and management. However, I do not have any reliable numbers". | Step F2, built 2027-01-02. Two sets of shares, one for city practices and one for the others: below. |
| **The transoesophageal echocardiogram goes with reversal**: "new diagnosis of AF -> chronicity unlikely -> patient suitable for reversal -> rule out clot -> ifnot doable within a few days, anticoagulate - and then TTE will suffice". It is preferred for a new onset, but slots are few, some patients do not consent, in some the anaesthetic is the greater risk, and it is "pointless in patients where there is no good indication for reversal (eg the very old, people with known dilated atrium)". | Not built. The shares are to come from published numbers, not from the maintainer's own referrals, which are "quite selective". The transthoracic echocardiogram of step F1 stays. |
| **Who first finds a new atrial fibrillation, in the city and outside it** ("accepted"): city practices, the GP 0.45, the emergency department 0.15 (sent home), admitted for it 0.15, during another admission 0.25; elsewhere 0.60, 0.15, 0.10 and 0.15. | Step F2, built 2027-01-02; every practice counts as outside the city until the suburb list has the remoteness area. They replace the one set of 2026-12-29. The city's are near England's figures; the difference follows Victoria's ambulance patients, whose odds of an admission outside the cities were about 0.6 of those in them. |
| **The remoteness area of the Bureau of Statistics is added to the suburb list**: "ABS remoteness adding is a good idea". | Not built: the last part of step F2. Its website is offline until 4 January 2027. |
| **Reversal of the rhythm is a step of its own, F3, directly after F2**: "yes". | The transoesophageal echocardiogram, an anticoagulant first where it cannot be done within days, cardioversion and the return to sinus rhythm, for the patients of GPs and hospitals alike. Until then no patient is cardioverted, and the hospital's summaries will under-represent it. The shares put for it (the echocardiogram for 0.40 of the suitable in cities, 0.20 elsewhere) are ruled with it. |
| **The design of step F2 is approved**: "I approve the design". | `docs/superpowers/specs/2027-01-01-atrial-fibrillation-hospital-design.md`. Built 2027-01-02, but for the remoteness area. |
| **Atrial fibrillation found during another admission is found at a pneumonia, for now** ("Agreed"). | 0.55 of them: at the admission they have, or at a pneumonia that comes with it. The other 0.45 wait until the cohort has operations and heart attacks. |
| **A hospital starts the anticoagulant for most of those who consent and whose stroke score is above the bleeding score**: "In the hospitals I work in, the majority gets started on an anticoagulant for those patients who consent and thromboembolic risk score exceeds bleeding risk; other cases are usually referred back to the GP to discuss options and risks in more detail". | Step F2. Who gets one in the end stays as ruled on 2026-12-29. The session reads "the majority" as 0.6 in the emergency department and during another admission, and 0.8 when admitted for it; accepted 2027-01-02. |
| **Accepted as built**: "rate controlled" right under 110; 14 days between a medicine for the rate and the review; 8% already on a beta blocker; nobody diagnosed under 18; "changed to" and "dose changed", with no note; the three titles; "the patient prefers not to start one"; "the bleeding risk was weighed against the benefit". | Questions 11, 12, 14 to 16, 21 to 23 and 25. |

## Standing rules of the project

These are not dated rulings but the maintainer's standing rules for the generator, from the
project's working instructions:

- Everything generated is synthetic. No real patient data enters the repository or a cohort.
- Licensed reference data (PBS Schedule, SNOMED CT-AU and AMT, RCPA SPIA, full LOINC) is never
  committed or redistributed, and a generator refuses what the terms do not allow.
- Structured first, then rendered: every fact a document states comes from the record; no model
  writes facts, and codes never pass through a model.
- No priority bands: the expected band is a clinician's judgement, never written by the generator.
- Every clinical parameter cites its source or is marked a judgement or knob; none is changed to
  make a test pass, and none is invented unasked.
- The same seed gives the same cohort.

## Decisions owed

These wait on the maintainer. Each is marked where it is used, and listed in
[docs/ROADMAP.md](../../ROADMAP.md#decisions-owed).

| Decision | Detail |
|---|---|
| **Atrial fibrillation found during an adult's history** (issue 20) | Ruled in two rounds on 2026-12-29; step F1, the GP's route, is built (2026-12-30). The 25 questions at the head of the drawn examples (`out/review/adult_af_onset_examples.md`) are all ruled and built (2026-12-30 and 2027-01-01, above). To judge: the calls listed in the design's "As built: F1" (`docs/superpowers/specs/2026-12-28-adult-onset-atrial-fibrillation-design.md`). Of the plan's nine these are open: which year before today a year of life is; where the onset of a patient under 65 with symptoms falls; blood collected 1 to 3 days after the diagnosis; PT as the INR times 11 seconds, and how APTT and fibrinogen vary; the pulse of a later note; the words at a score of 0; the treatment targets' test leaving out these patients. Of those made while building (10 to 22), above all what the review does about an echocardiogram. Four are new (23 to 26): the sentence that no atrial thrombus is seen, the words where nothing is repeated, an INR that is stable after the same two weeks for everyone, and an earlier echocardiogram's findings carried into the new one. Two values are the session's as well: the intervals of PT, APTT and fibrinogen, and the share of 0.63 who start from 85. Found beside it: issues 160, 161 and 162. |
| **Atrial fibrillation found by a hospital** (issue 20, step F2) | Built 2027-01-02, but for the remoteness area. The drawn examples and the rate on arrival are ruled (2027-01-02). To judge: the calls in the design's "As built: F2" (`docs/superpowers/specs/2027-01-01-atrial-fibrillation-hospital-design.md`), and those of a slow pulse (`docs/superpowers/specs/2027-01-02-slow-pulse-design.md`), with its drawn examples (`out/review/adult_slow_pulse_examples.md`). |
| **A remote practice** (issue 120) | Ruled; step R1 (the place and its people) is built (2026-12-20). To judge: the session's calls of R1 (chapter 2, "A remote practice": a resident with no stated status counted as likely as the others, one set of ages for all communities and patients, the split at 85, the residents' sex shares, the clinic's name), and a drawn cohort (`--remote Aurukun`). Step R2 (diabetes, high blood pressure, kidney disease, back pain) was ruled and built on 2026-12-22. To judge: its calls (the design's "As built: R2": who has the rates when the status is not stated, dialysis by age, Cherbourg); the drawn patients were approved on 2026-12-23. Step R3, acute post-streptococcal glomerulonephritis, is ruled (2026-12-23) and built (`docs/superpowers/specs/2026-12-23-apsgn-design.md`): skin sores, a case, the household and the adult who had it as a child. To judge: the drawn examples (`out/review/remote_apsgn_examples.md`, `out/review/remote_skin_sores_examples.md`); the case's calls (the design's "As built: the case"); the session's calls (the design's "As built: skin sores": the visits a year, 28 days between them, clindamycin from 15 kg, children with no status recorded); and whether the injection should be 7 in 10, as an audit of 15 clinics counted, and not the accepted 9 in 10. The household is built (2026-12-23). To judge: its examples (`out/review/remote_household_examples.md`) and its calls (the design's "As built: the household": the household comes for 43 cases of 68, within 5 days; skin sores in 44.5%; no injection within 28 days of another; a contact's blood pressure; nobody in New South Wales, and whether every child there should go to hospital). The adult is built (2026-12-24). To judge: the examples (`out/review/remote_apsgn_adult_examples.md`) and the calls (the design's "As built: the adult"), above all what counts as an uncertain cause for a referral, and whether the nephrologist's letter should speak of a biopsy or serology. Each figure of `remote_practice.md` is checked at its source before it becomes a parameter. |
| **The cause of known kidney disease** (issue 120, part A) | Ruled and built. To judge: the redrawn examples (`out/review/kidney_cause_examples.md`), above all whether the ages now read right (median 66; it was 78), and the session's calls in making the cause follow age: the sex of every glomerular disease, the quartiles read as a normal distribution, the patient's age standing for the age at the start of dialysis, a clinic's chart measured by its pixels, and the clinics' shares for a patient at stage 5 who is not on dialysis. Dialysis depends on age since 2026-12-20 (issue 129); to judge there: the session's two calls (new cases stand for those living with stage 5; the age is the patient's today), and whether what is left matters (a median age of 69 on dialysis against the registry's 65, with too few under 65). Judgements in `[kidney_cause]`: the 5 to 25 years since the cause was found; the kidney lengths of polycystic disease (14 to 22 cm) and of reflux nephropathy (the smaller 6.5 to 8.0 cm, the other 1 to 2 cm longer); the chance of a diabetic cause in an Aboriginal or Torres Strait Islander patient with diabetes, taken from all patients; hydroxychloroquine for all and prednisolone for a half of lupus nephritis not on dialysis, and the doses. |
| **IgA nephropathy found in an adult** (issue 120, step D1) | Ruled and built on 2026-12-27. To judge: the drawn examples (`out/review/glomerular_iga_examples.md`) and the session's calls in the design's "As built: D1" (`docs/superpowers/specs/2026-12-27-glomerular-adult-design.md`), above all: the long tail of the uACR (one in forty of these patients above 1,000 mg/mmol); trimethoprim with sulfamethoxazole for a patient on warfarin or spironolactone; the wording where no ACE inhibitor or ARB, or no corticosteroid, is started. |
| **ANCA-associated vasculitis found in an adult** (issue 120, step D2) | Ruled and built on 2026-12-27. To judge: the drawn examples (`out/review/glomerular_anca_examples.md`) and the session's calls in the design's "As built: D2", above all: the creatinine that steps up in a day; the usual eGFR that settles at 15 or more, with no kidney failure on record; the uACR left as it was beside a dipstick with protein; what a medicine needs to come back (its own eGFR limit, and a potassium under 5.0 for an ACE inhibitor or ARB) and that an anticoagulant is not looked at; the diagnosis named by the antibody; the wording of the notes, the summary and the letters. |
| **Albuminuria with a normal eGFR** (issue 134) | Ruled on 2026-12-25 (above); step K1, the city, is built. To judge: the drawn examples (`out/review/albuminuria_examples.md`) and the session's calls in the design's "As built: K1" (`docs/superpowers/specs/2026-12-24-albuminuria-design.md`), above all: the ACE inhibitor or ARB at the diagnosis as ruled again (call 12: the 100 also with high blood pressure on record, the 0.4 for A3 too, the wording "BP 128/73: no ACE inhibitor or ARB for now", nothing said where one may start and none does, and none started later); the ACE inhibitor or ARB of type 2 diabetes fitted again (0.29, from 0.32), which gives people with diabetes other medicines for the same seed; kidney disease known at the start with no ACE inhibitor or ARB; the wording of a diagnosis that was passed over; and a yearly ratio that can come two years apart (issue 146). Step K2, the remote community, is built (2026-12-25). To judge: the drawn examples (`out/review/remote_albuminuria_examples.md`) and the session's calls in the design's "As built: K2", as changed on 2026-12-26 (above), above all the shares known when the history begins (0.6 with diabetes and 0.2 of the others, or 0.72 for everyone with diabetes, which is from a sample chosen for kidney disease: call 5). What is on record of kidney disease in a remote practice is ruled (2026-12-26, above); that every usual eGFR under 60 when the history begins is on record in every practice is issue 152. |
| **A new chronic kidney disease** | The days marked as judgements in `[onset.ckd]`: a result to its visit (1 to 7), the diagnosis to its tests (1 to 7), to the ultrasound (7 to 28) and to the pain management review (14 to 28); the least fall in eGFR (1 a year); the rate at 18 to 24 taken as that at 25 to 34. That a passed-over diagnosis is made at the next *low* routine result, and that a uACR older than a year does not stage. |
| **The judgements of `data/acute.toml`** | The acute share of children's visits, presentation weights, treatment, review and attendance shares, the safety net, the age for capsules, the infant fever rule, the asthma flare. (The dose questions of issue 54 were ruled on 2026-12-15.) |
| **The judgements of `data/child_conditions.toml`** | Onset shapes, remission, adrenaline device and steroid shares, reactions, review rates, flares a year, asthma regimen shares for 6–11, note wording. |
| **Eczema at 15–17** | HealthNuts' figures with the judged remission leave about 13% with eczema current, against the ABS survey's 3% (a different measure). Which to follow. |
| **ADHD and mood** | The 0.75 of children with ADHD and the 0.4 of teenagers with anxiety or depression who are treated, the stopping after 5 years, the GP's share of ADHD scripts, forms, review rates, note wording; no boy diagnosed after 12 (the fit's output). |
| **Type 1 diabetes, severe asthma and influenza for children at risk** | The prevalence by age band and the onset from 6 months; the pump share from 5; the GP's 0.5 reviews a year; a pump filled from cartridges (no vial item was read); the 0.2 of asthma that is severe; the influenza uptake of 0.4 and 0.6 a season, and the brands at 5 to 17; the directions and note wording; whether montelukast added to an inhaled steroid carries its PBS item, which is restricted to a single preventer. |
| **A child's tests** (part 3) | Confirmed on 2026-12-06 (above), but for one thing not shown: a log-normal fitted to the quartiles gives a neutrophil count above 30 to about 1 in 25 children with consolidation. |
| **ICD-11 entities from Wikidata** | Eczema, allergic rhinitis, food hypersensitivity, ADHD and type 1 diabetes: to be confirmed against WHO's API. |

Two more things are awaited from outside the project: **written PBS permission** (until it
arrives, PBS use is assumed: [refdata.md](../../refdata.md#permissions-beyond-the-licence)), and
**better data** for the treatment shares flagged as weakest and for the other calibration gaps
listed in [chapter 11](11-limitations.md#calibration-gaps).
