# Atrial fibrillation first found by a hospital: published figures, and what the cohort has to hold them

Research note, 1 January 2027, for step F2 of atrial fibrillation (AF) in adults (issue 20). Purpose: what happens
when an emergency department or a ward finds AF, what the GP is told, and whether today's admissions can carry it.
Who gets AF, and where it is first found, is in `adult_onsets_atrial_fibrillation.md` (section 2); the guideline and
general practice's care are in `adult_onsets_atrial_fibrillation_care.md`. Anything marked **judgement** or **my
calculation** is not a published figure. AU = Australia; every other figure is labelled with its country.

"How read": **full text**, the document itself; **abstract**, the PubMed abstract only, so the paper may qualify the
figure; **web page via tool**, read through a summarising fetch tool. The abstracts are from PubMed.

## Summary

1. **The cohort does not draw the admissions this step needs.** Of 202 patients whose AF a hospital would find, 15
   have any admission in the history (section 1). The accepted share "found during another admission" (0.40 of all
   new AF) needs about 11 admissions in a default cohort of 3,000 patients; pneumonia, the one reason with a
   published rate of new AF, would give about 3.
2. **Sent home or admitted, about half each, holds up**: 58% of emergency presentations for AF in Australia are
   admitted. The accepted shares (0.15 and 0.15) say 50%.
3. **AF found during another illness is often brief.** In a Canadian study of AF that had stopped before discharge it
   had lasted a median of 16 hours, and a third of the patients had it again within a year. It carries the same risk
   of stroke as other AF, and is treated with an anticoagulant much less often.
4. **The hospital often leaves the decision to the GP**, or does not mention the AF at all: a Brisbane intensive care
   unit acknowledged it at discharge from the unit in 54.5% of survivors, and 21.3% left hospital on an
   anticoagulant.
5. **Outside the cities fewer are kept in.** Of Victorians an ambulance brought to an emergency department with AF,
   80% from major cities were admitted, 70% from inner regional and 73% from outer regional and remote areas (section
   2.1). It fits the maintainer's experience, that rural and remote GPs manage AF without an admission.
6. **No Australian figure was found for a transoesophageal echocardiogram (TOE) at a new diagnosis.** In Germany 74%
   had a transthoracic one (TTE) and 20% a TOE (section 2.2).
7. **A correction.** The figure of 43% leaving the Royal Hobart Hospital without an indicated anticoagulant is about
   patients with AF known for longer than three months. It says nothing direct about newly found AF (section 5).

## 1. What the cohort holds today

Measured on 1 January 2027 on the branch of pull request 168, with scratch scripts that are not in the repository.

| Measured | Result |
|---|---|
| Patients whose AF a hospital would find (the onset falls in the history, and the GP does not find it); 30,000 patients of the default cohort, seeds 4 and 5 | 202, so 20 per 3,000. Mean age 73.7; 22 under 65, 19 from 85; half are men |
| Of those 202, with any admission in the history | **15**: pneumonia 7, acute kidney injury 4, heart failure 4 |
| Of those 202, with the condition on record | hypertension 95, diabetes 27, ischaemic heart disease 19, COPD 10, heart failure 7 |
| The same among residents (60,000 patients, seeds 4 to 6, no patient drawn for a chronic condition) | 360, so 18 per 3,000; 33 have an admission |
| All admissions of adults; 15,000 patients of the default cohort, seed 4 | 463, so 93 per 3,000: acute kidney injury 45, pneumonia 40, heart failure 8 |
| Of those admissions, in a patient who has AF already | acute kidney injury 16 of 224, pneumonia 26 of 199, heart failure 8 of 40 |

The accepted shares split the 20 as follows (**my calculation**: 0.15, 0.15 and 0.40 of the 0.70 that hospitals find):
sent home from the emergency department 4.3, admitted for AF 4.3, found during another admission 11.4.

New AF at 7.6% of the pneumonia admissions of patients without AF (section 3) is 2.6 per 3,000, and 1.5 to 4.5 over
the range of that figure's prediction interval (**my calculation**). No rate was found for the cohort's other two
reasons, an acute kidney injury with gastroenteritis and a decompensation of heart failure.

