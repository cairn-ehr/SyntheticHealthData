# IgA nephropathy found in an adult (step D1) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or
superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A few adults develop IgA nephropathy during their history, at the published rate times
`--glomerular-disease N`, with every test, note, letter and medicine from the first visit to the nephrologist's third
letter.

**Architecture:** `glomerular.py` draws who, which disease and when, and the usual kidney values.
`glomerular_course.py` plays the visits step by step, as `kidney_onset.played` does. It fills a
`kidney_diagnosis.Course` in `Baseline.kidney`, so `monitoring.py` follows the action plan without a change, and a
`glomerular.Course` in `Baseline.glomerular` for the documents. `glomerular_notes.py` and `glomerular_letters.py`
render them.

**Tech Stack:** Python 3.11+, tomllib, pytest, uv.

**Spec:** `docs/superpowers/specs/2026-12-27-glomerular-adult-design.md` (ruled 2026-12-27). Its draft notes are the
wording to follow.

## Global Constraints

- Gates before every commit: `uv run ruff check && uv run ruff format --check && uv run mypy && uv run pytest -q`.
- uv only; tests never touch the network; code files under 500 lines; an inline explanation a junior can follow.
- Every figure in the new `data/glomerular.toml` cites its source or is marked a judgement; none is tuned to pass a
  test.
- Everything is synthetic; every fact of a document comes from the record; no priority band; LOINC codes only, never
  LOINC names.
- The same seed gives the same cohort. New draws come from new streams: `"glomerular"`, `"glomerular values"`,
  `"glomerular course"`, `"glomerular notes"`. A patient without the disease is identical to `main`.
- The disease, "CKD" and a stage appear in no document before the visit for the second letter; that letter names them
  first.
- `cohort.sqlite` keeps format 11: no column changes.
- Branch `iga-nephropathy` from `main`, after pull request 156 is merged. Stage files by name.

## Review Focus

- **The history ends in the middle of the course** (or the patient dies): the documents and medicines after that day
  are absent, and nothing dated earlier mentions them. Test in Task 6.
- **Already on an ACE inhibitor or ARB, or an SGLT2 inhibitor:** none is started twice, and the letter says
  "continue". Task 6.
- **An allergy to sulfonamides with a prednisolone course:** no trimethoprim with sulfamethoxazole, and the letter
  does not mention it. Task 6.
- **A teenager who turns 18 in the history:** the first day of the disease is never before the 18th birthday. Task 2.
- **A routine collection between the first visit and the diagnosis:** the yearly review does not treat its raised uACR
  as news. Task 5.

---

### Task 1: Make room in `simulate.py`

**Files:**
- Modify: `synthetichealthdata/cohort/simulate.py` (487 lines), `synthetichealthdata/cohort/advice.py`

**Interfaces:**
- Produces: `advice.followed(rng, record, course, beside, held, egfr_now, end) -> tuple[PatientRecord, Baseline]`,
  where `course: Callable[[PatientRecord], tuple[PatientRecord, Baseline]]` and
  `beside: Callable[[PatientRecord, MedicationEntry], PatientRecord]`. It returns the last `(first, usual)`.

- [ ] **Step 1:** Write the fingerprint of three cohorts before the move, to the scratchpad: the sha256 of
  `repr(draw_cohort(spec))` for `CohortSpec(seed=1, patients=600)`,
  `CohortSpec(seed=7, patients=300, identity_noise=1.0)` and `CohortSpec(seed=1, patients=300, remote="Aurukun")`.
  Task 4 uses the same three.
- [ ] **Step 2:** Move the `while True:` loop over the letters, and its comment, from `draw_patient` into
  `advice.followed` unchanged. `beside` is `lambda r, e: risk_factors.beside_advised(r, e, quitting)`.
- [ ] **Step 3:** Run the fingerprints again. Expected: the same three. `simulate.py` is under 475 lines.
- [ ] **Step 4:** Gates; commit "Move the following of specialists' advice into advice.py".

### Task 2: Who has it, and when

**Files:**
- Create: `synthetichealthdata/data/glomerular.toml`, `synthetichealthdata/cohort/glomerular.py`,
  `tests/test_glomerular.py`

