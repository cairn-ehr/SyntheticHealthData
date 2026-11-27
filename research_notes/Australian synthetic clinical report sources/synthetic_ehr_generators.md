# Synthetic EHR generators and synthetic patient datasets for the Australian context (as of late November 2026)

Scope note: this covers generators and ready-made datasets for testing ReportTriage, an AGPL-3.0 tool that triages incoming pathology, imaging and specialist reports. ReportTriage takes in HL7 v2 ORU^R01 now and plans FHIR, PIT and PDF readers. Its open vocabularies are LOINC, ICD-11 and drugref; SNOMED CT-AU, AMT and ICD-10-AM come only through site-supplied mappings. "Inference" bullets are the researcher's reasoning, not sourced facts.

## Q1. Synthea: Australian adaptations, chronic-disease modules, labs, imaging, exports, and how hard it is to localise

### Takeaway
There is no official Synthea-AU, and the official `synthea-international` repository has no Australian configuration. Two independent Australian adaptations exist:
- **CSIRO AEHRC's "Australianised Synthea"**: a 117,258-patient Queensland dataset, CC BY 4.0, released July 2024.
- **A community "Synthea_AU" configuration**: on Zenodo since September 2025, with Australian census demographics, postcodes and a Medicare-only payer. Its code repository returns 404.

In both, the clinical content is still US Synthea underneath: RxNorm medicines, SNOMED CT conditions, LOINC observations, US-derived module logic and US-style names and identifiers. Synthea itself is Apache-2.0 and actively maintained (v4.0.0, March 2026). It exports FHIR R4/STU3/DSTU2, Bulk FHIR, C-CDA, CSV, CPCDS and plain text. It writes only template-based "notes" and no narrative pathology, imaging or specialist reports.

