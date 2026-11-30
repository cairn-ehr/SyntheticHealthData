# Children Exist (paediatric records, pull request 1) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or
> superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for
> tracking.

**Goal:** Children aged 0 to 17 are drawn into a cohort, each linked to a parent where one fits, with a full
immunisation history since birth, growth measurements, a practice nurse and the nurse's notes, written out in
database format 7.

**Architecture:** `draw_cohort` hands a patient number that is a child to `children.draw_child`; the adult
`draw_patient` is not touched. The child path is an orchestrator (`children.py`) over three pure modules that
take a stream and their parameters as arguments, as `visits.py` and `history.py` do: `growth.py`,
`immunisation.py`, `nurse_visits.py`. All paediatric parameters live in new data files read by a leaf module,
`childdata.py`.

**Tech Stack:** Python 3.11+, standard library only (no new dependency), pytest, ruff, mypy strict, uv.

**Spec:** `docs/superpowers/specs/2026-11-30-paediatric-records-design.md` (its "Delivery" step 1). Read it
first; this plan argues from it.

## Global Constraints

- Every value in a new data file cites a source in a comment beside it, or is marked "A judgement" or "A
  knob", as in `data/cohort.toml`. Never tune a value to pass a test.
- GP and practice-nurse conventions are researched and cited, not recalled. Each task's research goes in
  `research_notes/Children, November 2026/<topic>.md` in the table form of
  `research_notes/Open issues, November 2026/record_gaps.md` (figure, place and year, source with URL, how it
  was read, use, confidence). A figure that cannot be found is written "Not found" and becomes a marked
  judgement.
- Same seed, same cohort. Every draw comes from `simulate.stream(spec.seed, <labels>, index)` with labels of
  its own; a patient depends only on patients with a lower number, so a larger cohort never changes the
  patients already in it.
- An adult is never redrawn or altered. With `child_share=0` a cohort is exactly today's.
- New modules stay under 500 lines. `simulate.py` gains only what Task 1 and Task 3 name.
- Australian spelling. Comments and docstrings at line length 100, markdown at 110. Reflow a paragraph after
  editing it; never split a backticked span.
- Gates, run after every task, each checked by its own exit status: `uv run pytest -q`, `uv run ruff check`,
  `uv run ruff format --check`, `uv run mypy`.
- JSON written with `ensure_ascii=False`.
- Commit messages end with `Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>`.
- ReportTriage refuses database format 7 until its `DATABASE_FORMATS` lists it. Its pull request merges
  before this one (Task 8). Do not push or open a pull request in either repository without the maintainer's
  word.

## Review Focus

1. **A child with nobody before them** (patient 1, or a cohort of one, or `child_share=1`): no parent can be
   found; the child is drawn unlinked, nothing raises. Test in Task 3.
2. **A newborn** (days old, no dose yet due, or only the birth dose): draws, measures and writes; the status
   is `none_recorded` or `recorded`, never an error. Test in Task 5.
3. **A history longer than the child's life, or very short** (`history_years=20`, `0.1`): nothing is dated
   before birth; no visit falls outside the history. Test in Task 6.
4. **An `as_of` long ago** (`date(2015, 6, 1)`): births back to 1997 fall before the first schedule era; the
   first era is used for them, as a stated shortcut, and nothing raises. Test in Task 5.
5. **`identity_noise=1.0` with children:** a child has no registrations in this pull request; the cohort
   draws and every writer accepts it. Test in Task 7.

## File Structure

| File | Responsibility |
|---|---|
| `synthetichealthdata/data/children.toml` (new) | Paediatric parameters: population, families, growth, immunisation behaviour, nurses. |
| `synthetichealthdata/data/immunisation.toml` (new) | The dated schedule: one row per dose per era. |
| `synthetichealthdata/data/growth_who.csv`, `growth_cdc.csv` (new) | LMS tables. |
| `synthetichealthdata/cohort/childdata.py` (new) | Reads the four files, cached. Imports nothing from `simulate`. |
| `synthetichealthdata/cohort/growth.py` (new) | LMS arithmetic, a child's growth trajectory, a measurement. |
| `synthetichealthdata/cohort/immunisation.py` (new) | Which doses are due, which were given, when and where. |
| `synthetichealthdata/cohort/nurse_visits.py` (new) | Immunisation visits: encounters, measurements, notes. |
| `synthetichealthdata/cohort/children.py` (new) | Who a child is, their parent and household; `draw_child`. |
| `synthetichealthdata/cohort/model.py` | `Clinician.role`, `Immunisation`, new `PatientRecord` fields. |
| `synthetichealthdata/cohort/practice.py` | `Practice.nurses`. |
| `synthetichealthdata/cohort/simulate.py` | `CohortSpec.child_share`, `is_child`, sizing, the hand-off. |
| `synthetichealthdata/cohort/export.py`, `database.py`, `narrate.py`, `__main__.py` | Write the new content. |
| `tests/test_children.py`, `test_growth.py`, `test_immunisation.py`, `test_nurse_visits.py` (new) | One per module. |

---

### Task 1: Hold the adults still, and decide who is a child

**Files:**
- Create: `synthetichealthdata/data/children.toml`, `synthetichealthdata/cohort/childdata.py`,
  `tests/test_children.py`, `research_notes/Children, November 2026/population.md`
- Modify: `synthetichealthdata/cohort/simulate.py` (`CohortSpec`, `cohort_practices`, `_relation`),
  `synthetichealthdata/cohort/__main__.py`, every existing `tests/test_*.py` that builds a `CohortSpec`

**Interfaces:**
- Produces: `childdata.parameters() -> dict[str, Any]` (cached, `children.toml`);
  `CohortSpec.child_share: float | None = None`; `simulate.child_share(spec: CohortSpec) -> float`;
  `simulate.is_child(spec: CohortSpec, index: int) -> bool`.

- [ ] **Step 1: Write the adult guard, on untouched `main` code.** In `tests/test_children.py`:

```python
def _adult_digest(records) -> str:  # type: ignore[no-untyped-def]
    """Everything of a record that this work must not move. Clinicians are left out: they gain a field."""
    kept = [
        (r.person, r.conditions, r.medications, r.allergies, r.episodes, r.observations,
         [(d.id, d.written, d.text) for d in r.documents],
         [(e.id, e.when, e.mode, e.reason) for e in r.encounters],
         [(a.admitted, a.discharged) for a in r.admissions], r.registrations)
        for r in records
    ]  # fmt: skip
    return hashlib.sha256(repr(kept).encode()).hexdigest()

def test_without_children_the_cohort_is_what_it_was() -> None:
    records = draw_cohort(CohortSpec(seed=3, patients=120, identity_noise=1.0))
    assert _adult_digest(records) == "<paste>"
```