An admission is drawn at most once by `admissions._admit`, but a record can hold two: the course of ANCA-associated
vasculitis adds its own (`vasculitis_course.py`), with a summary of its own (`vasculitis_summary.py`).

## 2. The emergency department, and admission for AF

| Figure | Population and year | Source | How read |
|---|---|---|---|
| 49,200 emergency presentations with AF as principal diagnosis, **58% admitted**. Per 100,000 people: 55 at 35 to 44, 135 at 45 to 54, 294 at 55 to 64, 509 at 65 to 74, 811 at 75 to 84, 1,027 from 85; men 1.3 times women. All presentations, not first ones | AU, 2024-25 | AIHW [1] | web page via tool |
| Admitted with AF as principal diagnosis: mean stay **2.4 bed-days, 37% discharged on the same day**. AF in any position: 9.9 bed-days, 6.2% on the same day | AU, 2017-18 | AIHW [2] | full text |
| First choice of emergency physicians in recent AF: rate control 61.1%; metoprolol is the usual drug (65.9%). Cardioversion attempted by 49.9%, with a drug first, amiodarone in 63.4% | Australasia, survey, 38% answered | [3] | abstract |
| Of 410 presentations with AF or flutter 158 had an electrical cardioversion: mean age 57, 83.5% men, 71.5% within 24 hours of onset, 87.3% without a precipitant; 76.6% went home from the department, 12.7% to a short-stay unit, 10.1% were admitted | AU (Brisbane), 2020-2023 | Maouris 2026 [4] | abstract |
| 21 of 23 selected patients sent home in AF were back in sinus rhythm within 48 hours of onset | AU, one department | Liang 2025 [5] | abstract |
| A stroke score was written down in 16% of patients with fast AF before an improvement project and 47% after it; how long the symptoms had lasted, in 62% and 81% | AU, ten Victorian departments | [6] | abstract |
| Treated and sent home from the emergency department: inappropriate anticoagulation in **65%**, against 18% in a cardiology clinic. 115 patients, new and known AF together | AU (Adelaide) | Rangnekar 2019 [7] | abstract |
| New AF sent home from the department: **56% started an anticoagulant**; of the others with follow-up, 62.5% started within a year | US, 88 patients, 2017-2020 | [8] | abstract |

The patients who are cardioverted are young (a mean of 57): most belong to step F3, paroxysmal AF.

### 2.1 By remoteness

| Figure | Population and year | Source | How read |
|---|---|---|---|
| Admitted from the emergency department (a short stay there counts): **major cities 80.2%, inner regional 70.3%, outer regional and remote 73.1%**. Adjusted odds against major cities 0.57 (0.52 to 0.63) and 0.64 (0.52 to 0.77) | AU (Victoria), 16,372 first ambulance attendances for AF, 2015 to June 2019; 38% to 43% had known AF | Lankaputhra 2026 [21] | full text |
| Attendances per 100,000 people a year: 54.2, 71.3 and 68.1 | The same | [21] | full text |
| Admissions with AF as principal diagnosis per 100,000, age-standardised: major cities 240, remote and very remote 278; "similar across remoteness areas" | AU, 2017-18 | AIHW [22] | web page via tool |

The first row counts only people who called an ambulance, so it says nothing of those a GP kept. The last counts
admissions, not people, and known AF with new. No count was found of new AF that a rural GP manages alone.

### 2.2 The echocardiogram

| Figure | Population and year | Source | How read |
|---|---|---|---|
| First-detected AF: **TTE 74.0%, TOE 19.6%** | Germany, 1,035 patients of 194 centres (GPs and internists enrolled 8.5% of all patients), 2004 to 2006 | [23] | web page via tool |
| A TTE for every new patient; a TOE, or three weeks of an anticoagulant, before cardioverting AF of more than 48 hours or unknown duration | AU, guideline of 2018 | the care note, section 1 | full text |

## 3. AF found during an admission for something else