### Cited Findings
**Synthea core: licence, maintenance and exports**
- Licence is Apache-2.0, copyright The MITRE Corporation 2017-2025; about 5,019 commits on master. — [synthetichealth/synthea](https://github.com/synthetichealth/synthea)
- Recent releases on the releases page:
  - v4.0.0 (05 Mar): US Core 7 support in the FHIR R4 exporter, a new scoliosis module, Gradle 9 and JDK 25 support, JDK 17 minimum.
  - v3.4.0 (05 Nov): hypertension onset recalibrated, outdated SNOMED codes replaced, ICD-10-CM condition mapping added to the FHIR R4 exporter.
  - v3.3.0 (06 Sep): Flexporter, dental modules, US Core 3.1.1 and 6.1.0.
  - v3.2.0 (16 Jun).
  - A rolling "master-branch-latest" build dated 25 Nov fixes encounter order in text exports.

  The page gives day and month only, no year. — [Synthea releases](https://github.com/synthetichealth/synthea/releases)
- Export formats:
  - FHIR R4, STU3 and DSTU2.
  - Bulk FHIR ndjson (`exporter.fhir.bulk_data`).
  - C-CDA (`exporter.ccda.export`).
  - CSV (`exporter.csv.export`).
  - CPCDS.
  - — [Synthea README](https://github.com/synthetichealth/synthea)
- More exporter switches:
  - FHIR R4 is on by default.
  - `exporter.fhir.use_us_core_ig` defaults to false, with US Core 5.0.1 as the default version when it is enabled.
  - `exporter.text.export` produces a "simple text format".
  - `exporter.years_of_history` defaults to 10 years.
  - — [Synthea wiki: Common Configuration](https://github.com/synthetichealth/synthea/wiki/Common-Configuration)
- Synthea's FHIR output includes DocumentReference resources with US Core category "clinical-note". — [Synthea-generated sample patient (Greifswald medax test data)](https://git.uni-greifswald.de/MILA_public/medax_pipeline/src/commit/c2785e5b6f73de97c49f273303cf07790bfacc3c/testData/Dorthy94_Klocko335_50390ac6-8c15-46f2-3b23-767f52a2e80c.json)

**Synthea clinical notes**
- Note text comes from one FreeMarker template, `templates/notes/note.ftl`. — [Synthea templates/notes](https://github.com/synthetichealth/synthea/tree/master/src/main/resources/templates/notes)
- The template's sections are:
  - Date.
  - Chief complaint, from symptoms.
  - History of present illness: age, ethnicity, race, sex and active conditions.
  - Social history.
  - Allergies.
  - Medications.
  - Assessment and plan, including lab reports, procedures, prescribed medicines, immunisations and care plans.

  It is fill-in-the-blanks text, for example "The patient was prescribed the following medications:". — [note.ftl (raw)](https://raw.githubusercontent.com/synthetichealth/synthea/master/src/main/resources/templates/notes/note.ftl)

**Synthea CSV output and code systems**
- There are 18 CSV tables, including observations, imaging_studies, medications, conditions, procedures, encounters, providers, organizations and payers. — [Synthea wiki: CSV File Data Dictionary](https://github.com/synthetichealth/synthea/wiki/CSV-File-Data-Dictionary)
- Code systems per data type:
  - Observations and labs: LOINC.
  - Conditions, procedures and body sites: SNOMED CT.
  - Medications and medication allergies: RxNorm.
  - Immunisations: CVX.
  - Imaging studies: DICOM DCM modality and SOP codes, plus DICOM series and instance UIDs.
  - Units are an optional free column with no defined unit system.
  - — [Synthea wiki: CSV File Data Dictionary](https://github.com/synthetichealth/synthea/wiki/CSV-File-Data-Dictionary)

**Synthea disease modules**
- The modules folder has about 78 top-level modules (the listing may be truncated). Chronic-disease modules relevant to ReportTriage:
  - `asthma`, `copd`, `chronic_kidney_disease`, `congestive_heart_failure`, `hypertension`, `atrial_fibrillation`, `stable_ischemic_heart_disease`, `myocardial_infarction`, `stroke`, `hypothyroidism`, `gout`, `osteoporosis`, `osteoarthritis`, `rheumatoid_arthritis`, `lupus`, `dementia`, `epilepsy`, `sleep_apnea`.
  - Diabetes sits in `metabolic_syndrome_disease` and `metabolic_syndrome_care`, plus `diabetic_retinopathy_treatment`.
  - Cancers: `breast_cancer`, `colorectal_cancer`, `lung_cancer`, `acute_myeloid_leukemia`, `veteran_prostate_cancer`.
  - Also `dialysis`, `kidney_transplant`, `sepsis`, `urinary_tract_infections`, `covid19`, `hiv_care`.
  - There is no standalone "diabetes" or "depression" module. Depression appears only as `veteran_mdd`.
  - — [Synthea modules directory](https://github.com/synthetichealth/synthea/tree/master/src/main/resources/modules)

**Localising Synthea to a non-US area**
- Files to supply:
  - `demographics.csv`, `zipcodes.csv` and `timezones.csv`.
  - Hospital and primary-care provider files.
  - A payers file that maps Medicare, Medicaid and Dual Eligible to a local payer.
  - Optionally, name files and cost files.
  - `generate.geography.country_code`.
- Caveats from the wiki:
  - Patients still get US features such as a Social Security Number and a US-style phone number.
  - "Localization in Synthea is not fully solved."
  - In the worked example, latitude and longitude appear swapped.
  - — [Synthea wiki: Other Areas](https://github.com/synthetichealth/synthea/wiki/Other-Areas)

**synthea-international**
- About 27 country or area folders, including New Zealand (`nz`) but no Australia (`au`). Licence is Apache-2.0, MITRE 2020-2021, 71 commits. — [synthetichealth/synthea-international](https://github.com/synthetichealth/synthea-international)
- Localisation quality is limited:
  - Providers come from OpenStreetMap.
  - Postcodes come from geonames.org.
  - Finnish demographics are reused for all European countries.
  - Names are US names except for Finland.
  - Phone numbers stay in US format.
  - Some regions do not work.
  - — [synthetichealth/synthea-international](https://github.com/synthetichealth/synthea-international)

**CSIRO AEHRC Australianised Synthea and dataset**
- Dataset record:
  - Title: "Australian synthetic healthcare data with Synthea".
  - Authors: Diouf, O'Brien, Hassanzadeh, Truran, Ngo, Raniga, Bauer, Hansen, Khanna, Reguant, Lawley and Grimes.
  - Publisher: CSIRO, 2024 (v1), available from 2024-07-04.
  - Licence: CC BY 4.0.
  - Size: 117,258 synthetic patients from Queensland.
  - DOI: 10.25919/efcw-bm49.
  - Download: CSIRO Data Access Portal collection csiro:61499.
  - No code repository is linked.
  - — [researchdata.edu.au record](https://researchdata.edu.au/australian-synthetic-healthcare-synthea/3378771); [CSIRO DAP collection](https://data.csiro.au/collection/csiro:61499)
- The companion paper is Diouf et al., "An approach for generating realistic Australian synthetic healthcare data", MEDINFO 2023, Studies in Health Technology and Informatics 2024. It generated 100,000 patients following Queensland demographics. — [Griffith repository](https://research-repository.griffith.edu.au/items/72eabf86-d519-4451-bb65-08accab5cdc4); [DOI 10.3233/SHTI231079](https://doi.org/10.3233/SHTI231079)
- The CSIRO MEDINFO slides (11 July 2023) list these AEHRC changes:
  - Family history added to the asthma, osteoarthritis and cystic fibrosis modules.
  - Australian patient names.
  - Australian time zones.

  Sample output still shows:
  - Synthea-style numbered names, such as "Kristen940 Wolf938".
  - US-style driver IDs, such as "S99978024".
  - Queensland localities with latitude and longitude, such as Seisia and Morningside.
  - LOINC vital signs.
  - RxNorm US medicines with US costs, such as "198405 Ibuprofen 100 MG Oral Tablet" and "313782 Acetaminophen 325 MG Oral Tablet".

  Cohort example: 67% of CKD patients were prescribed "Lisinopril 10mg tablet". The stated limitations are that the model "may deviate from Australian healthcare intricacies" and does not capture disease relationships outside each module. CSIRO's "current work" was ML-based generation. — [HISA-hosted CSIRO presentation PDF](https://airdrive.eventsair.com/eventsairaueprod/production-hisa-public/ab5424f7dd96434ca0215524f24a65f0)

**Community "Synthea_AU" (Zenodo)**
- Record details:
  - Title: "Australian Version of Synthea" / "Synthea_AU: Synthetic Patient Population Dataset for Australia".
  - Author: Roger Ward.
  - Published 18 Sep 2025, v1.
  - Licences listed: CC BY 4.0 and Apache-2.0.
  - Inputs: a subset of the 2016 Australian Census, plus CSV configuration files from Dr Ibrahima Diouf (CSIRO).
  - Disease incidence, progression and medicines are aligned to Australian patterns "where available", but the condition distribution was left unchanged.
  - The record mentions about 6.2 GB of CSV and 46 GB of FHIR output, but only a README is downloadable.
  - Linked code repository: github.com/Evinett/synthea_AUv2, which returned HTTP 404 when checked in November 2026.
  - — [Zenodo 10.5281/zenodo.17149993](https://zenodo.org/records/17149993)
- README contents:
  - AU geography (cities, states, postcodes such as Melbourne 3000) under `src/main/resources/geography/`.
  - `payers/au/insurance_companies.csv`; the US payer and eligibility workflow is "bypassed / replaced" with a simplified Medicare-only setup.
  - Run per state with `./gradlew run --args="-p 10 -s 12345 \"New South Wales\""`.
  - Only NSW and Victoria are verified; other states are "configured".
  - Outputs: CSV and FHIR bundles.
  - OMOP export is mentioned only as a possible future request.
  - — [Zenodo README file](https://zenodo.org/records/17149993/files/Australian_Synthea_README.md?download=1)

**PySynthea and the FHIR community**
- PySynthea (Cruz and Rey-Blanco, TietAI; arXiv 2606.28346, June 2026; paper licensed CC BY 4.0) is a Python-native reimplementation of Synthea. It exports FHIR R4 bundles, CSV in the Synthea convention, JSON and Parquet. No Australian or localisation features and no notes generation were found in the paper. No repository URL was found in the extracted text. — [arXiv 2606.28346](https://arxiv.org/pdf/2606.28346)
- A 2018 FHIR community thread asked for synthetic data conforming to the Australian Patient profile. This shows the need is long-standing. — [chat.fhir.org archive: Synthetic Australian patient data](https://chat-archive.fhir.org/stream/179173-australia/topic/Synthetic.20Australian.20patient.20data.html)

### Inferences
**Fit for ReportTriage**
- Neither Australian adaptation touches clinical vocabularies. Medicines are still RxNorm and US products, units and reference ranges are US Synthea defaults, and no AMT/PBS, SNOMED CT-AU or ICD-10-AM content was seen.
- Using either for ReportTriage needs four mappings:
  - RxNorm to drugref identifiers. This needs an open crosswalk or a hand-curated subset of about 200 to 400 commonly used drugs.
  - SNOMED CT to ICD-11 for conditions. WHO publishes ICD-11 mapping tables.
  - Checking LOINC lab codes against Australian RCPA/PITUS-style pathology codes and SI units. For example, Australian labs report glucose and creatinine in mmol/L and µmol/L, while US Synthea uses mg/dL. This is an inference to verify against Synthea output.
  - Replacing US identifiers (SSN, driver's licence, phone) with the sister project's Medicare, IHI, address and facility generator.
- Synthea is best used as a longitudinal "patient record backbone": conditions, medicines and serial LOINC observations, for example HbA1c and lipids from the metabolic syndrome modules and eGFR from CKD, though this was not verified. ReportTriage needs earlier results and chronic conditions to compare against, and this backbone supplies them.
- Synthea does not produce HL7 v2 ORU^R01 pathology messages, narrative radiology reports or specialist letters. A bridge is needed, for example FHIR Observation or DiagnosticReport to HL7 v2.4 ORU with Australian MSH/OBR/OBX conventions. The sister project's local LLM could then write report prose seeded from Synthea facts.
- Imaging output is DICOM study metadata only (modality, body site, UIDs), with no report text.

**Licensing and choice of base**
- Licences are compatible with AGPL-3.0: Apache-2.0 code can be incorporated into AGPL-3.0 work, and CC BY 4.0 data needs only attribution. Nothing here needs a commercial licence.
- The 2024 CSIRO dataset is a fixed snapshot built on 2023-era Synthea, with no public code found. The Zenodo Synthea_AU code link is dead.
- It is probably more maintainable to build a small, owned Australian config layer on current upstream Synthea (v4.x) than to depend on either. That layer would hold geography, demographics, payers and providers from the sister project, plus a medicine and code crosswalk post-processor.

### Gaps
- Whether the 2024 CSIRO dataset ships CSV, FHIR or both, and which Synthea version it used: the DAP page did not render through the fetch tool. A search snippet suggests a FHIR Patient file set ("lg") on data.csiro.au.
- Whether the CSIRO Australianised Synthea source code is public anywhere.
- The status of the Evinett/synthea_AUv2 repository (404: private, renamed or deleted?).
- The exact years of Synthea releases: the page shows day and month only. The reading of v4.0.0 as March 2026 and v3.4.0 as November 2025 is inferred from ordering and not confirmed.
- The exact lab panels (LOINC lists) and reference ranges emitted by each chronic-disease module were not enumerated. Reading the module JSON or a sample run would confirm them.
- No published validation of Synthea-AU against Australian prevalence data (AIHW, BEACH) was found beyond the cohort summaries in the CSIRO slides.

## Q2. CSIRO AEHRC, Sparked, HL7 AU (AU Core / AU Base) and ADHA test data

### Takeaway
The most useful official Australian synthetic source is HL7 Australia's `au-fhir-test-data` repository (CC0 1.0). It holds synthetic FHIR JSON for AU Core, AU Base, AU Patient Summary and AU eRequesting, with Medicare, IHI and HPI test identifiers, and supports Sparked testing events. AU Core 2.0.0 (the current published standard) also ships example resources, including a lipid panel and a COVID pathology Observation. These are small, hand-curated conformance examples, not populations, and have no narrative reports. ADHA's My Health Record test data is restricted to conformance testing.

### Cited Findings
**HL7 AU FHIR test data**
- Repository `hl7au/au-fhir-test-data`:
  - Licence: CC0 1.0 Universal.
  - Contents: "Synthetic (realistic but not real) FHIR test data" for Connectathons, Sparked test events and developer testing.
  - Coverage: AU Core, AU Patient Summary, AU eRequesting, AU Base and a "connected-care" story set.
  - Activity: about 785 commits on master, with releases tagged from master.
  - Identifiers: a source spreadsheet supplies Services Australia-derived identifiers (Medicare, IHI, HPI).
  - — [hl7au/au-fhir-test-data](https://github.com/hl7au/au-fhir-test-data)
- A fork/mirror README describes:
  - Generation from CSV via CSV-to-FHIR maps (`Sparked.Csv2FhirMapping/Maps`) and GitHub workflows.
  - A Postman collection for AU Core testing, including instances with missing and suppressed data.
  - A separate set of non-conformant "fail case" files.
  - Batch upload to a FHIR server via PUT.
  - Coverage at that snapshot: AU Core 1.1.0-preview, eRequesting 0.3.0-preview, AU Base 5.1.0-preview.

  This is a fork, so versions may lag the official repository. — [Sudo-JHare/au-fhir-test-data (fork)](https://www.github.com/Sudo-JHare/au-fhir-test-data)

**Sparked program**
- Sparked's Reference Implementation and Testing Service for AU Core gives implementers open-source tools, test data and infrastructure. — [Sparked Products & Resources](https://sparked.csiro.au/index.php/sparked-products-resources); [Sparked home](https://sparked.csiro.au/)
- An evaluation of the program for 2023-2025 was published by the Department of Health in January 2026. Not read in detail. — [Sparked Program Review (health.gov.au PDF)](https://www.health.gov.au/sites/default/files/2026-01/sparked-program-review-evaluation-report-2023-2025.pdf)

**AU Core examples**
- The examples page for AU Core 2.0.0 Working Standard ("current published version", page built 2026-01-28) includes:
  - Observation: COVID pathology result (not detected).
  - Observation: lipid panel (HDL, LDL, triglycerides, total cholesterol/HDL ratio).
  - Specimen: nasal swab.
  - Medication: branded pack, two-ingredient product, simvastatin 40 mg.
  - MedicationRequest: paracetamol/codeine, Reaptan, simvastatin.
  - MedicationStatement: bisoprolol 2.5 mg, Bactrim DS, chloramphenicol 1% eye ointment, Diflucan.
  - Condition: CKD, UTI, "no known condition".
  - There are no DiagnosticReport, HbA1c or eGFR examples on that page.
  - — [AU Core examples](https://hl7.org.au/fhir/core/examples.html)

**ADHA / My Health Record**
- The Agency's conformance test data is "for CCD testing only". Notice of Connection (NoC) testing uses data supplied and observed by the National Infrastructure Operator (Services Australia). FHIR Gateway software is outside the conformance assessment scope. — [ADHA developer: Testing and conformance](https://developer.digitalhealth.gov.au/products/testing-and-conformance); [ADHA developer: Conformance test specification](https://developer.digitalhealth.gov.au/resources-and-documentation/nsms-product-component-types/conformance-test-specification)
- A 2017 paper on a third-party My Health Record app said developer test data should be larger and richer, reflecting complete records of several patients. This is a researcher's view, not an Agency position. — [arXiv 1709.03577](https://arxiv.org/pdf/1709.03577)

**Other CSIRO synthetic data work**
- Other AEHRC synthetic work (from the slides):
  - Synthetic brain MRI with a GAN (Rusak et al. 2020, 2021).
  - "Historically informed" synthetic data for patient-flow simulation (Kenny et al. 2021).
  - — [CSIRO presentation PDF](https://airdrive.eventsair.com/eventsairaueprod/production-hisa-public/ab5424f7dd96434ca0215524f24a65f0)
- CSIRO Data61's Information Security and Privacy group has a privacy-preserving synthetic data generation project. A resulting synthetic dataset was released via Australian Dataverse, but it is not clearly health-specific. — [CSIRO ISP: Privacy-Preserving Synthetic Data Generation](https://research.csiro.au/isp/privacy-preserving-synthetic-data-generation/)

### Inferences
- `au-fhir-test-data` (CC0) is the safest base for AU-conformant FHIR fixtures for ReportTriage's planned FHIR reader. CC0 has no attribution or copyleft friction with AGPL. It is also the place to find realistic AU identifier formats.
- It probably carries SNOMED CT-AU and AMT codes, as AU Core profiles do. ReportTriage's licence-clean core vocabularies (LOINC, ICD-11, drugref) would then need a mapping layer for these fixtures. This is inferred from AU Core's terminology bindings and is not verified in the files.
- None of these official sources gives longitudinal multi-result histories or narrative reports. They test format conformance, not triage logic.
- ADHA and My Health Record test data cannot be redistributed or repurposed for a public demo. That follows from the "CCD testing only" and NIO-supplied data terms.

### Gaps
- Exact current release tag and date of `hl7au/au-fhir-test-data`, patient count, and whether it has DiagnosticReport or pathology Observations with LOINC codes: the GitHub page did not show them, and the GitHub API was blocked in this session.
- The code systems used in the AU Core examples (LOINC vs SNOMED CT-AU for results; AMT for medicines): not shown on the examples page.
- Whether ADHA publishes CDA or FHIR sample documents (for example Discharge Summary, Pathology Result Report or Diagnostic Imaging Report clinical packages) with synthetic narrative, and on what terms. Not reached in this pass.
- Whether HL7 AU's eRequesting test data includes matching pathology result messages.
- No synthetic dataset from Ontoserver or Pathling test data was found. Pathling is an analytics server, not a generator.

## Q3. Other generators and datasets: tabular synthesisers, HL7 v2 generators, LLM clinical-note corpora, and Australian/NZ government synthetic data

### Takeaway
**Narrative text.** The one Australian-specific narrative corpus is SynGP500: 500 GPT-5-generated Australian GP notes reviewed by a GP and coded to SNOMED CT-AU. Its licence is CC BY-NC-SA 4.0, which is non-commercial and share-alike. Large open note corpora such as Asclepius are also non-commercial and US-centric.

**Messaging generators.** Open-source HL7 v2 generators that can emit ORU^R01 exist (hl7gen, Pidgeon, the InterSystems patient generator, the Rust `hl7v2` crate). Google's Simulated Hospital (Apache-2.0) was archived in March 2025. None is pathology- or Australia-specific.

**Tabular synthesisers.** The MOSTLY AI SDK is Apache-2.0 and runs locally. SDV is Business Source License, which restricts production use: flag it.

**Government synthetic data.** The only Australian government synthetic health data found is WA Health's application-gated EDDC, HMDC and WA Cancer Registry files. No synthetic datasets from NSW Health, VAHI, AIHW, ABS or Te Whatu Ora were found.

### Cited Findings
**SynGP500**
- Release details:
  - Author: Piyawoot Songsiritat (GP, FRACGP), self-funded.
  - arXiv 2512.15259, 17 Dec 2025.
  - 500 adult GP notes, about 245k words, mean about 606 words.
  - Generated with GPT-5 (batch API, temperature 1.0).
  - Guided by RACGP 2022 curriculum topics, BEACH prevalence weighting, nine consultation settings, remoteness classes MM1-MM7, psychosocial factors and clinician writing personas.
  - LLM-screened, then GP-reviewed.
  - Plain UTF-8 text named `{SNOMED_code}_{ID}_{condition}.txt`, mapped to SNOMED CT-AU.
  - Licence: CC BY-NC-SA 4.0, at github.com/pisong314/syngp500.
- Stated limitations:
  - No paediatrics.
  - Single-GP review.
  - Notes are longer than real ones.
  - Not yet compared with real notes.
- The authors state that no public Australian primary-care clinical text corpus, real or synthetic, existed before it.
- — [arXiv 2512.15259 (SynGP500)](https://arxiv.org/html/2512.15259v1)

**Synthetic clinical-note and report corpora**
- Asclepius-Synthetic-Clinical-Notes: about 158k synthetic discharge summaries generated with GPT-3.5 from PMC-Patients case reports, with instruction-answer pairs. CSV and Parquet, 402 MB, CC BY-NC-SA 4.0. The paper is arXiv 2309.00237 (Sept 2023). A MIMIC-III-based variant is on PhysioNet. — [Hugging Face: starmpcc/Asclepius-Synthetic-Clinical-Notes](https://huggingface.co/datasets/starmpcc/Asclepius-Synthetic-Clinical-Notes)
- RXL-RADSet: 1,600 synthetic radiology reports (CT, MRI, mammography, ultrasound), validated by radiologists. CC BY-NC-SA 4.0, gated access with a stated-use requirement. — [Hugging Face: RadioX-Labs/RADSet](https://huggingface.co/datasets/RadioX-Labs/RADSet/blob/main/README.md)
- Other radiology and pathology sets:
  - The "Chameleon" set of 500 synthetic radiology reports (GPT-4) has no licence shown. — [SIIM 2025 poster](https://annualmeeting.siim.org/wp-content/uploads/2025/04/12-Chameleon-Dataset-Large-Synthetic-Satvik-Tripathi.pdf)
  - A set of 227 synthetic oncology pathology reports from several LLMs is described in JoVE, with no hosting or licence found. — [JoVE visualize](https://visualize.jove.com/40270415/)
  - WitnessDataFactory sells synthetic pathology datasets commercially. — [Hugging Face: WitnessDataFactory](https://huggingface.co/WitnessDataFactory)

**Synthea Coherent Data Set**
- Synthea Coherent Data Set (MITRE): cardiovascular-focused synthetic records combining FHIR, DICOM MRI images, genomics, ECG and "simple clinical notes". CC BY 4.0, freely available at `s3://synthea-open-data/coherent/` on the AWS Open Data Registry. Paper: Electronics 2022. — [AWS Registry of Open Data: Synthea Coherent](https://registry.opendata.aws/synthea-coherent-data/); [Walonoski et al., Electronics 11(8):1199](https://www.doi.org/10.3390/electronics11081199)

**HL7 v2 message generators**
- hl7gen (PyPI, MIT): synthetic HL7 v2.5 messages of any type (ADT_A01, ORU_R01, ORM_O01 and others), with validation and ORU-to-FHIR conversion. An optional `--realistic` mode uses Claude, an external LLM API, for personas. — [PyPI: hl7gen](https://pypi.org/project/hl7gen/)
- Pidgeon (GitHub): generates and validates HL7, FHIR and NCPDP messages, for example `pidgeon generate ORU^R01 --count 10`. — [ConnorBritain/pidgeon](https://github.com/ConnorBritain/pidgeon)
- Google Simulated Hospital:
  - Generates HL7 v2 hospital event streams.
  - Apache-2.0, 150 commits.
  - Archived (read-only) on 28 Mar 2025.
  - Demographics are configurable.
  - Lab result and reference-range configurability is not stated on the README.
  - — [google/simhospital](https://www.github.com/google/simhospital)
- Other generators:
  - The InterSystems tool-patient-generator (Node.js) produces ADT^A28, ADT^A08, ORU^R01 and SIU^S12 from seeded patients and clinicians. — [intersystems-ib/tool-patient-generator](https://github.com/intersystems-ib/tool-patient-generator)
  - The Rust `hl7v2` crate has a template-based synthetic generator. — [docs.rs hl7v2 1.2.1](https://docs.rs/crate/hl7v2/1.2.1/source/src/synthetic/generate.rs)
  - IRIS HL7v2Gen needs InterSystems IRIS for Health, a commercial platform. — [InterSystems Open Exchange: iris-HL7v2Gen](https://openexchange.intersystems.com/package/iris-HL7v2Gen)

**Tabular synthesisers**
- MOSTLY AI SDK: Apache-2.0 ("fully permissive"). It trains and generates locally by default and supports single-table, multi-table and time-series data. Text columns use an LSTM or fine-tuned Hugging Face language models. — [mostly-ai/mostlyai](https://github.com/mostly-ai/mostlyai)
- SDV (DataCebo): the public "SDV Community" is distributed under the Business Source License. PyPI metadata for an older version says "Free for non-commercial use (BSL-1.1)". The paid SDV Enterprise handles larger multi-table schemas. A SourceForge mirror wrongly lists MIT. — [sdv-dev/SDV](https://github.com/sdv-dev/SDV); [PyPI: sdv](https://pypi.org/project/sdv/); [TechCrunch](https://techcrunch.com/?p=2638908)

**Australian and NZ government synthetic data**
- WA Department of Health synthetic datasets:
  - Datasets: EDDC 2022 and HMDC 2022, each unlinked and linked; WACR Melanoma 2010-2020; WACR Stomach Cancer 2010-2022.
  - Generated with AI/ML models trained on real data and described as "entirely artificial".
  - Access by online application, with review usually taking about 10 business days. External users get delivery through MyFT; internal users get SQL access.
  - Data dictionaries are provided in Excel or PDF.
  - No licence or cost is stated on the page, which was last reviewed 19-10-2026.
  - — [WA Health: Synthetic data](https://www.health.wa.gov.au/Articles/A_E/data-linkage/Synthetic-data)
- New Zealand:
  - An NZMJ viewpoint argues for synthetic primary-care data, citing OpenSAFELY as precedent. — [NZMJ vol 139 no 1636](https://nzmj.org.nz/journal/vol-139-no-1636/our-health-data-is-our-wealth-improving-primary-healthcare-data-access-for-research-in-aotearoa-new-zealand)
  - The Te Whatu Ora Primary Health Data Set Programme (Phase 2, May 2023) and the Auckland Health Data Platform curate real, not synthetic, collections. — [Te Whatu Ora PHDP Phase 2](https://www.tewhatuora.govt.nz/assets/Publications/Primary-Health-Data-Set-Programme/PHDP-Phase-2-Summary-Establishment-of-a-Foundational-Primary-Care-Data-Set-for-New-Zealand.pdf); [Auckland Health Data Platform](https://healthdata.auckland.ac.nz/datasets)
  - synthea-international has an `nz` configuration. — [synthea-international](https://github.com/synthetichealth/synthea-international)

### Inferences
**Licence fit for an AGPL project**
- CC BY-NC-SA 4.0 corpora (SynGP500, Asclepius, RXL-RADSet) can be used for internal testing, style reference or prompt exemplars. They should not be vendored into the AGPL-3.0 ReportTriage repository or its demo bundles:
  - NC conflicts with AGPL's permission for commercial use.
  - SA creates a second, incompatible copyleft.
  - SynGP500 is still the best style and realism benchmark for Australian GP note prose. The sister project's local-LLM notes could be compared against it.
- No open, Australian-specific corpus of synthetic pathology, radiology or specialist letters was found. Generating these with local LLMs, seeded from structured Synthea-style facts, is the realistic route. Output licence would then be controlled by the project, for example CC0 or CC BY.

**Generators and tools**
- hl7gen (MIT) or a small in-house ORU builder (for example, HAPI-based or python-hl7) could render Australian v2.4/v2.3.1 ORU^R01 messages from Synthea observations. This would need AU pathology conventions:
  - OBX-3 coded with LOINC.
  - Australian units and reference ranges.
  - Abnormal flags.
  - NTE or ED/PDF segments carrying report text.

  hl7gen's `--realistic` mode calls an external LLM API and should be avoided for offline, data-sovereign use.
- SDV's BSL makes it unsuitable as a hard dependency for an "every dependency usable without a commercial licence" policy. MOSTLY AI SDK (Apache-2.0) is the licence-clean tabular option. Tabular synthesisers need real seed data to train on, though, so they are of little use without access to real Australian GP data.
- The WA Health synthetic files (ED and hospital morbidity) are hospital administrative data, application-gated and probably ICD-10-AM coded. They are not suitable for redistribution with an open-source tool, but could validate case-mix realism.

### Gaps
- Gretel: status after its reported 2025 acquisition by NVIDIA and the licence of gretel-synthetics were not checked in this pass.
- MIMIC-derived synthetic sets and "Synthea for ICU" were not researched. Separately from this research, MIMIC is known to need PhysioNet credentialing and a data use agreement, but that was not verified here.
- MedSyn, PADARSER, HAPI test data and other Hugging Face synthetic-note sets (for example augmented-clinical-notes) were not covered for lack of time.
- No synthetic health datasets were found from NSW Health, VAHI, SA Health, AIHW or ABS. The ABS offers confidentialised, not synthetic, microdata, but this was not verified here. Absence of evidence is not proof.
- Licence and maintenance details of Pidgeon and the InterSystems generator were not confirmed.

## Q4. Australian GP clinical system demo and training databases (Best Practice, MedicalDirector, Medtech, Zedmed, Genie)

### Takeaway
Only Best Practice (Bp Premier) has documented evidence of a bundled "Samples" training database with fictitious users and patients. It sits inside the licensed product, and no evidence was found that it can be exported or used outside the vendor's software. No public documentation was found for MedicalDirector, Medtech (Evolution/32), Zedmed or Genie demo databases. None of these is a usable open data source for ReportTriage.

### Cited Findings
- Bp Premier and its Samples database:
  - Bp Premier "ships with a samples database" for training new staff without touching real records.
  - Users log in with sample usernames such as "Dr Fredrick Findacure" and the password "samples".
  - It opens via a `/samples` shortcut switch.
  - It is excluded from Bp Premier backups.
  - The installation guide recommends it for staff training at trial sites.
  - The pages are versioned by Bp release (Orchid, Saffron, Jade, Oxford); the Orchid guide was last updated January 2022.
  - — [Bp Premier KB: Access the samples database (Orchid)](https://kb.bpsoftware.net/bppremier/Orchid/Utilities/SamplesDB.htm); [Bp Premier KB (Saffron)](https://kb.bpsoftware.net/bppremier/saffron/Database/SamplesDB.htm); [Bp Premier Installation Guide (Orchid)](https://kb.bpsoftware.net/docs/orchid/BpPremier_InstallationGuide.pdf)
- Medtech: public pages describe onsite training, trial migrations and the Insight Portal for guides and webinars, but no demo patient database. — [Medtech Evolution FAQ](https://medtechglobal.com/nz/evolution-product-faq); [Medtech Insight](https://insight.medtechglobal.com)
- Searches for MedicalDirector, Zedmed and Genie demo or training databases returned no relevant vendor documentation. — (no source; recorded as a gap)

### Inferences
- The Bp Samples database is proprietary data inside a commercially licensed product, and its terms are unknown. Even if it holds sample investigation results and correspondence, it cannot be used or redistributed by an AGPL project without vendor permission.
- Its real value is as a target environment for site testing, for example checking how Bp imports HL7 results, not as a data source.
- Vendor developer or partner programmes (Bp Partner API, MedicalDirector developer programmes) may have test sandboxes. These would also be under NDA or commercial terms. This is unverified.

### Gaps
- What the Bp Samples database holds: whether sample patients have pathology results, inbox items or letters. The PDF and some KB pages returned 404.
- Whether any vendor allows Samples or demo data to be exported or used outside the product.
- MedicalDirector, Zedmed, Genie and Medtech32 (Australia) training-data documentation: not found publicly.

## Q5. Consolidated inventory: licence, activity, formats and narrative content

### Takeaway
For a licence-clean, Australian-flavoured ReportTriage demo, the usable components are:
- Upstream Synthea (Apache-2.0, active), plus a self-maintained AU config. The CSIRO and Zenodo AU configs are reference material.
- HL7 AU `au-fhir-test-data` (CC0) and the AU Core examples, for FHIR conformance.
- An open HL7 v2 builder (for example hl7gen, MIT) to render ORU^R01 messages.
- Local-LLM narrative reports. No open-licence Australian report corpus exists.
- CC BY-NC-SA corpora (SynGP500, Asclepius, RADSet) as references only.
- SDV (BSL), IRIS HL7v2Gen (needs IRIS), WA Health files (application-gated), ADHA/NIO test data (conformance-only) and vendor Samples databases are flagged as restricted.

### Cited Findings
Each row's sources are cited under Q1 to Q4. Abbreviations: AU = Australia; "Active" = activity seen in 2025-2026.

| Resource | AU adaptation | Licence | Activity / status | Output formats | Narrative text? | Key restriction / flag |
|---|---|---|---|---|---|---|
| Synthea (MITRE) — [repo](https://github.com/synthetichealth/synthea) | None upstream; needs a config | Apache-2.0 | Active: v4.0.0 05 Mar (2026 inferred); master build 25 Nov | FHIR R4/STU3/DSTU2, Bulk ndjson, C-CDA, CSV, CPCDS, text | Template notes (note.ftl) only | US codes (RxNorm, SNOMED, CVX), US identifiers |
| synthea-international — [repo](https://github.com/synthetichealth/synthea-international) | No AU; has NZ | Apache-2.0 | Low activity (71 commits) | Config files | n/a | Weak localisation (US names and phone numbers) |
| CSIRO "Australian synthetic healthcare data with Synthea" — [record](https://researchdata.edu.au/australian-synthetic-healthcare-synthea/3378771) | QLD demographics, AU names, AU time zones, family-history tweaks | CC BY 4.0 | Static v1, July 2024 | Unconfirmed (FHIR and/or CSV) | Synthea-level only | US medicines (RxNorm); no public code found |
| Synthea_AU (Zenodo, R. Ward) — [record](https://zenodo.org/records/17149993) | 2016 Census, AU postcodes, Medicare-only payer | CC BY 4.0 + Apache-2.0 | v1, 18 Sep 2025; code link 404 | CSV, FHIR | Synthea-level only | Only NSW and Vic verified; condition distribution unchanged |
| PySynthea — [arXiv](https://arxiv.org/pdf/2606.28346) | None | Paper CC BY 4.0; code licence not found | June 2026 preprint | FHIR R4, CSV, JSON, Parquet | Not found | Repository not located |
| Synthea Coherent Data Set — [AWS](https://registry.opendata.aws/synthea-coherent-data/) | None (US) | CC BY 4.0 | Static (2022) | FHIR, DICOM, genomics, ECG, notes | Simple notes | US-centric, cardiovascular only |
| HL7 AU au-fhir-test-data — [repo](https://github.com/hl7au/au-fhir-test-data) | Native AU (Medicare, IHI, HPI) | CC0 1.0 | Active (about 785 commits; tagged releases) | FHIR JSON; Postman; CSV inputs | No | Small conformance fixtures, not populations |
| AU Core 2.0.0 examples — [IG](https://hl7.org.au/fhir/core/examples.html) | Native AU | HL7 AU IG terms (not checked) | Current published (built Jan 2026) | FHIR JSON/XML | No | Few pathology examples (lipids, COVID) |
| ADHA / My Health Record conformance test data — [ADHA](https://developer.digitalhealth.gov.au/products/testing-and-conformance) | Native AU | Restricted to CCD testing | Current | Varies | Unknown | Not redistributable |
| SynGP500 — [arXiv](https://arxiv.org/html/2512.15259v1) | Native AU GP (RACGP, BEACH, MM1-7, SNOMED CT-AU) | CC BY-NC-SA 4.0 | v1, Dec 2025 | .txt notes | Yes (GP consult notes) | NC + SA: do not bundle in AGPL repo |
| Asclepius synthetic notes — [HF](https://huggingface.co/datasets/starmpcc/Asclepius-Synthetic-Clinical-Notes) | None (US case reports) | CC BY-NC-SA 4.0 | Static (2023) | CSV/Parquet | Yes (discharge summaries) | NC + SA |
| RXL-RADSet — [HF](https://huggingface.co/datasets/RadioX-Labs/RADSet/blob/main/README.md) | None | CC BY-NC-SA 4.0, gated | Recent (date not checked) | Text | Yes (radiology reports) | NC + SA, gated |
| hl7gen — [PyPI](https://pypi.org/project/hl7gen/) | None | MIT | Unverified | HL7 v2.5 (incl. ORU_R01), FHIR conversion | No (optional external LLM personas) | Avoid external-LLM mode |
| Google Simulated Hospital — [repo](https://www.github.com/google/simhospital) | None | Apache-2.0 | Archived 28 Mar 2025 | HL7 v2 | No | Abandoned |
| InterSystems tool-patient-generator — [repo](https://github.com/intersystems-ib/tool-patient-generator) | None | Not checked | Not checked | HL7 v2 (ORU^R01 etc.) | No | — |
| IRIS HL7v2Gen — [OpenExchange](https://openexchange.intersystems.com/package/iris-HL7v2Gen) | None | n/a | n/a | HL7 v2 (184 types) | No | Needs commercial IRIS for Health |
| MOSTLY AI SDK — [repo](https://github.com/mostly-ai/mostlyai) | None | Apache-2.0 | Not checked | Tabular, multi-table, time-series, text | Via LM fine-tune | Needs real seed data |
| SDV — [repo](https://github.com/sdv-dev/SDV) | None | Business Source License (BSL-1.1) | Active | Tabular | No | Restrictive licence: flag |
| WA Health synthetic EDDC/HMDC/WACR — [WA Health](https://www.health.wa.gov.au/Articles/A_E/data-linkage/Synthetic-data) | Native AU (WA hospital data) | Not stated; by application | Page reviewed Oct 2026 | Via MyFT/SQL; dictionaries in Excel/PDF | No | Application-gated; no redistribution evident |
| Bp Premier Samples DB — [KB](https://kb.bpsoftware.net/bppremier/Orchid/Utilities/SamplesDB.htm) | Native AU GP | Proprietary (part of a licensed product) | Ships with product | Inside Bp only | Unknown | Commercial; not usable outside vendor |

### Inferences
- **Recommended stack for ReportTriage test data.** Each piece is licence-clean:
  1. Upstream Synthea v4.x with an in-repo AU config: geography, demographics and providers from the sister project; a Medicare/private payer file; Australian name files.
  2. A post-processor that:
     - maps RxNorm to drugref and SNOMED CT to ICD-11;
     - converts US units to SI and Australian reference ranges;
     - swaps US identifiers for synthetic Medicare and IHI numbers.
  3. An ORU^R01 v2.4 renderer, either in-house or using hl7gen as MIT-licensed reference code.
  4. Local-LLM narrative for radiology and specialist letters and for pathology comment fields.
  5. `au-fhir-test-data` (CC0) fixtures for the FHIR reader.
- **Effort.** Localising Synthea's geography and payers is low effort: the Zenodo README shows it is a handful of CSV and properties files. Clinical localisation is the hard part: medicines (AMT/PBS-like prescribing), Australian lab units and ranges, and Australian care patterns such as GP management plans and PBS authority items. No existing project has done it.

### Gaps
- Licence terms for the AU Core IG example files (HL7 AU IG content is commonly CC0 or similar, but this was not checked).
- Last-commit dates for several GitHub repositories: the GitHub API was blocked in this session, and the HTML pages omit dates.