**Interfaces:**
- Produces, in `glomerular.py`:
  - `parameters() -> dict[str, Any]` (cached, reads `glomerular.toml`)
  - `IGA = "iga_nephropathy"`, `ANCA = "anca_vasculitis"` (the concept keys of cohort.toml)
  - `rate(disease: str, age: int, sex: str) -> float`: new cases per person a year, at multiplier 1
  - `Onset(disease: str, day: date)`, frozen
  - `drawn(rng: random.Random, times: float, age: int, sex: str, start: date, end: date) -> Onset | None`

`glomerular.toml`, `[rates]`:

| Key | Value | Source |
|---|---|---|
| `iga_nephropathy.per_100000_adults` | 1.41 | Jegatheesan 2016 |
| `iga_nephropathy.ages` (median, quartiles) | [41, 31, 52] | Pitcher 2023 |
| `iga_nephropathy.male` | 0.71 | Pitcher 2023 |
| `anca_vasculitis.per_100000_adults` | 1.18 | 0.93 per 100,000 people (doi:10.1111/imj.16127) times 27,194,286 people over 21,350,441 adults |
| `anca_vasculitis.ages` | [68, 59, 77] | the same |
| `anca_vasculitis.male` | 0.56 | PEXIVAS |
| `population.from_age` | [18, 30, 40, 50, 60, 70, 80] | |
| `population.male` | [2136273, 1978957, 1748066, 1621692, 1424854, 1052513, 528000] | World Bank, 2024, by five-year group (CC BY 4.0); 18 and 19 are two fifths of 15 to 19 |
| `population.female` | [2028144, 2000877, 1779705, 1677190, 1526017, 1149347, 698807] | the same |

- [ ] **Step 1: Write the failing tests**

```python
def test_rates_by_age_add_up_to_the_published_rate():
    p = glomerular.parameters()["population"]
    for disease, published in ((IGA, 1.41), (ANCA, 1.18)):
        cases = sum(rate(disease, a, s) * n for s in ("male", "female") for a, n in zip(p["from_age"], p[s]))
        adults = sum(p["male"]) + sum(p["female"])
        assert cases / adults * 100_000 == pytest.approx(published, rel=1e-6)

def test_iga_is_a_disease_of_men_in_middle_life_and_vasculitis_of_the_old():
    assert rate(IGA, 45, "male") * 100_000 == pytest.approx(3.21, abs=0.02)
    assert rate(IGA, 45, "female") * 100_000 == pytest.approx(1.29, abs=0.02)
    assert rate(ANCA, 75, "male") > 5 * rate(ANCA, 45, "male")

def test_a_higher_multiplier_keeps_everyone_on_the_same_day():
    # drawn() for 200,000 streams, age 45, male, three years, at 1, 20 and 1000
    assert all(at_20[i] == onset for i, onset in at_1.items())
    assert all(at_1000[i] == onset for i, onset in at_20.items())

def test_the_number_drawn_is_the_rate_times_the_multiplier(): ...  # at 1000: within 4 sqrt(expected) of the sum over both
def test_none_at_zero(): ...            # times=0 draws nobody
def test_none_before_the_18th_birthday(): ...  # start is the birthday: every day drawn is >= start and < end
```

- [ ] **Step 2:** Run `uv run pytest tests/test_glomerular.py -q`. Expected: import error.
- [ ] **Step 3: Implement.** `rate`: the ages as a normal distribution cut at 18, sd = (upper - lower) / 1.349 as in
  `kidney_cause.glomerular_weights`; its share in the band, times `male` or `1 - male`, times rate and all adults,
  over the band's population. `drawn` always takes four numbers, two for each disease:

```python
needs = -math.log(1 - rng.random()) / (rate(disease, age, sex) * years)  # the multiplier that gives it to this person
day = start + timedelta(days=int(rng.random() * (end - start).days))     # does not depend on `times`
# has it if needs <= times; with both, the one with the smaller `needs`
```

- [ ] **Step 4:** Tests pass. Gates; commit "Draw who has a new glomerular disease, at the published rates".

### Task 3: Three antibodies in the feed

**Files:**
- Modify: `cohort/analytes.py` (474), `cohort/panels.py`, `cohort/hl7_codes.py`; Test: `tests/test_glomerular.py`

