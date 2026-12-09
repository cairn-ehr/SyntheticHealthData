# Diabetes care (children's pull request 4e) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A child with type 1 diabetes is under a hospital clinic (0.79) or a private specialist (0.21). One
course per child holds the visits, an HbA1c at each and the complications screen (abnormal results included). The
GP receives the clinic's letters, the laboratory reports copied to them, and a thyroxine start filed with a note.

**Architecture:** A step in `children.py` where `hba1c_episodes` is called today, on a stream of its own
(`"diabetes"`). `diabetes_course.py` draws the course: pure, every draw to the 18th birthday in a fixed order, then
cut at the as-of date. `diabetes_reports.py` turns its laboratory collections into `Episode`s.
`diabetes_letters.py` writes the letters and the thyroxine filing note, and merges them into the record with
`ed_summaries.merged`. `hl7.py` delivers a copied report to the GP's practice and names the GP in OBR-28. No
database format change.

**Tech Stack:** Python 3.11+, tomllib, pytest, uv.

**Spec:** `docs/superpowers/specs/2026-12-09-diabetes-care-letters-design.md`; research
`research_notes/Children, November 2026/diabetes_care_routes.md` ("routes notes") and, from Task 1,
`diabetes_screening.md` ("screening notes").

## Global Constraints

- Gates before every commit: `uv run ruff check && uv run ruff format --check && uv run mypy && uv run pytest -q`.
- Every value in the new `synthetichealthdata/data/diabetes.toml` cites its notes' section and source, or is
  marked `judgement` or `knob`; never tune one to pass a test. `[conditions.type_1_diabetes]`,
  `[treatment.type_1_diabetes]` and `[hba1c]` of `child_conditions.toml` are unchanged, but for `[hba1c]`'s
  `to_gp` comment (it now means "measured by a laboratory and copied to the GP" on the hospital route).
- The maintainer's rulings of 2026-12-09 (spec, status line): screen in the letters, abnormal results included,
  hospital and private routes only, national shares, adult intervals where a child's are not found.
- New code in new modules. `condition_visits.py` is not touched. `hl7.py` (398) and `analytes.py` (396) stay
  under 500. `children.py` grows by a few lines.
- An adults-only cohort is byte-identical to `main`. A child without type 1 diabetes keeps every file but the
  clinician numbering in `cohort.sqlite`.
- No `FORMAT` change in `cohort/database.py`: a copy is told apart by its requester's practice.
- Wording is illustrative, for test data, chosen by the day (no draw), as in `adhd_letters.py`.
- Stage files by name; `out/` is never committed.

## Calls made in this plan (beyond the spec)

- Parameters in a new `data/diabetes.toml`, loaded by `childdata.diabetes()`. Thyroxine joins
  `[medicines]` of `child_conditions.toml` (as `levothyroxine`), so `condition_notes._medicine` builds its
  entry.
- The letter is dated the visit day, as 4b's are. Only a thyroxine start is filed, `filed_days` later, with a
  note `-DMF-n` at `adhd_letters.FILED_EARLY`.
- A laboratory collection is a few days before the visit (`collected_days_before`, a judgement) at the
  practice's community laboratory (`record.laboratory`). That applies to every private visit, and to the
  hospital's `to_gp` share. Its Episode id is `{patient}-H{visit.n:03d}`.
- After a positive coeliac serology no later coeliac screen is drawn: the child is with gastroenterology.
- The GP's type 1 diabetes notes (`[notes.type_1_diabetes]`) are reworded to fit either route ("the diabetes
  team"), because they are written before the route is known and `condition_visits.py` stays as it is.
- No visit on or after the 18th birthday.

## Review Focus

