# Sources for synthesising Australian pathology reports (HL7 v2 ORU and rendered text)

Research date: 27 Nov 2026. Scope: Australia, with NZ only where shared (RCPA/AACB are Australasian). Several government hosts (health.gov.au PDFs, safetyandquality.gov.au PDFs, rcpa.edu.au) returned HTTP 403/503 to automated fetches during this session. Findings about those documents come from search-result metadata and are marked as such. Re-check them by hand before relying on them.

## Message standards: AS 4700.2, HL7AU v2.4 (ADRM), HB 262, conformance, PIT, and public example ORU messages

### Takeaway
The current Australian pathology messaging standard is HL7 Australia's "Australian Diagnostics and Referral Messaging – Localisation of HL7 Version 2.4" (ADRM). It is free to read online but copyright-restricted ("all rights reserved"). Its Appendix 6 publishes real-shaped, fictitious example ORU^R01 and REF^I12 messages: structured prostate and colorectal histopathology, the SN datatype, PDF display segments, and Level 1/Level 2 REF zip bundles. These are the best public templates. AS 4700.2-2012 and HB 262-2012 are paid Standards Australia products and have been superseded in practice by ADRM. The Commission's pathology requirements set "HL7 v2.4 as localised for Australia (ADRM 2021.1 or later)" as the minimum.