**Interfaces:**
- Produces: analytes `anti_mpo` (IU/mL, interval (None, 3.5)), `anti_pr3` (IU/mL, (None, 2.0)), `anti_gbm` (U/mL,
  (None, 7)), one decimal; panels `"ANCA": ("ANCA: antibodies to MPO and PR3", "CH", ("anti_mpo", "anti_pr3"))` and
  `"GBM": ("Glomerular basement membrane antibody", "CH", ("anti_gbm",))`; LOINC 6969-0, 6968-2, 49774-3.

- [ ] **Step 1:** Failing test: each analyte flags `N` just under its limit and `H` above, and `hl7_codes` gives the
  code above.
- [ ] **Step 2:** Add them, each with its source (Monash Pathology WIN-QS-19 v13, 2024; ACTIVE in LOINC 2.83, read
  2026-12-27).
- [ ] **Step 3:** Gates; commit "Add ANCA and anti-GBM to the laboratory's tests".

### Task 4: The course, up to the diagnosis, and the option

**Files:**
- Create: `synthetichealthdata/cohort/glomerular_course.py`, `tests/test_glomerular_course.py`
- Modify: `cohort/glomerular.py`, `cohort/physiology.py` (one field of `Baseline`), `cohort/monitoring.py`
  (`_episodes`: one line), `cohort/simulate.py`, `cohort/spec.py`, `cohort/__main__.py`, `data/glomerular.toml`

**Interfaces:**
- Consumes: Task 2's `drawn`; `kidney_diagnosis.Course`, `free_day`, `span`, `pressure_allows`, `_without_nsaids`,
  `_start`; `advice._started_on_advice`; `kidney_onset.beside`.
- Produces:
  - `CohortSpec.glomerular_disease: float = 1.0`; `--glomerular-disease N`, refused below 0 or above 1000 (in
    `spec.py` too)
  - `Baseline.glomerular: glomerular.Course | None = None`
  - `glomerular.Course` (frozen): `first: date`, `visible: bool`, `collected: date`, `ultrasound: date`,
    `results: date`, `repeat: date`, `letters: tuple[date, date, date]`, `biopsy: date`, `diagnosis: date`,
    `before_third: date`, `uacr: float`, `casts: bool`, `red_cells: int`, `stopped: str | None`,
    `pressure: tuple[int, int] | None`, `started: tuple[MedicationEntry, ...]`, `steroid: bool`
  - `glomerular.usual(baseline: Baseline, day: date) -> Baseline`: `chemistry.uacr` is `course.uacr` from `first` on
  - `glomerular_course.begun(seed, record, baseline, onset, hypertension: float, start, end) -> tuple[PatientRecord, Baseline]`:
    draws the days and the usual values
  - `glomerular_course.played(seed, record, baseline, start, end, egfr_now) -> tuple[PatientRecord, Baseline]`: same
    shape as `kidney_onset.played`
  - `glomerular_course.serology(rng, record, course, zone, end) -> Episode | None`: C3, C4, ANCA and GBM, id `-G001`,
    collected with the first bloods

Days in `glomerular.toml`, `[iga.days]`; all judgements but where the design has a source:

| Key | Days | From |
|---|---|---|
| `collected` | 0 to 1 | first visit |
| `ultrasound` | 2 to 7 | first visit |
| `serology` | 3 to 7 | the collection, to its report |
| `results` | 1 to 3 | the last of the serology, the urine report and the ultrasound |
| `repeat` | 28 | the visit for the results |
| `first_letter` | 28 to 70 | the visit for the results |
| `biopsy` | 14 to 42 | first letter |
| `second_letter` | 14 to 28 | biopsy |
| `diagnosis` | 3 to 14 | second letter; never a day blood is collected |
| `third_letter` | 100 to 150 | the visit of the diagnosis |
| `before_third` | -10 to -7 | third letter: EUC and uACR, so at least 90 days on the medicine |

Other values: `visible = 0.25` (doi:10.1159/000183673); `egfr = [73, 30]`, least 30; `decline = 2.4`;
`uacr = [95, 37, 190]`, least 30 (VALIGA); `high_blood_pressure = 0.65` (VALIGA); `casts = 0.3`,
`red_cells = [50, 500]` (judgements); `acei_arb = 0.86` (VALIGA; ruled).

- [ ] **Step 1: Write the failing tests**, on
  `CohortSpec(seed=1, patients=1500, child_share=0.0, glomerular_disease=1000)` in a module fixture (`draw_patient`
  for each; about 5 seconds), `found` being those with `usual.glomerular`:

