# Children's admissions (children's pull request 4d) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A child admitted from the emergency department, for one of nine medical presentations or
a fever at 28 days or under, has the ward's discharge summary to the GP, by four routes (straight
there, sent by the GP, on the GP's advice, the GP's review of a not-settling infant pneumonia), and
a medicine the ward sends home joins the medicine list with a GP filing note.

**Architecture:** A step after `ed_record` in `children.py`, on a stream of its own (`"ward"`):
`ward_stays.py` draws the stays (pure functions over the record, `data/ed.toml` and a new
`data/ward.toml`), `ward_summaries.py` renders the summary, the GP's referral note and the filing
note, and returns the record with them. 4c's summaries are untouched: the admitted rate is the
complement of ed.toml's `home`, and stays avoid 4c's visits. No database format change.

**Tech Stack:** Python 3.11+, tomllib, pytest, uv.

**Spec:** `docs/superpowers/specs/2026-12-08-children-admissions-design.md`; research
`research_notes/Children, November 2026/admissions.md` ("admission notes") and
`emergency_department.md` ("ED notes").

## Global Constraints

- Gates before every commit: `uv run ruff check && uv run ruff format --check && uv run mypy && uv run pytest -q`.
- Every value in `data/ward.toml` cites the admission notes' section and source, or is marked
  `judgement` or `knob`; never tune one to pass a test. ed.toml's values are not changed (the
  maintainer's choice A or B under the spec's "The rate", and #84, are theirs).
