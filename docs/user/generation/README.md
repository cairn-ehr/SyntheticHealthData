# How the synthetic data is generated

This guide explains how SyntheticHealthData makes a synthetic Australian general-practice
cohort and what each part of it rests on: the published sources, the figures derived from them,
the judgements made where no figure exists, and the decisions the maintainer has made along the
way. It is written for people who use the data or review it, clinicians among them, not only for
developers.

> **Everything the generator produces is synthetic.** It describes no real person and is not for
> clinical use. The clinical wording in its documents is conservative and illustrative: it is
> test data, not guidance.

## Who should read what

| If you want to know… | Read |
|---|---|
| The ideas the generator is built on, and the order in which a patient is put together | [1. Principles and pipeline](01-principles-and-pipeline.md) |
| Who the patients are: age, sex, practices, GPs, where they live, names, households | [2. Population, practices and people](02-population-and-practices.md) |
| Which chronic conditions adults have, how often, and since when | [3. Adult conditions](03-conditions.md) |
| Which medicines they take, at what strength, and why some were stopped | [4. Medicines, allergies and treatment in 2025](04-medicines.md) |
| How results are produced, which tests are done when, and how they are flagged | [5. Pathology and physiology](05-pathology.md) |
| Which documents are written, and the deliberately hard cases planted in them | [6. Documents, admissions and hard cases](06-documents.md) |
| How children are modelled: households, growth, immunisation, illness, conditions, tests, and the letters and summaries of the clinics, departments and wards that see them | [7. Children](07-children.md) |
| Identity noise, HL7 messaging, coding and how the data says it is synthetic | [8. Identity, messages and coding](08-identity-and-messages.md) |
| Every source the generator rests on, in one place | [9. Sources](09-sources.md) |
| Every decision the maintainer has made, with its date | [10. Rulings and open decisions](10-rulings.md) |
| What the generator does not do yet, and where it is known to differ from reality | [11. Limitations](11-limitations.md) |

To run the generator, see the [runbook](../manual/runbook.md). For the full technical reference
(every table, column and measured check), see [docs/cohort.md](../../cohort.md). For licensed
reference data, see [docs/refdata.md](../../refdata.md).

## How to read a value

Every clinical parameter the generator uses lives in a TOML file under
[`synthetichealthdata/data/`](../../../synthetichealthdata/data/), with its source or its status
written beside it:

| File | What it holds |
|---|---|
| `cohort.toml` | Adults: population, conditions, treatment, dosing, laboratory, documents, identity |
| `cohort_calibration.toml` | Condition prevalence by sex and age, generated from ABS data by the calibration tool |
| `children.toml` | Children: who they are, households, growth, the practice nurse |
| `immunisation.toml` | The National Immunisation Program schedule as dated eras, 2008 to 2026 |
| `acute.toml` | Children's acute illnesses: rates, presentations, treatment, reviews, the tests they send and what those find |
| `child_conditions.toml` | Children's long-term conditions: onset, remission, medicines, visits |
| `remote.toml` | A remote practice (`--remote`): the 31 communities, their people, the ages of remote residents, and the rates of four diseases |
| `child_letters.toml` | The fracture clinic's schedule and wording; the ADHD paediatrician's visits, plans and wording |
| `ed.toml` | Children's emergency department visits: presentations by age and sex, routes, what the department does |
| `ward.toml` | Children admitted from the department: courses, lengths of stay, the summary |
| `diabetes.toml` | Type 1 diabetes: the clinic route, visits and HbA1c, the complications screen, the admission at diagnosis, the pump |
| `imaging_findings.toml` | The findings planted in imaging and histology reports |

This guide uses the same words as those files, with these meanings:

| Word | Meaning |
|---|---|
| **Cited** | Read from a named publication or data set. The guide says which, and whether it was read in full, as an abstract, or only as a search-result summary. |
| **Derived** | Computed from cited figures by a stated method: for example a 2023 share carried forward to 2025 by the change in PBS supply, or an onset curve fitted so that the share with a condition meets a survey's figure. |
| **Calibrated** | Tuned so that the cohort, as generated, reproduces a cited figure, and held there by a test. |
| **Judgement** | A clinical value chosen by reasoning where no figure was found. Judgements are the maintainer's to confirm, and the guide says which have been. |
| **Knob** | A setting chosen for test data, not a claim about the world: for example how many imaging reports carry a buried finding. |
| **Illustrative** | A plausible starting value that has not been calibrated, such as most effect sizes. |
| **Ruling** | A decision the maintainer has made, recorded with its date and, where there is one, the GitHub issue. Chapter 10 lists them all. |

A value that is none of these is a defect: the project's rule is that every clinical parameter
cites its source or is marked as a judgement or a knob, and that no parameter is changed to make
a test pass.

## Which version this guide describes

This guide was written on 2026-12-04 and has been kept in step with `main` since; this edition
describes `main` on 2026-12-30, at database format 11: adults with a smoking status, adults with
type 2 diabetes, chronic kidney disease or atrial fibrillation found during the history, and
children with their tests, the letters of the fracture clinic, the ADHD paediatrician and the
diabetes team, the summaries of the emergency department and the ward, and the admission at the
diagnosis of type 1 diabetes, with the maintainer's rulings to 2026-12-30. Figures measured on a
generated cohort name the seed and size they were measured on, as in `docs/cohort.md`. Where this
guide and the parameter files disagree, the parameter files are what the generator uses; please
report the difference as an issue.
