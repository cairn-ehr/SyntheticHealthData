# 1. Principles and pipeline

[Back to the guide](README.md)

## Why the generator exists, and why it was built from scratch

The project needed synthetic Australian pathology, imaging and specialist reports to test
clinical software, in particular [ReportTriage](https://github.com/cairn-ehr/ReportTriage), which
decides how urgently a GP must see a report. The research behind the design
([`reports/Australian synthetic clinical report sources.md`](../../../reports/Australian%20synthetic%20clinical%20report%20sources.md))
found that nothing suitable could be downloaded:

- **No openly licensed Australian report corpus exists.** The one Australian synthetic
  narrative corpus (SynGP500, 500 GP notes) and the large overseas ones (Asclepius, RXL-RADSet)
  are licensed CC BY-NC-SA, which cannot be combined with this project's AGPL licence. MIMIC and
  similar sets need credentialed access and forbid redistribution.
- **Existing generators carry United States medicine.** Synthea, and the two Australian data
  sets built with it, code medicines in RxNorm and conditions in SNOMED CT, use US units, and
  write no report prose. One of those cohorts had 67% of patients with kidney disease on
  lisinopril, a US prescribing pattern an Australian clinician recognises at once as wrong.
  Re-coding Synthea's SNOMED CT conditions into ICD-11 would mean publishing a crosswalk, which
  WHO's ICD-11 licence reserves to a separate written agreement.
- **Free text written by a language model invents facts.** The project's earlier note
  generator produced "Lisinopril (PBS code: 73219)", a made-up code in the wrong format for a
  medicine that is barely used in Australia.

So the generator composes its data: it simulates a patient's state from Australian figures and
renders every report from that state.

## The principles

1. **Structured first, then rendered.** Each patient has one record: conditions with onset
   dates, medicines with start and stop dates, every result, every visit. Every document and
   message is rendered from that record as it stood on the day it was written. Reports cannot
   disagree with each other or with the patient's conditions and medicines, and a result that
   should move because a medicine was started does move.
2. **Australian, not American.** Prevalence comes from the Australian Bureau of Statistics
   (ABS), drug choice from Pharmaceutical Benefits Scheme (PBS) dispensing, reference intervals
   from Australasian harmonisation, messages from the HL7 Australia standard. Clinical norms are
   treated as Australian questions: for example, well-controlled diabetics with an HbA1c below 42
   mmol/mol are plausible here, and HbA1c is reported in both % and mmol/mol, as Australian
   reports still do.
3. **Calendar year 2025.** Treatment is meant to represent 2025 (the maintainer's ruling of
   2026-11-28). Where the latest Australian figure is older, it is carried forward to 2025 by
   the change in PBS supply (see [chapter 4](04-medicines.md)).
4. **Repeatable.** The same seed always gives the same cohort, down to the byte. A content
   digest in the manifest lets anyone check that two cohorts are the same.
5. **No model writes facts.** A local language model may reword a finished document
   (`--narrate`), but a rewrite that changes a number or a name, or drops a medicine, problem,
   allergy or finding, is rejected and the template text kept. Codes never pass through a model.
6. **No priority bands.** How urgent a report is, is a clinician's judgement. The generator
   never writes one: an expected band must come from a clinician working independently of it.
7. **Marked synthetic.** Every HL7 message is marked synthetic three ways, and the SQLite file
   carries a marker a reader can check before accepting it (see [chapter 8](08-identity-and-messages.md)).
8. **Licences decide what ships.** Reference data whose licence forbids redistribution (the PBS
   Schedule, SNOMED CT-AU and AMT, RCPA SPIA, the full LOINC release) is never committed to the
   repository. The cohort uses codes only where the licence allows, and carries the notices and
   cautions each source requires in its manifest.
9. **Every clinical parameter is accounted for.** Each value cites its source or is marked a
   judgement, a knob or illustrative (see [How to read a value](README.md#how-to-read-a-value)).
   Clinical judgements are the maintainer's.

## What a cohort is

A cohort is the patients on the books of one or more general practices on a chosen day
(`--as-of`, by default 2026-11-01), each with a history of a chosen length before that day
(`--years`, by default three). About a fifth of patients are children, as among the people who
saw a GP in 2025 (`--child-share`). By default 80% of adults are drawn until they have at least
one of sixteen chronic conditions (`--chronic-share`), because a practice's patients are sicker
than the population.

The cohort is written as:

- `feed.hl7`: every pathology collection, imaging report, histology report and urine culture as
  an HL7 v2.4 ORU^R01 message, oldest first, as a laboratory would send them;
- `letters.hl7` (with `--letters-hl7`): specialist letters and discharge summaries as REF^I12;
- `context.jsonl`: what the practice's record knows about each patient;
- `documents.jsonl` and `documents/`: each note, letter and report, with a *facts sidecar*
  stating as data what the document says;
- `manifest.json`: seed, parameters, counts, the source of each parameter, licence notices and
  cautions;
- `cohort.sqlite`: all of it in one file.

The [runbook](../manual/runbook.md) describes the files in detail.

## Random streams: why the same seed gives the same cohort

Every random choice is drawn from a stream of its own, named by its labels: the seed, the
patient's number, and what is being drawn ("patient", "chemistry", "allergies", "identity",
"child … immunisation" and so on). A stream is seeded from a SHA-256 hash of those labels
(`spec.stream`). Three things follow:

- **The same seed gives the same cohort**, on any machine.
- **A larger cohort keeps the patients a smaller one had.** Patient 37 is drawn from streams
  named for patient 37, however many patients follow. Whether a patient is a child is also a
  draw of its own, so changing the size never turns an adult into a child.
- **A new part of the model does not disturb the old ones.** When a feature is added in a
  stream of its own (identity noise, the added blood tests, plain films and CT), every other
  part of every patient stays as it was. Where the project has had to change an existing stream
  (as when the name lists were replaced in December 2026), the change is recorded, with what
  moved.

## How an adult is put together

`simulate.draw_patient` builds an adult's record in a fixed order, and a later step never
changes the draws of an earlier one.

```mermaid
flowchart TD
    A[Who: age, sex, chronic conditions] --> B[Where: practice, usual GP, laboratory, home]
    B --> C[The person: name, date of birth, identifiers, gender, next of kin, death]
    C --> D[Onset date of each condition]
    D --> E[Usual physiology: eGFR and its decline, chemistry, added tests, heart failure type, blood pressure]
    E --> F[Current medicines by condition; the laboratory's registration]
    F --> G[Past medicines: stopped or replaced, and why]
    G --> H[A hospital admission, and the medicines it withholds or starts]
    H --> I[Registrations held by the hospital, imaging practice and clinics, with identity noise]
    I --> J[Strength, directions and coding of each medicine; restarts after admission]
    J --> K[Allergy and adverse reaction list]
    K --> L[The course: collections and results, stage 5 kidney disease on record, documents, imaging, histology, cultures]
    L --> M{A specialist letter advises a medicine?}
    M -- the GP starts it --> N[Medicine added; the course is drawn again from that day]
    N --> M
    M -- no more letters --> O[Visits to the GP, with blood pressure and pulse]
```

1. **Who.** Age and sex are drawn from the people who saw a GP in 2025, then the sixteen
   conditions, each by its prevalence for that sex and age band. A patient meant to have a
   chronic condition is redrawn until they have one ([chapter 3](03-conditions.md)).
2. **Where.** The patient is enrolled at a practice, with a usual GP and a main laboratory,
   and given a home in or near the practice's suburb ([chapter 2](02-population-and-practices.md)).
3. **The person.** Name, date of birth, Medicare number and IHI, Aboriginal and Torres Strait
   Islander status, concession card, gender, the name they go by, next of kin, and whether they
   die during the history. After a death the record ends: nothing is drawn after that day.
4. **Onsets.** Each condition gets an onset date. Most predate the history; eleven may begin during
   it, and type 2 diabetes, chronic kidney disease and atrial fibrillation are found during it in a
   few.
5. **Physiology.** Each patient has their own usual values: eGFR and how fast it falls, the
   chemistry, the six added tests, the kind of heart failure, and an untreated blood pressure
   ([chapter 5](05-pathology.md)).
6. **Medicines.** Which classes are taken for which conditions, and which drug of each class
   ([chapter 4](04-medicines.md)).
7. **Past medicines, admission, allergies.** Medicines stopped or replaced, a hospital
   admission with its changes to the medicines, and the allergy list, each drawn from a stream
   of its own.
8. **The course.** The monitoring schedule produces collections with results that follow the
   patient's physiology and medicines on each day. Stage 5 kidney disease goes on record once
   the results confirm it. Then the documents: the GP's review, letters, imaging, a discharge
   summary, histology and urine cultures ([chapter 6](06-documents.md)).
9. **Specialist advice.** Letters are weighed oldest first. Where the GP starts a medicine a
   specialist advised, the course is drawn again with it, so later results and letters follow
   that medicine, while everything before its first day stays exactly as it was.
10. **Visits.** Each collection is requested at a visit, each note is written at one, and
    further consultations bring the yearly number near the MBS figure for the patient's age.

## How a child is put together

Children are drawn on a path of their own (`children.draw_child`), so no adult is redrawn or
altered by them. With `--child-share 0` a cohort is its adults alone, and a test pins their
digest. A child is put together in this order ([chapter 7](07-children.md)):

1. a parent among the adult patients with a lower number, where one fits, or a household of
   their own;
2. practice, usual GP and home (a linked child takes the parent's);
3. the person: name, date of birth, Medicare reference number, next of kin;
4. growth: the child's place on the WHO and CDC charts and how it changes;
5. the courses of the long-term conditions (asthma, severe in some; eczema, food allergy,
   allergic rhinitis, ADHD, a teenager's anxiety or depression, type 1 diabetes), drawn before
   the immunisations because severe asthma and type 1 diabetes bring influenza doses;
6. every immunisation since birth, under the schedule in force on the day each fell due;
7. the practice nurse's visits at which the practice gave doses during the history, with
   measurements and notes;
8. for a child with type 1 diabetes, the admission at diagnosis (placed clear of the
   vaccinations; its days are then kept free of every later visit, collection and X-ray) and
   the diabetes team's course of clinic visits, each on a stream of its own;
9. the GP's diagnosis, review and resolution visits for the conditions, with their medicines
   and the allergy list, and for ADHD the paediatrician's visits, whose letters change the
   medicine;
10. asthma flares, then acute illnesses at the rate of the child's age;
11. the tests those illnesses send, what each finds and its report, on a stream of their own;
12. the GP's note of each illness, with a short course where one is given, a review, and the
    visit that answers a result needing action (what follows a test on a stream of the illness's
    own, so that sending a test moves no other visit);
13. the fracture clinic's letters after a fracture the GP referred;
14. the documents of the admission at diagnosis of type 1 diabetes, then the diabetes team's
    letters and the laboratory reports copied to the GP;
15. the emergency department's summaries of the child's visits there, then the ward's of the
    child's admissions from it, each on a stream of its own, with the GP's notes that send the
    child or file a course started there.

## Writing the cohort

When every record is drawn, `export.write_cohort` writes the text files and `cohort.sqlite` from
the same records, and a test holds them equal. The SQLite file is written under a temporary name
and renamed when complete. The manifest records the seed and parameters, the counts, every
source with its licence notice, any caution (for example that PBS data is used under a
permission still being confirmed in writing), and the content digest.

With `--narrate MODEL`, each document is offered to a local model for rewording before it is
written. The checks a rewrite must pass are in [chapter 6](06-documents.md#rewording-by-a-local-model).