- New code in new modules; `ed_visits.py`, `ed_summaries.py`, `acute_visits.py` grow by at most a
  few lines (Task 1's helper). Every module under 500 lines.
- An adults-only cohort is byte-identical to `main`; 4c's summaries and every other draw of a
  child are unchanged, but for a GP course the ward takes over (its stop date) and the new
  documents, encounters and observations.
- No `FORMAT` change in `cohort/database.py`.
- Wording is illustrative, for test data; doses come from the child's weight on the day.
- Stage files by name; `out/` is never committed.

## Review Focus

- A stay that would cross the as-of date: dropped with its route 2 referral visit and note, and
  no course or filing note. Test in Task 3.
- A stay that would cross any practice encounter, a 4c department visit or another stay: never.
  Test in Task 3.
- A child already on the drug the ward sends home: no two entries of one drug overlap. Test in
  Task 5.
- A medicine not given at the child's weight (`prescription` returns None): no course, no filing
  note, the summary says so. Test in Task 5.
- A newborn whose presentation window (days 0-28) is partly before the history start: drawn only
  inside both. Test in Task 3.

---

### Task 1: Readers read `admission`; the hospital is drawn once

**Files:**
- Modify: `synthetichealthdata/cohort/visits.py:175`, `synthetichealthdata/cohort/reports.py:425`
- Modify: `synthetichealthdata/cohort/ed_visits.py:230` (the hospital draw)
- Test: `tests/test_ward_summaries.py` (new)

**Interfaces:**
- Produces: `ed_visits.childrens_hospital(rng: random.Random, cfg: dict[str, Any]) -> bool`
  (`rng.random() < cfg["visit"]["childrens_hospital"]`), called by `draw_ed_visits` in place of
  its inline draw, so 4c's stream is unchanged. A `discharge_summary` whose facts have no
  `admission` (`ward` or `emergency`) passes `visits.py` and `reports.py`.

- [ ] **Step 1: Write the failing tests** `test_hospital_observations_skip_a_ward_summary` and
  `test_no_chest_xray_follows_a_ward_summary`, as `tests/test_ed_summaries.py`'s two reader tests
  (`_with_emergency_summary`) with `facts={"ward": {"presentation": "pneumonia"}}`; and
  `test_childrens_hospital_is_the_first_draw_of_the_ed_stream`: for 50 seeds,
  `childrens_hospital(stream(s, "child", 0, "ed"), cfg)` equals `"Children's" in` the hospital of
  `draw_ed_visits` on a fresh stream of the same seed (a child with visits).
- [ ] **Step 2: Run** `uv run pytest tests/test_ward_summaries.py -q`. Expected: FAIL (`KeyError:
  'admission'`; `ImportError`).
- [ ] **Step 3:** Both readers test `"admission" in d.facts` instead of `"emergency" not in`
  (comment: only an admission's summary has hospital results or a pneumonia admission). Add
  `childrens_hospital` and use it in `draw_ed_visits`.
- [ ] **Step 4: Run** the whole suite. Expected: PASS; 4c's tests unchanged (same draws).
- [ ] **Step 5: Commit** "Readers read a summary's admission; the department's hospital drawn by a helper".

### Task 2: ward.toml, the admission rate and the courses

**Files:**
- Create: `synthetichealthdata/data/ward.toml`
- Modify: `synthetichealthdata/cohort/childdata.py` (add `ward()`, `@cache`, as `ed()`)
- Create: `synthetichealthdata/cohort/ward_stays.py`
- Test: `tests/test_ward_stays.py`

**Interfaces:**
- Consumes: `ed_visits.band_rate`, `_band_average`, `open_share`, `band_of`.
- Produces:

```python
def admission_rate(key: str, years: int, sex: str, ed: dict[str, Any], ward: dict[str, Any],
                   conditions: dict[str, Any]) -> float:
    """Admissions a year for presentation `key` for a child of `years` and `sex` it is open to:
    the all-ends rate (as ed_visits.presentation_rate, before `home`) x (1 - home). `key` is an
    ed.toml presentation in ward.toml's [presentations], or a ward.toml-only one (the newborn's
    fever), whose `weights`, `days` and `home` (0) are its own."""

def draw_course(rng: random.Random, p: dict[str, Any]) -> str:
    """A course key of ward.toml's presentation `p`, by the shares of its [courses]."""

def stay_hours(rng: random.Random, course: dict[str, Any]) -> float:
    """Hours from arrival to discharge, by the course's `stay_hours` rows [[from, to, share]]."""
```

ward.toml (a header as ed.toml's, citing the admission notes):
- `[ward]`: `childrens` "Synthetic Children's Hospital {state}", `general` "Synthetic General
  Hospital {state}" (judgement, as ed.toml), `ward_after_hours` [2, 5] (department to ward,
  judgement), `day_hours` [8, 20] and `morning` 10 (a discharge outside the day hours moves to
  10:00 the next morning, judgement). Route 3 takes ed.toml's `after_advice` x (1 - home) / home
  (spec, "The rate"), so ward.toml has no share of its own for it.
- `[presentations.<key>]` for `bronchiolitis`, `croup`, `asthma`, `pneumonia`,
  `gastroenteritis`, `uti`, `skin_infection`, `febrile_seizure`, `infant_fever` (their rate,
  ages, `referred`, triage, history and GP wording stay ed.toml's), and two of its own:
  `newborn_fever` (`label`, `weights = {"0-4" = 0.3}` derived from FIDO's 23.8% of febrile infants
  under 91 days aged 28 days or under against `infant_fever`'s 1, `days = [0, 29]`, `home = 0`,
  `referred` 0.5, triage [[2, 0.5], [3, 0.5]], `febrile` 1.0, its own `history` and `gp`, all
  judgements but the derivation) and `pneumonia_not_settling` (route 4 only).
- `[presentations.<key>.courses.<course>]`: `share`, `stay_hours`, and lists of wording
  (`course`, `investigations`, `diagnosis`, `recommendations`, `information`), one index for all,
  as ed.toml; `iv` (text only: `drug`, `mg_per_kg`, `max_mg`, `every_hours`, or `by_age` [[from
  days, mg_per_kg, max_mg]]) with "{iv}" in `course`; `continues` (as ed.toml's: drug of
  acute.toml's [medicines], `mg_per_kg`, `max_mg`, `times`, `total_days`). The courses and stays
  are the spec's "The stay": bronchiolitis `oxygen`, `nasogastric`, `observed`; croup `observed`,
  `adrenaline`; asthma `weaned`, `escalated` (prednisolone 1 mg/kg, at most 50 mg, 3 days in all);
  pneumonia `oral`, `intravenous` (benzylpenicillin 60 mg/kg 6-hourly, at most 2.4 g, RCH's
  table; amoxicillin 30 mg/kg, at most 1 g, three times daily, 5 days in all); gastroenteritis
  `rapid_ng`, `slow_ng`, `intravenous`; uti `intravenous` (gentamicin by age; cefalexin 25 mg/kg
  four times daily under 12 months, 45 mg/kg at most 1.5 g three times daily from 12 months, 7-10
  days in all: two courses split by `months`, or one with a regimen by age, the builder's call);
  skin_infection `intravenous` (cefazolin 50 mg/kg 8-hourly at most 2 g; cefalexin 20 mg/kg at most
  750 mg three times daily, 7 days in all, judgement within 5-10); febrile_seizure `observed`;
  infant_fever `none` 0.72, `uti` 0.28 (FeBRILe3: 140 of 500); newborn_fever `none` 0.75, `uti`
  0.17, `bacteraemia` 0.06, `meningitis` 0.02 (admission notes, section 3, judgement);
  pneumonia_not_settling `intravenous` (blood count, CRP, blood culture, chest X-ray;
  benzylpenicillin; amoxicillin to 7 days in all counting the home doses).

- [ ] **Step 1: Write the failing tests:**
  - `test_admission_rate_is_the_complement_of_home`: for every ed presentation in ward.toml, at
    ages in its span, `admission_rate * home == pytest.approx(presentation_rate * (1 - home))`.
  - `test_the_newborn_is_always_admitted_and_never_sent_home` (its `home` is 0, its rate > 0 in
    the first year, 0 from 1; `"newborn_fever" not in ed["presentations"]`).
  - `test_every_course_share_sums_to_one_and_every_wording_list_is_even` (each list length N or
    1, as `ed_summaries.alternatives`).
  - `test_every_continued_drug_is_an_acute_medicine` and `test_stay_hours_stay_in_their_rows`.
- [ ] **Step 2: Run** `uv run pytest tests/test_ward_stays.py -q`. Expected: FAIL.
- [ ] **Step 3: Write ward.toml and the three functions.** Every value cited or marked in a
  comment (no test checks this: the task's reviewer does).
- [ ] **Step 4: Run.** Expected: PASS.
- [ ] **Step 5: Commit** "Ward: ward.toml, the admission rate and the courses".

### Task 3: Drawing the stays (routes 1 and 2, and the newborn)

**Files:**
- Modify: `synthetichealthdata/cohort/ward_stays.py`
- Test: `tests/test_ward_stays.py`

**Interfaces:**
- Consumes: `ed_visits.busy_days`, `_open_on`, `_birthday`, `_five_minutes`, `acute._years`,
  `visits._poisson`, `workdays.is_working_day`.
- Produces:

```python
@dataclass(frozen=True)
class WardStay:
    presentation: str  # a key of ward.toml's [presentations]
    course: str        # a key of its [courses]
    route: str         # "direct", "referred", "advised" or "review"
    arrived: datetime
    admitted: datetime  # to the ward
    discharged: datetime
    triage: int
    hospital: str      # ward.toml's name, formatted with the state
    gp: Clinician | None
    gp_seen: datetime | None
    follows: str | None  # route 3: the GP's -ACU-n; route 4: the review -ACU-nR

def draw_stays(rng: random.Random, record: PatientRecord, gps: tuple[Clinician, ...],
               zone: ZoneInfo, start: date, as_of: date, childrens: bool, ed: dict[str, Any],
               ward: dict[str, Any], conditions: dict[str, Any], usual_gp: float,
               acute: dict[str, Any]) -> tuple[WardStay, ...]:
    """Routes 1 and 2 (and the newborn), then 3 and 4 (Task 4), oldest first."""
```

As `draw_ed_visits`: for each year of age from `max(start, birth)` to 18, each presentation of
ward.toml in key order (but `pneumonia_not_settling`), a Poisson count at `admission_rate` x the
year's days / 365.25, and for each, always and in this order: day, referred, triage, course
(`draw_course`), hours (`stay_hours`), arrival hour and minute (ed.toml's `arrival`), GP visit
time, GP (`usual_gp`), hours after the GP (`after_gp_hours`), hours to the ward
(`ward_after_hours`). Discharge = arrival + hours, rounded to 5 minutes, moved to `morning` the
next day if outside `day_hours`. Then dropped if: before `start`; outside its span or condition
(`_open_on`; the newborn's `days`); a day from arrival to discharge has a practice encounter, a 4c
department visit (the record's `-ED-` summaries' arrival-to-departure days), or (routes 1, 2) is
in `busy_days`' managed days; it overlaps a stay already kept; a referral not on a working day;
discharge on or after `as_of`.

- [ ] **Step 1: Write the failing tests** (a module fixture drawing stays for the children of a
  cohort, as `tests/test_ed_visits.py` does, with ed_record applied first):
  - `test_no_stay_crosses_an_encounter_a_department_visit_or_another_stay`.
  - `test_no_stay_is_discharged_on_or_after_as_of`.
  - `test_a_stay_follows_its_course` (hours within the course's rows, but for the night move).
  - `test_a_referral_is_on_a_working_day_and_arrives_after_the_gp`.
  - `test_a_newborn_stay_is_inside_its_days_and_the_history` (force with a high `weights` in a
    copied ward cfg).
  - `test_moving_as_of_only_drops_later_stays` (as 4c's).
- [ ] **Step 2: Run.** Expected: FAIL.
- [ ] **Step 3: Implement** `draw_stays` (routes 1 and 2).
- [ ] **Step 4: Run.** Expected: PASS.
- [ ] **Step 5: Commit** "Ward: draw the stays a child makes straight there or sent by the GP".

### Task 4: Route 3 (the GP's advice) and route 4 (the GP's review)

**Files:**
- Modify: `synthetichealthdata/cohort/ward_stays.py`
- Test: `tests/test_ward_routes.py`

**Interfaces:**
- Consumes: `ed_visits._ACU`, `managed_by_illness`.
- Produces: `advised_stays(...)` and `review_stays(...)` (signatures as `ed_visits.advised_visits`,
  plus `ward`, `childrens` and the kept stays), called at the end of `draw_stays`.

Route 3: as `advised_visits`, eligible GP first notes whose acute.toml `advice` names the
emergency department, `safety_net` true, no review note, and no 4c summary `follows` it; go with
probability `after_advice x (1 - home) / home` of the ed presentation (`asthma_flare` is
`asthma`); same draws and drops as `advised_visits` plus Task 3's stay drops. Route 4: every review
`-ACU-nR` with `facts["not_settling"] == "hospital"`: arrival `after_gp_hours` after the review's
time, presentation `pneumonia_not_settling`, its only course, GP the review's author, `follows`
the review id; dropped only by Task 3's crossing and as-of rules.

- [ ] **Step 1: Write the failing tests:**
  - `test_an_advised_stay_follows_an_eligible_note_with_no_department_visit`.
  - `test_advised_share_is_the_complement_share` (a record with many eligible notes built from
    one note copied, as `tests/test_ed_routes.py` builds them: the share kept within a binomial
    tolerance of `after_advice x (1 - home) / home`).
  - `test_a_review_that_sends_to_hospital_is_admitted` (build a record with a review note whose
    facts say `not_settling = "hospital"`: one stay, route `review`, arriving 1-3 hours after).
  - `test_a_review_stay_crossing_an_encounter_is_dropped`.
- [ ] **Step 2: Run.** Expected: FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run.** Expected: PASS. `wc -l ward_stays.py` < 500 (split routes 3 and 4 into
  `ward_routes.py` if not).
- [ ] **Step 5: Commit** "Ward: route 3 on the GP's advice, route 4 from the GP's review".

### Task 5: The summary, the referral note, the course and the filing note

**Files:**
- Create: `synthetichealthdata/cohort/ward_summaries.py`
- Test: `tests/test_ward_summaries.py`

**Interfaces:**
- Consumes: `WardStay`, `draw_stays`; `ed_summaries.referral_note`, `wording`-like indexing;
  `acute_visits._course`, `_temperature`; `growth.measure`; `rendering.Context`, `_day`,
  `_person`, `patient_named`; `nurse_visits.age_in_words`; `adhd_letters.FILED_EARLY`;
  `workdays.working_day`.
- Produces:

```python
def ward_record(rng: random.Random, record: PatientRecord, growth: Growth,
                gps: tuple[Clinician, ...], zone: ZoneInfo, start: date, as_of: date,
                childrens: bool, ed: dict[str, Any], ward: dict[str, Any], acute: dict[str, Any],
                conditions: dict[str, Any], growth_cfg: dict[str, Any], usual_gp: float,
                uncoded: float) -> PatientRecord:
    """The record with each stay's summary, route 2's GP encounter and note, the courses the ward
    sent home and their filing notes, and the GP's courses it took over stopped on admission."""
```

Ids: summary `<pid>-WARD-n` (n from 1 in stay order); route 2 note: `ed_summaries.referral_note`
with its id changed to `<pid>-WR-n` (by `dataclasses.replace`), encounter `<pid>-W{n:03d}` with
temperature and weight observations as 4c's; filing note `<pid>-WF-n`. Summary: kind
`discharge_summary`, title "Discharge summary", author a resident `_person(rng, hospital)`,
senior clinician a consultant `_person(rng, hospital)`, recipient the GP of routes 2 and 4 else
`record.gp`, specialty "Paediatrics", written at `discharged`. Sections in the spec's order ("The
summary": the Commission's 2025 order, recommendations near the top with "For action by: GP" or
"hospital team"). Per stay, always and in this order: the wording's index, the weight, febrile
and temperature, the two doctors, the continued drug's course. `facts["ward"]`: route,
presentation, course, hospital, arrived, admitted, discharged, triage, diagnosis, iv (text),
continues (line or None), stopped (the GP's line taken over, or None), recommendations, answers
(route 2 note id) or follows; and `facts["medications"]`, `facts["allergies"]` as 4c's. The
oral course: `_course(...)` with the regimen's `days` = max(1, `total_days` - whole days from
admission to discharge), started on the discharge day. A GP course of the same drug running on
the admission day: stopped that day, `reason_stopped` "changed in hospital"; where it already
runs past the ward's end, kept, the summary says "continue", no new entry, no filing note.
Filing note on `working_day(discharged.date() + 1 day)` at `FILED_EARLY`, by `record.gp`:
"Correspondence: discharge summary of {day}, {hospital}." then "Started {line}, as advised." or
"Changed: {gp line} stopped on admission; {ward line} from discharge, as advised.", then
"Medication list updated."; facts `{"visit": "correspondence", "letter": id, "medicine": drug}`.
Not written when the filing day is on or after `as_of`; a course running at `as_of` is open.

- [ ] **Step 1: Write the failing tests:**
  - `test_every_stay_has_a_summary_to_the_right_gp`.
  - `test_a_summary_states_the_record` (name, age, allergies, the weight-dosed iv text equals
    `min(round(mg_per_kg x kg, 1), max_mg)`, the diagnosis of the course).
  - `test_the_recommendations_come_before_the_clinical_summary`.
  - `test_a_referral_note_precedes_its_summary_and_is_answered`.
  - `test_a_review_summary_names_the_review` (route 4: the GP and day of `-ACU-nR`).
  - `test_a_course_taken_over_stops_on_admission_and_no_drug_overlaps` (route 4 built as in Task 4).
  - `test_a_started_course_joins_the_list_with_a_filing_note`.
  - `test_no_course_no_filing_note` (patch `prescription` to None).
  - `test_a_filing_day_at_or_after_as_of_is_not_written_and_a_running_course_is_open`.
  - `test_the_summary_passes_the_readers`.
- [ ] **Step 2: Run.** Expected: FAIL.
- [ ] **Step 3: Implement** `ward_summaries.py` (wording lines live in ward.toml, not code).
- [ ] **Step 4: Run.** Expected: PASS; `wc -l` < 500.
- [ ] **Step 5: Commit** "Ward: the summary, the referral note, the course and the filing note".

### Task 6: Into the cohort

**Files:**
- Modify: `synthetichealthdata/cohort/children.py` (after `ed_record`, before the HbA1c)
- Modify: `tests/test_ed_summaries.py`, `tests/test_ed_records.py` (their "without" fixtures also
  patch `children.ward_record` to the identity, so 4c's tests still compare 4c alone)
- Test: `tests/test_ward_records.py`

Call `ward_record(stream(spec.seed, "child", index, "ward"), record, growth, practice.gps, zone,
history_start, spec.as_of, childrens_hospital(stream(spec.seed, "child", index, "ed"),
childdata.ed()), childdata.ed(), childdata.ward(), acute, conditions, cfg["growth"],
parameters()["encounters"]["usual_gp"], parameters()["coding"]["uncoded_medicines"])`.

- [ ] **Step 1: Write the failing tests:**
  - `test_the_cohort_carries_the_ward_summaries` (> 10 in a cohort of 1,500, seed 13).
  - `test_the_ward_and_the_department_name_one_hospital` (a child with both: same name after
    "Emergency Department, ").
  - `test_the_ward_moves_no_other_draw` (patch `children.ward_record` to the identity: equal once
    `-WARD-`, `-WR-`, `-WF-` documents, `-W` encounters, their observations and the ward's
    courses are removed and a taken-over course's stop restored; 4c's documents identical).
  - `test_an_adults_only_cohort_is_unchanged` and `test_the_adults_of_a_mixed_cohort_are_unchanged`.
  - `test_the_ward_summaries_are_in_the_feed_and_the_database` (as 4c's).
- [ ] **Step 2: Run.** Expected: FAIL.
- [ ] **Step 3: Wire it**, and patch 4c's fixtures.
- [ ] **Step 4: Run the full gates.** Expected: all pass; record the new test count.
- [ ] **Step 5: Commit** "Ward: the summaries into the children's cohort, the feed and the database".

### Task 7: Examples, documents and the pull request

**Files:**
- Create (not committed): `out/review/ward_summaries_examples.py`, `out/review/ward_summaries_examples.md`
- Modify: `docs/cohort.md` ("Children", "What it does not do yet"), `docs/user/generation/07-children.md`,
  `06-documents.md`, `09-sources.md`, `10-rulings.md`, `11-limitations.md`, `docs/HANDOVER.md`,
  `docs/ROADMAP.md`, the spec's "Status"

- [ ] **Step 1: Draw the examples** as `out/review/ed_summaries_examples.py` (20,000 patients,
  seed 3): one summary of each presentation, course and route (route 4 built if none is drawn,
  said so), the referral and filing notes, and tables: admissions by presentation and band against
  the rate, admitted against sent home by presentation (the A/B question shown as numbers under
  both), stays by course against the spec's table, route shares, the share dropped, and what the
  newborns were found to have.
- [ ] **Step 2: Update the documents**: approval of 2026-12-08, what is owed (the spec's "Owed",
  A or B, #84), the sources, the test count and line counts in HANDOVER.
- [ ] **Step 3: Run the gates; commit; push**; turn draft pull request #85 to ready, its body
  updated: references #20, the examples for the maintainer, ReportTriage's check (`finalcheck`)
  owed for ward summaries in the feed.