```python
def test_nobody_else_moves():   # 600 patients at 0 and at 1000: every patient without the disease is equal
def test_who_is_left_out():     # no one in `found` has an admission, diabetes found in the history, or ckd before `first`;
                                # none at all with remote="Aurukun"
def test_the_days_follow_each_other():  # first <= collected < results < letters[0] < biopsy < letters[1] < diagnosis < letters[2]
def test_the_serology_is_normal():      # each result flagged N; issued 3 to 7 days (or the next working day) after collected
def test_the_egfr_does_not_drop_on_the_first_day():     # usual eGFR line is continuous; with an earlier eGFR on file it is
                                                        # at least min(own usual, NON_CKD_FLOOR) on `first`
def test_the_albumin_starts_with_the_disease():         # ACR results before `first` come from the patient's own usual value
def test_both_conditions_are_dated_at_the_visit():      # iga_nephropathy and ckd onset == diagnosis, if diagnosis < end
def test_acei_or_arb():     # of those who may (none before, potassium < 5.0, systolic >= 100): 0.86 +- 4 se start on `diagnosis`,
                            # at the lowest strength, with an EUC after; nobody starts two
def test_an_nsaid_stops_at_the_results():   # none taken after `results`, reason "stopped: suspected glomerular disease"
def test_high_blood_pressure_in_two_thirds():  # 0.65 +- 4 se of `found` have an untreated systolic of someone with hypertension
def test_the_option_is_checked():  # -1 and 1001 exit with an error; the manifest's spec has glomerular_disease
```

- [ ] **Step 2:** Run them. Expected: failures on the missing field.
- [ ] **Step 3: Implement `begun`.** The eGFR on `first` is drawn from the normal distribution cut at 30; for a
  patient with an eGFR on file before `first` (read from `_episodes` of the record with the course begun), cut at
  `NON_CKD_FLOOR` (70), so that no earlier result was low. It is never above the patient's own usual one.
  `Baseline.egfr` is that plus 2.4 a year back to `start`, `egfr_decline` 2.4. `Course.uacr` is the drawn ratio over
  0.65 where an ACE inhibitor or ARB is taken on `first`, and over 0.7 for an SGLT2 inhibitor, so that the measured
  one is as drawn. `untreated_bp` is drawn again with `untreated_pressure(rng, True, ...)` for those without
  hypertension at the chance `max(0, (0.65 - h) / (1 - h))`, where `h` is `hypertension`, the cohort's prevalence at
  the age and sex. `Baseline.kidney` is a `kidney_diagnosis.Course(None, parameters()["onset"]["ckd"])` with the
  collections: `collected` (EUC, FBC, ACR) and `repeat` (EUC, ACR).
- [ ] **Step 4: Implement `played`.** Episodes as so far; at `diagnosis`, the stage (`kdigo_g` of the settled eGFR)
  and albuminuria category of the latest results go into `Baseline.kidney` (`diagnosed`, `stage`, `category`,
  `plan_category`), the two `ConditionEntry`s and the ACE inhibitor or ARB into the record. `pressure_allows` is asked
  with category "A3". A step after `end` is not taken. Task 6 adds the third letter's treatment.
- [ ] **Step 5: Wire it.** `_episodes`: `usual = glomerular.usual(baseline, day)`. `simulate.draw_patient`, after
  `kidney_albuminuria.followed`: for an adult who is eligible (not `spec.remote`, no `ckd` in `has` or on record,
  `found is None`, no admission), `drawn` from the later of the 18th birthday and the history's start; for `IGA`,
  `begun` (`ANCA` is left as it is until step D2). In `course`, `play` is `glomerular_course.played` where
  `baseline.glomerular` is set, the serology is added to the episodes (sorted by collection, then issue), and
  `kidney_documents` is not called for them.
- [ ] **Step 6:** Tests pass; `simulate.py` stays under 500 lines; the three fingerprints of Task 1, at
  `glomerular_disease=0`, are the same (once, by hand: not a test, since any later change to a cohort moves them).
  Gates; commit "Play the course of IgA nephropathy".

### Task 5: The GP's notes, the urine report and the scan

**Files:**
- Create: `synthetichealthdata/cohort/glomerular_notes.py`, `tests/test_glomerular_notes.py`
- Modify: `cohort/scans.py` (`renal_ultrasound(..., history: str | None = None)`), `cohort/kidney_notes.py`
  (`_note(..., key: str = "CKD", examined: str = "")`), `cohort/simulate.py`