- Moving `--as-of` changes only how many visits, reports and letters there are: the same earlier documents
  with the same values. (This is the lesson of #87.) Test in Task 3.
- A diagnosis before the history's start: no document before the start, and a thyroxine started before it is
  on the list from the start with no filing note. Test in Task 5.
- A diagnosis days before `--as-of`: no visit and no document, and no error. Test in Task 3.
- A letter and a report of one measurement agree as printed: the letter's HbA1c and screen values are rounded
  to the analyte's `decimals`, the same rounding the report uses. Test in Task 5.
- A copied report in the strict profile still parses as one ORU^R01 with OBR-28 in the right place. A report
  requested by the GP is byte-identical to `main`. Test in Task 4.

---

### Task 1: Research the screen's rates, intervals and thyroxine

**Files:**
- Create: `research_notes/Children, November 2026/diabetes_screening.md`

No code. In the house table style of `paediatric_reports.md` section 3 (Finding | Where, when | Source | Read
as | Use for the cohort | Confidence), each figure marked as read in full, abstract, or search summary, and
"Not found" or "Suggested, judgement" where so:

- [ ] **Step 1:** Coeliac autoimmunity in Australian (else international) children with type 1 diabetes: the
  share positive at diagnosis, and the incidence after (per year, or cumulative by years since diagnosis).
  tTG-IgA values when positive and when negative. The share with IgA deficiency is optional.
- [ ] **Step 2:** Hypothyroidism (treated) in children with type 1 diabetes: the share at diagnosis and the
  incidence after. TSH and free T4 when found. The starting dose of levothyroxine for a child (mg/kg or a
  fixed dose by age; Australian Medicines Handbook Children's Dosing Companion, or RCH). Its PBS item, form
  and strength, read on pbs.gov.au with the date.
- [ ] **Step 3:** A raised urine albumin/creatinine ratio in adolescents with type 1 diabetes (ADDN, or
  AdDIT), by sex. The ISPAD threshold for children. A raised LDL (above 2.6 mmol/L, ISPAD 2022) in children
  with type 1 diabetes (ADDN if found). The distribution of each (mean, SD) for drawing values.
- [ ] **Step 4:** Children's reference intervals by age for TSH, free T4, total cholesterol, HDL, LDL,
  triglycerides, the albumin/creatinine ratio, tTG-IgA and total IgA. Use the sources chosen on 2026-12-06
  (AHRIP, NSW Health Pathology, SA Pathology PUB-0816 v5, RCPA), and a laboratory's printed tTG-IgA cut-off.
  Where none is found, write "adult interval" (the maintainer, 2026-12-09).
- [ ] **Step 5:** The distributions to draw a healthy child's TSH, free T4, lipids and albumin/creatinine
  ratio, where `child_results.healthy` does not already cover them.
- [ ] **Step 6: Commit** `git add "research_notes/Children, November 2026/diabetes_screening.md"`, with the
  message "Diabetes care (4e): research on the screen's rates, intervals and thyroxine".

### Task 2: Parameters, thyroxine and the screen's analytes

**Files:**
- Create: `synthetichealthdata/data/diabetes.toml`
- Modify: `synthetichealthdata/cohort/childdata.py` (one loader), `synthetichealthdata/data/child_conditions.toml`
  (`[medicines.levothyroxine]`, `[notes.type_1_diabetes]` wording, the `to_gp` comment)
- Modify: `synthetichealthdata/cohort/analytes.py` (`by_age` for tsh, ft4, cholesterol, triglycerides, hdl, ldl,
  uacr; new `ttg_iga`, `iga`; panel `COELIAC`), `synthetichealthdata/cohort/hl7_codes.py` (LOINC and display of
  the two new analytes and the panel, as the others)
- Test: `tests/test_diabetes_parameters.py` (new)

**Interfaces:**
- Produces: `childdata.diabetes() -> dict[str, Any]`. `diabetes.toml` tables:
  - `[routes]`: `hospital = 0.79`, `private = 0.21`;
  - `[visits]`: `per_year = 3.4`, `spread` (days), `first_visit_days = [low, high]`, `collected_days_before = [low, high]`;
  - `[screen]`: at diagnosis `share = 0.9`; `thyroid_years = 2`; `coeliac_years = [2, 5]`; `lipids_from = 11`,
    `lipids_years = 3`; `acr_from = 11`, `acr_after_years = [2, 5]`, eyes the same start, `eyes_years = 2`;
  - `[abnormal]`: the rates and value distributions of Task 1;
  - `[thyroxine]`: `filed_days`, the dose rule;
  - `[letters]`: `hospital` and `private` letterheads, `signed` by kind, the wording variants.
- Produces: `analytes.ANALYTES["ttg_iga"]`, `["iga"]`, `PANELS["COELIAC"] = ("Coeliac serology", "CH", ("ttg_iga", "iga"))`.

- [ ] **Step 1: Write the failing tests**
  - `test_routes_sum_to_one`: `sum(diabetes()["routes"].values()) == pytest.approx(1)`.
  - `test_every_value_is_cited_or_marked`: every `key = value` line of `diabetes.toml` sits under a comment
    block that names a source (a notes section, a DOI or a URL) or the word `judgement` or `knob`. No helper
    exists for this yet: write it in the test file.
  - `test_child_intervals_by_age`: at each of Task 1's bands, `ANALYTES[k].interval(sex, age)` equals the
    notes' value. Where the notes say "adult interval", it equals the adult one at age 10.
  - `test_coeliac_panel`: `PANELS["COELIAC"]` and both analytes have LOINC codes in `hl7_codes`.
  - `test_levothyroxine_entry`: `_medicine("levothyroxine", day, True, conditions())` has the PBS item and form
    of the notes.
  - `test_diabetes_notes_name_no_hospital`: no variant of `[notes.type_1_diabetes]` contains "hospital's".
- [ ] **Step 2:** Run `uv run pytest tests/test_diabetes_parameters.py -q`. Expected: FAIL (no `diabetes`).
- [ ] **Step 3:** Write the toml, the loader, the analytes and the codes from the screening notes.
- [ ] **Step 4:** Run the file, then the full gates. Expected: PASS. An adults-only cohort is unchanged: the
  adult intervals are untouched (check with `tests/test_analytes*`).
- [ ] **Step 5: Commit** "Diabetes care (4e): diabetes.toml, the screen's intervals by age, thyroxine".

### Task 3: The course

**Files:**
- Create: `synthetichealthdata/cohort/diabetes_course.py`
- Test: `tests/test_diabetes_course.py` (new)

**Interfaces:**
- Consumes: `childdata.diabetes()`, `child_conditions.toml`'s `[hba1c]`, `growth.measure`,
  `workdays.working_day`, `child_letters.clinic_day`, `child_monitoring.ngsp`.
- Produces:

```python
@dataclass(frozen=True)
class Screen:
    test: str                     # "tft", "coeliac", "lipids", "acr", "eyes"
    values: dict[str, float]      # analyte key -> value; {} for eyes
    abnormal: bool
    repeat: bool                  # a repeat of the last visit's raised acr or ldl

@dataclass(frozen=True)
class DiabetesVisit:
    n: int                        # from 1, in order of day
    day: date
    hba1c: float                  # IFCC mmol/mol
    collected: datetime | None    # the laboratory collection, None at the point of care
    screen: tuple[Screen, ...]    # what was due at this visit
    weight: float
    height: float
    next_day: date | None
    starts_thyroxine: bool
    hour: int
    minute: int                   # when the letter is written

@dataclass(frozen=True)
class DiabetesCourse:
    route: str                    # "hospital" or "private"
    clinic: str                   # the letterhead's organisation
    team: Clinician
    specialty: str                # "Paediatric Endocrinology" or "Paediatrics"
    at_diagnosis: tuple[Screen, ...]
    hypothyroid_from: date | None
    coeliac_from: date | None
    visits: tuple[DiabetesVisit, ...]

def diabetes_course(rng: random.Random, person: Person, growth: Growth, diagnosed: date, as_of: date,
                    childrens: bool, state: str, cfg: dict[str, Any], hba1c: dict[str, Any],
                    growth_cfg: dict[str, Any], zone: ZoneInfo) -> DiabetesCourse
```

`childrens` is `ed_visits.childrens_hospital(stream(seed, "child", index, "ed"), childdata.ed())`, the same
answer the department and ward use. A hospital route at a children's hospital writes as "Paediatric
Endocrinology", at a general hospital as "Paediatrics". A private route writes as its rooms (the split is a
judgement in the toml).

The order of draws is fixed: route first, then the team, the child's own HbA1c offset, the thyroid and coeliac
onsets, then every visit to the 18th birthday. Only then are the visits on or after `as_of` dropped. Do not stop
drawing at `as_of`.

- [ ] **Step 1: Write the failing tests**
  - `test_route_shares`: over 4,000 courses, the hospital share is within 3 standard errors of 0.79.
  - `test_visits_per_year`: the mean count a year from diagnosis is within a tolerance of 3.4 that comes from
    the sample size. The first visit is within `first_visit_days`. Days strictly increase, are working days,
    and none is on or after the 18th birthday.
  - `test_same_rng_same_course`, and `test_as_of_moves_only_the_end`: as-of A < B gives `course_A.visits`
    equal to the prefix of `course_B.visits` before A, with the same route, team and onsets.
  - `test_diagnosed_just_before_as_of`: no visits; no error.
  - `test_screen_schedule`: TFT at least every 2 years from diagnosis. Lipids never before 11. ACR and eyes
    never before 11 or before `acr_after_years[0]` of duration. ACR yearly once started.
  - `test_collection_by_route`: private, every visit has `collected`; hospital, the share with `collected` is
    within a tolerance of `[hba1c].to_gp`. `collected` falls `collected_days_before` before the day.
  - `test_abnormal_states_persist`: every TFT on or after `hypothyroid_from` and before the thyroxine start is
    abnormal. Exactly one visit `starts_thyroxine`, the first with an abnormal TFT. After it the TSH is in
    the interval. No coeliac screen follows the first positive one.
  - `test_raised_acr_or_ldl_repeats`: a raised ACR or LDL at a visit puts that test, with `repeat` True, in
    the next visit's screen.
- [ ] **Step 2:** Run the file. Expected: FAIL (no module).
- [ ] **Step 3:** Implement the dataclasses and `diabetes_course`. Weight and height come from
  `growth.measure` at the visit's age in months. The HbA1c comes from `[hba1c]`'s model (the mean by age +
  the child's own offset + within-visit noise, not below the floor), moved here from `hba1c_episodes`.
- [ ] **Step 4:** Run the file and the gates. Expected: PASS.
- [ ] **Step 5: Commit** "Diabetes care (4e): the course: route, visits, HbA1c and the screen".

### Task 4: The laboratory reports, and a copy delivered to the GP

**Files:**
- Create: `synthetichealthdata/cohort/diabetes_reports.py`
- Modify: `synthetichealthdata/cohort/hl7.py:251-300` (`encode_episode`)
- Modify: `synthetichealthdata/cohort/child_monitoring.py` (remove `hba1c_episodes`, keep `ngsp` and
  `REASON`; the module docstring says where the reports are now), `tests/test_child_monitoring.py` (keep
  `ngsp`'s tests; move the rest to the new tests)
- Test: `tests/test_diabetes_reports.py` (new)

**Interfaces:**
- Consumes: `DiabetesCourse`, `child_results.result` and `panel`.
- Produces: `diabetes_episodes(course: DiabetesCourse, person: Person, start: date, as_of: date, zone: ZoneInfo) -> tuple[Episode, ...]`.
  One Episode per visit with `collected`, whose collection is on or after `start` and whose `issued` is before
  `as_of`. Its panels are `HBA1C`, then the screen's `TFT`, `LIPIDS`, `ACR`, `COELIAC` where due (ACR's
  specimen "Urine"). `requested_by=course.team`, `reasons=(REASON,)`, id `{person.id}-H{n:03d}`.

- [ ] **Step 1: Write the failing tests**
  - `test_one_series`: each Episode's HbA1c (IFCC) equals its visit's `hba1c`, and its collection is that
    visit's `collected`.
  - `test_interval_of_age`: a TSH report at 9 carries the 9-year interval of Task 2.
  - `test_copy_to_the_gp`: `encode_episode` of a report whose requester is not of the GP's practice has MSH-6
    as the GP's practice and OBR-28 naming `record.gp`. Strict profile: it parses with the existing HL7
    parser test helper.
  - `test_gp_request_unchanged`: for an Episode with `requested_by=None`, `encode_episode` output equals the
    output before this task (a stored fixture string, or compare against `main` by hand once and freeze it).
- [ ] **Step 2:** Run. Expected: FAIL.
- [ ] **Step 3:** Implement `diabetes_episodes`. In `encode_episode`, the receiver is `record.gp.practice`.
  When `episode.requested_by` is set and `episode.requested_by.practice != record.gp.practice`, append
  OBR-26 and OBR-27 empty and OBR-28 `_clinician(record.gp)`. Nothing changes otherwise.
- [ ] **Step 4:** Run the file and the gates. Expected: PASS; `hl7.py` under 500.
- [ ] **Step 5: Commit** "Diabetes care (4e): the course's laboratory reports, copied to the GP".

### Task 5: The letters, the thyroxine filing note, and the record

**Files:**
- Create: `synthetichealthdata/cohort/diabetes_letters.py`
- Modify: `synthetichealthdata/cohort/children.py:329-342` (replace the `hba1c_episodes` call)
- Test: `tests/test_diabetes_letters.py` (new)

**Interfaces:**
- Consumes: `DiabetesCourse`, `diabetes_episodes`, `condition_notes._medicine`, `ed_summaries.merged`,
  `adhd_letters.FILED_EARLY`, `rendering._day` and `patient_named`.
- Produces:
  - `diabetes_letter(record: PatientRecord, course: DiabetesCourse, visit: DiabetesVisit, zone: ZoneInfo, cfg: dict[str, Any]) -> Document`.
    Id `{patient}-DM-{n}`, kind `specialist_letter`, title "Diabetes clinic letter", specialty
    `course.specialty`, recipient `record.gp`. Facts: `visit` (n), `route`, `hba1c_ifcc`, `hba1c_ngsp`,
    `measured` ("point of care" or the Episode id), `screen` (a list of {test, values, abnormal, repeat}),
    `at_diagnosis` (first letter only), `eyes`, `weight_kg`, `height_cm`, `thyroxine` (the entry's line or
    None), `next_visit`.
  - `filing_note(letter: Document, entry: MedicationEntry, author: Clinician, filed: date, zone: ZoneInfo) -> Document`,
    id `{patient}-DMF-{n}`, as `ed_summaries.filing_note`.
  - `diabetes_record(rng: random.Random, record: PatientRecord, course: DiabetesCourse, start: date, as_of: date, zone: ZoneInfo, cfg: dict[str, Any], conditions: dict[str, Any], coded: bool) -> PatientRecord`.
    It adds the Episodes, the letters (visit before `as_of`, on or after `start`), the thyroxine entry (started
    on the filing day; one started before `start` appears with no note) and its filing note, through
    `merged`. `rng` draws only the GP who files (`usual_gp`, as 4b does).

- [ ] **Step 1: Write the failing tests**
  - `test_letter_states_its_visit`: the text contains the HbA1c as printed (IFCC to 0 decimals, NGSP to 1) and
    every screen value rounded to its analyte's `decimals`. Facts equal the visit. A screen result reported by
    a laboratory has the same printed value in the letter.
  - `test_first_letter_states_the_screen_at_diagnosis`, and that no later letter does.
  - `test_abnormal_wording`: hypothyroidism says thyroxine is started. A positive coeliac result says
    "referred for gastroscopy". A raised ACR or LDL says it will be repeated. No letter starts an ACE
    inhibitor or a statin.
  - `test_thyroxine_filed`: one `levothyroxine` entry, started on the filing day, and one `-DMF-` note that
    names the letter. Before `start`: the entry, with no note.
  - `test_nothing_before_start_or_after_as_of`: no Episode, letter or note outside [start, as_of).
  - `test_child_without_diabetes_unchanged`: `draw_child` for a child without type 1 diabetes gives the same
    record as before the task (freeze one by seed).
- [ ] **Step 2:** Run. Expected: FAIL.
- [ ] **Step 3:** Implement. In `children.py`, the course is drawn from `stream(spec.seed, "child", index, "diabetes")`,
  and `diabetes_record` gets `stream(spec.seed, "child", index, "diabetes", "filing")`. The `"hba1c"` stream is
  no longer used.
- [ ] **Step 4:** Run the file and the gates. Expected: PASS. Then `uv run python -m synthetichealthdata.cohort out/4e --patients 300
  --seed 3 --child-share 0`: byte-identical to `main`, file by file.
- [ ] **Step 5: Commit** "Diabetes care (4e): the clinic's letters, the thyroxine filing note, into the record".

### Task 6: Examples, ReportTriage, and the documents

**Files:**
- Create: `out/review/diabetes_care_examples.py` (not committed; `out/` never is)
- Modify: `docs/cohort.md` ("Children", "What it does not do yet"), `docs/user/generation/` (children chapter,
  ch. 9 sources, ch. 10 register: the rulings of 2026-12-09), `docs/ROADMAP.md`, `docs/HANDOVER.md`, the spec's
  "As built" section

- [ ] **Step 1:** Write the examples script on the pattern of `out/review/ward_summaries_examples.py`. Run it
  over 20,000 patients or more and write `out/review/diabetes_care_examples.md`. It should show:
  - a table of routes, hospital kinds, visits a year, HbA1c by age, laboratory share, screens due, and
    abnormal counts;
  - three full histories (letters, reports, notes): one hospital, one private, one with thyroxine.
- [ ] **Step 2:** Run ReportTriage's check (the `finalcheck` skill's steps) on a cohort holding children with
  type 1 diabetes on both routes. Record what it reads and rejects in `cohort.md`, "Checked against
  ReportTriage".
- [ ] **Step 3:** Update the documents, then run the gates.
- [ ] **Step 4: Commit** "Diabetes care (4e): the documents say what 4e built and what the maintainer owes".