- [ ] **Step 2: Run it, paste the digest it reports into the test, run again.** Expected: PASS. Commit this
  test alone (`git commit -m "Pin the adult cohort before children are added"`), so the digest is of `main`.

- [ ] **Step 3: Research.** In `population.md`: from the Department of Health workbook that `age_weights` in
  `cohort.toml` cites (sheet "National - Patients", calendar year 2025), the share of patients aged 0 to 17
  among all patients (15 to 17 taken as three fifths of 15-19, as 18 and 19 are taken as two fifths), the
  shares of 0-4, 5-9, 10-14 and 15-17 among them, and the share of girls in each. If the workbook cannot be
  reached, say so and use ABS Patient Experiences and the estimated resident population, marked as such.

- [ ] **Step 4: Write the failing tests.**

```python
def test_children_are_drawn_in_the_share_that_attends() -> None:
    spec = CohortSpec(seed=4, patients=4000)
    share = sum(is_child(spec, i) for i in range(1, 4001)) / 4000
    assert share == pytest.approx(childdata.parameters()["population"]["share"], abs=0.02)
    assert not any(is_child(replace(spec, child_share=0.0), i) for i in range(1, 400))

def test_a_patient_number_is_a_child_whatever_the_size_of_the_cohort() -> None:
    small, large = CohortSpec(seed=4, patients=50), CohortSpec(seed=4, patients=5000)
    assert [is_child(small, i) for i in range(1, 51)] == [is_child(large, i) for i in range(1, 51)]

def test_the_paediatric_parameters_are_whole() -> None:
    p = childdata.parameters()["population"]
    assert 0.1 < p["share"] < 0.3
    assert sum(p["age_weights"].values()) == pytest.approx(1.0, abs=0.005)
    assert set(p["age_weights"]) == set(p["female_share"]) == {"0-4", "5-9", "10-14", "15-17"}

def test_practices_are_sized_for_their_adults() -> None:
    cfg = parameters()["practice"]
    spec = CohortSpec(seed=1, patients=20000)
    adults = 20000 * (1 - child_share(spec))
    assert len(cohort_practices(spec)) == number_of_practices(round(adults), cfg)
```

- [ ] **Step 5: Run them.** Expected: FAIL, `is_child` and `childdata` not defined.

- [ ] **Step 6: Implement.**
  - `children.toml`: `[population]` with `share`, `age_weights`, `female_share`, each with its source comment.
  - `childdata.parameters()`: `tomllib` over `files("synthetichealthdata.data")`, `@cache`.
  - `CohortSpec.child_share: float | None = None`, docstring: "Share of patients who are under 18. None
    takes the share of GP attenders ([population] in children.toml); 0 gives an adult cohort."
  - `child_share(spec)`: the field, or `childdata.parameters()["population"]["share"]` when None.
  - `is_child(spec, index)`: `stream(spec.seed, "child", index).random() < child_share(spec)`.
  - `cohort_practices`: replace `spec.patients` by `spec.patients * (1 - child_share(spec))` in both places
    (the count, and the per-practice size). `adults_per_gp_fte` stays: its source derives it from 750
    patients of all ages, 83% of them adults. With every patient a child, one practice with one GP.
  - `_relation(spec, index)`: return None when `is_child(spec, index)` or `is_child(spec, index - 1)`. The
    patient before a child, or a child, is nobody's twin or namesake.
  - `__main__.py`: `--child-share` (float, default None) into the spec.

- [ ] **Step 7: Pin the existing tests to adults.** They assert adult facts over whole cohorts. Add
  `child_share=0.0` to every `CohortSpec(` in the test files that existed before this task, with a perl or
  Python script (not `sed`), and `"--child-share", "0"` to each `main([...])` call that draws a cohort. Then
  `git diff --stat` and `grep -rn "CohortSpec(" tests | grep -v child_share` must list only
  `tests/test_children.py`.

- [ ] **Step 8: Run all gates.** Expected: every test passes, including Step 1's digest, with the test count
  up by exactly the four new tests since Step 2.

- [ ] **Step 9: Commit** (`Decide which patients are children, and size practices for their adults`).

### Task 2: The practice nurse

**Files:**
- Modify: `synthetichealthdata/cohort/model.py` (`Clinician`), `practice.py`, `export.py:157,233`,
  `narrate.py`, `children.toml`
- Create: `research_notes/Children, November 2026/practice_nurse.md`
- Test: `tests/test_children.py`

**Interfaces:**
- Produces: `Clinician.role: str = "doctor"` ("doctor" or "practice_nurse"; a nurse's `provider_number` is
  `""`, for a nurse has none); `Clinician.titled -> str` (property: `"Dr Given Family"`, or
  `"Given Family, RN"`); `Practice.nurses: tuple[Clinician, ...]`, never empty.

- [ ] **Step 1: Research.** `practice_nurse.md`: nurses per general practice or per GP in Australia (APNA
  workforce survey, RACGP Health of the Nation, Report on Government Services); the share who are women;
  whether a registered nurse has an HPI-I (expected yes, as an Ahpra registrant) and a Medicare provider
  number (expected no; nurse practitioners aside); who gives and records childhood vaccines in general
  practice.

- [ ] **Step 2: Write the failing tests.**

```python
def test_every_practice_has_a_nurse_and_its_gps_are_who_they_were() -> None:
    spec = CohortSpec(seed=2, patients=9000)
    for practice in cohort_practices(spec):
        assert practice.nurses
        for nurse in practice.nurses:
            assert nurse.role == "practice_nurse" and nurse.provider_number == ""
            assert ids.luhn_valid(nurse.hpii) and nurse.practice == practice.name
            assert nurse.titled == f"{nurse.given} {nurse.family}, RN"
        assert all(gp.role == "doctor" and gp.titled.startswith("Dr ") for gp in practice.gps)
```

  Task 1's digest test already holds that no GP, laboratory or suburb moved.

- [ ] **Step 3: Run.** Expected: FAIL, `Practice` has no `nurses`.

- [ ] **Step 4: Implement.** `[practice]` in `children.toml`: `nurses_per_gp`, `female_nurse_share`, cited.
  In `draw_practice`, draw the nurses **after** every existing draw (after `other = rng.choice(...)`), so the
  practice's earlier draws are unchanged: `max(1, round(len(gps) * nurses_per_gp))` of them. Pass the
  `[practice]` table of `children.toml` in from `cohort_practices` as a new last argument. In `export.py`
  use `.titled` for an encounter's clinician and a document's author. In `narrate.py` the author is
  "practice nurse" when `doc.author.role == "practice_nurse"`.

- [ ] **Step 5: Run all gates.** Expected: PASS.

- [ ] **Step 6: Commit** (`Give each practice its nurses`).

### Task 3: A child, their parent and their household

