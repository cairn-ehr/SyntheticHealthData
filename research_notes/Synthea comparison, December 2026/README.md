# Synthea and this generator: what we lack, and what to take from it

Research note, 25 December 2026, by a Claude Code session. The maintainer asked where the generator falls short of
[Synthea](https://github.com/synthetichealth/synthea), and what can be learnt from it without breaking its licence or
leaving our mission: records that reflect Australian communities, remote Aboriginal and Torres Strait Islander
communities among them.

**Nothing here is ruled.** The order and the effort sizes (S, M, L) are the session's judgement.

## Summary

Synthea is ahead on **breadth** (conditions, a whole life, risk factors, FHIR) and on **machinery** (moving a
population forward in time, selecting patients, damaging a record on purpose). We are ahead on what the project was
built for: report text, HL7 v2 in the Australian profile, Australian medicines, units and intervals, cited parameters,
and documents that agree with the record.

The four gaps that matter most to the mission:

1. **An adult has no smoking status, alcohol, height, BMI or immunisations.** All 787 adults of a test cohort lack
   them (5 have a weight). Cardiovascular risk cannot be worked out for anyone.
2. **A cohort cannot move forward in time.** The same seed one month later gives other dates of birth and other
   results, so software cannot be shown the next month's reports for the same patients.
3. **Care that was due and did not happen is not represented.** That is the everyday fact of remote practice.
4. **There is no FHIR output.** AU Core is the obvious target.

Take Synthea's ideas, not its content. Its clinical content is American, it holds SNOMED CT codes we may not
redistribute, and it knows nothing of the diseases of remote Australia.

## How the two were compared

- Synthea's source at commit `42693e9` (18 December 2026), read in part: the engine, the life-cycle, encounter, death,
  provider and editor classes, the properties, and the disease modules by script and in extract. Its authors'
  prebuilt `master-branch-latest` jar was run, as Maven Central refused our build from source, so the jar may not be
  exactly that commit.
- Synthea: 500 living patients asked for, 558 written (58 had died), seed 1, Massachusetts, 3 years of history, CSV and
  notes. 408 living adults.
- Ours, at commit `01bd457`: 1,000 patients, seed 1, 3 years (787 adults); and the same with `--remote Maningrida`
  (636 adults).

One seed each: read the figures as sizes, not as rates.

| | Synthea | Ours |
|---|---|---|
| Chronic and acute disease | 242 module files, 6,976 states; 154 different disorders in the run | 16 adult chronic conditions, about as many acute presentations in children |
| Course of life | Birth to death, with a cause of death | The last few years; a death has a date and no cause |
| Smoking status, height, weight, BMI | All 408 adults | No adult (5 of 787 have a weight) |
| Adult immunisations | 406 of 408 adults | None |
| Pregnancy, contraception, cancer, stroke, dementia, gout | Modelled | Absent |
| Procedures, care plans, devices as data | 291, 35 and 25 different codes | None (a care plan is a line in a note) |
| An adult's GP visits | 83% of visits other than check-ups have a coded reason | 15,444 of 19,177 are "consultation" with no reason or note; each adult has about one note, the chronic condition review |
| Admissions | More than one for 47 of the 156 patients admitted; 28 reasons | At most one for an adult, from three causes |
| Output | FHIR R4, STU3 and DSTU2, Bulk FHIR, C-CDA, CSV | HL7 v2.4 (ORU, REF), JSON Lines, SQLite |
| Report text | A filled-in template of headings; no pathology, imaging or specialist prose | Full documents, with a facts sidecar |
| Units and medicines | mg/dL; US products (lisinopril the commonest pressure medicine) | SI units, Australian intervals, PBS |
| Data faults | Growth measurement errors, split records | Identity noise |
| Remote Australian disease | None: no module mentions rheumatic fever, scabies, trachoma or impetigo | Skin sores, APSGN, community rates of diabetes and kidney disease |

## What to take, in order

### Quick wins

**1. Adult risk factors and measurements (S to M).** Synthea keeps smoking, alcohol, height and weight as attributes of
the person, and its disease modules read them. We should draw smoking, alcohol, height, weight and BMI, and write them
as observations and in the review note. Sources: ABS National Health Survey 2022 for the cities. For remote communities
the figures are already in `remote_practice.md`, 2d: daily smoking 46.3% remote and 25.5% elsewhere; obesity 33.9% and
42.8%; underweight 9.7% and 2.9%.
Drawn *before* the conditions, BMI and smoking would also be the shared cause that makes diabetes, high blood pressure
and COPD come together, which is a principled route into #148. The conditions must then still meet their calibrated
prevalence, so this belongs in that design.
*Corrected the same day, when it was designed* (`docs/superpowers/specs/2026-12-25-adult-risk-factors-design.md`): a
shared BMI alone would make high blood pressure 1.2 to 1.4 times as common with diabetes, against 1.8 to 2.1 published.
#148 needs its direct links either way, so the design draws the risk factors after the conditions.

**2. Adult immunisations (S to M).** The schedule machinery exists for children. Adults need influenza, pneumococcal,
zoster and COVID-19, with the program's earlier ages for Aboriginal and Torres Strait Islander people.

**3. Choosing patients (S).** Synthea's *keep module* (`-k`) draws until a patient meets a stated condition. A
`--keep` that takes a small expression ("ckd and acei_arb and nsaid") would make test sets of rare cases cheap. The
manifest must say that such a cohort is selected and has no meaningful rates.

**4. Faults in the clinical record (S to M).** Synthea's `HealthRecordEditor` damages a finished record and leaves the
patient's true state alone, the same split as our `true_birth_date`. Its growth editor swaps kilograms and pounds,
transposes digits, and carries a value forward. We could extend `--identity-noise` to a clinical noise option: weight
errors, a stale problem list, a diagnosis left as free text, a duplicate medicine, "allergy" for an intolerance. The
truth is kept beside each fault. Its error rates come from US records and need an Australian source or a judgement.

### Foundations

**5. A cohort that moves forward in time (S for a first form, L for the whole).** Synthea saves a population and
resumes it later (`-i`, `-u`, `-t`). Here, the same 200 patients and seed drawn at 1 October and at 1 November 2026
share 2 of about 9,480 results, and no date of birth: ages are drawn as at the as-of date, and everything is dated back
from it.
- *First form*: draw once at the later date and write successive cuts, "what the practice held on 1 October", then each
  week's new messages. Nothing in the drawing changes. Care is needed that no cut holds a later diagnosis, a
  medicine's later stop, or a death.
- *Whole*: draw people on a fixed calendar and simulate forwards. This moves every cohort, so it is a decision.

**6. Care that was due and did not happen (M to L).** Synthea can keep a second record of care a patient missed, used
only when they cannot pay, and marked experimental. The idea is worth more here than there. For each patient: what a
guideline made due, whether it happened, when, and if not why, written as facts apart from the clinical record, so that
recall software can be tested against a known answer. #146 is a small case of it. Figures already in
`remote_practice.md`:
- 35% of people in remote areas received 80% or more of their rheumatic fever prophylaxis doses (2g);
- no HbA1c in the year for 21% of people with diabetes in Territory remote clinics (2e);
- a health check in 24 months for 43% to 44% of clients aged 15 and over in remote areas, 62% in major cities (section 4).

The reasons must describe the service (no doctor that week, a clinic closed, a flight cancelled, a result back a week
later) at least as much as the patient. A record that says only "did not attend" would teach software to blame the
patient.

**7. AU Core FHIR (M).** Our largest gap in who can use the data. Build it as a new exporter from `PatientRecord`,
beside `hl7.py`, for Patient, Practitioner, Encounter, Condition, Observation, DiagnosticReport, MedicationRequest,
AllergyIntolerance, Immunization and DocumentReference. The AU Core pages carry a CC0 notice. Open question for the
design: AU Core prefers SNOMED CT-AU and AMT codes, which we do not redistribute, so what validates with ICD-11, PBS and
text alone must be tested with the validator first.

**8. A cheaper way to add a condition (M).** Synthea adds a disease as a data file; a clinician can read it as a drawn
flow chart. We write Python: the adult-onset, kidney and APSGN modules take about 4,000 lines. Do **not** adopt
Synthea's framework: its modules run side by side and barely know of each other, which is the fault #148 describes in
ours. Do take two things:
- a small table-driven pattern in TOML (onset, tests, treatment, review, end) for conditions that need no
  physiology of their own, such as gout or shingles;
- flow charts drawn from the parameter files, for a clinician or community reviewer who does not read code.

### Clinical breadth, for the mission

**9. A visit with a reason (M).** Synthea adds up symptoms from every disease and sends the patient to a GP, urgent care
or emergency when they pass a threshold. The thresholds are arbitrary; the direction is right. Adults here need what
children already have: acute presentations at BEACH's mix, with notes.

**10. The diseases a remote clinic is built around (L, in parts).** Synthea offers nothing here. The research is done
for most of it (`remote_practice.md`, 2g and 3):
- *Rheumatic fever and rheumatic heart disease* first. On the Territory's register rate of 3.4%, about 24 of the 708
  Aboriginal and Torres Strait Islander patients of the test cohort would have it; none does. It brings echocardiograms,
  a register, and penicillin every four weeks, and so is the best first use of item 6.
- Then chronic suppurative otitis media, anaemia in young children, and scabies.

**11. How a remote clinic works (L).** Synthea finds the nearest provider of each service by distance, and has a file of
Indian Health Service facilities. The equivalent here: remote area nurses and Aboriginal health practitioners as
authors (every GP-type note in the Maningrida cohort is by a doctor), the confirmed referral hospitals in place of the
state's one synthetic hospital, retrieval by air, visiting specialists, point-of-care tests, supply without a
prescription. Do **not** copy its rule that only people recorded as Native American may use those services.

**12. Pregnancy (L).** Synthea has a 180-state module, on US practice. For us: antenatal tests, diabetes in pregnancy,
syphilis screening, anaemia, and medicines to avoid. It also opens hard cases for triage (an eGFR in pregnancy, an ACE
inhibitor and a positive test) and would link a child's birth to a mother's record.

**13. Cancer screening and the commoner missing conditions (M each).** Bowel, breast and cervical screening with their
result letters; then stroke, dementia, gout and the common cancers. Each also widens admissions and causes of death.

## What not to take

- **Social history by rule.** In the run, 119 of 408 living adults had "victim of intimate partner abuse" recorded at
  some time in 3 years, and 97 "has a criminal record". Attached to an Aboriginal community by a similar rule, that
  would be a harmful stereotype presented as data. Housing, food and transport matter to health there, and belong in
  the record only with community guidance.
- **A race multiplier.** Synthea's diabetes, gallstone and self-harm modules take a fixed figure from a recorded race.
  Our practice is better: rates by community and age, each from a cited source.
- **Costs, insurers and claims**; the ECG and circulation models; quality-of-life scores.
- **Its modules, translated.** Every probability, medicine and pathway would need an Australian source anyway.

## Governance comes before items 6, 10, 11 and 12

They would describe Aboriginal and Torres Strait Islander people's care in more detail than anything so far, and name
real communities. Even synthetic, such data can misrepresent a community. The Maiam nayri Wingara and CARE principles
and the AIATSIS Code of Ethics were written for data about people; the search made for this note found nothing in them
on synthetic data. The draft paper says that no Aboriginal or Torres Strait Islander organisation has reviewed
`--remote`. The session's advice: seek that review before building further, and ask whether real community names should
appear at all.

## Licences

Not legal advice.

| Material | May we? |
|---|---|
| Ideas, architecture, the shape of an interface | Yes. Copyright does not cover them. Say where the idea came from. |
| Synthea's code and module files (Apache 2.0) | Yes, one way: Apache 2.0 material may go into a GPLv3-family work such as ours. Keep the copyright and licence text, the relevant parts of `NOTICE`, and mark changed files. |
| SNOMED CT codes in the modules, and in Synthea's output | **No.** Synthea's `NOTICE` claims United States fair use, which does not help an Australian project, and our own rule is not to redistribute SNOMED CT content. This also rules out committing Synthea output as a fixture. |
| `gbd_disability_weights.csv` | **No.** They appear to be IHME's Global Burden of Disease weights, whose downloads are under a non-commercial agreement. |
| LOINC codes | As now, with the notice. |
| RxNorm, US costs, US providers | No use to us. |
| Its published sources | Read the source itself, and cite that. |
| The name | Synthea is a trademark of MITRE: refer to it, do not brand with it. |

**Advice: copy no file.** Nothing above needs one, and it keeps the code free of third-party terms.

## Published evidence

Found through PubMed, abstracts only:

- Chen et al. 2019, [doi:10.1186/s12911-019-0793-0](https://doi.org/10.1186/s12911-019-0793-0): Synthea is reliable on
  demographics and services offered, and weak on outcomes and on departures from standard care. Supports item 6.
- Teeple et al. 2025, [doi:10.1093/haschl/qxaf165](https://doi.org/10.1093/haschl/qxaf165): for 2 of 3 conditions
  Synthea showed more intervention for everyone and smaller or no disparities than the literature. Supports item 6.
- Kramer et al. 2026, [doi:10.1093/jamiaopen/ooaf123](https://doi.org/10.1093/jamiaopen/ooaf123): language models
  drafted Synthea modules, with frequent wrong codes and no thought to comorbidity. Supports keeping codes and
  clinical values out of a model's hands.
- Diouf et al. 2024, [doi:10.3233/SHTI231079](https://doi.org/10.3233/SHTI231079): CSIRO's 100,000 patients on
  Queensland demographics.

**For the draft paper:** it cites Chen 2019 for "no synthetic patient had their blood pressure controlled". That
was true of the version tested. In this run of the current version, 65 of 100 living adults with hypertension had
a last pressure below 140/90. The sentence should give the date, or a reviewer who knows Synthea will object.

## Sources for the licence and governance statements

- Synthea's `LICENSE` and `NOTICE`, read in full or in the parts cited.
- Apache Software Foundation, [GPL compatibility](https://apache.org/licenses/GPL-compatibility) (search summary; it
  speaks of GPLv3, and AGPLv3 is taken to follow as it shares that text).
- IHME, [GBD terms](https://www.healthdata.org/node/822) (search summary).
- [AU Core](https://hl7.org.au/fhir/core/) (the page's licence notice read).
- [Indigenous data sovereignty](https://libraryguides.vu.edu.au/research-data-management/indigenousdatasovereignty),
  Victoria University library; [Data Policy Partnership
  definitions](https://www.abs.gov.au/about/aboriginal-and-torres-strait-islander-peoples/data-policy-partnership/DPP%20Data%20Definitions%20and%20Terminology%20Reference%20Document.pdf),
  ABS (search summaries).
