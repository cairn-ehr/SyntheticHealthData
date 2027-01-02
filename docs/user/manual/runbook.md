# Runbook: generating synthetic data and feeding it to ReportTriage

This runbook is for anyone who wants synthetic Australian general-practice data, to
demonstrate or test [ReportTriage](https://github.com/cairn-ehr/ReportTriage). It covers
generating a cohort, what the files contain, and how to put them through ReportTriage. It
also covers optional rewording by a local model, recalibration, and the licence rules that
come with the data.

For how the cohort is modelled, see [`docs/cohort.md`](../../cohort.md). For the licensed
reference data, see [`docs/refdata.md`](../../refdata.md).

> **Everything produced here is synthetic.** It describes no real person. Never mix it with
> real patient data, and never run a real feed through the steps below that are marked
> `--synthetic`.

---

## 1. Set up

You need **git** and **[uv](https://docs.astral.sh/uv/)**. Python 3.11 or later is fetched
by uv if you do not have it.

```bash
git clone https://github.com/cairn-ehr/SyntheticHealthData
```

```bash
cd SyntheticHealthData
```

```bash
uv sync
```

To update an existing clone later:

```bash
git pull && uv sync
```

Nothing needs to be downloaded before the first cohort. The calibrations from ABS and PBS
data are committed in the repository.

To check the installation (it takes a few seconds):

```bash
uv run pytest -q
```

---

## 2. Generate a cohort

```bash
uv run python -m synthetichealthdata.cohort out/cohort1 --patients 300 --seed 1
```

It prints a one-line summary, for example
`300 patients, 898 collections, 3091 reports, 1065 documents -> out/cohort1`.

| Option | Default | What it does |
|---|---|---|
| `OUT` (first argument) | — | Folder to write into. Created if needed; files in it are overwritten. `out/` is git-ignored, so cohorts written there are never committed by accident. |
| `--patients N` | 100 | Number of patients, children included. |
| `--seed S` | 1 | The same seed always gives the same cohort. Increasing `--patients` keeps every patient the smaller cohort had and adds more. |
| `--as-of YYYY-MM-DD` | 2026-11-01 | The "today" each history runs up to. |
| `--years Y` | 3 | Length of each patient's history. |
| `--chronic-share F` | 0.8 | Share of adult patients drawn until they have a chronic condition. 0.8 resembles a practice's monitored patients; `0` gives a population sample. Children's conditions are drawn at their own prevalences, whatever this share. |
| `--child-share F` | 0.202 | Share of patients under 18: by default the share of children among the people who saw a GP in 2025 (0.348 with `--remote`). `0` gives an adult cohort. A child has a household (usually with a parent who is also a patient) and immunisations since birth; one given doses at the practice during the history also has the practice nurse's notes and the measurements taken at those visits. See [docs/cohort.md](../../cohort.md), Children. |
| `--practices` | from the size | How many practices the patients come from. By default the number a cohort of this size would come from: one for up to about 4,000 adults. Each practice is in one suburb, so a larger number spreads the cohort over more states and time zones. |
| `--remote [COMMUNITY]` | off | Makes the cohort the one clinic of a remote Aboriginal and Torres Strait Islander community: every patient lives there and has its residents' status, origin and ages, and 34.8% are children unless `--child-share` is given. Name one of the 31 communities of `data/remote.toml` (`--remote "Halls Creek"`, `--remote Aurukun`), or give the option alone, after `OUT`, and the seed draws one; `manifest.json` names it under `spec`. Not with a `--practices` above 1. Its Aboriginal and Torres Strait Islander adults have the rates of remote communities for diabetes, high blood pressure, kidney disease and back pain, one in twenty of them had post-streptococcal glomerulonephritis as a child, and its children have skin sores and that disease; the record still reads as a city general practice's (docs/cohort.md, "What it does not do yet"). |
| `--glomerular-disease N` | `1` | Multiplies the published rate of a glomerular disease found in an adult's history, from 0 to 1,000. At `1` about one default cohort in six has a patient with new IgA nephropathy or ANCA-associated vasculitis; at `50` a cohort has about four of each, at `1000` about 70 with IgA nephropathy and 80 with vasculitis. Above `1` the cohort is for testing, and does not show how common the disease is. Nobody in a `--remote` cohort has it. |
| `--identity-noise` | `0` | `1` gives each patient a laboratory's own registration (its number, and its version of the name, date of birth, identifiers and address, in each message's PID), registers some people twice and leaves some facts missing, at the rates in [docs/cohort.md](../../cohort.md); the record says what differs. `0` keeps every identity clean. It reaches adults only. ReportTriage reads a noisy cohort (see Checked against ReportTriage in docs/cohort.md). |
| `--letters-hl7` | off | Also write the specialist letters and discharge summaries, adults' and children's, as REF^I12 to `letters.hl7`. See section 4.4. |
| `--hl7-profile` | `strict` | The default follows the HL7 Australia standard: no NTE, a display segment in every result, SNOMED CT-AU document types in letters. `compatible` keeps the older shape (the synthetic marker in an NTE, imaging text as FT segments, LOINC document types) for a reader that counts a display segment as a result; ReportTriage reads the default from its pull request 89. A cohort carrying the SNOMED CT-AU codes may be shared because it is synthetic: never add real patient data to it, and a recipient needs the SNOMED CT-AU licence (see the manifest's notices and cautions). See [docs/cohort.md](../../cohort.md). |
| `--narrate MODEL` | off | Reword notes, letters and imaging reports with a local model. See section 5. |
| `--narrate-url URL` | `http://127.0.0.1:8000/v1` | The OpenAI-compatible server `--narrate` talks to. |

Rough sizes: 300 patients (229 adults and 71 children at seed 1) give, in a few seconds:

- about 1,000 messages in `feed.hl7` (14 of them about children) and 3,100 pathology reports;
- about 50 imaging reports and 80 histology and urine culture reports;
- 61 letters and discharge summaries: 18 for adults, and 43 for children (31 from an emergency
  department, 3 from a ward, 5 from a paediatrician, 4 from a fracture clinic);
- 230 GP progress notes for adults, and 535 for children (444 for acute illness, 84 for a
  long-term condition, 7 that send a child to a department or file what it started);
- 100 practice nurse's notes and 1,000 immunisations.

A child with type 1 diabetes, and so its admission, clinic letters and copied reports, is about
one in 3,000 patients: draw a few thousand children (`--child-share 1`) to see them. Adults
whose type 2 diabetes is found during the history are about one in a hundred.

### Choosing parameters

- **For a demonstration queue**, a few hundred patients with the default chronic share give
  a realistic mix. About 2% of reports are promoted to IMMEDIATE on the value alone, and
  about 1% once history is weighed.
- **To test against population rates**, use `--chronic-share 0`.
- **For adults only**, as every cohort was before children were added, use
  `--child-share 0`.
- **For a repeatable test set**, fix `--seed`, `--patients` and `--as-of`, and write them
  down. They are also recorded in `manifest.json`.

---

## 3. What you get

| File | Contents |
|---|---|
| `feed.hl7` | Every pathology collection, imaging report, histology report and urine culture as an HL7 v2.4 ORU^R01 message, oldest first, the way a laboratory would send them. Segments are separated by carriage returns. |
| `letters.hl7` | Only with `--letters-hl7`: every specialist letter and discharge summary as an HL7 v2.4 REF^I12 message, oldest first, as a GP receives them by secure messaging. The same messages are always in `cohort.sqlite` (`letter_message`). |
| `context.jsonl` | One line per patient: identifiers, the GP, conditions (with ICD-11 entity codes), medicines (start dates, PBS item codes) and the reason for every collection. For a child: the parent (`relative_of`, and as next of kin), the nurse's visits, the measurements taken at them (`observations`), `immunisation_status` and every immunisation since birth (`immunisations`). |
| `documents.jsonl` | One line per document (GP progress note, practice nurse's immunisation note, specialist letter, discharge summary, imaging report, histology report or urine culture) with its text and a **facts sidecar**: exactly what the document states, as data. A child's letters (fracture clinic, paediatrician, diabetes team) and discharge summaries (emergency department, ward) are among them. |
| `documents/*.txt` | Each document as plain text, headed "SYNTHETIC DATA". |
| `manifest.json` | Seed and parameters, counts, where each parameter came from, licence notices, and cautions. |
| `cohort.sqlite` | All of the above in one SQLite file, with views for the common questions. Its tables are described in [the cohort reference](../../cohort.md#cohortsqlite). |

### The HL7 feed

- **Profile.** HL7 Australia's v2.4 profile (ADRM): `2.4^AUS…` in MSH-12.
- **Patient identifiers** go in PID-3: the cohort's MRN (`SHDSYN^MR`), an IHI (`AUSHIC^NI`)
  and an 11-digit Medicare number including the IRN (`AUSHIC^MC`).
- **Ordering GP** is in ORC-12 and OBR-16, with a Medicare provider number (`AUSHICPR`, typed
  `UPIN`): the patient's usual GP, or for a child's test the GP the child saw that day. A
  diabetes team's report is requested by the team and copied to the GP (OBR-28).
- **Results** carry LOINC codes and units coded `UCUM`, a reference range and a flag (H, L,
  HH, LL). eGFR is CKD-EPI 2009 (LOINC 62238-1), as Australian laboratories report it.
  Every date-time carries its UTC offset.
- **Panels:**
  - EUC (sodium, potassium, urea, creatinine, eGFR)
  - FBC
  - LFT
  - lipids
  - HbA1c (both % and mmol/mol, % first)
  - urine albumin/creatinine ratio
  - INR
  - a coagulation profile (PT, INR, APTT, fibrinogen), at a new atrial fibrillation
- **Imaging** has OBR-24 `RUS` (renal ultrasound), `CUS` (echocardiogram), `RAD` (plain
  films, a child's included) or `CT`; histology is `SP` and urine culture `MB`. The report text
  is in the display segment (the default `strict` profile) or in FT segments (`compatible`).
- **Synthetic markers.** Every message is marked synthetic three ways: MSH-11 = `T`, the
  sending application `SHD^SYNTHETIC`, and the words SYNTHETIC DATA on every report (a report
  comment and the display segment's first line; an NTE in the `compatible` profile).
- **Profiles.** The details of the `strict` and `compatible` profiles, and what was decided
  against the HL7 Australia standard, are in [docs/cohort.md](../../cohort.md#feedhl7).

### Which patients get which documents

| Document | Who | When |
|---|---|---|
| GP chronic condition review | everyone with routine results | a few days after the latest routine results |
| Renal ultrasound | CKD G3b and worse | early in the history |
| Echocardiogram, then a cardiology letter | heart failure | |
| Nephrology letter | anyone whose eGFR falls below 30 | after the first such result |
| Nephrology letter for albuminuria | with `--remote`, an adult referred for kidney disease found by the urine albumin | 4 to 10 weeks after the urine report and the ultrasound |
| GP's notes (`-NOTE-GNn`), urine microscopy (`-GNU-1`), ultrasound and three nephrology letters of an IgA nephropathy | an adult in whom it is found during the history (`--glomerular-disease`) | from the first visit to about eight months after |
| GP's notes (`-NOTE-AAVn`), urine microscopy (`-AAVU-1`), the discharge summary and two nephrology letters of an ANCA-associated vasculitis | an adult in whom it is found during the history (`--glomerular-disease`) | from the first visit to about six months after the discharge |
| Endocrinology letter | diabetes with HbA1c above 64 mmol/mol | after the first such result (not one of the first 6 months after a new diagnosis) |
| GP's notes of a new type 2 diabetes (`-NOTE-DMn`) | about 1 adult in 100, whose diabetes is found during the history | at the diagnosis, and at a remission |
| GP's notes of a new atrial fibrillation (`-NOTE-AFn`), and an echocardiogram | about 24 patients in a default cohort of 3,000, in whom the GP (16) or a hospital (8) finds it during the history | at the diagnosis, or on the day the GP sends the patient in and 3 to 10 days after the hospital; about a week later with the results, 2 to 4 weeks after an NSAID was stopped, at the review, where the anticoagulant is changed for the kidneys, and within two weeks of a slow pulse; the echocardiogram 2 to 6 weeks after the diagnosis, or in the summary of an admission for it |
| Emergency department discharge summary of an adult (`-ED-1`) | about 4 in a default cohort of 3,000, whose new atrial fibrillation a department finds | on leaving the department |
| Discharge summary | about 1 patient in 10: heart failure, acute kidney injury or pneumonia, a few of them with a new atrial fibrillation; and about 2 in 3,000 admitted for one | on the day of discharge |
| Practice nurse's immunisation note | a child given doses at the practice during the history | at each such visit |
| A child's urine culture, X-ray (ankle, wrist, chest) or full blood count with CRP | a child seen for a urinary infection or an injured ankle or wrist; a few with pneumonia or a viral illness | from the day after the visit that sent it |
| A child's HbA1c | type 1 diabetes, the 1 in 5 a laboratory reports to the GP | through the history |
| A GP's telephone note ("Telephone: ...") | about 1 in 20 children whose test result asks for no change in management (most such results are never told) | the working day after the report, or the next free one |
| Fracture clinic letter (`-FRX-…`) | a child whose ankle or wrist fracture the GP referred | after each clinic visit, until the fracture has healed |
| Paediatrician's letter (`-PAED-n`), and the GP's note filing it | a child with ADHD | after each visit: the assessment, titration, reviews, the hand-over of the scripts, the stop |
| Emergency department discharge summary (`-ED-n`) | a child sent home from a department, who went straight there, was sent by the GP (with the GP's note `-EDR-n`) or went on the GP's advice | at departure; a course it starts is filed by the GP (`-EDF-n`) |
| Ward discharge summary (`-WARD-n`) | a child admitted from the department | at discharge; a course sent home is filed by the GP (`-WF-n`) |
| Admission at the diagnosis of type 1 diabetes (`-DMR-1`, `-DMA-1`, `-DMAF-1`) | every child diagnosed with type 1 diabetes during the history | the GP's note before, the ward's discharge summary, the GP's note filing it |
| Diabetes team's letter (`-DM-n`) and copied laboratory report | a child with type 1 diabetes | after each clinic visit, about 3.4 a year; a report where a laboratory collected the blood |

A **discharge summary** follows each hospital admission: acute decompensated heart failure,
acute kidney injury or pneumonia. The admission changes the record: heart failure starts a
medicine, and acute kidney injury withholds the ACE inhibitor or ARB, diuretics, metformin
and SGLT2 inhibitor, so the GP's later results follow. Each summary asks the GP for
something (repeat EUC within a week, recommence the withheld medicines, repeat chest X-ray
in 6 weeks), and about 30% of those requests are **buried** in the clinical course instead
of the follow-up section. List them with:

```bash
sqlite3 -readonly out/cohort1/cohort.sqlite "SELECT document.id, json_extract(a.value, '$.key'), json_extract(a.value, '$.placement') FROM document, json_each(facts, '$.gp_actions') a WHERE kind = 'discharge_summary'"
```

Imaging reports carry **planted findings**, the harder cases for triage:

- **Actionable** findings unrelated to the request: a solid renal lesion, an abdominal aortic
  aneurysm or hydronephrosis on renal ultrasound; an LV thrombus or severe aortic stenosis on
  echo. About 10% of renal ultrasounds and 8% of echos have one.
- About 40% of those are **buried**: stated in the findings, with a routine conclusion.
- **Decoys** that sound alarming but are not: a simple Bosniak I cyst, a stable
  angiomyolipoma, "no evidence of malignancy", a trivial pericardial effusion, "no
  intracardiac thrombus", aortic sclerosis without stenosis.

The facts sidecar records each one: what it is, whether it is actionable, and whether it is
in the conclusion or only in the findings. It does not say what band the report should get.
The list of findings, their wording and shares are in
`synthetichealthdata/data/imaging_findings.toml`. List them all with:

```bash
sqlite3 -readonly out/cohort1/cohort.sqlite 'SELECT document_id, key, actionable, placement FROM imaging_finding'
```

or only the actionable ones, buried or not:

```bash
sqlite3 -readonly out/cohort1/cohort.sqlite "SELECT document_id, key FROM imaging_finding WHERE actionable AND placement = 'findings_only'"
```

ReportTriage reads these reports today but does not yet assess imaging text, so for now they
test the reader and wait for an imaging assessor.

### Looking inside

Count the messages. HL7 separates segments with carriage returns, so turn them into
newlines first:

```bash
tr '\r' '\n' < out/cohort1/feed.hl7 | grep -c '^MSH'
```

Read one patient's record:

```bash
head -1 out/cohort1/context.jsonl | python -m json.tool
```

List the cohort's GPs and their provider numbers, which you need for the review screen
(section 4.3):

```bash
sqlite3 -readonly out/cohort1/cohort.sqlite 'SELECT provider_number, given, family, patients FROM gp'
```

The `sqlite3` command comes with macOS and most Linux distributions. Without it, use
`uv run python -c "import sqlite3; ..."`; Python reads SQLite with nothing added.

---

## 4. Feed it to ReportTriage

Clone ReportTriage beside this repository and set it up:

```bash
git clone https://github.com/cairn-ehr/ReportTriage
```

```bash
cd ReportTriage && uv sync
```

The commands below are run from the ReportTriage folder, with the cohort at
`../SyntheticHealthData/out/cohort1`.

**A cohort is database format 11** (an adult's smoking status, from 2026-12-25). ReportTriage
reads it from its pull request 166 (merged 2026-12-26); an older ReportTriage refuses
`cohort.sqlite` (with `--cohort`, and in its own tests), so update it first. The survey and
`--record` read the text files and are not affected.

### 4.1 Survey: no database needed

The survey reads the feed and prints counts only. It shows:
- how messages were read;
- how patients were identified;
- which codes map to rules;
- how many reports each band would promote, on the value alone and with earlier results
  from the same feed.

```bash
uv run python -m report_triage.survey ../SyntheticHealthData/out/cohort1 --timezone Australia/Brisbane
```

What to expect from a 300-patient cohort:
- every message is read and none is rejected;
- the patients with a message are told apart: at seed 1 the 229 adults, and the 13 children
  who had a test (14 messages);
- about 98% of results carry a LOINC code;
- the analytes ReportTriage has no rules for yet are listed under "codes without a rule":
  urea, eGFR, LFTs, lipids, HbA1c and uACR.

The `--timezone` flag is required, but it only applies to date-times sent without an
offset, and this feed sends none.

### 4.2 Store and triage: PostgreSQL 18 or later

Create the schema once, then run the worker. **`--synthetic` is essential**: without it the
worker treats the feed as real patients.

```bash
export REPORT_TRIAGE_DSN=postgresql://USER@HOST:PORT/DATABASE
```

```bash
uv run python -m report_triage.adapters.postgres migrate
```

```bash
uv run python -m report_triage.worker --timezone Australia/Brisbane --synthetic --cohort ../SyntheticHealthData/out/cohort1/cohort.sqlite
```

- **What the worker does.** It stores every message and report, then triages whatever is
  waiting, oldest first. Each patient's earlier results come from what the feed has
  already delivered, so trends count.
- **`--cohort` gives it the feed and the record.** It reads the messages from
  `cohort.sqlite` as a laboratory would send them, and each patient's conditions and
  medicines as they stood on the day of the report. So a rule that needs a known condition
  or a recently started medicine has it. ReportTriage refuses a file that is not marked as
  a synthetic cohort, and refuses `--cohort` without `--synthetic`.
- **Safe to repeat.** You can run it again; nothing is stored or triaged twice.
- **Output.** It prints counts only. The last line says how many patients' records were
  read, and how many of them could not be matched to a patient: expect none.

The text files give the same result. Name the folder as the feed and `context.jsonl` as the
record:

```bash
uv run python -m report_triage.worker ../SyntheticHealthData/out/cohort1 --timezone Australia/Brisbane --synthetic --record ../SyntheticHealthData/out/cohort1/context.jsonl
```

Without `--cohort` or `--record` the worker weighs earlier results only.

To load a second, different cohort into the same database, generate it with **another
seed**. The same seed gives the same patients and message identifiers again.

### 4.3 Review screen

The review queue is filtered by the clinicians each report names, so link your database
login to one of the cohort's GPs. Use a provider number from the list in section 3, then
open the review window. The review window is built from `gui/`, in Rust, which needs
`cargo` installed.

```bash
uv run python -m report_triage.adapters.postgres reviewer YOUR_LOGIN --provider-number PROVIDER_NUMBER
```

```bash
cd gui && REPORT_TRIAGE_REVIEW_DSN=$REPORT_TRIAGE_DSN cargo run -p review-app
```

A cohort's practices and GPs follow from its size: 300 patients have one practice with one
GP, 2,000 have four GPs in one practice, 10,000 have 18 GPs in three practices, and
`--practices N` spreads a cohort over more. Each GP is a queue of their own, and a report
names the GP who requested it, so a child's test sent from a visit with another GP of the
practice is in that GP's queue. To look at the screen without a database:
`cargo run -p review-app -- --demo`.

### 4.4 What ReportTriage does not read yet

- **The `result` table of `cohort.sqlite`.** On purpose: ReportTriage reads results from the
  messages, because its HL7 reader is what will meet a real laboratory. Its own tests use
  the table to check that the reader got out of each message what the generator meant.
- **Half the analytes.** It has no rule yet for urea, eGFR, LFTs, lipids, HbA1c or uACR.
  Those results are stored and shown, and promoted only when the laboratory flags one
  critical (`HH` or `LL`), and then to SOON.
- **Conditions and medicines it has no use for.** Dyslipidaemia, statins, metformin, SGLT2
  inhibitors, beta blockers and calcium channel blockers are in the record; no rule asks
  about them.
- **`context.jsonl`** (conditions and medicines). ReportTriage weighs trends from the feed
  itself. A context reader for this file has not been written, so rules that need a known
  condition or medicine (for example "on dialysis", "recently started spironolactone")
  cannot use it yet.
- **What imaging reports say.** ReportTriage reads imaging reports, with their text, but has
  no imaging assessor yet, so a planted finding does not change a band.
- **Letters and progress notes.** ReportTriage does not read correspondence from HL7 yet.
  Specialist letters and discharge summaries, children's included, are sent as REF^I12, ready
  for when it does: always in
  `cohort.sqlite` (`letter_message`), and in `letters.hl7` with `--letters-hl7`. Don't give
  the survey or the worker a directory that holds `letters.hl7`: they read every file in it,
  take ORU^R01 only, and would count every one as a rejected message. Progress notes are in
  `documents.jsonl` and `documents/` only.
- **A child's record.** Immunisations, growth, the nurse's notes and the link to a parent
  are in `context.jsonl`, `documents.jsonl` and `cohort.sqlite`; ReportTriage reads none of
  them. A child's few results (a urine culture, an X-ray, a blood count, and for type 1
  diabetes the HbA1c and the screen's thyroid, coeliac, lipid and urine albumin results) are
  in the feed as an adult's are, with the reference interval of the child's age.
- **HbA1c in mmol/mol.** It is sent under LOINC 59261-8, the term in the RCPA SPIA
  reference set, beside the per cent result (4548-4). ReportTriage reads both from its pull
  request 84 on, and judges the pair as one result; an older one reads the per cent result
  only.

### 4.5 Expected bands

The generator never assigns priority bands. In ReportTriage, the expected band for a case
is a clinician's judgement, written independently of the rules. The facts sidecar in
`documents.jsonl` and the record in `context.jsonl` give you what you need to label a case:
conditions, medicine start dates, earlier results, and planted imaging findings with
where each one sits in the report.

---

## 5. Optional: freer prose from a local model

The documents are written from templates. A local model behind any OpenAI-compatible
server (oMLX, ollama, LM Studio, llama.cpp, vLLM) can reword them into more natural clinical
prose. No extra packages are needed. `--narrate-url` defaults to oMLX at
`http://127.0.0.1:8000/v1`:

```bash
uv run python -m synthetichealthdata.cohort out/cohort2 --patients 100 --narrate Inkling-2-Mini-oQ4e-mtp
```

For ollama, add `--narrate-url http://127.0.0.1:11434/v1` and name an ollama model.

**The model rewords only.** A rewrite is rejected, and the template text kept, if it drops
or changes any number, adds a number, changes a person's name, adds a character the
template does not use (markdown, `µ`, `≥`, typographic spaces), or leaves out a medicine,
a problem or a planted finding. In a nurse's note each dose must keep its brand, dose
number, batch and site together in one line or sentence, and no centile, dose number or
brand may be changed or added. Codes never pass through the model. Each document's facts
record the outcome:

```bash
grep -o '"narration": "[^"]*"' out/cohort2/documents.jsonl | sort | uniq -c
```

Many rejections mean the model is paraphrasing numbers, dropping content or adding
typography. On 10 test documents (2026-11-30), Inkling-2-Mini-oQ4e-mtp had all 10 accepted
at about 40 s each; gpt-oss-20b had 3 accepted (non-ASCII spaces and hyphens, abbreviated
problems); Qwen3.8-27B was faithful but about 5 minutes a document.

---

## 6. Optional: recalibrate from newer data

The committed calibrations come from:
- ABS National Health Survey 2022: hypertension, diabetes, high cholesterol, heart failure;
- ABS National Health Measures Survey 2022–24: CKD (measured eGFR below 60), and the HbA1c
  target in `cohort.toml`;
- PBS Date of Supply data 2025–26: which drug of each class is prescribed, and its PBS item.

To rebuild them from the latest releases:

```bash
uv sync --extra calibrate
```

```bash
uv run shd-refdata fetch abs-nhs-2022
```

```bash
uv run shd-refdata fetch abs-nhms-2022-24
```

```bash
uv run shd-refdata fetch pbs-date-of-supply
```

```bash
uv run python -m synthetichealthdata.cohort.calibrate
```

- **Licence terms.** The first `fetch` of each source shows the licensor's own terms and asks
  you to type the source's name to accept them. In a script, pass `--accept-licence SOURCE`
  once you have read the terms with `uv run shd-refdata show SOURCE`.
- **Where the data goes.** Downloads go to a per-user folder outside the repository (see it
  with `uv run shd-refdata where`).
- **What changes.** The calibration rewrites
  `synthetichealthdata/data/cohort_calibration.toml`. Review the change with `git diff`
  before committing it.

Other `shd-refdata` commands:

```bash
uv run shd-refdata list
```

```bash
uv run shd-refdata status
```

SNOMED CT-AU and AMT come from the NCTS with your own NCTS credentials (`NCTS_CLIENT_ID`,
`NCTS_CLIENT_SECRET`). Releases you have already downloaded can be registered without
fetching them again; the file is matched to the NCTS feed by its checksum:

```bash
uv run shd-refdata import snomed-ct-au-rf2-snapshot PATH/TO/NCTS_SCT_RF2_DISTRIBUTION_...zip
```

The cohort does not need SNOMED CT-AU today.

---

## 7. Adjusting the model

These files hold every clinical judgement in the generator, for review and editing:

| File | Holds |
|---|---|
| `synthetichealthdata/data/cohort.toml` | Prescribing probabilities, medicine classes (by ATC), effect sizes, monitoring intervals, the diabetic HbA1c, lipid and uACR settings, AF prevalence by sex (from Ball et al. 2015), admissions |
| `synthetichealthdata/data/children.toml` | Children: their share and ages, practice nurses, parents and households, growth, immunisation coverage and lateness, how often the nurse measures a child |
| `synthetichealthdata/data/immunisation.toml` | The childhood immunisation schedule as dated eras since 2008, with brands, and the influenza seasons |
| `synthetichealthdata/data/acute.toml` | Children's acute illnesses: rates by age, presentations, treatment and doses, reviews, safety nets, the tests a visit sends and what they find |
| `synthetichealthdata/data/skin_sores.toml` | Skin sores in the children of a remote community: visits by age, treatment and doses, resistant strains, the notes' wording |
| `synthetichealthdata/data/apsgn.toml` | Post-streptococcal glomerulonephritis in the children of a remote community: rates, signs, results, the hospital, the follow-up by state, the household, the adult who had it, the wording |
| `synthetichealthdata/data/glomerular.toml` | IgA nephropathy found in an adult: rates by age and sex, the first signs, results, the days of the course, prednisolone and what goes with it. ANCA-associated vasculitis (`[anca]`): its rate, complaints, results, the days of the course, what the hospital stops and starts |
| `synthetichealthdata/data/child_conditions.toml` | Children's long-term conditions: onset and remission curves, medicines by age, adrenaline devices, the GP's visits |
| `synthetichealthdata/data/child_letters.toml` | The fracture clinic's schedule and wording, and the ADHD paediatrician's visits and plans |
| `synthetichealthdata/data/ed.toml`, `ward.toml` | Emergency department visits by presentation, age and sex, the share admitted, the ward's courses and lengths of stay |
| `synthetichealthdata/data/diabetes.toml` | Type 1 diabetes: the clinic route, visits, HbA1c, the complications screen and its abnormal rates, the admission at diagnosis, the pump |
| `synthetichealthdata/data/imaging_findings.toml` | The actionable findings and decoys planted in imaging and histology reports, with their shares |
| `synthetichealthdata/data/icpc2_chapters.toml` | For `synthetichealthdata.medical` (diagnoses by specialty, which no cohort uses): which specialties see which ICPC-2 chapter, sex and age limits |

After editing, run `uv run pytest -q`. Tests check, for example, that simulated prevalence
still matches the calibration, that diabetic HbA1c still matches the NHMS target, and that a
derived onset curve still meets its cited figures. `diabetes.toml` is also checked when it is
read, and a file the screen cannot be drawn from is refused. Then regenerate.

Every value is marked in its file as cited, derived, a judgement or a knob; the
[generation guide](../generation/README.md) explains what each means, and its
[chapter 10](../generation/10-rulings.md) lists the decisions the maintainer has made and those
still owed.

---

## 8. Licences and sharing a data set

Before you give a generated data set to anyone outside the project, read its
`manifest.json`:

- **`notices`.** Attribution that must travel with the data (ABS and South Australia's
  baby names under CC BY 4.0, the United States census's surnames, WHO ICD-11, LOINC, the
  WHO Child Growth Standards and the CDC growth charts).
- **The WHO growth standard tables.** The tables for birth to 24 months are in the
  repository (`synthetichealthdata/data/growth_who.csv`) by the maintainer's decision of
  2026-12-01. WHO's terms of use ask for written permission to reproduce substantial
  portions; the maintainer clarified this use with WHO for an earlier project (GNUmed),
  where WHO's concern was with reproductions in print (see
  [docs/cohort.md](../../cohort.md), Children).
- **`cautions`.** Today this says that the PBS-derived content (drug choice and PBS item codes)
  relies on permission that is **assumed pending written confirmation** from the Department
  of Health, Disability and Ageing. When the permission is confirmed in writing, update
  `synthetichealthdata/refdata/permissions.toml`; if it is refused, remove the grant and
  regenerate.
- **LOINC.** The data uses LOINC codes only, never LOINC's names or descriptions; this project
  does not distribute LOINC content until its licence is clarified.
- **Identifiers.** IHI, Medicare and provider numbers are valid in form, with correct check
  digits, but no range is reserved for synthetic data, so a number could belong to a real
  person. Keep the SYNTHETIC markers with the data, and never present it as real.
- **Real hospitals.** Patient suburbs and postcodes come from the declared hospitals list.
  Practice, laboratory, clinic and clinician names are invented.
- **Names of people.** A given name and a surname are drawn separately from published counts
  of names (South Australian baby names, CC BY 4.0; surnames of the United States 2010 census,
  public domain; both credited in `notices`), so a name that is also a real person's is so by
  chance. A cohort drawn before 2026-12-01 took its names from a list that probably held the
  names of real people (see [docs/cohort.md](../../cohort.md), Names): draw it again before
  you share it.

---

## 9. Troubleshooting

| Symptom | Cause and fix |
|---|---|
| `uv: command not found` | Install uv: see its documentation. |
| `shd-refdata: the terms of … have not been accepted` | Read them with `uv run shd-refdata show SOURCE`, then accept with `uv run shd-refdata accept SOURCE`. |
| `shd-refdata: … inside the git repository` | The download folder must be outside any repository. Unset `SHD_REFDATA_HOME`, or point it elsewhere. |
| `… downloads with your own credentials … set NCTS_CLIENT_ID and NCTS_CLIENT_SECRET` | NCTS sources need credentials from your own NCTS account. |
| `ModuleNotFoundError: openpyxl` when calibrating | Run `uv sync --extra calibrate` first. |
| `Connection refused` with `--narrate` | The model server is not running at `--narrate-url`. Start it, or pass the right URL. |
| ReportTriage worker treats the feed as real | You left out `--synthetic`. Clear that database before reloading. |
| The same cohort loaded twice shows nothing new | Expected: the worker never stores a message twice. Use a different `--seed` for new data. |
