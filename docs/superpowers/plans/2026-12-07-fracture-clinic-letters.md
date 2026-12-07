# Fracture Clinic Letters Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A child whose fracture a GP refers to the fracture clinic gets a letter from the clinic
after each visit, to the GP who referred.

**Architecture:** A new pure module `cohort/child_letters.py` finds each referral in the GP's
notes (facts `action == "refer"`), draws the clinic's visits from a stream of its own, and
renders one `specialist_letter` per visit from `data/child_letters.toml`. `draw_child` adds them
to the record. `hl7_letters.encode_letter` names the letter's recipient instead of insisting on
the patient's GP.

**Tech Stack:** Python 3.11+, tomllib, pytest, uv.

**Spec:** `docs/superpowers/specs/2026-12-07-fracture-clinic-letters-design.md`

## Global Constraints

- Gates before each commit: `uv run ruff check && uv run ruff format --check && uv run mypy && uv run pytest -q`.
- No database format change; `acute_visits.py`, `identity.py`, `narrate.py` are not touched.
- Every parameter in `child_letters.toml` cites RCH (or Lurie for the ankle's sport) or is marked
  a judgement; wording quotes the design's lines.
- The letters draw only from `stream(spec.seed, "child", index, "letters")`.
- Inline docs a junior contributor can follow; new files under 500 lines.

## Review Focus

- A fracture referred at the review (`-ACU-nR`, `results` list) as well as at a result contact
  (`-ACU-nC`, `result_of`): both bring letters. Test in Task 2.
- A clinic visit on or after `as_of`: its letter is absent, the earlier letter still names its
  date. Test in Task 2.
- A referral by a GP other than the child's own: the letter and its HL7 message name that GP.
  Tests in Tasks 1 and 3.
- A missed fracture, a buckle fracture, no fracture: no letter. Test in Task 3.
- A child without a referral is unchanged by the new code. Test in Task 3.

---

### Task 1: A letter's message names its recipient

**Files:**
- Modify: `synthetichealthdata/cohort/hl7_letters.py` (`encode_letter`: the check at line 46,
  `prd("IR", gp)`, OBR-16 `_clinician(gp)`, `_pv1(record.gp)`)
- Test: `tests/test_hl7.py`

**Interfaces:**
- Produces: `encode_letter(record, doc, strict)` names `doc.recipient or record.gp` in PRD (IR),
  OBR-16 and PV1; MSH's receiving facility stays `record.gp.practice` (same practice).

- [ ] **Step 1: Write the failing test** `test_a_letter_names_its_recipient_when_another_gp_referred`:
  take an adult record with a `specialist_letter` (from the module's existing cohort fixture),
  make `other = replace(record.gp, given="Other", family="Doctor", provider_number="2222222A")`,
  `doc = replace(letter, recipient=other)`; for `strict` in (False, True) assert the PRD segment
  with role IR, OBR field 16 and PV1 contain `other.provider_number` and not
  `record.gp.provider_number`.
- [ ] **Step 2: Run** `uv run pytest tests/test_hl7.py -k recipient -q`; expected FAIL with
  `ValueError: ... a letter is sent to the patient's GP`.
- [ ] **Step 3: Implement**: `gp = doc.recipient or record.gp`, drop the `ValueError` check, use
  `gp` in the three places; one-line comment as in `hl7.py:338`. Update the docstring.
- [ ] **Step 4: Run** `uv run pytest tests/test_hl7.py -q`; expected PASS (adults' letters
  unchanged: their recipient is the patient's GP).
- [ ] **Step 5: Commit** `hl7_letters.py`, `tests/test_hl7.py`.

### Task 2: The fracture clinic's letters, as a pure module

**Files:**
- Create: `synthetichealthdata/data/child_letters.toml`, `synthetichealthdata/cohort/child_letters.py`
- Modify: `synthetichealthdata/cohort/childdata.py` (add `letters()`, cached like `acute()`)
- Test: `tests/test_child_letters.py`

**Interfaces:**
- Consumes: Task 1 (encoding letters to another GP).
- Produces:
  - `childdata.letters() -> dict[str, Any]`: the whole of `child_letters.toml`.
  - `CHILDRENS_HOSPITAL = "Synthetic Children's Hospital {state}"` in `child_letters.py`.
  - `@dataclass(frozen=True) class Referral: n: str; outcome: str; first_seen: date;
    referred: date; referrer: Clinician` (n the illness's number, as in `-IMG-n`).
  - `referrals(record: PatientRecord, fractures: Collection[str]) -> list[Referral]`: from notes
    whose facts have `action == "refer"`; the report is `result_of` (`-ACU-nC`) or the
    `-IMG-` id in `results` (`-ACU-nR`); `outcome` is that report's facts; `first_seen` the day
    of the note named by `first_visit` or `review_of`; only outcomes in `fractures`.
  - `fracture_letters(rng: random.Random, record: PatientRecord, zone: ZoneInfo, as_of: date,
    cfg: dict[str, Any]) -> tuple[Document, ...]`: `cfg` is `childdata.letters()`.

**`child_letters.toml` shape** (`[fracture_clinic]` with `clinic`, `signed`; one table per
finding key, `distal_radius_fracture` and `distal_fibula_fracture`, each with `label` (as the
film's `finding`), `cast` (what the GP applied: "below-elbow backslab", "below-knee backslab")
and `[[...visits]]` rows of `days = [low, high]` after the referral, `xray`, `management`,
`advice` (may be empty), `next` (the reason for the next visit, absent on the last row),
`discharged` (true on the last row)). Values, from the design's "Design" and "Decided":
- radius: visit 1 `days = [2, 7]` (judgement inside RCH's "within 7 days"), X-ray in plaster,
  position maintained, backslab completed to a below-elbow cast "to stay on for 6 weeks from
  {referred}", next "removal of the cast and an X-ray"; visit 2 `days = [42, 42]`, cast off, X-ray
  out of plaster healed, "Gradual return to sport 4 to 6 weeks after removal of the cast",
  discharged.
- fibula: visit 1 `days = [7, 10]`, X-ray position maintained, below-knee cast, non-weight
  bearing with crutches, next "removal of the cast and an X-ray"; visit 2 `days = [28, 28]`,
  cast off, X-ray healed, "Weight bearing as tolerated; gradual return to sport over the next 2
  weeks" (judgement, Lurie), discharged.
Each comment quotes its source line from the design.

- [ ] **Step 1: Write the failing tests** in `tests/test_child_letters.py`, on a module fixture
  `children_tested(CohortSpec(seed=13, patients=1500))` (from `tests.test_acute_tests`) with
  `fracture_letters` applied by the test (Task 3 wires it in):
  - `test_each_referral_brings_a_letter_per_visit`: for every `Referral` of every child, the
    letters are `len(cfg[outcome]["visits"])` minus those whose day is `>= as_of`; ids
    `<pid>-FRX-<n>-<v>`; visit days within `referred + days` (moved to a working day) and in
    order; there are referrals of both outcomes and both note kinds (`C` and `R`).
  - `test_a_letter_goes_to_the_gp_who_referred`: `recipient == referral.referrer`; at least one
    referrer is not `record.gp`.
  - `test_a_letter_states_the_record`: the text contains the label, `_day(first_seen)`,
    `_day(referred)` and, but on the last visit, `_day` of the next visit; `facts` hold `fracture`,
    `first_seen`, `referred`, `visit`, `xray`, `management`, `plan`, `next_visit` (None on the
    last), `discharged` (True only on the last), each as stated in the text.
  - `test_a_visit_after_the_as_of_date_is_not_written`: with `as_of` set to the day after a
    first visit, only letter 1 is returned and it still names visit 2's date.
- [ ] **Step 2: Run** `uv run pytest tests/test_child_letters.py -q`; expected FAIL (import error).
- [ ] **Step 3: Implement** the toml, `childdata.letters()` and `child_letters.py`. Draw per
  referral, in referral order: the clinic doctor (`rendering._person(rng, clinic)`) once, then
  each visit's day (`working_day(referred + timedelta(rng.randint(*days)))`), then each letter's
  time (`rendering._moment`). Name the child with `rendering.patient_named(record, clinic, day)`.
  The letter follows the design's sketch; the plan line is "Review in fracture clinic on {date},
  for {next}." or "Discharged from fracture clinic."; the signature `signed`.
- [ ] **Step 4: Run** the tests; expected PASS.
- [ ] **Step 5: Commit** the four files.

### Task 3: A child's record carries the letters

**Files:**
- Modify: `synthetichealthdata/cohort/children.py` (after `acute_visits`, before the diabetes branch)
- Test: `tests/test_child_letters.py`

**Interfaces:**
- Consumes: `fracture_letters`, `childdata.letters()` (Task 2).

- [ ] **Step 1: Write the failing tests**:
  - `test_the_cohort_carries_the_letters`: on `children_tested(...)` (now drawn with letters),
    every referral's letters are in `record.documents`, sorted by `written`; a child whose wrist
    film shows a buckle fracture or none, or whose fracture was missed (no `refer` note), has no
    `-FRX-` document.
  - `test_letters_move_no_other_draw`: draw the same spec with `child_letters.fracture_letters`
    monkeypatched to return `()`; every record equals the real one once its `-FRX-` documents
    are removed.
  - `test_the_letters_are_in_the_feed`: `write_cohort(..., letters_hl7=True)` on a few children
    with letters; `letters.hl7` and `cohort.sqlite` hold a REF^I12 for each `-FRX-` id, and one
    from another GP names that GP in PRD (IR).
- [ ] **Step 2: Run**; expected FAIL (no letters in the record).
- [ ] **Step 3: Implement**: `letters = fracture_letters(stream(spec.seed, "child", index,
  "letters"), record, zone, spec.as_of, childdata.letters())`, merged into `record.documents`
  sorted by `written`.
- [ ] **Step 4: Run** the full gates; expected PASS, test count 655 + the new tests.
- [ ] **Step 5: Commit** `children.py`, the test.

### Task 4: Examples, docs and the pull request

- [ ] **Step 1:** Draw a cohort with letters into `out/review/fracture-clinic/` and copy two
  examples of each fracture (both letters, one from another GP) with the GP's referring note
  beside them, for the maintainer.
- [ ] **Step 2:** Update `docs/cohort.md` ("Children", "What it does not do yet"), the user
  guide's children chapter and chapter 10 (the rulings of 2026-12-07), README if it lists
  document kinds, ROADMAP ("Children": 4a done, the other streams left), HANDOVER; the design's
  "As built". Reflow edited paragraphs; check `wc -l` of HANDOVER and ROADMAP stay under 500.
- [ ] **Step 3:** Gates; commit docs by name; push; mark PR #77 ready with a body listing what
  is built and the judgements to confirm from the examples. Run the `finalcheck` skill's
  ReportTriage check if time allows, else name it as owed.