### Cited Findings
**ADRM (HL7 Australia localisation of v2.4)**
- Table of contents: 1 Introduction; 2 Patient Administration for Pathology; 3 Datatypes; 4 Observation Reporting; 5 Observation Ordering; 6 Identifiers; 7 Patient Referral; Appendix 1 Parsing HL7v2; Appendix 2 Rendering of reports and display format; Appendix 3 Common Errors; Appendix 4 HL7 Code Tables; Appendix 5 Conformance statements; Appendix 6 Example messages; Appendix 7 Significant changes; Appendix 8 Simplified REF profile (Normative); Appendix 9 HL7v2 Virtual Medical Record (Normative) — [HL7AU ADRM index](https://hl7.org.au/archive/hl7v2wg/Australian-Diagnostics-and-Referral-Messaging---Localisation-of-HL7-Version-2.4_1278265.html)
- Status is shown as "HL7 Australia Standard Document - Current Draft", last modified 03 May 2021; the archive was generated 11 Aug 2023 — [HL7AU ADRM index](https://hl7.org.au/archive/hl7v2wg/Australian-Diagnostics-and-Referral-Messaging---Localisation-of-HL7-Version-2.4_1278265.html)
- **Licence:** "Joint Copyright © 2016-2021 Health Level Seven International and HL7 Australia Limited… reproduction of this material in any form is strictly forbidden without the written permission of the publishers." The text is free to read online. Do not copy it into an AGPL repository; implement from it instead — [HL7AU ADRM index](https://hl7.org.au/archive/hl7v2wg/Australian-Diagnostics-and-Referral-Messaging---Localisation-of-HL7-Version-2.4_1278265.html)
- A newer working copy of the conformance appendix lives on Atlassian: "Appendix 5 Conformance Statements (Normative)" — [hl7v2wgau.atlassian.net](https://hl7v2wgau.atlassian.net/wiki/spaces/OO/pages/1147296/Appendix+5+Conformance+Statements+Normative)
- Conformance statements are written to support testing. Sender conformance can be checked automatically against real or sample messages; receiver conformance has to be observed — [HL7AU Appendix 5](https://hl7.org.au/archive/hl7v2wg/1279290.html)
- The localisation guide states that it supersedes the specifications in AS 4700.2-2012 (from a search-result summary; not verified on the page) — [HL7AU Introduction](https://hl7.org.au/archive/hl7v2wg/1-Introduction_1278269.html)

**Appendix 6 example messages (public templates)**
- 6.1 Pathology ORU examples: "Structured reporting of colorectal cancer" (page 2621489), "Structured Prostate Cancer Histopathology Report" (page 2622059), "Use of Structured Numeric (SN) datatype" (page 31589982). Attachments: `20161019 - ProstateExample3-PDF.ORU` and `20180807 - Colorectal example.hl7` — [HL7AU Appendix 6](https://hl7.org.au/archive/hl7v2wg/2000213.html)
- 6.2 REF^I12 examples:
  - Level 1: "a single OBR/OBX group and a PDF display segment"
  - Level 2: "multiple OBR/OBX groups and a variety of display segments"
  - Versions 1.5 to 1.9 are available as zip bundles. Each bundle includes a readme.txt that describes the expected display outputs. There are also "Imperfect Referral" examples, which are negative test cases.
  - [HL7AU Appendix 6](https://hl7.org.au/archive/hl7v2wg/2000213.html)
- 6.3 points to the RCPA PITUS-18-20 project for SPIA example rendered reports, CDA and HL7 representations (rcpa.edu.au returned 403 to this session) — [HL7AU Appendix 6](https://hl7.org.au/archive/hl7v2wg/2000213.html); [RCPA PITUS-18-20](https://www.rcpa.edu.au/Library/Practising-Pathology/PTIS/PITUS-18-20)
- The direct attachment URL I tried (`/attachments/2000213/14581923.hl7`) returned an HTML "Content Not Found" stub, so the archive attachments may be broken. The inline example pages do work — [HL7AU archive](https://hl7.org.au/archive/hl7v2wg/2000213.html)
- **Prostate example (verbatim fragments)**, retrieved from the archive page:
  - `MSH|^~\&|MOADLEDIT^MOADLEDIT:3.1.2 (Build 6381) [win32-i386]^L|Unassigned^8D9FE669-...^GUID|||20161019162427+1100||ORU^R01^ORU_R01|XX10191624300-4735|P|2.4^AUS&Australia&ISO3166_1^HL7AU-OO-201701&&L|||AL|AL|AUS||en^English^ISO639`
  - Other segments: `PV1` with provider number `419786CW^CRUICE^ANTHONY^^^DR^^^AUSHICPR^L^^^UPIN`; `OBR-4 84908-3^Prostate Cancer Histopathology^LN`.
  - Hierarchical OBX-4 sub-IDs (1.1, 1.2.2.1 …) carry the RCPA protocol structure: `70949-3` CLUSTER rows, mixed LN, `LN-RCPA-000xx` local codes, SCT-coded values, `NM` with `mm^^ISO+`/`ug/L^^ISO+` units.
  - `OBX|40|FT|35266-6^Gleason score^LN...|3+4=7\.br\...`
  - The Base64 PDF is truncated on the page.
  - [HL7AU prostate example](https://hl7.org.au/archive/hl7v2wg/2622059.html)

**Display and rendering rules (ADRM Appendix 2)**
- **Display segment:** mandatory (HL7au:000008). Allowed formats are XHTML, RTF, PDF and FT. Multiple display segments must carry the same report detail — [HL7AU Appendix 2](https://hl7.org.au/archive/hl7v2wg/1278289.html)
- **HTML display segment:**
  - Identifier is `HTML^Display Segment as HTML^AUSPDI`. It is sent as ED and Base64 encoded, and should be the last OBX.
  - Allowed content: XHTML 1.0 preferred, embedded CSS only. No JavaScript, forms or iframes.
  - Required divs: `sendingAuthorityHeader`/`sendingAuthorityFooter` and `reportDisplay`, plus a mandatory `patientDemographicHeader`.
  - Images are referenced as `hl7v2://OBX.<setID>`.
  - [HL7AU Appendix 2](https://hl7.org.au/archive/hl7v2wg/1278289.html)
- **PDF display segment:** ED with identifier `PDF^^AUSPDI`, subtype `application^pdf`, Base64 encoded — [HL7AU Appendix 2](https://hl7.org.au/archive/hl7v2wg/1278289.html)
- **FT:** only highlight is supported for emphasis; `\.br\` marks line breaks. A display width of about 78 characters "is usually assumed but not specified or reliably supported", and HTML tables are recommended for tabular data — [HL7AU Appendix 2](https://hl7.org.au/archive/hl7v2wg/1278289.html)

**Paid and legacy standards**
- AS 4700.2-2012, "Implementation of HL7 v2.4 Part 2: Pathology and diagnostic imaging (diagnostics)", is a paid Standards Australia product. Its contents include an ORU^R01 appendix, display formats (XHTML/PDF/RTF/FT) and a PIT section (D6). It is listed as current on the store and "active" on the ADHA developer portal — [Standards Australia AS 4700.2-2012](https://store.standards.org.au/product/as-4700-2-2012); [ADHA developer listing](https://developer.digitalhealth.gov.au/standards/as-4700-2-2012-implementation-of-health-level-seven-hl7-version-2-4-part-2-pathology-and-diagnostic-imaging-diagnostics)
- HB 262-2012 (handbook) is a paid product that includes HL7 v2 and CDA examples — [Standards Australia HB 262-2012](https://store.standards.org.au/product/hb-262-2012)

**Current regulatory minimum**
- The Commission's pathology requirements set HL7 v2.4 as localised for Australia (ADRM 2021.1 or later) as the minimum, and list HL7 FHIR AU Core as an approved standard (from a search-result summary; the PDF returned 503).
- The "Requirements for Information Communication and Reporting" sixth edition (2026) supersedes the fifth edition (2023).
- These NPAAC-lineage requirements are now published by ACSQHC.
- [ACSQHC sixth edition 2026](https://www.safetyandquality.gov.au/sites/default/files/2026-08/Requirements-for-Information-Communication-and-Reporting-sixth-edition-2026.pdf); [Superseded fifth edition 2023](https://www.safetyandquality.gov.au/sites/default/files/2026-07/Superseded-Requirements-for-information-communication-and-reporting-Fifth-Edition-2023.pdf); [ACSQHC pathology standards requirements (2026-06)](https://www.safetyandquality.gov.au/sites/default/files/2026-06/Pathology-standards-requirements-for-information-communication-and-reporting.pdf)

**Validation tooling**
- The ADHA Clinical Package Validator automates some HL7 v2 conformance checks but "does not test conformance against all requirements" (search summary) — [ADHA download component](https://developer.digitalhealth.gov.au/resources/download/component/9000/6c1bb496-21ba-4128-9268-b7926e17ced9)

**PIT format**
- PIT is one of two industry-standard formats for electronic pathology transfer; the other is HL7.
- MedicalDirector help reproduces the "QML/S&N Pathology Results Transfer – Version 07 – 1 July 1996" file specification:
  - Line codes 100–399 are "RESULT REPORT INFORMATION".
  - 100 is the patient name, 101 the address, and 104 the birth details (DD/MM/YYYY).
  - This comes from a search snippet; both fetch URLs returned 404 this session.
  - [MedicalDirector PIT Format](https://knowledge.clinical.medicaldirector.com/topics/PIT_Format.html); [alt URL](https://www.medicaldirector.com/help/shared-content/PIT_Format.htm); [V4.3a copy](https://knowledge.clinical.medicaldirector.com/V4.3a/topics/PIT_Format.html)

### Inferences
- MSH-12 in synthetic v2.4 messages should be `2.4^AUS&Australia&ISO3166_1^HL7AU-OO-201701&&L` or a later ADRM profile ID. v2.3.1 messages (older labs) normally carry a plain `2.3.1`.
- A realistic message has:
  - an atomic OBX group, NM/ST/FT/CE/SN types, LOINC with UCUM units in `^^ISO+` form;
  - a trailing display OBX, either `PDF^^AUSPDI` ED or `HTML^...^AUSPDI` ED, or an FT text block;
  - provider numbers in `AUSHICPR` assigning authority format;
  - GUID-style placer/filler identifiers.
- Because ADRM is "all rights reserved", ReportTriage fixtures should be newly written messages that follow the documented structure, not copies of the Appendix 6 files. The fictitious names in the examples (e.g. "CITIZEN^GEORGE") show the convention.

### Gaps
- I could not retrieve the full text of the REF/RRI zip bundles, the SN example, the colorectal example, or a cumulative-result example. ADRM Appendix 2 as fetched has no rules for cumulative reports.
- No public Medical-Objects, HealthLink or Argus conformance test message sets turned up. Medical-Objects staff edit the ADRM, so its examples are effectively theirs.
- The full PIT line-code list (102/103, the 200s and 300s, header 000–099) is not confirmed, and I found no current PIT governance document.
- The ACSQHC sixth-edition content (mandatory report elements and requirement numbers) could not be read (503) and needs a manual check.

## Terminology, units, reference intervals, alert limits and report-content requirements

### Takeaway
SPIA (formerly APUTS) is distributed by ADHA's National Clinical Terminology Service as an RCPA zip bundle; the latest is v20260531 (DH-4384:2026). It covers chemical pathology and haematology reporting sets, a UCUM Preferred Units Table, the chemical pathology harmonised reference intervals, the microbiology organism subset, requesting terms and cancer-protocol information models. It needs an NCTS login, and its RCPA Terms of Use allow personal, non-commercial or within-organisation reproduction with no change to wording. That likely makes the data non-redistributable in an AGPL repository without RCPA permission. Harmonised adult intervals (AHRIA) are published in open papers, and a harmonised alert list exists as a "starter set".

### Cited Findings
**SPIA bundle**
- Latest release is "RCPA SPIA refset zip bundle v20260531 (DH-4384:2026)", release note dated 20 May 2026 — [NCTS release note May 2026](https://www.healthterminologies.gov.au/news-and-events/rcpa-pathology-terminology-and-information-models-and-draft-fhir-reference-set-resources-31-may-2026-release-note/)
- Updated in May 2026: Haematology Transfusion Reporting reference set; Microbiology Subset of Organisms (SNOMED CT); Requesting Pathology Terminology (SNOMED CT); "Top 50 Priority Tests for SPIA adoption" — [NCTS release note May 2026](https://www.healthterminologies.gov.au/news-and-events/rcpa-pathology-terminology-and-information-models-and-draft-fhir-reference-set-resources-31-may-2026-release-note/)
- Unchanged components, by version:
  - Feb 2026: Chemical Pathology Reporting reference set; Requesting Allergens.
  - Dec 2025: Blood Gases, Immunopathology and Microbiology Serology/Molecular reference sets; Preferred Units Table (UCUM); information models for gastric cancer, radical prostatectomy, andrology, cytopathology and genetic pathology.
  - Dec 2024: Chemical Pathology Harmonised Reference Intervals; Generic Surgical Pathology information model; FHIR mappings for cervical, colorectal, endometrial, ovary/fallopian tube and polypectomy; Urine Microbiology and Salmonella information model (LOINC data elements).
  - [NCTS release note May 2026](https://www.healthterminologies.gov.au/news-and-events/rcpa-pathology-terminology-and-information-models-and-draft-fhir-reference-set-resources-31-may-2026-release-note/)
- The bundle ships with "RCPA Pathology Terminology and Information Models Terms of Use v1.0". The Agency provides it "as is" — [NCTS release note May 2026](https://www.healthterminologies.gov.au/news-and-events/rcpa-pathology-terminology-and-information-models-and-draft-fhir-reference-set-resources-31-may-2026-release-note/)
- Downloading needs an NCTS login and agreement to the Terms of Use (search summary). RCPA terms allow download, display, print and reproduction "for personal, non-commercial use or within your organisation", with the copyright notice kept and no change to the wording of the reference sets — [NCTS RCPA product page](https://www.healthterminologies.gov.au/access-clinical-terminology/rcpa-pathology-terminology-and-information-models); [NCTS other terminologies](https://www.healthterminologies.gov.au/understanding-clinical-terminology-landing/other-terminologies-and-third-party-content/)
- The ADHA listing marks the Requesting Pathology Terminology reference set as "Access: Open" — [ADHA SPIA requesting refset](https://developer.digitalhealth.gov.au/standards/rcpa-spia-requesting-pathology-terminology-reference-set)
- Earlier releases (Sept 2024, Jan 2025, May 2025) are superseded by v20260531 — [ADHA Sept 2024 release](https://developer.digitalhealth.gov.au/standards/rcpa-pathology-terminology-information-models-spia-release-30-september-2024); [NCTS Jan 2025 note](https://www.healthterminologies.gov.au/news-and-events/rcpa-pathology-terminology-and-information-models-31-january-2025-release-note/); [NCTS May 2025 note](https://www.healthterminologies.gov.au/news-and-events/rcpa-pathology-terminology-and-information-models-and-draft-fhir-reference-set-resources-31-may-2025-release-note/)

**Harmonised adult reference intervals (AHRIA)**
- Table 3 of Tate, Koerbin and Adeli, EJIFCC 2016, licensed CC BY-NC 3.0. Values below are lower–upper limits.

  | Analyte | Units | Interval |
  |---|---|---|
  | Sodium | mmol/L | 135–145 |
  | Potassium | mmol/L | 3.5–5.2 |
  | Chloride | mmol/L | 95–110 |
  | Bicarbonate | mmol/L | 22–32 |
  | Creatinine, male, up to age 60 | µmol/L | 60–110 |
  | Creatinine, female, up to age 60 | µmol/L | 45–90 |
  | Calcium | mmol/L | 2.10–2.60 (printed "2-10–2.60") |
  | Magnesium | mmol/L | 0.7–1.1 |
  | Phosphate | mmol/L | 0.75–1.50 |
  | LDH | U/L | 120–250 |
  | ALP | U/L | 30–110 |
  | ALT, male / female | U/L | 5–40 / 5–35 |
  | AST, male / female | U/L | 5–35 / 5–30 |
  | GGT, male / female | U/L | 5–50 / 5–35 |
  | Total protein | g/L | 60–80 |
  | Total bilirubin | µmol/L | 1–20 |

  The intervals are a consensus (Stockholm category 4) across eight platforms. Paediatric intervals were derived from more than 200,000 results from 15 laboratories, but the values appear only in figures — [Tate et al. 2016, PMC4975217](https://pmc.ncbi.nlm.nih.gov/articles/PMC4975217/)
- Intervals apply to adults aged 18 and over, serum or plasma, using JCTLM-traceable methods. Original paper: Clin Biochem Rev 2014 — [PMC4310061](https://pmc.ncbi.nlm.nih.gov/articles/PMC4310061)
- An update report is Koerbin et al., Clin Chem Lab Med (cclm-2017-0920). It notes the potassium interval starts at age 20 to align with paediatric intervals, and lists ALT, AST, GGT, CK, lipase and bilirubin as further candidates (search summary) — [CCLM update](https://www.degruyterbrill.com/document/doi/10.1515/cclm-2017-0920/html); [PMC5111244](https://pmc.ncbi.nlm.nih.gov/articles/PMC5111244)
- The AACB QUPP final report on harmonisation (2014) is a PDF with an adult intervals table — [AACB QUPP report](https://aacblm.imiscloud.com/common/Uploaded%20files/aacb/guidelines%20and%20position%20statements/position%20statements/supporting%20documentation/20140630%20GPS%20Harmonisation%20QUPP%20final%20report.pdf)

**Alert (critical) limits**
- The AACB began harmonising critical results after a survey in which 58 labs responded and 36 shared their limits — [PMC3529552](https://pmc.ncbi.nlm.nih.gov/articles/PMC3529552)
- The RCPA-AACB working party defined a minimum data set for each alert: test, units, sample type, thresholds or delta, and evidence. Its six-step method included a potassium systematic review in which upper thresholds ranged from 5.5 to 7.0 mmol/L across 62 papers. The resulting list "serves as a starter set for further local adaptation" — [CCLM cclm-2017-1114](https://www.degruyterbrill.com/document/doi/10.1515/cclm-2017-1114/html); [Macquarie listing](https://researchers.mq.edu.au/en/publications/an-evidence-and-risk-based-approach-to-a-harmonized-laboratory-al/)
- A follow-up paper, "Recommended 'starter' alert thresholds for a selection of chemical pathology tests", exists (metadata only) — [AMiner](https://www.aminer.org/pub/63d3b18a90e50fcafd5f8aab/recommended-starter-alert-thresholds-for-a-selection-of-chemical-pathology-tests)

### Inferences
- For an AGPL project, the safest path is to ship only LOINC codes (LOINC licence, free with attribution) and UCUM units (free), plus a loader that reads a site-supplied SPIA bundle. SPIA's non-commercial, no-modification terms are probably incompatible with redistribution. Ask RCPA if fixtures need SPIA preferred terms verbatim.
- Values from published, openly licensed harmonised-interval papers can be used as facts to drive H/L flags (OBX-8) and OBX-7 reference ranges. The CC BY-NC licence covers the article text, not the numeric facts; this is a legal judgment to confirm.

### Gaps
- I did not retrieve the numeric starter alert-threshold table (CCLM fetch 405).
- AHRIA intervals added after 2016 (lipids, CK, urate and so on) and paediatric intervals were not tabulated. Use the SPIA "Chemical Pathology Harmonised Reference Intervals" component (Dec 2024).
- I did not read the exact RCPA Terms of Use v1.0 text or confirm whether NCTS registration is restricted to Australia.
- LOINC licence terms were not re-checked this session.

## Report content and layout: community labs, cumulative reports, eGFR/uACR, HbA1c, histopathology protocols, cervical screening wording

### Takeaway
Public material on rendered layout is thin. The strongest sources are:
- ADRM Appendix 2: XHTML/PDF display segments, a roughly 78-column FT convention, a required patient demographic header;
- the RCPA structured cancer reporting protocols, which give histology report text structure but carry non-commercial or within-organisation copyright;
- NCSP/AIHW result categories for cervical screening wording.

eGFR guidance is moving from CKD-EPI 2009 to the race-free CKD-EPI 2021 equation (KDIGO 2024), but I found no AACB/KHA laboratory implementation date.

### Cited Findings
- ADRM requires HTML reports to keep the provider's letterhead in header and footer divs, the core report in a `reportDisplay` div, and a `patientDemographicHeader` — [HL7AU Appendix 2](https://hl7.org.au/archive/hl7v2wg/1278289.html)
- **Structured histopathology:**
  - The HL7AU prostate example shows protocol sections (Clinical details, Macroscopic findings, Microscopic findings) as OBX clusters, with an FT Gleason narrative such as "Composite Gleason Score (ISUP 2005): 3+4=7" — [HL7AU prostate example](https://hl7.org.au/archive/hl7v2wg/2622059.html)
  - The RCPA protocol copyright (2012 breast protocol) allows download, display, print and reproduction "for your personal, non-commercial use or use within your organisation subject to [terms]" — [ASBD copy of RCPA protocol](https://asbd.org.au/images/ASBD_documents/Education/Reporting-Protocol-invasive-breast-cancer.pdf)
  - Background is in the QUPP final report on Structured Pathology Reporting of Cancer 2017–20 — [health.gov.au SPRC final report](https://www.health.gov.au/resources/publications/quality-use-of-pathology-program-qupp-final-report-for-the-structured-pathology-reporting-of-cancer-in-australia-2017-20-project)
  - In NZ the protocols are ICCR-developed and RCPA-adapted — [Te Aho o Te Kahu](https://teaho.govt.nz/index.php/our-work/canshare/structured-pathology-reporting-cancer)
- **Cervical screening:**
  - AIHW (NCSP monitoring report 2026) lists the HPV result categories: "oncogenic HPV not detected"; "oncogenic HPV 16/18 detected"; "oncogenic HPV (not 16/18) detected"; "unsatisfactory HPV test". "Not detected" is low risk, rescreen in 5 years, no reflex LBC — [AIHW NCSP 2026](https://www.aihw.gov.au/reports/cancer-screening/ncsp-monitoring-report-2026/contents/national-cervical-screening-program)
  - NSW Cancer Institute describes HPV (not 16/18) as intermediate risk, with a repeat in 12 months. AIHW notes that reflex LBC showing high grade moves the person to higher risk. The two framings differ, so check the NCSP Guidelines — [Cancer Institute NSW](https://www.cancer.nsw.gov.au/Prevention-and-screening/Screening-and-early-detection/Cervical-screening/Cervical-screening-for-health-professionals/The-National-Cervical-Screening-Program); [Cancer Council NCSP summary guide](https://cancer.org.au/assets/pdf/ncsp-summary-guide-for-health-care-providers)
  - Patient-facing wording: "No HPV was found in your sample" — [health.gov.au understanding results](https://www.health.gov.au/our-work/national-cervical-screening-program/getting-a-cervical-screening-test/understanding-your-cervical-screening-test-results)
- **eGFR:**
  - CKD-EPI 2021 without a race coefficient "is now the recommended standard", per KDIGO 2024 (MJA 2025 editorial by Dawson and Jardine) — [MJA 2025](https://www.mja.com.au/journal/2025/222/2/re-thinking-kidney-function-new-approach-kidney-function-estimation-and)
  - In older Australians, 12% are classified as having CKD under the 2021 equation versus 17% under the 2009 equation. Australia has used CKD-EPI 2009 without ethnicity adjustment — [MJA 2025 classification study](https://www.mja.com.au/journal/2025/222/2/classification-chronic-kidney-disease-older-australian-adults-ckd-epi-2009-and)
  - KHA primary-care guidance pairs uACR with eGFR and blood pressure, and requires abnormality for at least 3 months to confirm CKD — [RACGP AJGP](https://www1.racgp.org.au/getattachment/23d236ab-91ce-4d4a-9147-dac3eca38b0d/The-hidden-threat.aspx)
- Fictitious name conventions in public examples include "CITIZEN^GEORGE" and the Dr CRUICE/SMITH provider numbers — [HL7AU prostate example](https://hl7.org.au/archive/hl7v2wg/2622059.html)

### Inferences
- For text rendering, a monospace layout of about 78–80 columns with a cumulative table (dates across, analytes down, H/L flags) reflects typical PIT/FT practice. This is my inference: no public lab style guide confirmed it.
- Generate HbA1c in both mmol/mol and %, and include eGFR and uACR. Make the eGFR equation a parameter, since labs may report 2009 or 2021.

### Gaps
- I found no public sample reports or style guides from Sonic/DHM, Laverty, QML, SNP, Healius, ACL, Pathology Queensland or NSW Health Pathology. Their published "sample report" pages were not located.
- I found no AACB or KHA laboratory statement on the CKD-EPI 2021 switch date, the eGFR reporting cap (for example ">90"), or sex-specific uACR thresholds in mg/mmol.
- The current RCPA protocol licence text and the SPIA rendering guidelines (PITUS) could not be fetched (rcpa.edu.au 403).
- No authoritative source was found for HbA1c dual reporting, lipid comment templates, INR or TSH comment wording.

## Realistic value distributions for Australian adults

### Takeaway
ABS's National Health Measures Survey 2022–24 (released 31 March 2025) is the newest national biomedical source. It gives prevalence for diabetes, CKD (by stage), dyslipidaemia, liver enzymes, iron, Hb, vitamin D and iodine, with microdata and TableBuilder. The 2011–12 Australian Health Survey biomedical results are the earlier comparator.

### Cited Findings
- NHMS 2022–24 ran from January 2022 to April 2024. Samples came from 2022 NHS and 2023 NNPAS respondents. A companion survey, NATSIHMS 2022–24, has higher undercoverage, so use it with caution — [ABS NHMS methodology](https://www.abs.gov.au/methodologies/national-health-measures-survey-methodology/2022-24)
- Headline results for adults (18+) — [ABS NHMS 2022–24](https://www.abs.gov.au/statistics/health/health-conditions-and-risks/national-health-measures-survey/2022-24):
  - **Diabetes, by fasting plasma glucose:** 6.6% (5.8% known, 1.0% newly diagnosed); high risk 2.7%.
  - **Diabetes, by HbA1c:** 6.4% (5.5% known, 0.9% new); high risk 4.8%.
  - **By sex:** males 8.5% vs females 4.7% (FPG).
  - **CKD indicators:** 14.2%.
    - By stage: 5.1% stage 1, 3.9% stage 2, 3.8% stage 3a, 1.4% stage 3b, 0.1% stage 4–5.
    - eGFR below 60: 5.2%. Albuminuria: 10.8%.
  - **Lipids:** total cholesterol ≥5.5 mmol/L 30.2%; LDL ≥3.5 mmol/L 27.8%; low HDL 14.9%; triglycerides ≥2.0 mmol/L 14.5%; dyslipidaemia 58.9%.
  - **Liver enzymes:** high ALT 25.5%; high GGT 14.5%.
  - **Iron and haemoglobin:** ferritin below 15 µg/L 3.3%; low Hb 7.7%.
  - **Vitamin D deficiency:** 20.6%, down from 23.8% in 2011–12.
  - **Iodine:** median urinary iodine 112 µg/L; 17.4% below 50 µg/L.
- Conflict: one search summary reported "15.5% with diabetes (12.6% known, 2.8% new)". The fetched ABS page gives 6.6%/6.4%. Treat the 15.5% figure as unreliable — [ABS NHMS 2022–24](https://www.abs.gov.au/statistics/health/health-conditions-and-risks/national-health-measures-survey/2022-24)
- The fetched page gave CKD as "14.2%, up from 10.8% a decade earlier". That 10.8% matches the albuminuria figure, so it may be a summarisation error; verify — [ABS NHMS 2022–24](https://www.abs.gov.au/statistics/health/health-conditions-and-risks/national-health-measures-survey/2022-24)
- NHMS microdata and TableBuilder exist (microdata released 27 May 2025, per search summary) — [ABS microdata NHMS](https://www.abs.gov.au/statistics/microdata-tablebuilder/available-microdata-tablebuilder/national-health-measures-survey)
- The ABS biomedical collection methodology includes a CKD biomarkers page — [ABS CKD biomarkers](https://www.abs.gov.au/statistics/detailed-methodology-information/concepts-sources-methods/intergenerational-health-and-mental-health-study-concepts-sources-and-methods/2020-24/biomedical-collections/chronic-kidney-disease-ckd-biomarkers)
- The previous release is AHS Biomedical Results for Chronic Diseases 2011–12 (cat. 4364.0.55.005) — [ABS 2011–12](https://www.abs.gov.au/AUSSTATS/abs@.nsf/DetailsPage/4364.0.55.0052011-12)

### Inferences
- The NHMS data cubes (CSV/XLSX per table) can calibrate abnormal-result prevalence by age and sex. A monitored-patient cohort in general practice will be enriched well above these population rates.
- ABS material is generally released under CC BY 4.0. I did not confirm this on the page (only footer links were visible), so check the ABS copyright page.

### Gaps
- I did not extract age- and sex-specific distributions (means and percentiles), B12, folate, PFAS or sodium/potassium figures. The page was truncated at 100k characters, and the data cubes need direct download.
- AusDiab, INR/anticoagulation and BNP/heart-failure distributions were not researched in the available budget.

## MBS pathology items, episode coning and test-frequency data

### Takeaway
MBS Category 6 (Pathology) and the Pathology Services Table regulations define items and coning rules. Services Australia's Medicare Statistics item and group reports give free item-level counts. AIHW reports overall volumes.

### Cited Findings
- AIHW: pathology tests grew from 89.8 million (2014–15) to 123.8 million (2024–25). One sample can generate several items. Coning means Medicare pays for only the 3 most expensive tests a GP orders for the same patient on the same day (out of hospital) — [AIHW pathology, imaging and other diagnostic services](https://www.aihw.gov.au/reports/diagnostic-services/pathology-imaging-and-other-diagnostic-services)
- Medicare Statistics item reports accept single or listed item numbers. Group reports drill down by group and subgroup (P1 Haematology, P2 Chemical, and so on). Counts include only processed claims, and more detailed data is cost-recovery — [Medicare Statistics item reports](https://medicarestatistics.humanservices.gov.au/statistics/mbs_item.html); [group reports](https://medicarestatistics.humanservices.gov.au/VEA0032/SAS.Web/statistics/mbs_group.html)
- Item definitions: MBS Online Category 6 Pathology Services PDF (1 July 2024) and the Health Insurance (Pathology Services Table) Regulations (F2020L00460, compilations through 2025) — [MBS Online Category 6](https://mbsonline.gov.au/internet/mbsonline/publishing.nsf/Content/B013E0789A07D708CA258B030013670A/$File/PDF%20Version%20-%201%20July%202024%20Category%206%20-%20Pathology%20Services.pdf); [Legislation F2020L00460](https://www.legislation.gov.au/F2020L00460/2025-03-01/2025-03-01/text/original/epub/OEBPS/document_1/document_1.html)
- From 2025 the MBS introduced annual indexation for certain pathology items — [MBS Online indexation fact sheet](https://www.mbsonline.gov.au/internet/mbsonline/publishing.nsf/650f3eec0dfb990fca25692100069854/d43378b744efcbe2ca258c65001e3205/$FILE/PDF%20Version%20-%20Introduction%20of%20annual%20indexation%20for%20certain%20pathology%20services.pdf)

### Inferences
- Commonwealth legislation and MBS text are generally available under CC BY 4.0 (not verified here). Item-level Medicare Statistics output can be used to weight panel frequencies.

### Gaps
- I did not retrieve specific item counts (HbA1c, FBC, E/LFT, lipids, TSH, uACR) or verify item numbers. The panel shorthand "MBA/EUC/LFT/FBE" and its regional variants (for example "E/LFT", "FBC" vs "FBE") are not sourced.

## Existing synthetic Australian pathology datasets or generators

### Takeaway
I found no Australia-specific synthetic pathology dataset or generator. The generic open-source HL7 v2 generators would need Australian profiles (ADRM MSH-12, AUSPDI display segments, AUSHICPR identifiers, SPIA/LOINC/UCUM).

### Cited Findings
- hl7gen (PyPI, MIT licence) generates HL7 v2.5 messages, including ORU_R01 — [PyPI hl7gen](https://pypi.org/project/hl7gen/)
- Pidgeon (.NET) generates v2.3 ORU^R01, FHIR R4 and NCPDP, and has a deterministic mode — [GitHub pidgeon](https://github.com/ConnorBritain/pidgeon)
- The Rust `hl7v2` crate includes a template-based synthetic generator and a faker module — [docs.rs hl7v2](https://docs.rs/crate/hl7v2/1.2.1/source/src/synthetic/generate.rs)
- NIST HL7 v2 testing tools are public domain but US-profiled — [NIST](https://www.nist.gov/node/1876986)
- The HL7 v2-to-FHIR mapping test conversions can serve as structure references — [HL7 v2 to FHIR](https://www.hl7.org/fhir/uv/v2mappings/test_conversions.html)

### Inferences
- The ADRM Appendix 6 structure is the most Australian-faithful public template. Combining it with NHMS prevalence and AHRIA intervals would make a credible generator.

### Gaps
- I could not check whether the Pathology Informatics and Interoperability Pilot ("Pathology and the Patient", final report Nov 2025) or PITUS 18-20 released reusable example datasets; health.gov.au returned 503 — [PI Pilot 22-24 final report](https://www.health.gov.au/sites/default/files/2025-11/final-report-for-the-pathology-informatics-and-interoperability-pilot-pathology-and-the-patient-project.pdf); [PITUS 18-20 QUPP final report](https://www.health.gov.au/sites/default/files/documents/2022/06/quality-use-of-pathology-program-qupp-final-report-for-the-pathology-information-terminology-and-units-standardisation-project-pitus-18-20.pdf)