**Files:**
- Create: `synthetichealthdata/cohort/children.py`, `research_notes/Children, November 2026/families.md`
- Modify: `simulate.py` (`draw_cohort` only), `children.toml`, `model.py` (docstring of `Person.relation`)
- Test: `tests/test_children.py`

**Interfaces:**
- Consumes: `is_child`, `stream`, `_enrol`, `_first_of_household`, `_relation`, `draw_name`, `STREETS`,
  `STREET_KINDS`, `parameters` from `simulate` (imported at module level; `simulate` imports `children`
  inside `draw_cohort`, as `database.py` imports `export`).
- Produces: `children.child_self(spec, index) -> tuple[str, date]` (sex, date of birth);
  `children.parent_of(spec, index) -> int | None`; `children.draw_child(spec, index) -> PatientRecord`.
  `Person.relation == "child"` with `relative_of` the parent's patient number.

- [ ] **Step 1: Research.** `families.md`: mothers' and fathers' ages at a birth (ABS, *Births, Australia*:
  the range that holds nearly all births, by sex of parent); the share of children who share their
  mother's or father's family name, if a figure exists; how a child appears on a Medicare card (same card
  number as a parent, own individual reference number).

- [ ] **Step 2: Write the failing tests** (a module fixture `mixed = draw_cohort(CohortSpec(seed=5,
  patients=1500))`, and `by_id = {r.person.id: r for r in mixed}`):

```python
def test_children_are_under_18_and_adults_are_not(mixed) -> None:
    spec = CohortSpec(seed=5, patients=1500)
    for i, r in enumerate(mixed, 1):
        assert (r.person.age_on(spec.as_of) < 18) == is_child(spec, i)

def test_a_linked_child_lives_with_a_parent_of_a_fitting_age(mixed, by_id) -> None:
    cfg = childdata.parameters()["families"]
    linked = [r for r in mixed if r.person.relation == "child"]
    children = [r for r in mixed if r.person.age_on(date(2026, 11, 1)) < 18]
    assert len(linked) > 0.8 * len(children)
    for r in linked:
        child, parent = r.person, by_id[r.person.relative_of]
        low, high = cfg["parent_age_at_birth"][parent.person.sex]
        assert low <= parent.person.age_on(child.birth_date) <= high
        assert (child.family, child.street, child.suburb, child.postcode) == (
            parent.person.family, parent.person.street, parent.person.suburb, parent.person.postcode)
        assert r.gp.practice == parent.gp.practice
        assert child.next_of_kin == NextOfKin(
            parent.person.family, parent.person.given, "parent", parent.person.id)
        assert child.indigenous_status == parent.person.indigenous_status
        assert child.concession_card == (
            parent.person.concession_card if parent.person.concession_card in ("PCC", "HCC") else None)

def test_a_family_shares_one_medicare_card_with_a_number_each(mixed, by_id) -> None:
    cards: dict[str, list[str]] = {}
    for r in mixed:
        if r.person.relation == "child" and by_id[r.person.relative_of].person.medicare:
            parent = by_id[r.person.relative_of].person
            assert r.person.medicare[:10] == parent.medicare[:10]
            cards.setdefault(parent.medicare, [parent.medicare]).append(r.person.medicare)
    assert cards and all(len(set(held)) == len(held) for held in cards.values())

def test_siblings_are_born_far_enough_apart(mixed) -> None:
    gap = childdata.parameters()["families"]["min_sibling_gap_days"]
    births: dict[str, list[date]] = {}
    for r in mixed:
        if r.person.relation == "child":
            births.setdefault(r.person.relative_of, []).append(r.person.birth_date)
    assert any(len(b) > 1 for b in births.values())
    for b in births.values():
        assert len(b) <= childdata.parameters()["families"]["max_children"]
        assert all(abs((x - y).days) >= gap for x in b for y in b if x is not y)

def test_a_child_with_nobody_before_them_is_drawn_unlinked() -> None:
    for spec in (CohortSpec(seed=1, patients=1, child_share=1.0),
                 CohortSpec(seed=1, patients=40, child_share=1.0)):
        for r in draw_cohort(spec):
            assert r.person.relation is None and r.person.next_of_kin.relationship == "parent"
            assert r.person.next_of_kin.patient_id is None and r.person.medicare

def test_a_larger_cohort_keeps_the_children_it_had(mixed) -> None:
    small = draw_cohort(CohortSpec(seed=5, patients=200))
    assert [r.person for r in small] == [r.person for r in mixed[:200]]

def test_the_adults_of_a_mixed_cohort_are_drawn_as_adults_alone_would_be(mixed) -> None:
    spec = CohortSpec(seed=5, patients=1500)
    for i, r in enumerate(mixed[:300], 1):
        if not is_child(spec, i) and r.person.relative_of is None:
            alone = _first_of_household(replace(spec, child_share=0.0), i)[0]
            assert (r.person.birth_date, r.person.sex, r.person.given) == (
                alone.birth_date, alone.sex, alone.given)
```

- [ ] **Step 3: Run.** Expected: FAIL, no module `children`.

- [ ] **Step 4: Implement `children.toml` `[families]`:** `parent_age_at_birth = { female = [lo, hi], male =
  [lo, hi] }` (cited), `parent_tries = 40` (knob), `max_children = 4` (knob), `min_sibling_gap_days = 300`
  (a judgement: no two births of one mother closer), `mother_named = <share>` (whom an unlinked child's
  record names; judgement).

- [ ] **Step 5: Implement `children.py`.**
  - `child_self(spec, index)`: from `stream(seed, "child", index, "self")`: a band by `age_weights`, a sex by
    `female_share[band]`, and a date of birth evenly over the band's days before `spec.as_of`, so the child
    is under 18 on that day.
  - `_families(spec) -> dict[int, int | None]`, `@cache`: one pass over the child numbers in ascending order.
    For child `i`, from `stream(seed, "child", i, "parent")`, up to `parent_tries` candidates
    `j = rng.randrange(1, i)` (none when `i == 1`). The first `j` is taken for which all hold: not
    `is_child(spec, j)`; `_relation(spec, j) is None`; the person `_first_of_household(spec, j)[0]` has a
    given name; their age on the child's date of birth is within `parent_age_at_birth` for their sex; they
    have fewer than `max_children` children so far; and each child they have so far was born at least
    `min_sibling_gap_days` from this one. Otherwise None. Only lower numbers are ever read, so the result
    for `i` is the same in any larger cohort. `parent_of(spec, index)` reads it.
  - The child's `Person`, from `stream(seed, "child", index, "person")`. Linked: the parent's family name,
    address, Indigenous status and (PCC or HCC only) concession card; `_enrol(spec, index, household=j)`;
    the parent's Medicare card number (its first ten digits) with the individual reference number
    `[d for d in range(1, 10) if d != parent's][k]`, `k` the count of that parent's children with a lower
    patient number; None if the parent has no Medicare number; `relative_of`, `relation="child"`; next of
    kin the parent, with their patient number. Unlinked: own family name, street and card
    (`ids.medicare_card(rng) + "2"`), `_enrol(spec, index)`, Indigenous status and card from
    `simulate._status(rng, sex, 35, state)` (drawn as an adult of a parent's age would be: a stated
    simplification), next of kin a parent of the child's family name, a mother with probability
    `mother_named`. Both: a given name by sex, a middle name at `[identity].middle_name`, an IHI, gender
    equal to sex, a short form as preferred name at `[identity.preferred_name].short_form`, no death.
  - `draw_child`: for now a `PatientRecord` with the person, a usual GP and laboratory from `_enrol`, no
    conditions, medicines, registrations or episodes. Tasks 4 to 6 fill it.
  - `simulate.draw_cohort`: `draw_child(spec, i) if is_child(spec, i) else draw_patient(spec, i)[0]`.

