# Emergency department summaries (children's pull request 4c) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A child sent home from an emergency department has a discharge summary to the GP, by three
routes (straight there, sent by the GP, on the GP's advice), and a medicine the department starts
joins the medicine list with a GP filing note.

**Architecture:** A step after the GP's acute visits in `children.py`, with a stream of its own
(`"ed"`): `ed_visits.py` draws the visits (pure functions over the record and `data/ed.toml`),
`ed_summaries.py` renders the summary, the GP's referral note and the filing note, and returns the
record with them. No database format change: the summary is a `discharge_summary` whose facts carry
`emergency`, not `admission`.

**Tech Stack:** Python 3.11+, tomllib, pytest, uv.

**Spec:** `docs/superpowers/specs/2026-12-08-emergency-department-summaries-design.md`; research
`research_notes/Children, November 2026/emergency_department.md` ("ED notes").

## Global Constraints

- Gates before every commit: `uv run ruff check && uv run ruff format --check && uv run mypy && uv run pytest -q`.
- Every value in `data/ed.toml` cites the ED notes' section and source, or is marked `judgement` or
  `knob`; never tune one to pass a test.
- New code in new modules; `acute_visits.py` (455), `condition_visits.py` (401), `reports.py` (468)
  do not grow beyond a one-line guard. Every module under 500 lines.
- An adults-only cohort is byte-identical to `main`; every other draw of a child is unchanged (the
  `"ed"` stream is the only new one).
- No `FORMAT` change in `cohort/database.py`.
- Wording is illustrative, for test data; doses come from the child's weight on the day.
- Stage files by name; `out/` is never committed.

## Review Focus

- A child with no history span (born at the as-of date, or history starting after it): no visits,
  no error. Test in Task 3.
- A presentation with an age bound in days (fever 29-90 days) for a child who passes through it in
  a few weeks: drawn only inside the bound. Test in Task 3.
- A summary or filing day on or after the as-of date: not written; a course still running at the
  as-of date is left open (`stopped=None`), as `acute_visits.py` does. Test in Task 5.
- A medicine not given at the child's weight (`prescription` returns None): the summary states no
  course and no filing note is written. Test in Task 5.
- Two department visits on one day, or a visit on a day the GP already saw the child: never. Test
  in Task 3.

---

### Task 1: Readers skip a discharge summary without an admission

**Files:**
- Modify: `synthetichealthdata/cohort/visits.py:175` (the `discharge_summary` branch)
- Modify: `synthetichealthdata/cohort/reports.py:425-427`
- Test: `tests/test_ed_summaries.py` (new)

**Interfaces:**
- Produces: a `Document(kind="discharge_summary", facts={"emergency": {...}})` passes through
  `visits.py` and `reports.py` without a `KeyError`.

- [ ] **Step 1: Write the failing tests** `test_hospital_observations_skip_an_emergency_summary` and
  `test_no_chest_xray_follows_an_emergency_summary`: build a minimal adult record (reuse a record
  from an existing fixture, `dataclasses.replace` its documents to add a `discharge_summary` with
  `facts={"emergency": {"presentation": "pneumonia"}}`), run the function that holds each branch
  (the caller of `hospital_observations` in `visits.py`; the follow-up imaging draw in
  `reports.py`), and assert no exception and nothing added for that document.
- [ ] **Step 2: Run** `uv run pytest tests/test_ed_summaries.py -q`. Expected: FAIL with `KeyError: 'admission'`.
- [ ] **Step 3: Guard both readers** with `"admission" in d.facts` (one condition each, with a
  one-line comment: an emergency department summary has no admission).
- [ ] **Step 4: Run** the two tests and the whole suite. Expected: PASS, test count +2.
- [ ] **Step 5: Commit** `visits.py reports.py tests/test_ed_summaries.py`: "Readers skip a
  discharge summary without an admission".

### Task 2: ed.toml and the rate of each presentation

**Files:**
- Create: `synthetichealthdata/data/ed.toml`
- Modify: `synthetichealthdata/cohort/childdata.py` (add `ed()`, `@cache`, as `letters()`)
- Create: `synthetichealthdata/cohort/ed_visits.py`
- Test: `tests/test_ed_visits.py`

**Interfaces:**
- Produces: `childdata.ed() -> dict[str, Any]`;
  `ed_visits.band_rate(years: int, sex: str, cfg: dict[str, Any]) -> float` (all presentations per
  year); `ed_visits.open_share(key: str, band: str, sex: str, cfg: dict[str, Any], conditions: dict[str, Any]) -> float`;
  `ed_visits.presentation_rate(key: str, years: int, sex: str, cfg: dict[str, Any], conditions: dict[str, Any]) -> float`.
  `conditions` is `childdata.conditions()`.

`ed.toml` layout (keys fixed here; values from the spec's tables, cited per the ED notes):

```toml
[rate]          # per child per year, ED notes 1: under_1/1-4/5-9/10-14/15-17 by sex
male = { "under_1" = 1.003, "1-4" = 0.556, "5-9" = 0.30, "10-14" = 0.26, "15-17" = 0.27 }
female = { "under_1" = 0.837, "1-4" = 0.464, "5-9" = 0.25, "10-14" = 0.22, "15-17" = 0.36 }
[visit]         # arrival curve (ED notes 4, judgement), referral delay, hospital share
arrival = [[0, 6, 0.06], [6, 9, 0.06], [9, 12, 0.14], [12, 15, 0.16], [15, 18, 0.20], [18, 21, 0.22], [21, 24, 0.16]]
after_gp_hours = [1, 3]
childrens_hospital = 0.25
childrens = "Emergency Department, Synthetic Children's Hospital {state}"
general = "Emergency Department, Synthetic General Hospital {state}"
after_advice = 0.25
managed_days = 7
[presentations.<key>]   # one table per row of the spec's mix, 16 + infant_fever
label, kind ("illness"|"injury"), weights = {band = w}, months = [lo, hi] or days = [lo, hi],
condition = "asthma" (optional), home, referred, triage = [[category, share], ...],
stay_hours = [lo, hi], febrile (share), history = [...], findings = [...],
investigations = [...], department = [...] (what was done; "{dose}" filled by `given`),
given = { drug, mg_per_kg, max_mg } (optional, a single dose in the department),
continues = { <drug> = {share, mg_per_kg, max_mg, times, days} } (acute.toml's regimen shape),
diagnosis, advice, follow_up, gp = { history, findings, reason } (route 2 note)
```

`infant_fever`: `days = [29, 90]`, weight 1.0 in 0-4 taken from `viral` (9 -> 8), `referred = 0.5`;
all marked judgement. `asthma` has `condition = "asthma"`. Drugs in `continues` are keys of
acute.toml's `[medicines]` (prednisolone, amoxicillin, cefalexin).

- [ ] **Step 1: Write the failing tests:**
  - `test_band_rate_matches_aihw`: `band_rate(2, "male", cfg) == cfg["rate"]["male"]["1-4"]`;
    `band_rate(0, "female", cfg) == cfg["rate"]["female"]["under_1"]`.
  - `test_under_5_rates_rebuild_the_aihw_0_4_rate`: `0.2 * under_1 + 0.8 * "1-4"` within 0.01 of
    0.645 (male) and 0.535 (female).
  - `test_the_mix_is_kept_for_a_presentation_open_to_few`: for each band, summing
    `presentation_rate(key, ...) * open_share(key, ...)` over keys equals `band_rate x
    sum(weight x home) / 100` (relative 1e-9).
  - `test_asthma_is_open_to_children_with_asthma`: `open_share("asthma", "5-9", "male", ...) == 0.131`.
  - `test_every_presentation_is_complete`: each table has every key above (optional ones excepted),
    every `continues` drug is in acute.toml's `[medicines]`, triage shares sum to 1, weights' bands
    are acute.py's `BANDS`.
  - `test_every_key_is_read`: as `test_child_letters.test_every_key_of_a_visit_is_read`.
- [ ] **Step 2: Run** `uv run pytest tests/test_ed_visits.py -q`. Expected: FAIL (no module).
- [ ] **Step 3: Write `ed.toml`, `childdata.ed()`, and the three functions.** `open_share` is the
  span's share of the band (months or days bounds over the band's months; `under_1` counts as part
  of `0-4` for the weights), times the band's asthma prevalence by sex for `condition = "asthma"`
  (`conditions["conditions"]["asthma"]["prevalence"]`, the row whose span is the band).
  `presentation_rate = band_rate x weight / 100 x home / open_share`, 0 where the weight is 0.
- [ ] **Step 4: Run** the tests. Expected: PASS.
- [ ] **Step 5: Commit** `ed.toml childdata.py ed_visits.py tests/test_ed_visits.py`.

### Task 3: Drawing the visits (routes 1 and 2)

**Files:**
- Modify: `synthetichealthdata/cohort/ed_visits.py`
- Test: `tests/test_ed_visits.py`

**Interfaces:**
- Consumes: Task 2's functions.
- Produces:

```python
@dataclass(frozen=True)
class EdVisit:
    presentation: str          # key of [presentations] in ed.toml
    route: str                 # "direct", "referred" or "advised"
    arrived: datetime
    departed: datetime
    triage: int
    hospital: str              # the department's name, formatted with the state
    gp: Clinician | None       # who referred (route 2) or saw the child (route 3)
    gp_seen: datetime | None   # the GP visit: same day (route 2) or the first note (route 3)
    follows: str | None        # route 3: the id of the GP's first note (-ACU-n)

def busy_days(record: PatientRecord, managed_days: int) -> tuple[set[date], set[date]]:
    """(days with a GP encounter, days inside an acute illness the GP manages)."""

def draw_ed_visits(rng: random.Random, record: PatientRecord, gps: tuple[Clinician, ...],
                   zone: ZoneInfo, start: date, as_of: date, cfg: dict[str, Any],
                   conditions: dict[str, Any], usual_gp: float) -> tuple[EdVisit, ...]:
    """Routes 1 and 2, oldest first; a visit departing on or after as_of is dropped."""
```

The draw (not determined by the signature): for each year of age from `max(start, birth)` to
`as_of`, for each presentation in key order, a Poisson count (`visits._poisson`) at
`presentation_rate x days/365.25`; for each event draw, in this order and always, the day, the
route (`rng.random() < referred`), triage, stay, arrival hour, GP choice; then drop it if the
day is outside its age bound, its condition is not `active_on` the day, the day is busy (GP
encounter) or managed, it is a second visit that day, or route 2 and not `is_working_day`. Route 2's
GP visit is between 08:00 and 17:45 on the quarter hour, the arrival `after_gp_hours` later;
route 1's arrival hour from `arrival`. Managed: from each `-ACU-n` note's day to `managed_days`
after, or to its last `-ACU-nR`/`-ACU-nC` note if later.

- [ ] **Step 1: Write the failing tests** (on `children_tested(SPEC)` records, `SPEC = CohortSpec(seed=13, patients=1500)`, drawn with an `"ed"` test stream):
  - `test_no_visit_on_a_gp_day_or_inside_a_managed_illness` (route 1 and 2 against `busy_days`).
  - `test_one_visit_a_day`.
  - `test_each_visit_is_inside_its_age_bound_and_condition` (infant fever 29-90 days; asthma active).
  - `test_a_referral_is_on_a_working_day_after_the_gp_visit` (`gp_seen < arrived`, same date).
  - `test_routes_and_rate_match_the_parameters`: over the cohort, visits per child-year within 4
    standard errors (Poisson, from the count) of the expected sum of rates less the dropped share,
    and the referred share of illnesses within 4 standard errors of the toml's (binomial).
  - `test_no_history_no_visits`: `start == as_of` gives `()`.
  - `test_moving_as_of_only_drops_later_visits` (as `test_moving_the_as_of_date_changes_only_which_letters_are_written`).
- [ ] **Step 2: Run** them. Expected: FAIL.
- [ ] **Step 3: Implement** `EdVisit`, `busy_days`, `draw_ed_visits`.
- [ ] **Step 4: Run** them. Expected: PASS.
- [ ] **Step 5: Commit**.

### Task 4: Route 3, on the GP's advice

**Files:**
- Modify: `synthetichealthdata/cohort/ed_visits.py`
- Test: `tests/test_ed_visits.py`

**Interfaces:**
- Produces: `advised_visits(rng: random.Random, record: PatientRecord, zone: ZoneInfo, as_of: date, cfg: dict[str, Any], acute: dict[str, Any]) -> tuple[EdVisit, ...]`.
  `draw_ed_visits` calls it after routes 1 and 2 and returns all three sorted; a route 3 visit on a
  day already holding a visit is dropped.

An eligible illness: a `-ACU-n` note whose `presentation`'s acute.toml `advice` contains
"emergency department", whose `safety_net` is true, and with no `-ACU-nR` note (no review, or not
attended). With probability `after_advice` (drawn for every eligible note) the child goes 1 to 3
days after the note, before its `review_due` if one; presentation the same key (acute.toml's
`asthma_flare` maps to ed.toml's `asthma`), `gp` the note's author, `gp_seen` its time, `follows`
its id.

- [ ] **Step 1: Write the failing tests:** `test_an_advised_visit_follows_an_unreviewed_note_with_the_net`
  (each route 3 visit's `follows` note has the safety net, no review note, and the visit is 1-3
  days later and before `review_due`); `test_no_advised_visit_after_an_attended_review`;
  `test_some_advised_visits_are_drawn` (count > 0 on the cohort).
- [ ] **Step 2: Run.** Expected: FAIL.
- [ ] **Step 3: Implement** `advised_visits` and call it from `draw_ed_visits`.
- [ ] **Step 4: Run.** Expected: PASS.
- [ ] **Step 5: Commit**.

### Task 5: The summary, the referral note, the course and the filing note

**Files:**
- Create: `synthetichealthdata/cohort/ed_summaries.py`
- Test: `tests/test_ed_summaries.py`

**Interfaces:**
- Consumes: `EdVisit`, `draw_ed_visits`; `acute_visits._course`, `acute.prescription`;
  `growth.measure`; `rendering._day`, `_person`, `patient_named`, `allergy_line`;
  `adhd_letters.FILED_EARLY`, `FILED_SAME_DAY`; `workdays.working_day`.
- Produces:

```python
def ed_record(rng: random.Random, record: PatientRecord, growth: Growth, gps: tuple[Clinician, ...],
              zone: ZoneInfo, start: date, as_of: date, cfg: dict[str, Any],
              acute: dict[str, Any], conditions: dict[str, Any], growth_cfg: dict[str, Any],
              usual_gp: float, uncoded: float) -> PatientRecord:
    """The record with each visit's summary, route 2's GP encounter and note, and the courses
    the department started with their filing notes."""
```

Ids: summary `<pid>-ED-n` (n from 1 in visit order), route 2 note `<pid>-EDR-n` with encounter
`<pid>-E{n:03d}` (reason `acute illness`, temperature and weight observations as `acute_visits.seen`
records them), filing note `<pid>-EDF-n`. Summary: kind `discharge_summary`, title "Emergency
department discharge summary", author `_person(rng, hospital)` (an ED registrar), recipient
`visit.gp` (route 2) else `record.gp`, specialty "Emergency medicine", written at `departed`.
Sections in the spec's order ("The summary"). `facts["emergency"]`: route, presentation, hospital,
arrived, departed, triage, diagnosis, given (text), continues (medicine line or None), follow_up,
answers (route 2 note id) or follows (route 3), and `facts["medications"]`, `facts["allergies"]`
as `discharge.py` keys them. Weight: `measure(growth, sex, months, rng, growth_cfg)["weight"]`.
A course: `_course(rng, drug, regimen, kg, years, day, indigenous, acute, uncoded)` where `drug` is
drawn by `continues` shares; it starts on the visit day. Filing note: on
`working_day(departed.date() + 1 day)` at `FILED_EARLY`, by `record.gp`, text:
"Correspondence: emergency department summary of {day}, {hospital}.", "Started {line}, as advised.",
"Medication list updated."; facts `{"visit": "correspondence", "letter": summary id, "medicine": drug}`.
Not written (and the course still added, open if running) when the filing day is on or after `as_of`.

- [ ] **Step 1: Write the failing tests:**
  - `test_every_visit_has_a_summary_to_the_right_gp`.
  - `test_a_summary_states_the_record` (child's name, age, allergies line, weight-dosed `given`
    equals `round(mg_per_kg x kg, 1)` capped at `max_mg`, diagnosis from the toml).
  - `test_a_referral_note_precedes_its_summary_and_is_answered` (`facts["emergency"]["answers"]`).
  - `test_an_advised_summary_names_the_gp_visit` (text contains the GP's name and `_day(gp_seen)`).
  - `test_a_started_course_joins_the_list_with_a_filing_note` (entry `started` = visit day; note
    next working day at 08:00; note `letter` = summary id).
  - `test_no_course_no_filing_note` (a medicine not given at the weight; patch `prescription` to
    return None).
  - `test_a_filing_day_at_or_after_as_of_is_not_written_and_a_running_course_is_open`.
  - `test_the_summary_passes_the_readers` (run `visits.py`'s and `reports.py`'s readers over a
    record holding summaries; Task 1's guard).
- [ ] **Step 2: Run.** Expected: FAIL.
- [ ] **Step 3: Implement** `ed_summaries.py`.
- [ ] **Step 4: Run.** Expected: PASS. Check `wc -l` of both new modules < 500.
- [ ] **Step 5: Commit**.

### Task 6: Into the cohort

**Files:**
- Modify: `synthetichealthdata/cohort/children.py` (after `fracture_letters`, before the HbA1c)
- Test: `tests/test_ed_summaries.py`

**Interfaces:**
- Consumes: `ed_record`.

Call `ed_record(stream(spec.seed, "child", index, "ed"), record, growth, practice.gps, zone,
history_start, spec.as_of, childdata.ed(), acute, conditions, cfg["growth"],
parameters()["encounters"]["usual_gp"], parameters()["coding"]["uncoded_medicines"])`.

- [ ] **Step 1: Write the failing tests:**
  - `test_the_cohort_carries_the_summaries` (ids equal a fresh `ed_record` on the record without
    them; > 20 summaries in `SPEC`).
  - `test_summaries_move_no_other_draw` (patch `children.ed_record` to the identity; records equal
    once the `-ED-`, `-EDR-`, `-EDF-` documents, `-E` encounters, their observations and the
    department's courses are removed).
  - `test_an_adults_only_cohort_is_unchanged` (`--child-share 0`: written files byte-identical with
    and without the patch).
  - `test_the_summaries_are_in_the_feed_and_the_database` (as
    `test_child_letters.test_the_letters_are_in_the_feed`; OBR-4 is the discharge summary's code).
- [ ] **Step 2: Run.** Expected: FAIL.
- [ ] **Step 3: Wire it.**
- [ ] **Step 4: Run the full gates.** Expected: all pass; record the new test count.
- [ ] **Step 5: Commit**.

### Task 7: Examples, documents and the pull request

**Files:**
- Create (not committed): `out/review/ed_summaries_examples.py`, `out/review/ed_summaries_examples.md`
- Modify: `docs/cohort.md` ("Children", "What it does not do yet"), `docs/user/generation/07-children.md`,
  `06-documents.md`, `09-sources.md`, `10-rulings.md`, `11-limitations.md`, `docs/HANDOVER.md`,
  `docs/ROADMAP.md`

- [ ] **Step 1: Draw the examples** as `out/review/adhd_letters_examples.py` does: one summary of
  each presentation and each route, the GP referral notes and filing notes, and tables of the
  achieved rate by age band and sex, the mix, the route shares, the arrival hours and the share
  of children with a summary, against the toml's values.
- [ ] **Step 2: Update the documents**: the rulings of 2026-12-08 (sent-home summaries for every
  route; admissions in 4d; the pneumonia referral to 4d; medicines on the list with a filing
  note), the judgements owed (the spec's "Still to confirm"), the sources, the test count and
  line counts in HANDOVER.
- [ ] **Step 3: Run the gates; commit; push; open the pull request** to `main`, referencing #20,
  noting the examples for the maintainer and that ReportTriage's check (`finalcheck`) is owed
  because the feed gains discharge summaries without an admission.