| Figure | Population and year | Source | How read |
|---|---|---|---|
| The leading principal diagnoses where AF is an additional one: heart failure, stroke, acute myocardial infarction, chronic ischaemic heart disease, pneumonia, sepsis, COPD, fracture of the femur. Known and new AF together; the shares are in a data table I did not find | AU, 2017-18 | AIHW [2] | full text |
| 31% of new AF came with a precipitant: cardiothoracic surgery 30% of those, **infection 23%**, other surgery 20%, myocardial infarction 18% | US, Framingham, 1,409 people | [9] | abstract |
| Precipitants: **infection 55.0%**, surgery 13.2%, myocardial infarction 12.0% | Denmark, 39,723 patients, 1996-2015 | [10] | abstract |
| New AF in **7.6%** (6.4 to 9.0; prediction interval 4.3 to 13.1) of admissions for community-acquired pneumonia | 10 studies, 280,589 patients | Corica 2023 [11] | abstract |
| New AF in 1.9% of mild sepsis and up to 46.0% of septic shock | 13 studies | [12] | abstract |
| New AF after an operation for a hip fracture: 8.2% of 245 (median on day 2), 5.5%, 3.7% of 410 | Korea [13]; country not stated in the abstract [14, 15] | [13], [14], [15] | abstract |
| New AF after any operation but on the heart: 1.8% of 251,837 | two sites, country not stated in the abstract | [16] | abstract |

## 4. What becomes of it, and what the GP is told

| Figure | Population and year | Source | How read |
|---|---|---|---|
| New AF that had stopped before discharge, half in medical illness and half after surgery: mean age 71, a median of **15.8 hours** in AF; **33.1% had AF again within a year**, against 5.0% of controls | Canada, 139 patients | [17] | abstract |
| Recurrence at 5 years 42% with a precipitant, 59% without; the risk of stroke the same | US, Framingham | [9] | abstract |
| The risk of stroke and embolism is the same or higher with a precipitant, thyrotoxicosis excepted | Denmark | [10] | abstract |
| On an anticoagulant 30 days after the diagnosis: odds ratio **0.31** with a precipitant against without | US, 357 patients | [18] | abstract |
| New AF in intensive care: of 235 survivors, acknowledged at discharge from the unit in **54.5%**; an anticoagulant at discharge from hospital in **21.3%**; AF diagnosed later in 31.9% | AU (Brisbane), 2015-2018 | [19] | abstract |
| New AF in intensive care units other than cardiac: 22.4% of 428 eligible left on an anticoagulant | US, 2009-2016 | [20] | abstract |

## 5. The Hobart figure, corrected

