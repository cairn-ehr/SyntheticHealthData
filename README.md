# SyntheticHealthData

[![CI](https://github.com/cairn-ehr/SyntheticHealthData/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/cairn-ehr/SyntheticHealthData/actions/workflows/ci.yml)

Synthetic Australian general-practice data for demonstrating and testing clinical software,
in particular [ReportTriage](https://github.com/cairn-ehr/ReportTriage).

A cohort is a set of patients, adults and children. Each adult has chronic conditions,
medicines, several years of pathology results, and the documents a GP receives or writes:
imaging reports, specialist letters, discharge summaries and progress notes. Each child has
a household, nearly always with a parent, immunisations since birth, the GP's notes for
their illnesses and long-term conditions, the reports of the few tests those visits send,
and the letters and discharge summaries of the clinics, emergency departments and wards that
see them; a child given doses at the practice during the history also has the practice
nurse's notes and the measurements taken at those visits. The cohort is written as HL7 v2.4 messages in the HL7 Australia
profile, as JSON Lines, and as one SQLite file.

> **Everything produced here is synthetic.** It describes no real person, and it is not for
> clinical use. Identifiers (IHI, Medicare and provider numbers) are valid in form, so a
> number could by chance belong to a real person: keep the synthetic markers with the data,
> and never mix it with real patient data.

## Quick start

You need **git** and **[uv](https://docs.astral.sh/uv/)**. uv fetches Python 3.11 or later
if you do not have it.

```bash
git clone https://github.com/cairn-ehr/SyntheticHealthData
```

```bash
cd SyntheticHealthData
```

```bash
uv sync
```

```bash
uv run python -m synthetichealthdata.cohort out/cohort1 --patients 300 --seed 1
```

That takes a few seconds and writes about 1,000 laboratory and imaging messages and 1,040
documents to `out/cohort1`. Nothing needs to be downloaded first: the calibrations are
committed in the repository. `out/` is git-ignored.

The [runbook](docs/user/manual/runbook.md) covers every option, what each file contains, and
how to put a cohort through ReportTriage.

## What a cohort contains

| File | Contents |
|---|---|
| `feed.hl7` | Every pathology collection, imaging report, histology report and urine culture as an HL7 v2.4 ORU^R01 message, oldest first, as a laboratory would send them. |
| `letters.hl7` | With `--letters-hl7`: specialist letters and discharge summaries, adults' and children's, as REF^I12 messages. |
| `context.jsonl` | One line per patient: identifiers, conditions (with ICD-11 entity codes), medicines past and present (with drugref moieties, PBS item codes, strength and directions), allergies, visits, observations, the reason for each collection, and a child's immunisations. |
| `documents.jsonl`, `documents/` | Each note (the GP's, or the practice nurse's at a child's immunisation), letter, discharge summary, imaging report and narrative pathology report, with a facts sidecar that states as data what the document says. |
| `manifest.json` | Seed and parameters, counts, the source of each parameter, licence notices and cautions. |
| `cohort.sqlite` | All of the above in one SQLite file, with views for common questions. |

What is modelled:

- **Conditions:** sixteen of the chronic problems Australian GPs manage most often:
  hypertension, type 2 diabetes, dyslipidaemia, chronic kidney disease (G3a to G5,
  including dialysis; with `--remote` also G1 and G2 with albuminuria), atrial
  fibrillation, heart failure, ischaemic heart disease, asthma, COPD, osteoarthritis,
  chronic low back pain, depression, anxiety, reflux, hypothyroidism and osteoporosis,
  each with the medicines it is treated with in 2025. In about one adult in a hundred, type
  2 diabetes is found during the history, at AIHW's incidence: the results that lead to it,
  the GP's diagnosis note, what is started, and for some a remission. In some, chronic
  kidney disease or atrial fibrillation is found during it, with the GP's notes, tests and
  treatment.
- **Pathology:** EUC, FBC, LFT, lipids, HbA1c (in % and mmol/mol), urine albumin/creatinine
  ratio, INR and a coagulation profile, and now and then thyroid function, iron studies,
  vitamin D, vitamin B12, CRP and PSA, with LOINC codes, UCUM units, reference ranges and
  flags.
- **Documents:** GP chronic condition reviews, renal ultrasounds, echocardiograms, chest
  and knee X-rays, CT of the lumbar spine, skin histology, urine cultures, cardiology,
  nephrology and endocrinology letters, and discharge summaries.
- **The record:** medicines with strength and directions, medicines that were stopped or
  replaced and why, an allergy and adverse reaction list, visits to the GP, blood pressure
  that follows the medicines taken, and for a few patients a death during the history.
- **Children:** about a fifth of patients, as among the people who saw a GP in 2025, nearly
  all in a household with a parent who is also a patient. Each has every immunisation since
  birth under the National Immunisation Program schedule of the day. A child given doses at
  the practice during the history (about a third, nearly all under 5) has the practice
  nurse's visits and notes, with growth along the WHO and CDC charts measured at them.
  Children bring acute illnesses to the GP at the rate of their age, each with a note, a
  short course where one is given, and a review the note may ask for. A few visits send a
  test (a urine culture, an X-ray of an ankle or wrist, rarely a chest X-ray or a blood
  count): its report is in the feed with the reference interval of the child's age, the
  notes follow the result, and a result that changes nothing is seldom told, and then by
  telephone. Some have asthma (severe in a fifth), eczema, a food allergy, allergic
  rhinitis, ADHD, anxiety or depression in their teens, or type 1 diabetes, with their
  medicines, allergy list and the GP's visits for them; asthma brings flares, and a child
  with severe asthma or type 1 diabetes is offered influenza vaccine every season.
- **Children's letters and summaries:** the fracture clinic's letters after a fracture the GP
  referred; the paediatrician's letters for a child with ADHD, which change the medicine and
  which the GP files with a note; the emergency department's summary of a child sent home, and
  the ward's of a child admitted, whether the child went straight there, was sent by the GP,
  or went on the GP's advice; and for type 1 diabetes, the admission at diagnosis with its
  discharge summary, then the diabetes team's letter after each clinic visit and the
  laboratory reports copied to the GP.
- **Who and where:** age and sex as in the people who saw a GP in 2025, practices with
  several GPs and their nurses placed by population, Aboriginal and Torres Strait Islander
  status, concession cards, gender, the name a person goes by, next of kin, and a few twins
  and same-name relatives.
- **Identity noise, on request** (`--identity-noise 1`): every sender's own registration of
  a patient in its messages (the laboratory's, the imaging practice's, the clinic's, the
  hospital's), people registered twice, missing identifiers, names in the wrong order,
  people with only one name, dates of birth known only to the year. The record says what
  differs from the truth.
- **A remote practice, on request** (`--remote`): the one clinic of a remote Aboriginal and
  Torres Strait Islander community, with its residents' status, origin and ages, and a remote
  community's rates of diabetes, high blood pressure, kidney disease and back pain.
- **More of a rare disease, on request** (`--glomerular-disease N`): IgA nephropathy and
  ANCA-associated vasculitis found in an adult come at their published rates, a patient with either
  in one cohort of 3,000 in six; this multiplies them.
- **Hard cases for triage:** recently started medicines, actionable imaging findings buried
  in the body of a report, alarming-sounding decoys, a melanoma where a benign lesion was
  expected, a urine culture growing a multi-resistant organism, and requests to the GP
  buried in a discharge summary's clinical course.

## How it works

- **Structured first, then rendered.** Each patient has one record, and every report is
  rendered from it. Reports cannot disagree with each other, or with the patient's
  conditions and medicines.
- **Calibrated to Australian data.** Prevalence comes from the ABS National Health Survey
  2022 and National Health Measures Survey 2022–24. Drug choice, strengths and PBS item
  codes come from PBS Date of Supply data. Treatment shares are estimates for calendar year
  2025. Every parameter's source is beside it in `cohort.toml`, `children.toml`,
  `immunisation.toml`, `acute.toml`, `child_conditions.toml` and `remote.toml`, and in
  [docs/cohort.md](docs/cohort.md), which also says which values are judgements.
- **Repeatable.** The same seed always gives the same cohort. A content digest in the
  manifest lets you check that two cohorts are the same.
- **No model writes facts.** A local model (oMLX, ollama or any OpenAI-compatible server)
  can reword the documents (`--narrate`). A rewrite that changes a number or a name, drops a
  medicine, a problem or a finding, or parts a dose in a nurse's note from its brand, number,
  batch or site, is rejected and the template text kept. Codes never pass through the model.
- **No priority bands.** The expected band for a report is a clinician's judgement, written
  independently of the generator.
- **Marked synthetic.** Every HL7 message is marked three ways, and `cohort.sqlite` carries
  a marker that a reader can check before accepting the file.

How the data is generated, what each part rests on (sources, derived figures, judgements)
and every decision the maintainer has made are explained for users and reviewers in the
[generation guide](docs/user/generation/README.md). The full technical reference, with its
known gaps, is [docs/cohort.md](docs/cohort.md).

## Licensed reference data

Most Australian reference data cannot be redistributed with this project: the PBS Schedule,
SNOMED CT-AU and AMT, RCPA SPIA and the full LOINC release. The `shd-refdata` tool shows you
the licensor's own terms, records your acceptance, and downloads the data to a per-user
folder outside the repository. A generator then refuses to publish anything the terms do
not allow.

```bash
uv run shd-refdata list
```

See [docs/refdata.md](docs/refdata.md). The cohort generator needs none of this to run.

## Repository layout

| Path | Contents |
|---|---|
| `synthetichealthdata/cohort/` | The cohort generator: simulation, physiology, HL7, documents, SQLite export, calibration. The [developer guide](docs/developer/README.md) maps its modules. |
| `synthetichealthdata/data/` | The clinical parameters, as TOML, for review and editing: `cohort.toml` (and the generated `cohort_calibration.toml`) for adults; for children `children.toml`, the immunisation schedule `immunisation.toml`, `acute.toml`, `child_conditions.toml`, `child_letters.toml`, `ed.toml`, `ward.toml` and `diabetes.toml`; `imaging_findings.toml` for the findings planted in reports; and the growth charts, the suburbs and the name lists, as CSV. |
| `synthetichealthdata/refdata/` | `shd-refdata`: licence-gated reference data downloaders. |
| `tests/` | The test suite. |
| `docs/` | The [runbook](docs/user/manual/runbook.md), the [generation guide](docs/user/generation/README.md), the [cohort reference](docs/cohort.md), the [reference data guide](docs/refdata.md), and for developers the [developer guide](docs/developer/README.md), [HANDOVER](docs/HANDOVER.md), the [ROADMAP](docs/ROADMAP.md), and the designs and plans of each part in `docs/superpowers/`. |
| `research_notes/Open issues, November 2026/`, `research_notes/Children, November 2026/` | The research behind the parameters added in November 2026, for adults and for children, with how each figure was read. |
| `reports/`, `research_notes/` | The research behind the design: Australian sources, their licences, and generation methods. |
| `seed_data/` | The ICPC-2, specialty and hospital lists that the calibration and `synthetichealthdata.medical` read, from the repository root. A cohort needs none of it: the names it draws from are in `synthetichealthdata/data/` (`given_names.csv`, `surnames.csv`), built by `cohort/namelist.py` from published counts of names. |

## Development

The [developer guide](docs/developer/README.md) covers the project's rules, the map of the
code, random streams, how a new part is added, and which documents each change updates.
[HANDOVER](docs/HANDOVER.md) says where the work stands and what comes next.

```bash
uv sync
```

```bash
uv run pytest -q
```

```bash
uv run ruff check
```

```bash
uv run ruff format --check
```

```bash
uv run mypy
```

Tests never touch the network. The checks against the real upstream servers are marked
`network` and run only on request (`uv run pytest -m network`).

After changing a clinical parameter, run the tests: they check, for example, that simulated
prevalence still matches the calibration.

### Continuous integration

[`.github/workflows/ci.yml`](.github/workflows/ci.yml) runs on every pull request and on
every push to `main`. It has three checks:

| Check | What it runs |
|---|---|
| `Lint and type-check` | `ruff check`, `ruff format --check` and `mypy` (strict) |
| `Tests (Python 3.11)` | `pytest` on the oldest supported Python |
| `Tests (Python 3.13)` | `pytest` on a current Python |

Dependencies are installed with `uv sync --locked`, so a `pyproject.toml` that no longer
matches `uv.lock` fails the build. Run `uv lock` and commit the result.

### Branch rules

`main` is meant to be protected by the ruleset in
[`.github/rulesets/protect-main.json`](.github/rulesets/protect-main.json):

- changes reach `main` only through a pull request;
- the three CI checks must pass before merging;
- `main` cannot be force-pushed or deleted.

No approving review is required, so a sole maintainer can merge their own pull request once
the checks are green.

The file is a record of the rules, and GitHub does not read it. To apply or update them,
import it under **Settings → Rules → Rulesets → New ruleset → Import a ruleset**. If a CI
check is renamed, change its name in the ruleset as well, or pull requests will wait for a
check that never reports.

## Licence

The code is licensed under the [GNU Affero General Public License](LICENSE), version 3 or
later.

Generated data carries its own notices: ABS data and South Australia's baby names under
CC BY 4.0, the United States census's surnames, ICD-11 codes and the child growth standards
from the WHO, the CDC growth charts, and LOINC codes. Each cohort's `manifest.json` lists
them, with any cautions. The WHO growth standard tables are distributed with this
repository by the maintainer's decision (see [docs/cohort.md](docs/cohort.md), Children).
Read [section 8 of the
runbook](docs/user/manual/runbook.md#8-licences-and-sharing-a-data-set) before giving a
data set to anyone outside the project.