**Interfaces:**
- Consumes: Task 4's `Course`; `kidney_notes._note`, `printed`, `PLANS`, `ADVICE`; `beside_the_notes`; `ctx.settled`.
- Produces: `glomerular_documents(record, course, written, rng, zone, end) -> tuple[Document, ...]`, called where
  `kidney_documents` is for others. Ids `-NOTE-GN1` to `GN3` and `-GNU-1`. Task 6 adds the letters to it.

What each says (wording as in the design's draft notes; the facts from the record):

- **GN1**, day `first`, `facts["visit"] = "consultation"`. Visible blood: "Dark urine", the draft as it stands. Found
  on a test: title "Blood and protein in the urine", S "Attends for a blood pressure check. Dipstick done. No visible
  blood in the urine, no urinary symptoms.", the same plan without the line on the throat.
- **Urine report**, 2 or 3 days after `collected`: as the draft; after `apsgn_reports.culture`, with
  `course.red_cells`, and "Red cell casts seen." or "No casts seen."; outcome `dysmorphic_red_cells`, planted as that
  function plants it.
- **Ultrasound**, day `ultrasound`:
  `renal_ultrasound(..., normal=True, history="Blood and protein in the urine. Assess renal size and exclude obstruction.")`;
  its `stage` fact is then None.
- **GN2**, day `results`: "Review of results", the draft; "Stop ibuprofen: ..." where `course.stopped`.
- **GN3**, day `diagnosis`: title "IgA nephropathy"; results as of the day; plan: the biopsy's date and result; "CKD
  G2 A3 by KDIGO"; the ACE inhibitor or ARB started ("EUC in 1 to 2 weeks", contraception discussed as in
  `kidney_notes`), continued, or why not (potassium, or the blood pressure); "BP target 120/70."; `ADVICE`; "Sick day
  plan explained."; `PLANS[colour]`.

- [ ] **Step 1: Write the failing tests**, on Task 4's cohort:

```python
def test_no_document_names_the_disease_early():  # no "IgA nephropathy", "CKD" or "chronic kidney disease" in a document written
                                                 # before letters[1], but "IgA nephropathy to be considered" in GN1
def test_every_result_quoted_is_in_the_record(): # each value in facts["results"] equals the printed result of its collection
def test_the_urine_report_has_the_course_s_cells_and_casts():
def test_one_in_four_comes_with_visible_blood():  # 0.25 +- 4 se
def test_each_note_has_its_encounter_and_blood_pressure():  # Encounter.document_id, Observation of the note's bp
def test_no_review_makes_news_of_the_raised_ratio():  # no NOTE-1 about a routine collection from first to diagnosis
def test_the_plan_line_matches_the_medicine_list():   # "Start x" if and only if one started on `diagnosis`
```

