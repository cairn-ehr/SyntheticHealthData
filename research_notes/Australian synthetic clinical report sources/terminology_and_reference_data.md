# Australian clinical terminology and reference data for grounding a synthetic report generator (licensing and machine-readable access)

Scope note: research done 27 Nov 2026 with a budget of about 18 tool calls. Several primary pages blocked automated fetching (loinc.org/license returned 403; implementer.digitalhealth.gov.au/ncts/faqs returned 403). Where this happened the claim is in Inferences or Gaps, not Cited Findings. Check-digit algorithms below were **tested in this session** against the official example values published in the HL7 AU Base IG. All four algorithms (Luhn on the IHI, HPI-I and HPI-O; Medicare card weights 1-3-7-9; Medicare provider number mod-11) reproduced the published examples exactly.

### Summary table (one row per source; details and citations in the sections below)

| Source | Contents | Access | Licence / redistribution | Cadence | Generator use | Bundle in AGPL repo? |
|---|---|---|---|---|---|---|
| PBS Schedule (public API v3) | Items, fees, restrictions, prescribing texts, schedules; current + 12 months history | Public REST API, no login, **1 request / 20 s shared across all users**; Postman collection; v3 Data Dictionary PDF | pbs.gov.au: "© Commonwealth… reproduced… for personal use as general reference material only… all rights are reserved" otherwise; API page has no licence | Monthly (1st of month) | Snapshot a curated drug list (item code, name, form/strength, restriction/streamlined code) once a month, cache locally | Unclear. Bulk redistribution isn't licensed. Embedding individual item codes in synthetic notes is a low-risk factual use (inference) |
| PBS embargo API | Pre-release schedule | Health Products Portal, myID/RAM, subscription key in header | Terms accepted by an individual who is accountable for the credentials | Monthly | Not needed | No |
| MBS Online XML | MBS items, fees, descriptors | Monthly XML + TXT history files | Footer "© Commonwealth of Australia"; no explicit open licence found; "These files are not legal documents" | Several releases a year (2024–26: Jan, Mar, Jul, Nov) | Real item numbers for pathology, imaging, consults and chronic disease management | Unclear (as PBS) |
| WHO ICD-11 MMS | Codes, titles, URIs, foundation | ICD-API (REST + FHIR), local Docker API, Embedded Coding Tool | **CC BY-ND 3.0 IGO**. Software incorporation is not an "adaptation" if code + title + URI are kept. **Mappings/crosswalks need a separate WHO agreement** | Annual | Problem lists / diagnoses with code + title + URI | Yes, with attribution and code+title+URI. Do not ship a ReportTriage-authored ICD-11↔SNOMED map |
| SNOMED CT-AU (incl. AMT) | Clinical terms, AU medicines (AMT), refsets | NCTS registration; RF2 / FHIR; NCTS FHIR server (Ontoserver) | Two licences needed (SNOMED Affiliate + Australian National Terminology Licence), free in Australia; non-Affiliates may only use it under a sub-licence | Monthly | Generation-time lookup by a licensed user only; site-supplied mappings | No |
| RCPA SPIA refsets | Requesting (SNOMED) and reporting (LOINC) pathology terms, preferred units | NCTS login, zip incl. draft FHIR refsets | "© RCPA. All rights reserved"; personal/organisational use; "may not be used for profit or commercial gain"; no wording changes | About every 2 months (2026 releases: May, Jul) | Realistic AU test names + LOINC + units (licensed user only) | No |
| LOINC (+ UCUM) | Lab/clinical observation codes | loinc.org download (free account); also distributed via NCTS | Free licence; redistribution allowed with notice (from prior knowledge; licence page 403'd here) | Twice a year | Already packaged in ReportTriage | Yes (already) |
| HL7 AU Base identifier profiles | Formats + FHIRPath invariants for IHI, HPI-I, HPI-O, Medicare, PBS prescriber, DVA | hl7.org.au/fhir | "Licensed Under Creative Commons No Rights Reserved" (CC0) | IG releases (v6.0.0 current) | Source of truth for identifier validation | Yes (CC0) |
| Hermes (SNOMED server) | Open-source SNOMED terminology server | GitHub wardle/hermes | **EPL-2.0** (licence file checked) | n/a | Local server for licensed users' RF2 | Software yes; SNOMED data no |

---

## Medicines: PBS Schedule, PBS API, item/restriction/authority codes, RPBS, AMT, ARTG

### Takeaway
The PBS public API (v3) is free with no login, but it is heavily rate-limited (one request every 20 seconds, shared across all users) and has no stated open licence. pbs.gov.au content is "all rights reserved" apart from personal reference use. A generator should therefore pull a monthly snapshot of a small curated drug subset. Bundling a derived item-code table in an AGPL repo has no explicit permission, although real codes appearing in individual synthetic notes is a low-risk factual use. AMT is part of the NCTS SNOMED CT-AU licensing regime, so it cannot be bundled.

### Cited Findings
- data.pbs.gov.au: "The legacy outputs have been discontinued. The PBS embargo API is now the only source of embargo data available"; the Department is "modernising" distribution of "monthly PBS Schedule data" — [data.pbs.gov.au](https://data.pbs.gov.au/)
- Public API: "freely available to everyone, no login is required"; "This API is rate-limited to one request per twenty seconds", a limit "shared amongst all concurrent users of the PBS public API"; it covers the current Schedule and "The past 12 months of PBS Schedule data"; the schedules endpoint should be called at the start of each month when the new schedule is released; endpoints and examples are in the PBS API Catalogue (data-api-portal.health.gov.au/apis) and a Postman collection. The page contains no terms of use, licence or Creative Commons statement — [PBS API – Accessing the public API](https://data.pbs.gov.au/api/api-public.html)
- A v3 data dictionary is published (PBS API V3 Data Dictionary v3.7.8, PDF) — [data.pbs.gov.au download](https://data.pbs.gov.au/download/api/files/PBS-API-V3-Data-Dictionary-v3.7.8.pdf)
- Embargo API: access is requested through the Health Products Portal (HPP). The subscription key (primary or secondary) from the Developer Portal goes in a request header. An individual must "accept the terms and conditions and be accountable for the appropriate use of the credentials". myID/RAM sign-in is required — [PBS API FAQ](https://data.pbs.gov.au/api/api-faq.html); [Accessing the embargo API](https://data.pbs.gov.au/document/91330.html)
- PBS files are not a legal document; the legislation is the source document for payment — [PBS API FAQ](https://data.pbs.gov.au/api/api-faq.html)
- pbs.gov.au copyright: "© The Commonwealth of Australia as presented by the Department of Health, Disability and Ageing." It "may be reproduced in part for personal use as general reference material only" provided "any copyright and disclaimer notices remain intact"; apart from that and Copyright Act 1968 uses, "all rights are reserved". No Creative Commons licence is stated (page last updated 6 July 2022) — [PBS copyright](https://www.pbs.gov.au/info/general/copyright)
- The PBS prescriber number has an HL7 AU Base identifier profile ("assigned by Services Australia under the Pharmaceutical Benefits Scheme to practitioners…"). Example value `453221`. Profile copyright: "HL7 Australia© 2018+; Licensed Under Creative Commons No Rights Reserved" — [AU Base PBS prescriber number](https://hl7.org.au/fhir/StructureDefinition-au-pbsprescribernumber.html)

### Inferences
- **Item code format (not verified this session):** PBS item codes are short alphanumeric strings, usually 4–5 digits followed by one check letter (e.g., the pattern `NNNNL` or `NNNNNL`). The hallucinated "PBS code: 73219" in the current generator is therefore the wrong shape, not just a wrong value. Streamlined authority codes are purely numeric, typically 4–5 digits, and appear in the API as restriction/treatment-of codes. Validate both against the v3 Data Dictionary before coding a regex.
- Because the public API allows only about 3 requests a minute across *all* users, fetching at generation time is impractical. The generator should run a monthly offline harvest of a curated list (perhaps 100–300 common items such as statins, ACE inhibitors, metformin, anticoagulants) and cache it.
- Licensing for bundling: the pbs.gov.au "all rights reserved / personal use" notice does not grant redistribution of a derived table. Options in order of safety: (a) ship only a harvesting script and have each user build the cache; (b) ask the Department (HPP.Support@health.gov.au) whether data.gov.au carries PBS data under CC BY; (c) ship a small hand-curated list of generic names plus item codes, arguing these are facts, which is weaker. Individual codes appearing inside published synthetic notes are factual references and very unlikely to infringe. This is a legal judgement, not a sourced fact.
- RPBS (Repatriation PBS, for DVA clients) items are in the same Schedule data, flagged by program. Synthetic DVA patients can be given RPBS items from the same harvest (not verified in the data dictionary this session).
- Brand names: the PBS API carries brand names per item. AMT (in SNOMED CT-AU) carries trade product names but cannot be bundled. drugref, the sister open-source project, is the natural bundled source for generic→brand mapping.
- ARTG (TGA) data: not researched this session (see Gaps).

### Gaps
- Exact item-code and streamlined-authority-code formats were not confirmed from the v3 Data Dictionary (PDF not opened, to save budget).
- I found no terms of use for the public API, nor any statement on redistributing PBS data under CC BY. data.gov.au was not checked.
- ARTG licence and download options (TGA ARTG search; any data.gov.au ARTG extract) were not researched.
- AMT-specific licence text was not fetched. AMT is distributed through NCTS under the same registration as SNOMED CT-AU (prior knowledge; the NCTS licensing FAQ page returned 403).

## Medicare: MBS Online XML and item numbers

### Takeaway
MBS Online publishes item XML and history TXT files several times a year under a bare "© Commonwealth of Australia" with no open licence found. A generator can harvest real item numbers, but bundling is in the same grey zone as PBS.

### Cited Findings
- MBS downloads page lists XML files by release: November 2026, August 2026, July 2026, March 2026 and January 2026 are the most recent, with archives back to 1989. History files include "20261101_MBSONLINE_IMAP 21SEP26.TXT" (Item Map) and "20261101_MBSONLINE_DESC out.TXT" (Item Descriptors), both updated 7 October 2026. The page says "These files are not legal documents" and its footer reads "© Commonwealth of Australia"; no explicit licence for MBS data was found — [MBS Online downloads](https://www.mbsonline.gov.au/internet/mbsonline/publishing.nsf/Content/downloads)

### Inferences
- Use the XML (item number, category/group, descriptor, fee) to build a small lookup by report type: pathology (Category 6), diagnostic imaging (Category 5), specialist/consultant physician attendances, and GP chronic-condition management. Do not rely on remembered item numbers. From prior knowledge, the GP chronic disease management items (721/723/732) were restructured in 2025 (new GP chronic condition management plan items), so any hard-coded list must come from the current XML.
- Synthetic reports mostly need the MBS item on *requests* (pathology/imaging requests, referral letters), so a dozen correct items per category is enough.

### Gaps
- The MBS Online Copyright page was not fetched, so the exact reuse terms are unknown.
- Specific current item numbers were not verified this session.

## Conditions: ICD-11, ICD-10-AM/ACHI, SNOMED CT-AU, ICPC-2 / ICPC-2 PLUS, Australian refsets

### Takeaway
ICD-11 is the only condition vocabulary here that can be bundled openly. It is CC BY-ND 3.0 IGO, and use in software and data is fine if every coded instance carries the code, the title and the URI. Building crosswalks to other terminologies needs a separate WHO agreement. SNOMED CT-AU (with its refsets) needs two licences: it is free in Australia, but non-Affiliates may only use it under a sub-licence, so it stays out of the repo and is used only at generation time by a licensed user.

### Cited Findings
- ICD-11 licence: "The Classifications are licensed under the Creative Commons Attribution-NoDerivs 3.0 IGO license (CC BY-ND 3.0 IGO…)… you are NOT permitted to make 'adaptations'" — [WHO ICD-11 licence](https://icd.who.int/en/docs/icd11-license.pdf)
- §1.2.2: "WHO does not consider incorporation of the Classifications into a software product to be an 'adaptation', provided that you do not… a. Reproduce or remodelling the Classifications… under a different name or without attribution; b. … without the Classifications' codes; c. … without the Classifications URIs" — [WHO ICD-11 licence](https://icd.who.int/en/docs/icd11-license.pdf)
- §1.2.3: "Incorporation of Classifications into a software product, in data transmission and storage must include Classifications code, title and URI." — [WHO ICD-11 licence](https://icd.who.int/en/docs/icd11-license.pdf)
- §1.2.4: "Mapping or producing crosswalks between other classifications and terminologies and Classifications and producing translations are not covered by the Classifications License and are subject to a separate written agreement from WHO." — [WHO ICD-11 licence](https://icd.who.int/en/docs/icd11-license.pdf)
- §1.2.1: the classifications may not be used "for the purpose of developing or promulgating a different standard"; §1.2.5 permits adding data fields "clearly identified as additions that do not originate from WHO" — [WHO ICD-11 licence](https://icd.who.int/en/docs/icd11-license.pdf)
- Required citation (§1.3): "International Classification of Diseases, Eleventh Revision (ICD-11), World Health Organization (WHO) 2019 https://icd.who.int/browse11. Licensed under the Creative Commons Attribution-NoDerivatives 3.0 IGO licence (CC BY-ND 3.0 IGO)." — [WHO ICD-11 licence](https://icd.who.int/en/docs/icd11-license.pdf)
- ICD-API: "the HTTP-based REST and FHIR API, hosted by WHO". "Locally deployable versions of the ICD-API" are also provided. This Classifications Software is licensed separately: royalty-free, non-transferable, and usable in commercial and non-commercial systems; it is "not licensed under the Creative Commons license"; no modification or reverse engineering is allowed (§2.3–2.4) — [WHO ICD-11 licence](https://icd.who.int/en/docs/icd11-license.pdf)
- SNOMED CT in Australia: to access and use it "within Australia, you are required to hold both the SNOMED CT Affiliate Licence Agreement and the Australian National Terminology Licence Agreement"; the licence "is free of charge as any licensing fees have been paid for by the Agency" — [NCTS licensing FAQs (search snippet; page now redirects to implementer.digitalhealth.gov.au/ncts/faqs, which returned 403)](https://www.healthterminologies.gov.au/contact-and-support/licensing-faqs/)
- A non-Affiliate organisation "is only permitted to use SNOMED CT in accordance with the terms of a sub-license issued by an SNOMED International Affiliate" — [SNOMED NRC guide](https://docs.snomed.org/snomed-ct-practical-guides/snomed-nrc-guide/the-role-of-nrcs-related-to-snomed-ct-licensing)
- NCTS Registration Terms: individual registration is for "your own personal use". The content covers "the Australian National Terminology release comprising the International Release of SNOMED CT" plus "some third party terminology products licensed to the Agency by third parties". Users must answer a Statement of Usage survey "annually each June". The Agency "may amend these Registration Terms from time to time and without notice". Licensing and Ontoserver guidance have moved to the Implementer Hub — [NCTS licensing](https://www.healthterminologies.gov.au/licensing/)

### Inferences
- **ICD-11 is bundle-safe for ReportTriage** under these conditions: store and emit code + title + URI together (e.g., FHIR `Coding` with system `http://id.who.int/icd/release/11/mms`, code, display, plus the foundation URI), include the §1.3 citation, and keep any extra fields marked as non-WHO. CC BY-ND content inside an AGPL repo is a licence-compatibility question: ship it as separately licensed data files, not as AGPL code. Synthetic notes containing ICD-11 codes and titles can be published under CC BY with the WHO attribution kept, because instance data that cites codes is not an adaptation.
- **Risk:** a ReportTriage-authored ICD-11↔SNOMED or ICD-11↔ICPC-2 map published in the repo falls under §1.2.4 and needs a WHO agreement. Use WHO's own published ICD-10↔ICD-11 maps, or keep site-supplied mappings local.
- **SNOMED CT-AU in published synthetic data:** under the SNOMED Affiliate Licence (prior knowledge of the international template), Affiliates may create and share "Data" that contains SNOMED identifiers. What needs a licence is redistributing the terminology content itself (bulk descriptions and relationships). Publishing a synthetic corpus with scattered SNOMED concept IDs and preferred terms, generated by a licensed Australian user, is probably permitted. Shipping a SNOMED-derived lookup file in the AGPL repo is not. Confirm with the ADHA licensing team, and state in the corpus README that SNOMED CT content is © SNOMED International and used under licence.
- AMT ships inside SNOMED CT-AU and falls under the same rule.
- Australian refsets (e.g., the Emergency Department reference set, GP/primary care problem-list style refsets) are distributed in the SNOMED CT-AU release, so the same restrictions apply.

### Gaps
- ICD-10-AM/ACHI/ACS licensing (IHACPA) was not researched this session. The task brief says it is free with registration, but prior knowledge says IHACPA sells ICD-10-AM/ACHI under a paid licence. **Verify at ihacpa.gov.au before assuming free use.** Either way it cannot be bundled.
- ICPC-2 (WONCA) and ICPC-2 PLUS (originally University of Sydney Family Medicine Research Centre; current custodian uncertain) were not researched this session.
- The full text of the Australian National Terminology Licence was not obtained (Implementer Hub pages returned 403).
- WHO ICD-API registration and token details were not fetched. From prior knowledge it uses free registration with OAuth2 client credentials at icdaccessmanagement.who.int, plus a free local Docker deployment.

## Results: LOINC, UCUM, RCPA SPIA, NPAAC

### Takeaway
LOINC is already bundled and is the open backbone. The RCPA SPIA refsets add the Australian requesting and reporting test names, mapped to SNOMED for requesting and LOINC for reporting, with preferred units. They carry an RCPA "all rights reserved, non-commercial, no wording changes" licence and need an NCTS login, so they are fine for a licensed user at generation time and unsuitable for an AGPL/CC bundle.

### Cited Findings
- The SPIA Requesting Pathology Terminology reference set is third-party content (owner RCPA) distributed by NCTS with the SNOMED CT-AU release — [NCTS third-party content](https://www.healthterminologies.gov.au/understanding-clinical-terminology-landing/other-terminologies-and-third-party-content/)
- SPIA requesting refsets carry SNOMED CT codes and reporting refsets carry LOINC codes; some sets (e.g., blood gas, haematology) include preferred units — [RCPA release note (NCTS)](https://www.healthterminologies.gov.au/news-and-events/rcpa-pathology-terminology-and-information-models-release-note/)
- RCPA resources: "The intellectual property rights of these resources are owned and governed by the RCPA"; "Copyright © 2017 – 2022 RCPA. All rights reserved." They may be reproduced "for personal non-commercial use or use within your organisation" but not "for profit or commercial gain"; "any copy, reproduction or communication must include this RCPA copyright notice in full"; "no changes may be made to the wording". The zip includes "draft FHIR reference set resources", a Release Note and the Terms of Use v1.0. "You must be logged in to download the zip file." It contains LOINC content ("LOINC is copyright 1995-2022, Regenstrief Institute, Inc.", available at no cost under loinc.org/license) and SNOMED CT content used "by permission of" IHTSDO — [NCTS RCPA page](https://www.healthterminologies.gov.au/access-clinical-terminology/rcpa-pathology-terminology-and-information-models)
- RCPA SPIA plus draft FHIR refset releases came out on 31 May 2026 and 31 July 2026 — [31 July 2026 release note](https://www.healthterminologies.gov.au/news-and-events/rcpa-pathology-terminology-and-information-models-and-draft-fhir-reference-set-resources-31-july-2026-release-note/); [31 May 2026 release note](https://www.healthterminologies.gov.au/news-and-events/rcpa-pathology-terminology-and-information-models-and-draft-fhir-reference-set-resources-31-may-2026-release-note/)
- NCTS distributes LOINC through the National Terminology Server (version 2.80 was mentioned in 2025 news) — [NCTS news](https://www.healthterminologies.gov.au/category/news-and-events/page/4)

### Inferences
- The SPIA licence is "non-commercial / within your organisation". Publishing a synthetic corpus that reproduces SPIA preferred terms verbatim and in bulk under CC BY (which permits commercial reuse) is at odds with that licence. Safer: bundle LOINC long names and short names plus UCUM units, and let a site with an NCTS login switch on SPIA display names locally.
- UCUM: its licence (Regenstrief, free, attribution) was not fetched. It is already packaged by ReportTriage.
- NPAAC requirements for pathology report content (e.g., the Requirements for Pathology Reports) would shape report *structure* rather than codes. They were not researched.

### Gaps
- The exact LOINC licence wording was not retrieved (loinc.org/license returned 403 twice). Prior knowledge: free of charge, copying and distribution allowed, the LOINC notice must be included, LOINC content (codes, names) must not be altered, and third-party content is excluded, including the RSNA/RadLex parts of the LOINC-RSNA Radiology Playbook, which carry their own notices.
- RCPA Terms of Use v1.0 PDF not read; the date on the copyright notice (2017–2022) may be outdated.

## Imaging: diagnostic imaging procedure codes/refsets, RadLex, LOINC-RSNA Radiology Playbook

### Takeaway
Not researched in depth this session because of the tool budget. The open option is LOINC radiology codes, including the Radiology Playbook, which ships with LOINC under the Regenstrief licence plus RSNA notices. Any Australian imaging refset would arrive through NCTS/SNOMED CT-AU and would be licence-restricted.

### Cited Findings
- No sourced findings this session.

### Inferences
- From prior knowledge: RadLex (RSNA) uses a permissive free licence with attribution, and the LOINC/RSNA Radiology Playbook is distributed in the LOINC download. An "Australian diagnostic imaging procedure" refset (RANZCR/ADHA) exists, or existed, as SNOMED CT-AU content. Verify all of this.
- For grounding imaging reports, pair LOINC Playbook procedure codes with MBS Category 5 item numbers from the MBS XML.

### Gaps
- RANZCR/ADHA imaging refset existence, licence and access are unverified.
- RadLex and Radiology Playbook licence text is unverified.

## Providers and organisations: identifier formats, check digits, NHSD, hospitals, test ranges

### Takeaway
The HL7 AU Base IG (CC0) gives machine-checkable formats. The IHI, HPI-I and HPI-O are 16 digits with prefixes 800360, 800361 and 800362 and a Luhn check. The Medicare card number is 10 digits (11 with the IRN) with a weighted 1-3-7-9 mod-10 check digit. The Medicare provider number is a 6-digit stem, a practice-location character and a mod-11 check letter. All four algorithms were tested against official examples in this session. I found no ADHA-published "synthetic-safe" ranges, so collision avoidance needs a design choice (see Inferences).

### Cited Findings
- IHI: exactly 16 digits, prefix 800360, must pass Luhn; example `8003608833357361` — [AU Base IHI](https://hl7.org.au/fhir/StructureDefinition-au-ihi.html)
- HPI-I: 16 digits, prefix 800361, Luhn; example `8003619900015717` — [AU Base HPI-I](https://hl7.org.au/fhir/StructureDefinition-au-hpii.html)
- HPI-O invariants: `inv-hpio-0` "HPI-O shall be 16 digits" `value.matches('^([0-9]{16})$')`; `inv-hpio-1` "prefix shall be 800362" `value.startsWith('800362')`; `inv-hpio-2` "shall pass the Luhn algorithm check"; example `8003621566684455` — [AU Base HPI-O](https://hl7.org.au/fhir/StructureDefinition-au-hpio.html)
- Medicare card number: the profile "supports sending either the 10 digit Medicare card number or the 11 digit number (includes the individual reference number (IRN))"; example `32788511952`; licensed "Creative Commons No Rights Reserved" — [AU Base Medicare card number](https://hl7.org.au/fhir/StructureDefinition-au-medicarecardnumber.html)
- Medicare check digit: digits 1–8 are weighted 1,3,7,9,1,3,7,9, and the sum mod 10 gives digit 9. Digit 10 is the card issue number and digit 11 the IRN. One validator rejects a leading 0/1/7/8/9, and another says the first digit is in the range 2–6 (the two sources disagree in wording but are consistent with each other) — [starling R package check_medicare](https://rdrr.io/cran/starling/src/R/check_medicare.R); [Stack Overflow answer citing NEHTA conformance spec](https://kiwix.lema.org/stackoverflow.com_en_all_2023-11/a/41054166); [Trellix data class doc](https://docs-dr.trellix.com/data-and-email/docs/australian-medicare-card-number)
- Medicare provider number: FHIR system `http://ns.electronichealth.net.au/id/medicare-provider-number`, type code `UPIN`; example `2426621B`. The profile publishes no check-character invariant — [AU Base Medicare provider number](https://hl7.org.au/fhir/StructureDefinition-au-medicareprovidernumber.html)
- PBS prescriber number example `453221` — [AU Base PBS prescriber number](https://hl7.org.au/fhir/StructureDefinition-au-pbsprescribernumber.html)
- Healthcare identifiers are assigned under the HI Service; the IHI is for individuals and the HPI-I for providers involved in patient care — [AU Base HPI-I](https://hl7.org.au/fhir/StructureDefinition-au-hpii.html); [health.gov.au Healthcare Identifiers](https://www.health.gov.au/health-topics/health-technologies-and-digital-health/about/healthcare-identifiers)

### Verified algorithms (tested in this session against the examples above; all returned valid)
- **Luhn (IHI/HPI-I/HPI-O):** working from the rightmost digit, double every second digit (subtract 9 if the result is over 9) and sum all digits; the number is valid if the sum mod 10 = 0. `8003608833357361`, `8003619900015717` and `8003621566684455` all pass. Generate as `prefix(6) + 9 random digits + Luhn check digit`.
- **Medicare card:** `check = (d1*1 + d2*3 + d3*7 + d4*9 + d5*1 + d6*3 + d7*7 + d8*9) mod 10` = d9; d10 = issue number (1–9); optional d11 = IRN (1–9). `32788511952` passes: the weighted sum is 169 → 9.
- **Medicare provider number** (algorithm from prior knowledge of the NEHTA/Services Australia spec; it reproduces the AU Base example): `stem` = 6 digits; `PLV` = practice-location character from `0123456789ABCDEFGHJKLMNPQRTUVWXY` (index = value); `sum = s1*3 + s2*5 + s3*8 + s4*4 + s5*2 + s6*1 + PLV*6`; `check = "YXWTLKJHFBA"[sum mod 11]`. `2426621B`: sum 86, 86 mod 11 = 9 → `B`. Correct.

### Inferences
- **Avoiding collisions with real people:** I found no ADHA-published reserved synthetic range. Since Luhn-valid 800360 numbers can belong to real people, the options are: (1) mark every identifier in FHIR output with a distinct `system` URI (e.g., a ReportTriage synthetic namespace) rather than the real `http://ns.electronichealth.net.au/id/hi/ihi/1.0`, and/or (2) use a recognisable sub-range (e.g., `8003609999…`). Range-based schemes reduce collision risk but cannot rule it out. (3) For Medicare numbers, add a visible `SYNTHETIC` tag in rendered notes. ADHA conformance test data (test IHIs from the HI Service vendor test environment) exists for vendors under agreement (prior knowledge) and should not be republished.
- DVA file numbers: from prior knowledge the format is a state letter (N, V, Q, S, W, T) + a war/service code (1–3 letters) + up to 6 digits + an optional dependant suffix letter. The AU Base DVA page fetched empty, so this is unverified.
- NHSD (Healthdirect National Health Services Directory) and the declared-hospital lists were not researched. For synthetic data, invented organisation names with synthetic HPI-Os are safer than real hospital names anyway, because real names risk impersonation and accidental realism.

### Gaps
- No official Services Australia spec for the Medicare card or provider number check digits was fetched. The algorithms rely on secondary sources plus matching the AU Base examples.
- DVA file number format and the PBS prescriber number check digit (if any) are unverified.
- The NHSD licence and API (Healthdirect) and the list of declared hospitals (AIHW MyHospitals data) were not researched.
- Whether ADHA publishes synthetic or test identifier ranges for public use remains open.

## Terminology servers: NCTS/Ontoserver, tx.fhir.org, open alternatives

### Takeaway
For a licensed Australian user, the NCTS national FHIR terminology server (Ontoserver) is the natural generation-time lookup, accessed with NCTS system credentials. For an open, self-hosted path, Hermes (EPL-2.0) can load a user's own SNOMED RF2. The server software is open; the SNOMED content is not.

### Cited Findings
- NCTS Ontoserver and FHIR server guidance has moved to the Implementer Hub (implementer.digitalhealth.gov.au/ncts) — [NCTS licensing](https://www.healthterminologies.gov.au/licensing/)
- NCTS offers "terminology as a service" — [NCTS terminology as a service](https://www.healthterminologies.gov.au/implementing-in-software/terminology-as-a-service/terminology-as-a-service)
- Hermes (github.com/wardle/hermes) LICENSE file: "Eclipse Public License - v 2.0" (checked via raw GitHub in this session) — [Hermes LICENSE](https://raw.githubusercontent.com/wardle/hermes/HEAD/LICENSE)
- The ICD-API comes in hosted and locally deployable versions under the WHO software licence — [WHO ICD-11 licence](https://icd.who.int/en/docs/icd11-license.pdf)

### Inferences
- From prior knowledge (not verified this session): Snowstorm and Snowstorm Lite (IHTSDO) are Apache-2.0. Their LICENSE files returned 404 at the default path. Ontoserver (CSIRO) is proprietary, though the NCTS-hosted instance is free for registered Australian users. tx.fhir.org is HL7's public test server, not for production lookups, and its SNOMED content still falls under SNOMED licensing.
- Recommended architecture: a pluggable `TerminologyProvider` with (a) a bundled-open provider (LOINC, UCUM, ICD-11, drugref, harvested PBS/MBS cache if licensing allows), (b) an optional NCTS FHIR provider using the user's NCTS client credentials, read from environment variables and never committed, and (c) an optional local Hermes provider. Generated corpora would record in their provenance which providers contributed codes, so that publishers know which licence notices apply.

### Gaps
- NCTS FHIR server endpoint, OAuth client-credentials flow and fair-use terms were not fetched (Implementer Hub returned 403).
- Snowstorm, Snowstorm Lite and Ontoserver licence texts were not confirmed this session.
