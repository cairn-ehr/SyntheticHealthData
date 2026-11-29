# Identity noise in a synthetic Australian general-practice cohort: evidence for defaults

Research only, compiled 2026-11-28. No repository files were edited.

## How to read this file

- **How read** column: `full text` = I read the source text or data file myself; `abstract` = PubMed abstract only; `summariser` = full text was read for me by an automated page summariser, so numbers need a human check against the PDF; `snippet only` = seen only in a search-result snippet, not opened.
- **Derived** = my arithmetic on figures read from the cited source; the arithmetic is shown.
- "Knob" = no usable evidence; the default is a judgement and should be labelled as such in the config.
- Journal articles were retrieved through PubMed / PubMed Central; DOIs are given as links.
- Sources that could not be opened from this session: `servicesaustralia.gov.au` main site (HTTP 503 / stream reset; only `operational.servicesaustralia.gov.au` opened), `health.gov.au`, `digitalhealth.gov.au`, `meteor.aihw.gov.au` (403), `metadata.nsw.gov.au` (403), `aihw.gov.au`, `safetyandquality.gov.au`, the Internet Archive. AS 5017-2006 and AS 4590 are paywalled standards and were not read; what is said about them comes from METeOR search snippets and from HL7 Australia text that cites AS 4846.
- One trap found on the way: a search result described as "Tasmanian health service registration standards" (tadh.helpjuice.com) is in fact Timmins and District Hospital, Ontario, Canada (it lists Ontario health cards). It is not used below.

---

## 1. Duplicate patient records

### 1a. How common