- [ ] **Step 6: Run all gates.** Expected: PASS, the digest of Task 1 included.

- [ ] **Step 7: Commit** (`Draw children into households with a parent`).

### Task 4: Growth

**Files:**
- Create: `synthetichealthdata/data/growth_who.csv`, `growth_cdc.csv`, `synthetichealthdata/cohort/growth.py`,
  `tests/test_growth.py`, `research_notes/Children, November 2026/growth.md`
- Modify: `childdata.py`, `children.toml`

**Interfaces:**
- Produces: `childdata.growth_table() -> dict[tuple[str, str], tuple[tuple[float, float, float, float], ...]]`
  keyed by (chart, sex), rows (age in months, L, M, S) ascending; charts `"weight"`, `"height"`, `"head"`,
  `"bmi"`.
  `growth.value_at(chart: str, sex: str, months: float, z: float) -> float`;
  `growth.z_of(chart: str, sex: str, months: float, value: float) -> float`;
  `growth.centile(z: float) -> float` (0 to 100);
  `growth.Growth` (frozen dataclass: `z_height: float`, `z_weight: float`, `z_head: float`, `kind: str` in
  `steady`, `faltering`, `gaining`; `onset_months: float`; `change: float`, z-units in all for faltering, per
  year for gaining);
  `growth.draw_growth(rng: random.Random, cfg: dict[str, Any]) -> Growth`;
  `growth.measure(g: Growth, sex: str, months: float, rng: random.Random, cfg: dict[str, Any]) ->
  dict[str, float]` with keys `weight` (kg), `height` (cm; recumbent length under 24 months), and `head`
  (cm) under 24 months only.