- [ ] **Step 2:** Run them; they fail. **Step 3:** Implement. **Step 4:** They pass; the scans of everyone else are
  unchanged (Task 4's fingerprints). Gates; commit "Write the notes of IgA nephropathy".

### Task 6: The nephrologist's letters, prednisolone and the SGLT2 inhibitor

**Files:**
- Create: `synthetichealthdata/cohort/glomerular_letters.py`, `tests/test_glomerular_letters.py`
- Modify: `cohort/letters.py` (`_letter(..., opening: str | None = None)`), `cohort/glomerular_course.py`,
  `cohort/glomerular_notes.py`, `data/glomerular.toml`, `data/cohort.toml` (`calcium + colecalciferol` in
  `uncoded_combinations`)

**Interfaces:**
- Produces:
  `glomerular_letters.letters(record, course, rng_seed: float, zone, end, first_number: int) -> list[Document]`.

- The three letters have one nephrologist: `_letter` gets a fresh `random.Random(rng_seed)` for each. The second and
  third open with "I reviewed {called} today with the result of the biopsy." and "I reviewed {called} today.".
- **Letter 1:** impression "Blood and albumin in the urine, likely glomerular. C3, C4, ANCA and anti-GBM normal.";
  advises a biopsy as a day case, and no NSAIDs.
- **Letter 2:** the draft, with glomeruli 12 to 30 and an Oxford score drawn: M1 0.28, E1 0.11, S1 0.70, T1 or T2 0.21
  of which T2 0.036, C1 0.11 (VALIGA, full text, doi:10.1038/ki.2014.63). Its first advice is "Please start an ACE
  inhibitor or ARB if the potassium allows, increased to the highest dose tolerated.", or "Continue the ACE inhibitor
  or ARB, ...". **Never "Consider an ACE inhibitor or ARB"**: `advice._nephrologist_advises` reads those words, and
  would start a second one.
- **Letter 3:** by the results of `before_third`. `steroid`: uACR above 70, an ACE inhibitor or ARB taken for 90 days,
  no diabetes, eGFR 30 or more, and a draw below 0.4: "Prednisolone 40 mg daily for 2 months, then 5 mg less each
  month, 9 months in all, started today, with trimethoprim with sulfamethoxazole, calcium and vitamin D." Otherwise,
  by the rule and the words of `kidney_referral.referral_letter` (`[adult.referral.sglt2_inhibitor]` of apsgn.toml),
  "Suggest an SGLT2 inhibitor for kidney protection.", which `advice.followed` then follows in 0.4.
- **Medicines of the course**, `[iga.medicines]`, all from `letters[2]` for 274 days: prednisolone (class
  `corticosteroid`, PBS 1917X, "Tablet 5 mg", "40 mg once daily for 2 months, then 5 mg less each month");
  trimethoprim + sulfamethoxazole (PBS 2951H, 160/800 mg, "one tablet three times a week"), not with an
  `AllergyEntry.group` of `sulfonamide_antibiotics`; calcium + colecalciferol ("one tablet daily", no PBS item). EUC
  and FBC monthly (`Baseline.kidney.collections`).
- `glomerular_documents` leaves out a letter of `documents._nephrology_letter` (an eGFR below 30), and numbers its own
  after the highest `-LETTER-` number in use.

- [ ] **Step 1: Write the failing tests**

```python
def test_the_letters_are_from_one_nephrologist():
def test_no_letter_denies_a_rapid_process():      # and no Nephrology letter but the course's three
def test_letter_ids_are_unique():
def test_the_second_letter_never_says_consider(): # and no ACE inhibitor or ARB starts but on `diagnosis`
def test_prednisolone_only_where_the_rule_allows():  # each condition of the rule; 0.4 +- 4 se of those it allows
def test_what_goes_with_prednisolone():           # calcium always; trimethoprim + sulfamethoxazole unless the allergy, and the
                                                  # letter names exactly what is on the list
def test_no_sglt2_inhibitor_starts_with_or_after_prednisolone():
def test_a_history_that_ends_early():             # as_of in each gap of one patient's course: nothing dated on or after it, no
                                                  # condition before `diagnosis`, no result promised in a document that is lost
```

- [ ] **Step 2:** Run them; they fail. **Step 3:** Implement. **Step 4:** They pass. Gates; commit "Write the
  nephrologist's letters of IgA nephropathy, and its treatment".

### Task 7: Examples, documents and ReportTriage

**Files:**
- Create: `out/review/glomerular_iga_examples.py` and `.md` (not committed)
- Modify: `docs/cohort.md`, `docs/user/generation/` chapters 2, 3, 4, 5, 6, 9, 10, 11, `docs/user/manual/runbook.md`,
  `README.md` (the option), `docs/developer/README.md` (the code map), the design ("As built: D1"), `docs/ROADMAP.md`,
  `docs/HANDOVER.md` (both under 500 lines)

- [ ] **Step 1:** Draw six patients in full: visible blood; found on a test; an eGFR under 60; prednisolone; already
  on an ACE inhibitor; a history that ends before the biopsy.
- [ ] **Step 2:** Measure on 20,000 adults at 1000: the numbers by age and sex against `rate`, the shares above, the
  median eGFR and uACR at the first visit. Put them in the design's "As built: D1".
- [ ] **Step 3:** Update the documents. The limitations say: IgA nephropathy a tenth under its rate; few with an eGFR
  under 60 at the start; no glucose test during prednisolone, since an adult has none; blood pressure high before the
  first visit without a note.
- [ ] **Step 4:** ReportTriage's check as the `finalcheck` skill says, on cohorts of 300 at 1000 in both profiles.
  Lodge there what it has no rule for.
- [ ] **Step 5:** Gates; commit; push; open the pull request ("Refs #120").