| Figure | Population and year | Source | How read | Suggested default | Confidence and why |
|---|---|---|---|---|---|
| 8% to 12% of records are duplicates ("industry experts estimate") | US EHR / master patient indexes, stated without a reference in the paper | Just BH, Marc D, Munns M, Sandefer R. Why patient matching is a challenge: research on master patient index (MPI) data discrepancies in key identifying fields. Perspect Health Inf Manag 2016;13(Spring):1e. PMID 27134610, PMCID PMC4832129 (no DOI) | summariser (abstract read directly) | `duplicate.rate = 0.05` of patients have a second record in the practice | Low. International (US), hospital MPI not general practice, and the 8-12% is an unreferenced industry estimate. A single-site practice should sit below a multi-site hospital index, hence 5%, but that step down is my judgement |
| Average duplicate rate 8%; 15-16% in large systems | US healthcare organisations, 2008 | RAND, Hillestad et al., "Identity Crisis" (2008), as cited by Just et al. 2016 (reference 3) | summariser, secondary citation | same knob | Low; not read at source |
| Share of records where first and last name both match another record: 16.49% to 40.66%; adding date of birth: 0.16% to 15.47% | Five US healthcare organisations | McCoy AB, Wright A, Kahn MG, Shapiro JS, Bernstam EV, Sittig DF. Matching identifiers in electronic health records: implications for duplicate records and patient safety. BMJ Qual Saf 2013;22(3):219-24. PMID 23362505. [doi:10.1136/bmjqs-2012-001419](https://doi.org/10.1136/bmjqs-2012-001419) | abstract | Not a duplicate rate. Use as an upper bound: name + DOB collisions include true duplicates and different people | Medium for what it measures; it does not separate duplicates from namesakes |
| No rate published | Public acute hospitals, Victoria, about 2005 | Williams, Robinson, Toth. Data quality maintenance of the Patient Master Index (PMI). Health Inf Manag 2006;35(1):10-26. PMID 18216406. [doi:10.1177/183335830603500104](https://doi.org/10.1177/183335830603500104) | abstract | none | The abstract says duplicate monitoring is recommended but gives no number. Full text not open access |
| HI Service: "no replicas found since 1 July 2010"; duplicates (two IHIs for one person) are linked as primary and secondary; 24,301,436 IHIs at December 2011 | National, 2011 | NEHTA submission to a parliamentary inquiry (aph.gov.au document store) | snippet only | none | Old and not opened. No count of duplicate IHIs found in any annual report snippet |
| A resolved duplicate IHI returns informational message 01611 naming the surviving IHI; a resolved IHI "is not considered a valid IHI" | National, current | ADHA HI Service conformance material (implementer.digitalhealth.gov.au) | snippet only | Model one edge case: a stored IHI that has since been resolved to another IHI. Rate is a knob (`ihi.resolved_duplicate = 0.001`) | Mechanism is documented; frequency is not |
| NSW / Victorian state unique patient identifier projects, My Health Record duplicate rates | — | — | not found | — | **No Australian duplicate-rate figure was found.** |

### 1b. Which fields differ in confirmed duplicate pairs (Just et al. 2016)

Sample: 398,939 confirmed duplicate pairs, 10 US states, more than 100 clean-up projects, two-record patients only.

| Field | Pairs that differ | Per cent of all pairs | Break-down within that field (per cent of pairs that differ in the field) |
|---|---|---|---|
| Middle name | 231,566 | 58.1 (abstract and figure text say 58.30) | blank in one record 62.0; initial versus full name 20.3; first/middle swap 1.6; last/middle swap 0.8 |
| Social Security number | 213,003 | 53.4 (abstract says 53.54) | blank in one record 58.2; default value such as 999-99-9999 50.2 (as reported; the two overlap); typographic 7.8; over 92% of the rest differ in three or more digits |
| Last name | 94,661 | 23.7 | misspelling (one or two characters) 33.6; first/last swap 7.4; blank 5.1; last/middle swap 2.0 |
| First name | 90,035 | 22.6 | misspelling 53.1; blank in one record 31.3; first/last swap 7.8; first/middle swap 4.0 |
| Date of birth | 24,781 | 6.2 | day differs 48.3; year differs 40.0; month differs 22.1; month/day swap 2.6; blank 0.4; month/year and day/year swaps 0 |
| Gender | 34,014 | 6.0 as printed | blank in one record 16.5. **The count and the percentage do not agree** (34,014 / 398,939 = 8.5%); figure text gives 6.32% |
| No difference in any of the six fields | 19,912 | 4.99 | — |
| Two or more fields differ | — | 59.2 (2014) versus 48.2 (2007) | middle name + SSN together in 28.7% of all pairs |

How read: summariser over the PMC page (PMC would not release XML or PDF to this session). The two abstract figures (58.30%, 53.54%) were read directly and differ slightly from the Results text; the gender row is internally inconsistent in the paper. **Have a person check Table 2 of the PDF before quoting.** Not reported in the paper: nickname use, hyphenation, address, phone.

Suggested default mix for a synthetic duplicate pair (translate SSN to "Medicare number / IHI missing or different"):

| Parameter | Default | Basis |
|---|---|---|
| `dup.middle_name_differs` | 0.58 (of which 0.62 absent on one side, 0.20 initial versus full) | Just 2016 |
| `dup.identifier_missing_or_differs` | 0.50 | Just 2016 SSN row, transferred to Medicare/IHI: knob-by-analogy |
| `dup.family_name_differs` | 0.24 (one third typo, 7% swapped with given name) | Just 2016 |
| `dup.given_name_differs` | 0.23 (half typo, 8% swapped with family name, 4% swapped with middle) | Just 2016 |
| `dup.dob_differs` | 0.06 (day 48%, year 40%, month 22%, day/month swap 3%) | Just 2016 |
| `dup.sex_differs` | 0.06 | Just 2016, with the inconsistency noted |

Confidence: medium for the shape (large sample, confirmed pairs), low for transfer to Australian general practice.

---

## 2. Error types in personal data (record linkage literature)

### 2a. Australian hospital data: missing values per field

| Field | NSW admitted patients (13,534,177 records) | SA (2,509,914) | WA (6,772,949) | Suggested default (per record) |
|---|---|---|---|---|
| First name missing | 2.9% | 5.5% | 0.3% | `missing.given_name = 0.005` in the practice record, `0.03` in an incoming message |
| Middle name missing | 54.2% | 75.4% | 40.8% | `middle_name.present = 0.5` |
| Last name missing | 0% | 5.3% | 0% | `missing.family_name = 0` |
| Date of birth (year, month, day) missing | 0% | 0% | 0% | `missing.dob = 0` (see defaults in 2d instead) |
| Sex missing | 0% | 0% | 0% | 0 |
| Address missing | 1.5% | 8.1% | 0.2% | `missing.address = 0.02` |
| Suburb missing | 0.5% | 6.9% | 0.1% | — |
| Postcode missing | 0.8% | 8.5% | 0.2% | `missing.postcode = 0.01` |

Source: Brown AP, Randall SM, Ferrante AM, Semmens JB, Boyd JH. Estimating parameters for probabilistic linkage of privacy-preserved datasets. BMC Med Res Methodol 2017;17(1):95, Table 4. PMID 28693507. [doi:10.1186/s12874-017-0370-0](https://doi.org/10.1186/s12874-017-0370-0). Full text (PMC5504757). Hospital admission records made available through the PHRN Proof of Concept 1 project; years not stated in the paper.

Cross-check: Brown AP, Borgs C, Randall SM, Schnell R. BMC Med Inform Decis Mak 2017;17(1):83, Table 1. PMID 28595638. [doi:10.1186/s12911-017-0478-5](https://doi.org/10.1186/s12911-017-0478-5). Full text. Ten years of data: NSW public hospitals first name 3%, middle name 54%, last name <1%, DOB 0%, address 2%; NSW private hospitals carry **no name at all** (100% missing) and 22% missing address; WA first name <1%, middle name 41%.

Confidence: high that these are real Australian figures; medium for transfer (hospital PAS, not general practice or pathology).

### 2b. Australian hospital data: how often two records of the same person agree

Probability that a field agrees given the two records are the same person (EM-estimated m-probability; Brown et al. 2017, Table 5, full text):

| Field | NSW | SA | WA | Implied default: P(field differs between two records of one person) |
|---|---|---|---|---|
| First name | 0.9817 | 0.8707 | 0.9732 | 0.02 to 0.03 |
| Middle name | 0.4686 | 0.1846 | 0.4385 | about 0.55 (mostly present on one side only) |
| Last name | 0.9916 | 0.8931 | 0.9823 | 0.01 to 0.02 |
| Year of birth | 0.9973 | 0.9997 | 0.9935 | 0.003 |
| Month of birth | 0.9987 | 0.9988 | 0.9949 | 0.002 |
| Day of birth | 0.9965 | 0.9988 | 0.9963 | 0.003 |
| Sex | 0.9999 | 1.0000 | 0.9998 | 0.0002 |
| Address | 0.8325 | 0.6486 | 0.7338 | 0.17 to 0.35 |
| Suburb | 0.9303 | 0.7462 | 0.8402 | 0.07 to 0.25 |
| Postcode | 0.9540 | 0.7574 | 0.8640 | 0.05 to 0.24 |

Caveats: names, address and suburb were compared as Bloom filters with a Dice-coefficient partial-agreement curve, so "agree" tolerates small spelling differences; the model keeps "missing" as a separate state. SA is consistently worse and should not set the default.

Exact-match agreement between records of the same person, ten years of hospital admissions from one Australian state, almost 7 million records (Randall SM, Ferrante AM, Boyd JH, Semmens JB. The effect of data cleaning on record linkage quality. BMC Med Inform Decis Mak 2013;13:64, Table 6. PMID 23739011. [doi:10.1186/1472-6947-13-64](https://doi.org/10.1186/1472-6947-13-64). Full text):

| Field | Share of true pairs with exactly the same value | After cleaning | Derived |
|---|---|---|---|
| Given name | 94.61% | 94.72% with punctuation removed; 95.37% after nickname lookup | 5.4% of true pairs have a different given name string. Nickname versus formal name accounts for about 0.8 percentage points; punctuation or spacing for about 0.1 |
| Surname | 98.82% | 99.49% on Soundex | 1.2% differ; about 0.7 points are spelling variants that sound the same, about 0.5 points are a different-sounding surname (includes change of surname) |
| Address | 66.96% | 70.94% after removing "NO FIXED ADDRESS", "UNKNOWN" and similar | 33% differ over ten years of admissions |

The same paper's synthetic file (built from the WA electoral roll with error rates "abstracted manually from a number of real world datasets") used missing value rates of 1.98% surname, 1.99% forename, 1.01% postcode. The authors list the error classes they injected: equivalent names, phonetic spellings, hyphenated names, first and last name reversals, change of surname, partial matches, typographical errors, change of address. They do not publish the per-class rates.

Suggested defaults (per pair of records for the same person, i.e. practice record versus one incoming message header):

| Parameter | Default | Evidence class |
|---|---|---|
| `name.given.differs` | 0.05 | Evidence (Randall 2013: 5.4%) |
| of which nickname or short form | 0.15 of the above (about 0.008 overall) | Evidence, derived (Randall 2013) |
| `name.family.differs` | 0.012 | Evidence (Randall 2013) |
| of which spelling variant / different surname | 0.55 / 0.45 | Evidence, derived |
| `dob.component_differs` | day 0.003, month 0.002, year 0.003 | Evidence (Brown 2017) |
| `sex.differs` | 0.0002 | Evidence (Brown 2017) |
| `given_family_swapped` | 0.003 (7.4-7.8% of name mismatches in Just 2016 × about 0.05 mismatch rate) | Derived from US data; low confidence. Febrl uses 0.05 per corrupted record, which is a generator setting, not an observation |

### 2c. Christen: Febrl data set generator defaults

Source: `dsgen/generate.py` in Febrl 0.4.2 (Christen P, ANU), read from the GitHub mirror `J535D165/FEBRL-fork-v0.4.2`. Full text of the source file. These are **generator settings chosen by the author**, not measured rates; the file's own TODO says "Try to find real world error distributions for typographical errors and integrate them".

How it works: each duplicate record gets a bounded number of modifications; a field is picked with `select_prob`; then one modification type is drawn from the per-field distribution below.

| Field | select | misspell (lookup) | insert | delete | substitute | transpose | swap whole value | swap words | space ins / del | set missing | new value |
|---|---|---|---|---|---|---|---|---|---|---|---|
| given_name | 0.10 | 0.30 | 0.05 | 0.15 | 0.35 | 0.05 | 0.02 | 0.02 | 0.01 / 0.01 | 0.02 | 0.02 |
| surname | 0.15 | 0.30 | 0.10 | 0.10 | 0.35 | 0.04 | 0.02 | 0.02 | 0.01 / 0.02 | 0.02 | 0.02 |
| street_number | 0.10 | — | 0.10 | 0.15 | 0.60 | 0.05 | 0.05 | 0.01 | 0 / 0 | 0.02 | 0.02 |
| address_1 | 0.10 | — | 0.10 | 0.15 | 0.55 | 0.05 | 0.02 | 0.03 | 0.02 / 0.03 | 0.04 | 0.01 |
| suburb | 0.10 | 0.40 | 0.10 | 0.15 | 0.22 | 0.04 | 0.01 | 0.02 | 0.02 / 0.02 | 0.01 | 0.01 |
| postcode | 0.05 | — | 0 | 0 | 0.35 | 0.60 | 0.03 | 0 | 0 / 0 | 0.01 | 0.01 |
| date_of_birth | 0.10 | — | 0 | 0 | 0.50 | 0.30 | 0.05 | 0 | 0 / 0 | 0.10 | 0.05 |
| phone_number | 0.05 | — | 0 | 0 | 0.40 | 0.30 | 0.15 | 0 | 0 / 0 | 0.05 | 0.10 |
| soc_sec_id | 0.05 | — | 0 | 0 | 0.50 | 0.40 | 0.10 | 0 | 0 / 0 | 0 | 0 |

Other Febrl settings: swap between fields `given_name`↔`surname` 0.05, `address_1`↔`address_2` 0.02, `postcode`↔`suburb` 0.01; a substituted character comes from the same keyboard row with probability 0.40, same column 0.30.

Typing-error literature quoted in comments in the same file (secondary citation; originals not read):

| Statement | Original |
|---|---|
| 80% of misspellings are a single insert, delete, substitute or transpose; of 964 errors: 567 (59%) substitutions, 153 (16%) deletions, 99 (10%) insertions, 23 (2%) transpositions, 122 (13%) multiple errors | Damerau 1964 |
| 90-95% of keyboard misspellings contain one error; the first letter is wrong in only 7.8%, the second in 11.7%, the third in 19.2% | Pollock and Zamora 1984 |
| Two studies: transpose 2.6% / 13.1%; insert 18.7% / 20.3%; delete 31.6% / 34.4%; substitute 40.0% / 26.9% | Peterson 1986 |
| 13% of non-word errors merged two words, 2% split one | Kukich 1992 |

Suggested default for the mix **within** a typographic error: substitute 0.55, delete 0.17, insert 0.13, transpose 0.05, two or more edits 0.10; first character protected (error there 0.08 of the time). Evidence class: international, keyboard-typing studies from 1964 to 1992, via Febrl comments. Medium confidence for the shape.

GeCo (Christen P, Vatsalan D. Flexible and extensible generation and corruption of personal data. CIKM 2013; PDF read in full from users.cecs.anu.edu.au): describes corruptor types (character edits by position, keyboard neighbour, OCR pairs such as 5↔S and m↔rn, phonetic lookup, missing value, whole-value replacement) and says probabilities "need to be specified" by the user. **It publishes no default rates.** Christen's book "Data Matching" (2012) was not accessible.

Other Australian sources named in the brief:

| Source | Result |
|---|---|
| Bohensky MA, Jolley D, Sundararajan V, et al. Data linkage: a powerful research tool with potential problems. BMC Health Serv Res 2010;10:346. PMID 21176171. [doi:10.1186/1472-6963-10-346](https://doi.org/10.1186/1472-6963-10-346) | Abstract. Review of 33 studies: which patient groups link less well (age in 72% of studies, sex 50%, race 64%, site 93%, socio-economic status 82%, health status 72%). No per-field error rates |
| Boyd JH, Ferrante AM, Irvine K, et al. Understanding the origins of record linkage errors and how they affect research outcomes. Aust N Z J Public Health 2017;41(2):215. PMID 27868375. [doi:10.1111/1753-6405.12597](https://doi.org/10.1111/1753-6405.12597) | Not read (letter, no abstract, not open to this session) |
| Boyd JH, Randall SM, Ferrante AM, et al. BMC Health Serv Res 2015;15:312. PMID 26253452. [doi:10.1186/s12913-015-0981-2](https://doi.org/10.1186/s12913-015-0981-2) | Abstract. 3-5% of people in one state's hospital data also have records in another state (44 million records, four states, 1999-2009). Useful as a base rate for "this patient also exists elsewhere" |
| CHeReL (NSW) quality assurance pages | Site opened but no per-field rates extracted; not used |

### 2d. Date of birth: defaults, estimates and partial dates

| Figure | Population and year | Source | How read | Suggested default | Confidence |
|---|---|---|---|---|---|
| "Any child with a birthdate of 1/1/(year) is almost certainly younger. The 1st of January was previously often assigned as a birthdate when the actual birthdate was unknown. In theory, the 31st December is used instead, however we have not seen this in practice in recent years." | Refugee-background children seen at the Royal Children's Hospital Melbourne immigrant health clinic; page reviewed March 2026 | RCH Immigrant Health Service, "Birth date issues", rch.org.au/immigranthealth/clinical/Birth_date_issues/ | full text | Convention: 01/01/yyyy for refugee-background patients with unknown DOB | High for the convention; no frequency given |
| Home Affairs assigns assumed dates of birth; from 5 April 2004 the assumed date is 31 December; people given 1 January before then keep it | Humanitarian entrants | Services Australia operational blueprint 102-06010010 (pages -03/-05) | snippet only (page -01, read in full, says only that assumed DOBs are "most common among refugee migrants" and that only Home Affairs can change them) | Allow 31/12 as a rarer alternative | Low until the page is read |
| "When date of birth is an estimated or default value, national health and community services collections typically use 0101 or 0107 or 3006 as the estimate or default for DDMM"; an accuracy indicator should accompany estimated dates | National data standard | AIHW METeOR 287007, Person—date of birth, DDMMYYYY | snippet only (403) | Default set {01/01, 01/07, 30/06} | Medium: authoritative body, but not opened |
| Unknown DOB: record an estimate, or "a default value such as 00001800 or 01011800 or other as acceptable by the system being used; set the Estimated Date of Birth Flag to Estimated" | NSW public health system, guideline dated 19 December 2007, status "Review" | NSW Health Client Registration Guideline GL2007_024, section on disaster clients (www1.health.nsw.gov.au/pds/ActivePDSDocuments/GL2007_024.pdf) | full text | Unknown adult in a hospital-originated message: year 1800 default or an estimated year with day/month 01/01 | High for the convention |
| Year unknown and age cannot be estimated (for example unconscious patient): use 15-JUN-1900; HBCIS hospitals record unknown day or month as `**` | Queensland hospitals notifying the cancer register; May 2026 | Queensland Cancer Register, Notifier Guidelines Appendix A, Cancer Registration Data Dictionary v1.0 (cancerallianceqld.health.qld.gov.au) | full text | Queensland variant: 15/06/1900 | High for the convention; it is a registry rule that describes HBCIS behaviour, not the HBCIS manual itself |
| 1 July assigned as the birthday of many Aboriginal and Torres Strait Islander people without birth records; "up to one-quarter of all Aboriginal children born before 1967" | Aboriginal people born before 1967 | Marie Claire Australia; National Indigenous Times (1 July 2024) | snippet only, journalism | `dob.default_0107` applies to Aboriginal patients born before about 1967: knob 0.10 | Low. The practice is widely reported; the one-quarter figure has no primary source that I found |
| 86.7% of age estimates within 1 year of true age; SD of the difference 0.77 years | 60 refugee children with known DOB, Australia | Sypek SA, Benson J, Spanner KA, Williams JL. A holistic approach to age estimation in refugee children. J Paediatr Child Health 2016;52(6):614-20. PMID 27333847. [doi:10.1111/jpc.13174](https://doi.org/10.1111/jpc.13174) | abstract | If the truth file keeps a "true" DOB next to an assumed one, offset the assumed year by a draw with SD about 1 year | Medium |
| Adults from refugee source countries often have no birth documents | Australia | Phillips CB, Narayanasamy S. Proof of age required: estimating age in adults without birth records. Aust Fam Physician 2010;39(7):518-21. PMID 20628668 | abstract | qualitative support only | — |
| Share of humanitarian entrants, or of any practice's patients, with a default DOB | — | — | **not found** | `dob.default_date` overall: knob 0.002 of patients; concentrate it in refugee-background and older remote Aboriginal patients | Knob |
| Day/month transposition | US duplicate pairs | Just 2016: 2.6% of DOB mismatches | summariser | `dob.day_month_swap = 0.03` of DOB errors (only possible when day ≤ 12) | Low-medium |
| Off-by-one-digit versus other DOB error | Febrl generator | substitute 0.50, transpose 0.30, whole value swapped 0.05, missing 0.10, new 0.05 | full text | Within a DOB error: single digit substituted 0.55, two digits transposed 0.30, day/month swap 0.03, other 0.12 | Generator setting, not data |
| Year-only DOB | — | HL7 Australia ADRM 2021.1: PID-7 "allows for variable precision"; refers to AS 4846-2014 clause 5.2.3 Date of Birth Accuracy Indicator | full text (convention only) | `dob.year_only = 0.0005`: knob | No frequency data |

---

## 3. Surname change

### 3a. Marriages (ABS, registered 2025)

Source: ABS, Marriages and Divorces, Australia, 2025 (released 28 July 2026), data cube Table 1. Full text and spreadsheet read. 118,804 marriages; crude rate 5.3 per 1,000 residents aged 16 and over; median age 32.7 (men), 31.2 (women); 4,636 (3.9%) were of same or non-binary gender couples.

| Age group | Female marriages 2025 | Female rate per 1,000 women | Male rate per 1,000 men |
|---|---|---|---|
| 16-19 | 775 | 1.2 | 0.4 |
| 20-24 | 11,868 | 13.6 | 8.3 |
| 25-29 | 37,384 | 37.5 | 29.8 |
| 30-34 | 31,705 | 30.6 | 32.2 |
| 35-39 | 14,654 | 14.4 | 17.2 |
| 40-44 | 7,796 | 8.1 | 9.4 |
| 45-49 | 5,079 | 6.1 | 6.8 |
| 50-54 | 4,108 | 4.8 | 5.7 |
| 55-59 | 2,604 | 3.3 | 4.8 |
| 60-64 | 1,566 | 2.0 | 3.5 |
| 65-69 | 756 | 1.0 | 2.2 |
| 70-74 | 390 | 0.6 | 1.4 |
| 75 and over | 296 | 0.2 | 0.8 |
| Total | 118,981 | — | — |

Confidence: high. This is the 2025 reference year the cohort represents.

### 3b. Share who change surname at marriage

| Figure | Population and year | Source | How read | Suggested default | Confidence |
|---|---|---|---|---|---|
| "Over 80 per cent" of Australian women take their husband's name | Australia, stated 2016 | Assoc Prof Yvonne Corcoran-Nantes (Flinders University), quoted by ABC Adelaide 31 March 2016, relayed by Easy Weddings | summariser of the secondary article; no sample size or publication given | `surname_change.women_at_marriage = 0.80` | Low: a researcher's quoted estimate, no published study found |
| About 75% | Australia, 2017 | Same researcher, quoted in The New Daily | snippet only | supports a range of 0.75 to 0.80 | Low |
| 64% of married people in Victoria share a surname, and about 98% of those women had taken the husband's surname; survey: "more than half" of married women assumed the partner's surname | Victoria, about 2012 | Study attributed to Deborah Dempsey (Swinburne) and Jo Lindsay (Monash), as reported by Mamamia | snippet only; original paper not located | lower bound about 0.6 | Low |
| About 8 in 10 women in opposite-sex marriages took the husband's last name | United States, 2023 | Pew Research Center | snippet only, international | consistent with 0.80 | Medium for the US, not Australian |
| Men changing surname at marriage | Australia | Corcoran-Nantes: "almost unheard of" | summariser | `surname_change.men_at_marriage = 0.02`: knob | Low |

Derived base rate (my arithmetic): probability that a woman's surname changed through marriage in any one year ≈ age-specific marriage rate × 0.80, for example 37.5 per 1,000 × 0.80 = 3.0% a year at ages 25-29, 2.4% at 30-34, 1.1% at 20-24 and 35-39, under 0.7% from age 40. Whether the practice record or the laboratory still holds the earlier surname is a separate knob (`surname_change.stale_on_other_side = 0.3` for changes in the last 2 years).

### 3c. Registered changes of name (not marriage)

| Year | NSW registered changes of name |
|---|---|
| 2015 | 16,364 |
| 2016 | 17,212 |
| 2017 | 16,235 |
| 2018 | 15,875 |
| 2019 | 15,704 |
| 2020 | 15,486 |
| 2021 | 18,324 |
| 2022 | 20,607 |
| 2023 | 18,318 |
| 2024 | 14,247 |
| 2025 | 17,666 |

Source: NSW Registry of Births, Deaths and Marriages, "Change of Name Registrations" CSV on data.nsw.gov.au (dataset c6b6d0f7-bd7c-4519-acee-6daa433ca202). Full text. The registry notes that counts are registrations, not people. Taking a NSW population of roughly 8.5 million (not re-checked here), this is about 2 per 1,000 residents a year. Taking a spouse's surname after marriage does not need a registered change of name, so these come on top of 3b. Other states: not searched.

Suggested default: `name_change.registered_per_year = 0.002`. Confidence: medium (one state, real counts).

---

## 4. Twins, multiple births and the Medicare card

### 4a. Multiple births

| Figure | Population and year | Source | How read | Suggested default | Confidence |
|---|---|---|---|---|---|
| 1.4% of confinements were multiple births: 4,194 of 295,790, of which 4,148 twin and 46 triplet or higher. By state 1.2% (ACT) to 1.5% (Vic., Tas.). "Relatively consistent over the past decade" | Births registered in Australia, 2025 | ABS, Births, Australia, 2025, table "Multiple births by state and territory of usual residence" | full text | `twin.confinement_rate = 0.014` | High |
| 1.5% (4,118) in 2023; 1.5% (4,191) in 2024 | Australia | ABS Births 2023 and 2024 | snippet only | — | Medium |
| Share of babies who are a twin ≈ 2 × 4,148 / (291,596 + 2 × 4,148 + 3 × 46) = 2.77% | Derived from the 2025 table, treating every baby as counted | Derived | — | `person.is_twin = 0.027` | Medium-high; older cohorts were born when the rate was lower (1.3% of deliveries in 1992 per Wang 2018), so 0.025 is defensible for adults |
| Same-sex pairs: 71.4% of non-ART twins (10,756 of 15,056) and 55.2% of ART twins (2,526 of 4,574); combined 13,282 of 19,630 = 67.7% | Twins in the National Perinatal Data Collection 2007-2011, Vic., Qld, WA, Tas., ACT | Wang AY, Safi N, Ali F, Lui K, Li Z, Umstad MP, Sullivan EA. Neonatal outcomes among twins following assisted reproductive technology: an Australian population-based retrospective cohort study. BMC Pregnancy Childbirth 2018;18(1):320, Table 3. PMID 30089454. [doi:10.1186/s12884-018-1949-0](https://doi.org/10.1186/s12884-018-1949-0) | full text (combined figure derived) | `twin.same_sex = 0.68` | High |
| Probability a patient has a same-sex twin ≈ 0.027 × 0.68 = 1.9% | Derived | — | — | — | — |
| Whether the co-twin is registered at the same practice | — | — | not found | `twin.same_practice`: knob, 0.9 under age 15, 0.5 at 15-24, 0.1 above | Knob |
| Newborn naming before a name is chosen: mother's family name; given name "Baby of Fiona", twins "Baby 1 of Fiona" and "Baby 2 of Fiona"; recorded as Newborn Name Type | NSW public health system | NSW Health GL2007_024 | full text | For neonates in hospital-originated pathology: "BABY OF <mother>" / "TWIN 1 OF <mother>" as given name | High for NSW. Randall 2013 confirms such strings occur in real hospital first-name fields ("TWIN ONE OF MARTHA", "Baby of Rachael") |
| HL7 v2 carries twin status in PID-24 (multiple birth indicator) and PID-25 (birth order) | Australian pathology messaging | HL7 Australia ADRM 2021.1, section 2.2.1.24-25 | full text | Populate rarely (knob 0.1 of twins) | Convention only |

### 4b. Medicare card structure

| Statement | Source | How read | Note for the generator |
|---|---|---|---|
| The card shows a 10-digit number; the last digit is the card issue number, which "goes up sequentially to 9 then reverts to 1" | Services Australia operational blueprint 011-44150000 "Medicare cards" (operational.servicesaustralia.gov.au) | full text | Issue number never 0; wraps 9 → 1 |
| Everyone on a card has an Individual Reference Number (IRN) from 1 to 9; card number + IRN identifies one person; names are printed in ascending IRN order | same | full text | — |
| A card number can list up to 9 people: at most 5 on the first physical card and 4 on a second card with the same number | same | full text | — |
| An IRN cannot be changed once created; legacy records exist with IRN 0 or "suppressed" and are not printed on the card | same | full text | Optional rare edge case |
| A person's card number "may change if they are transferred or copied to a different card"; an internal Personal Identification Number links all their card numbers | same | full text | A stale Medicare number on one side is realistic |
| Standard (green) cards are "issued for a period of between 5 and 7 years", expiry printed MM/YYYY; interim (blue) and Reciprocal Health Care Agreement (yellow) cards carry a DD/MM/YYYY expiry tied to entitlement | same | full text | **The brief said 5 years; the source says 5 to 7** |
| Expiring standard cards are re-issued automatically to the group contact's address unless a returned-mail flag is set | same | full text | Re-issue raises the issue number |
| Replacement for a lost, stolen, damaged or expired card is a new issue; a "duplicate card" (same details) only when more than one member is 15 or older, maximum two cards with the same details | same | full text | — |
| HL7 FHIR AU Base accepts either the 10-digit number or the 11-digit number that includes the IRN; "the 10 digit Medicare card number is not sufficient to uniquely identify" a person because "a card may include up to 9 individuals" | HL7 Australia, AU Base Implementation Guide, AU Medicare Card Number profile (hl7.org.au/fhir) | full text | Emit 10 digits on some messages and 11 on others |
| HL7 v2: `PID-3` examples `4496818481^^^AUSHIC^MC` (10 digits), `21882253741^^^AUSHIC^MC` (11 digits), and with expiry; IHI as `8003608833357361^^^AUSHIC^NI`; both together separated by `~` | HL7 Australia ADRM 2021.1, section 6 Identifiers | full text | — |
| Ninth digit is a check digit over the first eight (weights 1, 3, 7, 9, 1, 3, 7, 9, modulo 10); first digit 2 to 6 | Third-party validators (R package `starling`, doccy.com.au); METeOR 270101 not reachable | snippet only | Not confirmed against a Services Australia page |
| At 15 a person can get their own card. They either transfer (leave the parent's card; the old number stops being valid for them) or copy (stay on the parent's card and also hold their own) | servicesaustralia.gov.au "What happens when your child turns 15", "Get your own Medicare card and number" | snippet only | The number changes only on transfer; with copy the person has two valid numbers |
| "You can only be on 2 Medicare cards at the same time"; for a child under 15 both parents or guardians complete form MS011 to copy or transfer | servicesaustralia.gov.au, form MS011 page | snippet only | A child on both separated parents' cards is supported |
| Long names are shortened on the card (first name over 12 characters, or last name over 18, or more than 25 in total; pages differ) while the full legal name is kept on record | servicesaustralia.gov.au "Update your personal details for Medicare" | snippet only | Source of truncated names on anything keyed from the card |
| Average 2.5 people per household; 1.8 children per family with children | ABS Census 2021 QuickStats, Australia | full text | Proxy only |
| People per Medicare card, share of children on two cards | — | **not found** | `medicare.people_per_card`: knob. Suggest building cards from the synthetic households (adults 15+ on own card with probability 0.6; children on a parent's card; 5% of children of separated parents on two cards) |

---

## 5. Missing identifiers

### 5a. People without Medicare

| Figure | Population and year | Source | How read | Suggested default | Confidence |
|---|---|---|---|---|---|
| 2,765,986 temporary visa holders in Australia at 30 June 2025: Special Category (New Zealand) 736,231; Student 592,342; Bridging 369,627; Visitor 325,969; Temporary Graduate 228,909; Skilled Employment 219,710; Working Holiday 210,971; Other Employment 61,507; Crew and Transit 13,782; Other Temporary 5,202; Temporary Protection 1,736 | Australia, 30 June 2025 | Department of Home Affairs, BP0019 "Number of Temporary visa holders in Australia" pivot table (edition to 30 September 2026) on data.gov.au; I summed the pivot cache | full text (data file) | see below | High for the counts |
| Estimated resident population 27,614,411 | Australia, 30 June 2025 | ABS, National, state and territory population, June 2025 | full text | — | High |
| Groups that are generally outside Medicare (student, graduate, skilled, other employment, working holiday): 1,313,439 = 4.8% of the resident population; adding bridging visa holders (mixed eligibility): 1,683,066 = 6.1% | Derived | Derived from the two rows above | — | `medicare.absent = 0.03` of practice patients | Medium-low. Eligibility by visa class is my reading, not a published mapping: New Zealand citizens living here are eligible; applicants for permanent residence may be; visitors from Reciprocal Health Care Agreement countries get a yellow card. Young temporary residents see a GP less than average and often use campus or bulk clinics, hence 3% rather than 5%. Not every temporary visa holder is in the resident population |
| 1,639,000 temporary visa holders on Census night, of whom 654,500 Special Category (New Zealand) and 363,900 students | Australia, August 2021 | ABS, Temporary visa holders in Australia, 2021 | full text | superseded by the 2025 stock | High, but pandemic-era |
| Who is eligible: citizens, New Zealand citizens and permanent residents residing in Australia, applicants for permanent residence (exclusions apply), people under Ministerial order; card types green, blue (interim), yellow (reciprocal) | — | Services Australia operational blueprint 011-44150000 | full text | Give a few patients an interim or reciprocal card with a full-date expiry | High |
| 27.8 million people enrolled in Medicare | Services Australia annual report 2025-26 | snippet only | Enrolment exceeds residents, so it cannot be used to estimate the uncovered share | Low |
| IHIs assigned to people not eligible for Medicare: 109,995 in 2023-24 and 145,013 in 2024-25 | HI Service Annual Report 2024-25 | snippet only | People without Medicare can still hold an IHI; make `ihi | no medicare` a knob at 0.2 | Low |
| How practices record patients without Medicare | — | not found | Leave the Medicare field empty and keep the practice's own record number; some record a private overseas health cover number in a free field: knob | Knob |

### 5b. IHI coverage

| Question | Result |
|---|---|
| Share of general-practice patient records holding a verified IHI | **Not found.** ADHA roadmap and progress reports, the 2018 HI Act review and the HI Service annual reports could not be opened (HTTP 503) |
| Volume indicators | HI Service Annual Report 2024-25: 901,154,347 IHI disclosures through web services in 2024-25 against 719,519,737 in 2023-24; 669,051 identifiers assigned to people in the year (snippet only; labels should be checked) |
| Share of pathology HL7 messages with an IHI in PID-3 | **Not found.** What exists is the rule: ADRM 2021.1 section 2.2.1.3 says "The Australian individual healthcare identifier (IHI) should be sent in this field" and "Only the sender's identifier(s) and the receiver's identifier(s) should be transmitted"; "Patient identifiers are not always unique" (full text) |
| Related | Government consultation summary: upload to My Health Record "is not possible where a consumer does not have an IHI or where IHI data matching fails" (snippet only), which implies laboratories match IHIs at upload time from demographics rather than receiving them on the request |
| Suggested defaults | `ihi.present_in_practice_record = 0.85`, `ihi.present_in_lab_pid3 = 0.30`, `medicare.present_in_lab_pid3 = 0.85`, `lab_mrn.present_in_pid3 = 1.0`. **All four are knobs.** Order of plausibility: lab MRN always, Medicare usually (billing needs it), IHI least often |

### 5c. Unidentified patients

| Convention | Jurisdiction | Source | How read |
|---|---|---|---|
| Family name "Unknown", given name "Unknown", name recorded as an Alias name type; search again and update once identity is known. Witness-protection clients may be registered under an alias number instead | NSW | NSW Health Client Registration Guideline GL2007_024 (19 December 2007), "Unidentified clients"; policy PD2007_094 makes registration mandatory for "clients/patients whose identity is unknown" | full text |
| Disaster clients: family name "Disaster", given name "Disaster", alias name type; estimated DOB or a default such as 00001800 or 01011800 with the Estimated Date of Birth flag | NSW | same | full text |
| "Registered as 'Unknown Male' or 'Unknown Female' using an emergency UMRN generated by webPAS"; a new ID band once identity is confirmed | WA Country Health Service | WACHS Patient Identification and Procedure Matching Policy, version 7.00, published 23 July 2025 | full text |
| Unknown year of birth with no estimable age: 15/06/1900; unknown day or month `**` | Queensland (HBCIS hospitals) | Queensland Cancer Register data dictionary v1.0, May 2026 | full text |
| "The default for unknown family name should be unknown in all instances and the name recorded as an alias name. Don't create a 'fictitious' family name such as 'Doe'" | National standard (superseded entry) | AIHW METeOR 270259, Person (name)—family name | snippet only |
| HL7 v2 flags: PID-31 identity unknown indicator (Y/N); PID-32 identity reliability code: UD unknown/default date of birth, UA unknown/default address, AL name is an alias | Australian pathology messaging | HL7 Australia ADRM 2021.1, sections 2.2.1.31-32 | full text |
| Queensland Health client identification standard; Victorian convention | — | not found | — |
| How often | — | **Not found for Australia.** One Turkish hospital reported 1,324 unidentified patients with altered consciousness over 3 years with no denominator (Acar D, Tekin FC. PLoS One 2024;19(7):e0307540. PMID 39046967. [doi:10.1371/journal.pone.0307540](https://doi.org/10.1371/journal.pone.0307540), abstract) | — |

Suggested default: `unknown_patient.rate = 0.0005` of hospital-originated pathology messages (knob), with jurisdiction-specific naming: NSW `UNKNOWN^UNKNOWN`, WA `UNKNOWN^MALE` / `UNKNOWN^FEMALE` (my rendering of "Unknown Male/Female"; the policy does not say which word goes in which field), DOB 01/01/1800 (NSW), 15/06/1900 (Qld) or an estimated year with 01/01. Set PID-31 = Y on a minority.

---

## 6. How names differ between a laboratory PID and the practice record

| Variation | What a source says | Source | How read | Suggested default | Confidence |
|---|---|---|---|---|---|
| Field layout | `PID-5` is `family^given^second and further given names or initials`; the legal name comes first with name type "L"; "Multiple given names and/or initials are separated by spaces" in the third component; aliases go in PID-9 or as repeats with type A; name at birth type B | HL7 Australia ADRM 2021.1, section 2.2.1.5 | full text | — | High |
| Middle name present or absent | Present on 46-59% of NSW and WA hospital records (25% in SA); agrees on only 44-47% of same-person pairs | Brown 2017 | full text | lab has middle name 0.5; when both have it, lab sends an initial only 0.2 (Just 2016) | Medium |
| Upper-case surnames or whole names | No Australian source found that states a rate or a rule | — | not found | `lab.name_uppercase = 0.7` per laboratory (a property of the sender, not the message) | Knob |
| Titles in the name | XPN has a prefix component; no data on use | ADRM | full text (structure only) | `title_in_given_name = 0.01` | Knob |
| Hyphenated or double surnames | Listed among real-world error classes (Randall 2013); removing punctuation changes 0.1% of given-name comparisons | Randall 2013 | full text | hyphen dropped or replaced by space 0.3 of hyphenated surnames; one half dropped 0.1 | Knob informed by one data point |
| Truncation | Medicare shortens long names on the card and keeps the full legal name on record | Services Australia | snippet only | truncate at 18 (family) or 12 (given) characters with probability 0.5 when the name is longer | Low |
| Given and family name swapped | 7.4-7.8% of name mismatches in duplicate pairs | Just 2016 (US) | summariser | 0.003 per pair; raise to 0.02 for Chinese and Vietnamese names (family name conventionally first) | Base rate low-medium; the uplift is a knob |
| Vietnamese / Chinese name order | No Australian source read | — | not found | knob as above | Knob |
| People with one name | "If the person has only one name, record it in the 'Family name' field and leave the 'Given name' blank"; METeOR also defines a "single name only" flag citing AS 4846:2014. WA Government data standards reportedly differ | AIHW METeOR 613331 / 286953 / 287035; METeOR 573052 | snippet only | Single-name patient: practice record `family=NAME, given=""`; other side one of: same, name repeated in both fields, or a placeholder given name. `single_name.rate`: knob 0.001 | Convention medium; frequency none |
| How Medicare prints a single name | — | not found. An identity-verification vendor (FrankieOne developer docs, read in full) says to put a single name in the family name field for the Australian Document Verification Service | not an official source | — | Low |
| Nickname or preferred name on one side | About 0.8 percentage points of same-person pairs differ only by nickname | Randall 2013 | full text, derived | 0.01 | Medium |
| "Baby of ..." or "Twin 1 of ..." as a given name | NSW convention; seen in real hospital data | GL2007_024; Randall 2013 | full text | neonates only | High for existence |
| AS 5017-2006, AS 4590 | Not readable (paywalled); ADRM points to AS 4846-2014 and METeOR items for DOB, sex and birth order | — | — | — | — |

---

## 7. Address change

| Figure | Population and year | Source | How read | Suggested default | Confidence |
|---|---|---|---|---|---|
| 14.3% lived elsewhere in Australia one year earlier, 0.7% overseas, 79.3% same address (remainder not stated) | Census, August 2021 | ABS, "Population movement in Australia" | full text | — | High |
| 35.3% elsewhere in Australia five years earlier (30.7% within the state, 3.8% interstate, 0.7% address not given), 5.4% overseas, 53.1% same address, 6.2% not stated | Census 2021 | same | full text | — | High |
| 15.4% at a different address one year earlier; 26.5% two years; 33.9% three; 39.8% four; 44.5% five | Administrative data, people in Australia at 30 June 2021 | ABS, Administrative data snapshot of population and housing (experimental), released 15 August 2023 | full text | `address.moved_per_year = 0.15` overall | High; experimental series, but it gives the one-year figure by age |

Moved within the last year and within five years, by age (administrative snapshot: 100 minus "same address"; Census column derived by me from the single-year-of-age table, movers ÷ (movers + stayers), which leaves out arrivals from overseas and not stated):

| Age | Moved in 1 year (admin data, 2021) | Moved in 5 years (admin data) | Moved in 5 years (Census 2021, derived) |
|---|---|---|---|
| 0-14 | 15.2% | 49.6% | 43.7% (ages 5-14) |
| 15-24 | 21.4% | 48.9% | 35.8% (15-19); 52.9% (20-24) |
| 25-34 | 29.4% | 72.4% | 70.3% (25-29); 67.8% (30-34) |
| 35-44 | 17.8% | 57.8% | 56.7% (35-39); 45.2% (40-44) |
| 45-54 | 11.5% | 38.7% | 33.1% |
| 55-64 | 8.9% | 30.1% | 25.4% |
| 65-74 | 6.1% | 23.8% | 21.1% |
| 75-84 | 4.1% | 17.7% | 18.2% (75 and over) |
| 85 and over | 3.9% | 16.2% | — |

Related Australian linkage evidence: 17-35% of same-person hospital record pairs disagree on address and 5-24% on postcode (Brown 2017); exact address strings agree on only 67% of pairs over ten years (Randall 2013), which mixes real moves with formatting differences.

Suggested defaults: annual probability of a move by age band from the "1 year" column; probability that the other side still holds the old address is a knob (`address.stale_on_other_side = 0.5` in the first year after a move). Separately, `address.format_differs = 0.15` (unit/number style, abbreviations) is a knob informed by the gap between Randall's 33% and what moves alone explain.

---

## Corrections to statements in the brief

1. Medicare standard card validity is "between 5 and 7 years", not 5 years (Services Australia operational blueprint 011-44150000).
2. A person's Medicare number does not necessarily change at 15: transfer gives a new number and removes them from the parent's card; copy leaves them on both (snippet only).
3. ABS multiple births are 1.4% of confinements in 2025 (1.5% in 2023 and 2024); the share of people who are a twin is about 2.7%.
4. The 2025 ABS marriage and birth releases already exist and are used here in place of 2023/2024.
5. Just et al. 2016: abstract and Results text give slightly different percentages for middle name and SSN, and the gender row is internally inconsistent.

## Sources I could not reach, in case a local session can

- Services Australia: HI Service annual reports 2023-24, 2024-25, 2025-26 (duplicate IHI counts, if published); "What happens when your child turns 15"; MS011.
- ADHA: National Healthcare Identifiers Roadmap 2023-2028 and its progress reports; HI Service conformance profile.
- Department of Health: Healthcare Identifiers Act and Service Review final report, November 2018.
- AIHW METeOR 613331 (family name), 287035 (given name), 287007 (date of birth), 270101 (Medicare card number), 573052 (single name only flag).
- NSW Health Data Dictionary (metadata.nsw.gov.au items 972 and 1998).
- Boyd et al. 2017 ANZJPH letter; Williams et al. 2006 HIMJ full text; the Dempsey and Lindsay surname study.