- [ ] **Step 1: Research and data.** `growth.md`: which charts Australian practice uses and from what age
  (expected: WHO standards to 2 years, adopted by all jurisdictions in 2012; CDC 2000 charts from 2 to 18;
  confirm with a source such as the Royal Children's Hospital or a health department). Download the LMS
  tables from WHO and CDC: weight-for-age, length-for-age and head-circumference-for-age, 0 to 24 months
  (WHO); weight-for-age, stature-for-age and BMI-for-age, 24 to 240 months (CDC). Write them to the two CSV
  files with columns `chart,sex,months,L,M,S` and, as `localities.csv` does, `#` comment lines at the top
  giving each source URL, the date read and the terms of use. Add a licence notice for them to the
  manifest's `notices` in `export.py`. Also: the share of Australian children aged 5 to 17 who are
  overweight or obese (ABS National Health Survey 2022; note its cut-offs are not the CDC centiles), and any
  figure for faltering growth in infancy.

- [ ] **Step 2: Write the failing tests.**

```python
def test_the_tables_cover_birth_to_eighteen_for_both_sexes() -> None:
    for sex in ("female", "male"):
        for chart, first, last in (("weight", 0, 216), ("height", 0, 216), ("head", 0, 24), ("bmi", 24, 216)):
            for months in (first, (first + last) / 2, last):
                assert value_at(chart, sex, months, 0.0) > 0

def test_the_medians_are_the_published_ones() -> None:
    # WHO Child Growth Standards, weight-for-age at 12 months: median 9.6 kg (boys), 8.9 kg (girls).
    assert value_at("weight", "male", 12, 0.0) == pytest.approx(9.6, abs=0.1)
    assert value_at("weight", "female", 12, 0.0) == pytest.approx(8.9, abs=0.1)
    # Add two anchors read from the CDC percentile tables (stature at 10 years, BMI at 10 years), each
    # with the table it was read from in a comment.

def test_a_value_and_its_z_score_round_trip() -> None:
    for chart, months in (("weight", 3.5), ("height", 23.9), ("height", 24.0), ("bmi", 130.0), ("head", 9)):
        for z in (-2.5, -0.4, 0.0, 1.3, 2.8):
            assert z_of(chart, "female", months, value_at(chart, "female", months, z)) == pytest.approx(z, abs=1e-6)
    assert centile(0.0) == pytest.approx(50.0) and centile(1.645) == pytest.approx(95.0, abs=0.1)

def test_a_steady_child_keeps_to_their_centile_and_some_children_cross() -> None:
    cfg = childdata.parameters()["growth"]
    rng = random.Random(7)
    drawn = [draw_growth(rng, cfg) for _ in range(4000)]
    kinds = Counter(g.kind for g in drawn)
    assert kinds["faltering"] / 4000 == pytest.approx(cfg["faltering"], abs=0.01)
    assert kinds["gaining"] / 4000 == pytest.approx(cfg["gaining"], abs=0.015)
    for g in drawn[:300]:
        zs = [z_of("weight", "male", m, measure(g, "male", m, rng, cfg)["weight"]) for m in (2, 4, 6, 12, 18)]
        if g.kind == "steady":
            assert max(zs) - min(zs) < 0.67      # within one centile band of the chart
        if g.kind == "faltering" and g.onset_months < 6:
            assert zs[0] - zs[-1] > 1.0

def test_as_many_children_are_overweight_as_the_survey_found() -> None:
    cfg = childdata.parameters()["growth"]
    rng = random.Random(11)
    over = 0
    for _ in range(4000):
        g, months = draw_growth(rng, cfg), rng.uniform(60, 215)
        m = measure(g, "female", months, rng, cfg)
        over += z_of("bmi", "female", months, m["weight"] / (m["height"] / 100) ** 2) >= 1.036  # 85th centile
    assert over / 4000 == pytest.approx(cfg["overweight_share"], abs=0.04)

def test_a_newborn_and_a_seventeen_year_old_can_be_measured() -> None:
    cfg, rng = childdata.parameters()["growth"], random.Random(3)
    g = draw_growth(rng, cfg)
    assert set(measure(g, "male", 0.0, rng, cfg)) == {"weight", "height", "head"}
    assert set(measure(g, "male", 215.9, rng, cfg)) == {"weight", "height"}
```

- [ ] **Step 3: Run.** Expected: FAIL, no module `growth`.

- [ ] **Step 4: Implement.** `[growth]` in `children.toml`: `overweight_share` (cited), `weight_z_mean` and
  `weight_z_sd` (fitted so the test's share meets `overweight_share`; say so in the comment, as a calibrated
  knob), `correlation` of the height and weight z-scores (cited or a judgement), `faltering`, `gaining`
  (shares), `faltering_drop`, `gain_per_year`, `measurement_sd = { weight, height, head }`.
  - LMS: `value = M * (1 + L*S*z) ** (1/L)`, or `M * exp(S*z)` when `L == 0`; `z_of` its inverse. Rows are
    interpolated linearly in age. WHO below 24 months, CDC from 24; `height` under 24 is recumbent length.
  - A child's z-score for weight at an age: `z_weight`, less `change` spread over the six months from
    `onset_months` for `faltering` (onset in the first 18 months), plus `change` a year from
    `onset_months` for `gaining` (onset between 4 and 12 years). Height and head keep their z-score.
  - `measure` adds one draw of `measurement_sd` to each value and rounds weight to 0.01 kg under 24 months
    and 0.1 kg after, height and head to 0.1 cm.
  - `centile` from `math.erf`.

- [ ] **Step 5: Run all gates.** Expected: PASS.

- [ ] **Step 6: Commit** (`Growth charts and a child's growth along them`).

### Task 5: Immunisations since birth

**Files:**
- Create: `synthetichealthdata/data/immunisation.toml`, `synthetichealthdata/cohort/immunisation.py`,
  `tests/test_immunisation.py`, `research_notes/Children, November 2026/immunisation.md`
- Modify: `model.py`, `childdata.py`, `children.toml`

**Interfaces:**
- Produces, in `model.py`:

```python
@dataclass(frozen=True)
class Immunisation:
    given: date
    vaccine: str            # the schedule's key, e.g. "dtpa_hepb_ipv_hib"
    label: str              # what it protects against, in words
    dose: int               # its number in the series
    point: str              # the schedule point it belongs to: "birth", "2 months", "year 7", "influenza 2026"
    brand: str
    setting: str            # practice, other_provider, school or hospital
    batch: str | None = None        # practice doses within the history only
    site: str | None = None         # likewise; None for an oral vaccine
    given_by: Clinician | None = None
    encounter_id: str | None = None
```

  `PatientRecord.immunisations: tuple[Immunisation, ...] = ()` (oldest first) and
  `PatientRecord.immunisation_status: str = "not_applicable"` (`recorded`, `none_recorded`, `declined`;
  `not_applicable` for an adult, whose immunisations this work does not draw).
- `childdata.schedule() -> tuple[dict[str, Any], ...]`: the `[[dose]]` rows of `immunisation.toml`.
- `immunisation.due(birth: date, indigenous: bool, state: str, on: date, rows) -> list[dict[str, Any]]`: the
  rows this child was due by `on`, each with a `"due": date` added, oldest first.
- `immunisation.draw_immunisations(rng: random.Random, birth: date, indigenous: bool, state: str,
  history_start: date, end: date, cfg: dict[str, Any], rows) -> tuple[tuple[Immunisation, ...], str]`: the
  entries and the status. Practice doses within the history carry `batch` and `site`; `given_by` and
  `encounter_id` are filled by Task 6.
- `immunisation.fully_immunised(entries: Sequence[Immunisation], birth: date, indigenous: bool, state: str,
  months: int, rows) -> bool`: every dose due by that age was given by that age plus three months.
- `immunisation.next_due(entries, birth, indigenous, state, after: date, rows) -> tuple[date, str] | None`.

- [ ] **Step 1: Research.** `immunisation.md`, from the Australian Immunisation Handbook, the NIP schedule
  pages and their archived versions, and NCIRS's "History of immunisation in Australia" tables: every
  funded childhood dose from 2008 to November 2026, with the date each change took effect and the brand
  supplied in each period, including state differences (rotavirus brand before 2017; state meningococcal B
  programs; hepatitis A and the extra pneumococcal dose for Aboriginal and Torres Strait Islander children
  in Qld, NT, SA and WA). Expected, to be confirmed with citations and corrected where wrong: 7-valent
  pneumococcal to mid-2011, 13-valent from then, 20-valent from 1 September 2025; MMRV at 18 months from
  July 2013; meningococcal ACWY at 12 months from July 2018, with the third pneumococcal dose moved to 12
  months; meningococcal B for Aboriginal and Torres Strait Islander infants from July 2020; one HPV dose
  from February 2023; infant RSV immunisation from 2025. Then: AIR coverage at 12, 24 and 60 months
  (latest year), timeliness of doses (NCIRS annual coverage reports), the share of doses given by general
  practice against councils and others, by state if available, hepatitis B birth-dose uptake, influenza
  uptake in children 6 months to under 5, adolescent coverage for the school doses, and what "declined" or
  "no immunisations recorded" looks like in a GP record now that objection is no longer registered.
  Medically at-risk doses are **not** drawn here: no child has a condition until pull request 2. Say so in
  the note.

- [ ] **Step 2: Write `immunisation.toml`.** One `[[dose]]` per dose per era:
  `vaccine`, `label`, `dose`, `point`, `due_days` (age when due), `brands` (name to weight), and optionally
  `from` and `until` (dates: the row applies to doses **due** in `[from, until)`; a first era has no `from`,
  so births before 2008 take the schedule of 2008), `who` (`"all"` default, or `"indigenous"`), `states`
  (default all), `oral = true`, `setting` (default `"practice"`; `"hospital"` for the birth dose,
  `"school"` for year 7 and year 10). Each row or group of rows has its source in a comment. Influenza is
  one `[influenza]` table: `from`, `months` (April to June), `ages_days`, `brands`, and uptake by age from
  `children.toml`.

  ```toml
  # shortcut: births before 2008 take the schedule of 2008; add earlier eras if a cohort dated before 2026
  # must be exact.
  ```

- [ ] **Step 3: Write the failing tests** (`rows = childdata.schedule()`,
  `cfg = childdata.parameters()["immunisation"]`):

```python
def test_the_schedule_is_whole() -> None:
    for row in rows:
        assert row["brands"] and sum(row["brands"].values()) == pytest.approx(1.0)
        assert "from" not in row or "until" not in row or row["from"] < row["until"]
    # At every date from 2008, each (vaccine, dose, who, state) has at most one row in force.
    for day in (date(y, m, 15) for y in range(2008, 2027) for m in (1, 7)):
        for state in ZONES:
            due_then = [(r["vaccine"], r["dose"]) for r in due(day, True, state, day + timedelta(days=7000), rows)]
            assert len(due_then) == len(set(due_then))

def test_a_dose_follows_the_schedule_of_the_day_it_was_due() -> None:
    def brand_at_2_months(birth: date) -> set[str]:
        return {b for r in due(birth, False, "NSW", birth + timedelta(days=90), rows)
                if r["vaccine"].startswith("pneumococcal") for b in r["brands"]}
    old, middle, new = (brand_at_2_months(date(y, 3, 1)) for y in (2009, 2018, 2026))
    assert old.isdisjoint(middle) and middle.isdisjoint(new)       # 7-valent, 13-valent, 20-valent
    at_12 = lambda birth: {r["vaccine"] for r in due(birth, False, "NSW", birth + timedelta(days=400), rows)}
    assert "meningococcal_acwy" in at_12(date(2019, 1, 1)) and "meningococcal_acwy" not in at_12(date(2012, 1, 1))
    extra = lambda ind: {r["vaccine"] for r in due(date(2022, 1, 1), ind, "NT", date(2026, 1, 1), rows)}
    assert extra(True) > extra(False)

def test_the_whole_history_is_there_whatever_the_length_of_the_cohorts() -> None:
    birth, end = date(2010, 5, 20), date(2026, 11, 1)
    def history(start: date) -> tuple[Immunisation, ...]:
        return draw_immunisations(random.Random(5), birth, False, "VIC", start, end, cfg, rows)[0]
    short, long = history(date(2026, 5, 1)), history(date(2006, 1, 1))
    assert [(i.given, i.vaccine, i.dose, i.brand, i.setting) for i in short] == [
        (i.given, i.vaccine, i.dose, i.brand, i.setting) for i in long]
    assert min(i.given for i in long) >= birth and max(i.given for i in long) <= end
    for i in short:
        assert (i.batch is not None) == (i.setting == "practice" and i.given >= date(2026, 5, 1))
    assert list(short) == sorted(short, key=lambda i: i.given)

def test_coverage_is_what_the_register_reports() -> None:
    rng, end = random.Random(9), date(2026, 11, 1)
    for months, key in ((12, "at_12_months"), (24, "at_24_months"), (60, "at_60_months")):
        births = [end - timedelta(days=rng.randint(months * 31 + 100, months * 31 + 700)) for _ in range(3000)]
        full = sum(
            fully_immunised(draw_immunisations(rng, b, False, "NSW", b, end, cfg, rows)[0], b, False, "NSW", months, rows)
            for b in births)
        assert full / 3000 == pytest.approx(cfg["coverage"][key], abs=0.03)

def test_statuses_and_no_dose_on_a_day_the_practice_is_shut() -> None:
    rng, end, seen = random.Random(2), date(2026, 11, 1), Counter()
    for _ in range(3000):
        entries, status = draw_immunisations(rng, date(2021, 2, 28), False, "QLD", date(2023, 11, 1), end, cfg, rows)
        seen[status] += 1
        assert (status == "recorded") == bool(entries)
        assert all(is_working_day(i.given) for i in entries if i.setting == "practice")
        assert len({(i.vaccine, i.dose, i.point) for i in entries}) == len(entries)
    assert seen["declined"] and seen["none_recorded"] and seen["recorded"] > 2700

def test_a_newborn_a_leap_day_birth_and_a_cohort_of_long_ago() -> None:
    end = date(2026, 11, 1)
    for birth in (end, end - timedelta(days=3), date(2024, 2, 29)):
        entries, status = draw_immunisations(random.Random(1), birth, True, "WA", birth, end, cfg, rows)
        assert status in ("recorded", "none_recorded", "declined")
    old = draw_immunisations(random.Random(1), date(1998, 4, 2), False, "TAS", date(2012, 6, 1), date(2015, 6, 1), cfg, rows)
    assert old[1] in ("recorded", "none_recorded", "declined")
```

- [ ] **Step 4: Run.** Expected: FAIL, no module `immunisation`.

- [ ] **Step 5: Implement.** `[immunisation]` in `children.toml`: `kinds = { on_time, late, partial, none }`
  (shares), `declined_of_none`, `delay_days = { on_time = [median, sigma], late = [...], partial = [...] }`
  (log-normal), `skip = { partial = <chance a dose is never given> }`, `elsewhere` (share of children whose
  doses another provider gives), `birth_dose`, `influenza_uptake` by age, `school_recorded`, and `[immunisation.coverage]`
  `at_12_months`, `at_24_months`, `at_60_months` (the cited AIR figures the kinds and delays are fitted to;
  say in the comments which values are fitted knobs).
  - A child is one kind for life. A dose is given on `working_day(due + delay)` if that is on or before
    `end`, else not yet; doses of one schedule point are given on one day. `none`: no entries; status
    `declined` for `declined_of_none` of them, else `none_recorded`.
  - Setting: the row's, except that a practice dose is `other_provider` for a child of the `elsewhere`
    kind. Doses with `setting == "school"` are kept with probability `school_recorded`.
  - `batch` (two capital letters and four digits, from the stream: never a real batch number) and `site`
    ("left anterolateral thigh" or "right anterolateral thigh" under 12 months, "left deltoid" or "right
    deltoid" after; None when `oral`) only for a practice dose given on or after `history_start`.
  - Draw every random number a dose needs whether or not it is used, so that `history_start` changes detail
    only (the test above holds this).

- [ ] **Step 6: Run all gates.** Expected: PASS.

- [ ] **Step 7: Commit** (`Immunisations since birth, by the schedule of the day`).

### Task 6: The nurse's visits and notes, and the whole child

**Files:**
- Create: `synthetichealthdata/cohort/nurse_visits.py`, `tests/test_nurse_visits.py`
- Modify: `children.py` (`draw_child`), `children.toml`

**Interfaces:**
- Consumes: Tasks 2, 4 and 5.
- Produces: `nurse_visits.immunisation_visits(rng: random.Random, record: PatientRecord, growth: Growth,
  nurses: tuple[Clinician, ...], zone: ZoneInfo, history_start: date, end: date, cfg: dict[str, Any], rows)
  -> PatientRecord`: the record with its encounters, observations and documents, and each practice dose of
  the history given its `given_by` and `encounter_id`. Observation kinds `weight` (kg), `height` (cm),
  `head_circumference` (cm). Encounter `reason="immunisation"`. Document `kind="progress_note"`,
  `title="Immunisation"`, id `f"{person.id}-IMM-{n}"`, author the nurse.

- [ ] **Step 1: Write the failing tests** (fixture `children`: the under-18 records of
  `draw_cohort(CohortSpec(seed=5, patients=1500))`):

```python
def test_every_practice_dose_of_the_history_has_its_visit_and_its_note(children) -> None:
    start = date(2026, 11, 1) - timedelta(days=round(3 * 365.25))
    seen = 0
    for r in children:
        notes = {d.id: d for d in r.documents}
        visits = {e.id: e for e in r.encounters}
        for i in r.immunisations:
            detailed = i.setting == "practice" and i.given >= start
            assert (i.encounter_id is not None) == detailed == (i.given_by is not None)
            if detailed:
                seen += 1
                visit = visits[i.encounter_id]
                assert visit.when.date() == i.given and visit.reason == "immunisation"
                assert visit.clinician == i.given_by and i.given_by.role == "practice_nurse"
                assert i.given_by.practice == r.gp.practice
                note = notes[visit.document_id]
                assert note.author == i.given_by and i.brand in note.text and i.batch in note.text
                assert {"vaccine": i.vaccine, "dose": i.dose, "brand": i.brand, "batch": i.batch,
                        "site": i.site} in note.facts["immunisations"]
        assert len(visits) == len({e.when.date() for e in visits.values()}) == len(notes)
    assert seen > 500

def test_a_note_states_the_measurements_of_its_own_visit(children) -> None:
    measured = 0
    for r in children:
        for d in r.documents:
            taken = {o.kind: o.value for o in r.observations if o.document_id == d.id}
            assert taken.get("weight") == d.facts.get("weight_kg")
            assert taken.get("height") == d.facts.get("height_cm")
            assert taken.get("head_circumference") == d.facts.get("head_circumference_cm")
            if "weight" in taken:
                measured += 1
                assert f"{taken['weight']} kg" in d.text and 0 <= d.facts["weight_centile"] <= 100
                months = (d.written.date() - r.person.birth_date).days / 30.4375
                assert ("head_circumference" in taken) == (months < 24)
    assert measured > 300

def test_a_note_says_what_is_due_next_or_overdue(children) -> None:
    late = 0
    for r in children:
        for d in r.documents:
            due = d.facts["next_due"]
            assert due is None or (date.fromisoformat(due["date"]) > d.written.date() and due["point"] in d.text)
            late += d.facts["overdue_days"] > 30 and "catch-up" in d.text.lower()
    assert late

def test_nothing_is_dated_outside_a_life_or_the_history() -> None:
    for years in (0.1, 20.0):
        spec = CohortSpec(seed=8, patients=300, child_share=1.0, history_years=years)
        start = spec.as_of - timedelta(days=round(years * 365.25))
        for r in draw_cohort(spec):
            assert all(i.given >= r.person.birth_date for i in r.immunisations)
            for e in r.encounters:
                assert max(start, r.person.birth_date) <= e.when.date() <= spec.as_of
            assert all(o.taken.date() >= r.person.birth_date for o in r.observations)

def test_a_child_is_the_same_child_again() -> None:
    spec = CohortSpec(seed=5, patients=200)
    assert draw_cohort(spec) == draw_cohort(spec)
```

- [ ] **Step 2: Run.** Expected: FAIL, no module `nurse_visits`.

- [ ] **Step 3: Implement.** `[nurse_visits]` in `children.toml`: `measured` (the chance a child is weighed
  and measured at an immunisation visit; a knob unless Task 2's research found a figure), by age if the
  research supports it.
  - One visit per day on which practice doses of the history were given, between 9:00 and 16:45 on the
    quarter hour, with a nurse of the child's practice drawn per visit; numbered `-V001` upward in date
    order, as `visits.visits` numbers them.
  - Measurements from `growth.measure` at the child's age that day; observations carry the encounter's and
    the note's id.
  - The note, rendered from the record and never the source of it, in this order: age in words ("4 months",
    "4 years 2 months"); each vaccine as `"{label} ({brand}), dose {dose}, batch {batch}, {site}"` or
    `"..., oral"`; measurements with centiles (`"Weight 6.84 kg (48th centile)"`, and from 24 months the BMI
    centile); `"Observed for 15 minutes. No immediate reaction."`; when the doses were more than 30 days
    overdue, a line beginning `"Catch-up:"` naming the schedule point and the weeks overdue; then
    `"Next immunisations due {date} ({point})."` from `immunisation.next_due`, or `"No further childhood
    immunisations due."`. Facts: `immunisations` (list of vaccine, dose, brand, batch, site), `weight_kg`,
    `height_cm`, `head_circumference_cm`, `weight_centile`, `height_centile`, `bmi_centile` (absent when not
    measured), `overdue_days`, `next_due` (`{"date", "point"}` or None).
  - `draw_child` (in `children.py`): after the person, in order: `draw_growth` from
    `stream(seed, "child", index, "growth")`; `draw_immunisations` from `(..., "immunisation")` with
    `indigenous = status in ("1", "2", "3")`; `immunisation_visits` from `(..., "visits")`, with
    `history_start = max(spec.as_of - history, birth)`.

- [ ] **Step 4: Run all gates.** Expected: PASS.

- [ ] **Step 5: Commit** (`The nurse's immunisation visits, measurements and notes`).

### Task 7: Write it out: context, database format 7, manifest

**Files:**
- Modify: `synthetichealthdata/cohort/export.py`, `database.py`, `docs/cohort.md` (the sections on
  `context.jsonl` and on the database's format and tables)
- Test: `tests/test_database.py`, `tests/test_children.py`

**Interfaces:**
- Produces: `context.jsonl`: `"immunisation_status"` and `"immunisations"` (a list of `given`, `vaccine`,
  `label`, `dose`, `point`, `brand`, `setting`, `batch`, `site`, `given_by` (titled name or null),
  `encounter_id`), oldest first. `database.FORMAT = 7`. Manifest keys `children`
  (`{"total": n, "with_parent_in_cohort": m}`) and `immunisations` (count).

- [ ] **Step 1: Write the failing tests.** In `tests/test_database.py`, a second fixture `written_mixed`
  writing `CohortSpec(seed=5, patients=300)` (children included), and:

```python
def test_format_7_holds_children_their_nurse_and_their_immunisations(written_mixed) -> None:
    out, records = written_mixed
    db = _open(out)
    assert db.execute("PRAGMA user_version").fetchone()[0] == 7
    given = sum(len(r.immunisations) for r in records)
    assert db.execute("SELECT count(*) FROM immunisation").fetchone()[0] == given > 0
    newest_first = [row[0] for row in db.execute(
        "SELECT given FROM immunisation_history WHERE patient_id = ?", (child_id,))]
    assert newest_first == sorted(newest_first, reverse=True) and len(newest_first) > 1
    assert db.execute("SELECT count(*) FROM clinician WHERE role = 'practice_nurse'").fetchone()[0] > 0
    assert db.execute("SELECT count(*) FROM patient WHERE relation = 'child'").fetchone()[0] > 0
    assert db.execute("SELECT count(*) FROM observation WHERE kind = 'head_circumference'").fetchone()[0] > 0
    assert {r[0] for r in db.execute("SELECT DISTINCT immunisation_status FROM patient")} >= {
        "recorded", "not_applicable"}
    manifest = json.loads((out / "manifest.json").read_text())
    assert manifest["children"]["total"] == sum(r.person.age_on(date(2026, 11, 1)) < 18 for r in records)
    assert 0 < manifest["children"]["with_parent_in_cohort"] <= manifest["children"]["total"]
    assert manifest["immunisations"] == given
    assert manifest["relatives"] == sum(r.person.relation in ("twin", "same_name") for r in records)
```

  (`child_id`: any patient with more than one immunisation.) Extend the existing
  `test_the_text_files_are_what_the_database_gives` and `test_same_seed_same_digest` to run on
  `written_mixed` too, and add `"children"` to the JSON-valued manifest keys in
  `test_the_file_says_it_is_synthetic`, with one more value in its `INSERT INTO manifest`.
  In `tests/test_children.py`:

```python
def test_identity_noise_leaves_children_writable(tmp_path: Path) -> None:
    spec = CohortSpec(seed=6, patients=200, identity_noise=1.0)
    records = draw_cohort(spec)
    assert all(not r.registrations for r in records if r.person.age_on(spec.as_of) < 18)
    manifest = write_cohort(records, spec, tmp_path, letters_hl7=True, hl7_profile="strict")
    assert manifest["children"]["total"] > 0
```

- [ ] **Step 2: Run.** Expected: FAIL (`user_version` is 6; no `immunisation` table).

- [ ] **Step 3: Implement.**
  - `export.context_of`: the two keys above. Manifest: `children`, `immunisations`; `relatives` counts
    `relation in ("twin", "same_name")` only, as before children. Check that
    `"relatives"`'s description in `docs/cohort.md` still reads true.
  - `database.py`: `FORMAT = 7`. `clinician` gains `role TEXT NOT NULL CHECK (role IN ('doctor',
    'practice_nurse'))`. `patient.relation` allows `'child'`; `patient` gains `immunisation_status TEXT NOT
    NULL CHECK (immunisation_status IN ('recorded', 'none_recorded', 'declined', 'not_applicable'))`.
    `observation.kind` allows `'height'` and `'head_circumference'`. `manifest` gains `children TEXT NOT
    NULL` and `immunisations INTEGER NOT NULL`, in the order `manifest.json` has them. New:

    ```sql
    CREATE TABLE immunisation (
        patient_id TEXT NOT NULL REFERENCES patient (id),
        n INTEGER NOT NULL,
        given TEXT NOT NULL,
        vaccine TEXT NOT NULL,
        label TEXT NOT NULL,
        dose INTEGER NOT NULL,
        point TEXT NOT NULL,
        brand TEXT NOT NULL,
        setting TEXT NOT NULL CHECK (setting IN ('practice', 'other_provider', 'school', 'hospital')),
        batch TEXT,
        site TEXT,
        given_by_id INTEGER REFERENCES clinician (id),
        encounter_id TEXT REFERENCES encounter (id),
        PRIMARY KEY (patient_id, n)
    ) STRICT;
    CREATE VIEW immunisation_history AS
        SELECT * FROM immunisation ORDER BY patient_id, given DESC, vaccine;
    ```

    `n` counts oldest first. Add `"immunisation": "patient_id, n"` to `KEYS`, so the content digest covers it.
  - `docs/cohort.md`: "now `7`", one sentence on what format 7 added, the new table and view in the table
    of tables, the new `context.jsonl` keys. The view exists because a reader shows immunisations newest
    first (the maintainer, 2026-11-30).

- [ ] **Step 4: Run all gates.** Expected: PASS.

- [ ] **Step 5: Commit** (`Database format 7: children, nurses, immunisations`).

### Task 8: ReportTriage, documents and the final gate

**Files:**
- Modify: `docs/cohort.md`, `README.md`, `docs/user/manual/runbook.md`, `docs/ROADMAP.md`, `docs/HANDOVER.md`,
  `synthetichealthdata/cohort/practice.py` (docstrings that say "adult patients"),
  `synthetichealthdata/data/cohort.toml` (the comment above `[practice]` and "Who the patients are")
- Other repository: `/Users/hherb/src/ReportTriage/src/report_triage/adapters/cohort_database.py:36`

- [ ] **Step 1: ReportTriage.** On a branch there, add 7 to `DATABASE_FORMATS`; check what else in its
  reader names a column or a `relation` value that format 7 changed. Draw
  `uv run python -m synthetichealthdata.cohort out/children --patients 300 --seed 1` here and run
  ReportTriage's check on it as `.claude/skills/finalcheck` describes, in both HL7 profiles and with
  `--identity-noise 1`. Record in `docs/cohort.md`, "Checked against ReportTriage", what it read and what it
  did with the children (it has rules for a child's results; this pull request sends none). **Stop and ask
  the maintainer before pushing either branch or opening either pull request.**

- [ ] **Step 2: `docs/cohort.md`.** A section "Children" stating what is drawn and from which source, with
  each judgement and knob named as such, in the manner of the sections beside it: who is a child and how
  many; parents and households, with the linked share of a 300- and a 5,000-patient cohort as measured;
  the practice nurse; growth; immunisations (eras, coverage as measured against the register's figures,
  settings). Rewrite "What it does not do yet", "Children": no acute visits, conditions, medicines,
  allergies, results or letters for a child until pull requests 2 to 4; no deaths in childhood; no twins
  among children; one parent linked, never two; children's Aboriginal and Torres Strait Islander share
  follows their parents' and so is below the ABS figure for children (give it); gender equals sex under 18;
  no medically at-risk doses; identity noise does not reach children; the schedule before 2008 is that of
  2008; a patient is a child or an adult for the whole history.

- [ ] **Step 3: The other documents.** README ("A cohort is a set of adult patients", the quick start's
  counts, "What is modelled"); runbook (`--child-share`, the new content of each file); ROADMAP (move
  "Children" from "Decisions owed" to a section of its own listing pull requests 2 to 4 as open items, and
  this one under Done; add `tests/` and module line counts only if they changed a figure it states);
  HANDOVER (state, database format 7, the test count as `uv run pytest -q` reports it, ReportTriage's
  pull request as a merge-order dependency, "Next"). `grep -rn "adult" README.md docs synthetichealthdata
  --include="*.md" --include="*.py" --include="*.toml"` and correct each line that children made false.
  `grep -rn "264" docs README.md` for the old test count.

- [ ] **Step 4: Run all gates**, then draw the 300-patient cohort once more and read one child's
  `context.jsonl` line and notes end to end as a GP would: notes, immunisations newest first, growth.
  Report anything that reads wrong to the maintainer rather than tuning a parameter.

- [ ] **Step 5: Commit** (`Document children in the cohort`).