`adult_onsets_atrial_fibrillation_care.md`, section 8, and the design of 28 December 2026 ("After this step") use Kefale
and others (the care note's source 29): of 232 patients admitted without an indicated anticoagulant, 43.1% left
without one. Read again in full, the study **left out AF diagnosed within the last three months, AF secondary to an
acute illness, and stays under 24 hours**. So it describes known AF on a ward, and none of the patients of this step.
AF was the reason for 12.7% of those admissions; the median stay was 7 days.

No Australian share was found for newly diagnosed patients on a general ward. The nearest figures are 65%
inappropriate after the emergency department [7], and 21.3% on an anticoagulant after intensive care [19]. Any share
for this step is therefore a **judgement** for the maintainer.

## Not found

| Question | What was tried |
|---|---|
| The share of Australian patients with newly found AF who leave hospital on an anticoagulant | PubMed, several wordings |
| What an Australian discharge summary says of newly found AF, and how often it leaves it out of the diagnoses | PubMed; only the intensive care figure above |
| The share of each principal diagnosis among admissions with AF as an additional diagnosis (the AIHW report's data table 10) | The report, its data page and a web search: no link to the workbook |
| New AF during an acute kidney injury, or a decompensation of heart failure without an infarction | PubMed, one search for heart failure; the papers found are about infarction. None for the kidney |
| The share of new AF that a rural or remote GP manages without a hospital | PubMed; nearest is section 2.1 |
| The share of Australian patients with new AF who have a TOE | PubMed, three searches |

## Sources

1. AIHW. Heart, stroke and vascular disease: Australian facts. Emergency department presentations.
   <https://www.aihw.gov.au/reports/heart-stroke-vascular-diseases/hsvd-facts/contents/treatment-and-management/emergency-department-presentations>
2. AIHW. Atrial fibrillation in Australia, 2020.
   <https://www.aihw.gov.au/reports/heart-stroke-vascular-diseases/atrial-fibrillation-in-australia/contents/about>
3. An international view of how recent-onset atrial fibrillation is treated in the emergency department. 2012.
   <https://doi.org/10.1111/acem.12016>
4. Anticoagulation Practices Surrounding Emergency Department Cardioversion for Atrial Fibrillation and Flutter. 2026.
   <https://doi.org/10.1111/1742-6723.70231>
5. Use of Single Lead ECG to Assist Cardioversion in Atrial Fibrillation in the Emergency Department (SELECTED): Proof
   of Concept Study. 2025. <https://doi.org/10.1111/1742-6723.70190>
6. A Clinical Network Project Improves Care of Patients with Atrial Fibrillation with Rapid Ventricular Response in
   Victorian Emergency Departments. 2016. <https://doi.org/10.1016/j.hlc.2015.07.009>
7. Oral Anticoagulation Therapy in Atrial Fibrillation Patients Managed in the Emergency Department Compared to
   Cardiology Outpatient: Opportunities for Improved Outcomes. 2019. <https://doi.org/10.1016/j.hlc.2018.03.024>
8. Factors Associated with Anticoagulation Initiation for New Atrial Fibrillation in an Urban Emergency Department.
   2022. <https://doi.org/10.18865/ed.32.4.325>
9. Long-term outcomes of secondary atrial fibrillation in the community: the Framingham Heart Study. 2015.
   <https://doi.org/10.1161/CIRCULATIONAHA.114.014058>
10. Comparative thromboembolic risk in atrial fibrillation with and without a secondary precipitant: Danish nationwide
    cohort study. 2019. <https://doi.org/10.1136/bmjopen-2018-028468>
11. Prevalence of new-onset atrial fibrillation in hospitalized patients with community-acquired pneumonia: a systematic
    review and meta-analysis. 2023. <https://doi.org/10.1007/s11739-022-03135-1>
12. Outcomes of new-onset atrial fibrillation in patients with sepsis: A systematic review and meta-analysis of 225,841
    patients. 2021. <https://doi.org/10.1016/j.ajem.2020.12.062>
13. Predictors and prognostic impact of post-operative atrial fibrillation in patients with hip fracture surgery. 2022.
    <https://doi.org/10.12998/wjcc.v10.i11.3379>
14. Postoperative New-Onset Atrial Fibrillation following Noncardiac Operations: Prevalence, Complication, and Long-Term
    MACE. 2020. <https://doi.org/10.1155/2020/8156786>
15. Perioperative atrial fibrillation is associated with increased one-year mortality in elderly patients after repair
    of hip fracture. 2017. <https://doi.org/10.1016/j.ijcard.2016.11.067>
16. Role of anticoagulation therapy in modifying stroke risk associated with new-onset atrial fibrillation after
    non-cardiac surgery. 2024. <https://doi.org/10.1038/s41591-024-03206-0>
17. Atrial Fibrillation Recurrence in Patients With Transient New-Onset Atrial Fibrillation Detected During
    Hospitalization for Noncardiac Surgery or Medical Illness: A Matched Cohort Study. 2023.
    <https://doi.org/10.7326/M23-1411>
18. Secondary Precipitants of Atrial Fibrillation and Anticoagulation Therapy. 2021.
    <https://doi.org/10.1161/JAHA.121.021746>
19. Critical illness associated new onset atrial fibrillation: subsequent atrial fibrillation diagnoses and other
    adverse outcomes. 2023. <https://doi.org/10.1093/europace/euac174>
20. Stroke prophylaxis in critically-ill patients with new-onset atrial fibrillation. 2019.
    <https://doi.org/10.1007/s11239-019-01854-5>
21. Remoteness and emergency care pathways for ambulance-attended atrial fibrillation: a population-based linked cohort
    study. 2026. <https://doi.org/10.1016/j.ijcha.2026.101997>
22. AIHW. Atrial fibrillation in Australia, 2020: atrial fibrillation as a principal diagnosis.
    <https://www.aihw.gov.au/reports/heart-stroke-vascular-diseases/atrial-fibrillation-in-australia/contents/hospital-care-for-atrial-fibrillation/atrial-fibrillation-as-a-principal-diagnosis>
23. The Registry of the German Competence NETwork on Atrial Fibrillation: patient characteristics and initial
    management. 2009. <https://doi.org/10.1093/europace/eun369>
