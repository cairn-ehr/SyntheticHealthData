"""The nephrologist's three letters of IgA nephropathy found in an adult, and the treatment they
bring (issue 120, step D1), after the drafts of
docs/superpowers/specs/2026-12-27-glomerular-adult-design.md, accepted on 2026-12-27."""

from __future__ import annotations

import random
import re
from collections import Counter
from dataclasses import replace
from datetime import date, timedelta
from zoneinfo import ZoneInfo

import pytest

from synthetichealthdata.cohort import advice
from synthetichealthdata.cohort.glomerular import IGA, Course, Onset
from synthetichealthdata.cohort.glomerular_course import (
    begun,
    immunosuppression,
    played,
    staged,
    with_serology,
)
from synthetichealthdata.cohort.glomerular_letters import _prednisolone
from synthetichealthdata.cohort.glomerular_notes import glomerular_documents
from synthetichealthdata.cohort.model import AllergyEntry, Document, PatientRecord
from synthetichealthdata.cohort.monitoring import _episodes
from synthetichealthdata.cohort.rendering import Context
from synthetichealthdata.cohort.simulate import draw_patient
from tests.glomerular_cohort import SPEC, START, Found, end_of, found, near, results

STARTED = "Prednisolone 40 mg daily for 2 months, then 5 mg less each month, 9 months in all"
SUGGESTED = "Suggest an SGLT2 inhibitor for kidney protection."


@pytest.fixture(scope="module")
def patients() -> Found:
    return found()


def _letters(record: PatientRecord) -> list[Document]:
    return [d for d in record.documents if d.specialty == "Nephrology"]


def _nth(patients: Found, n: int) -> list[tuple[PatientRecord, Course, Document]]:
    """The patients whose `n`th letter was written, of whom there are enough to say something."""
    have = [(r, c, _letters(r)[n]) for r, _, c in patients.values() if len(_letters(r)) > n]
    assert len(have) > 30
    return have


def _taken(record: PatientRecord, day: date) -> dict[str, date]:
    """The medicine classes taken on `day`, with the day each began."""
    return {m.drug_class: m.started for m in record.taking(day)}


def test_the_letters_are_from_one_nephrologist(patients: Found) -> None:
    for r, _, c in patients.values():
        letters = _letters(r)
        assert [d.written.date() for d in letters] == [d for d in c.letters if d < end_of(r)]
        assert len({d.author for d in letters}) <= 1
        for d, opening in zip(
            letters,
            ("Thank you for referring", "today with the result of the biopsy.", "I reviewed"),
            strict=False,
        ):
            assert opening in d.text
        for d in letters[1:]:
            assert "Thank you for referring" not in d.text


def test_no_letter_denies_a_rapid_process(patients: Found) -> None:
    for r, _, _ in patients.values():
        assert not [d.id for d in _letters(r) if "rapidly" in d.text]


def test_letter_ids_are_unique(patients: Found) -> None:
    for r, _, _ in patients.values():
        ids = Counter(d.id for d in r.documents)
        assert max(ids.values()) == 1, ids.most_common(1)


def test_the_first_letter_plans_the_biopsy(patients: Found) -> None:
    for _, _, d in _nth(patients, 0):
        assert "C3, C4, ANCA and anti-GBM normal" in d.facts["impression"]
        advised = " ".join(d.facts["recommendations"])
        assert "biopsy" in advised and "NSAIDs" in advised


def test_the_second_letter_reports_the_biopsy(patients: Found) -> None:
    marked: Counter[str] = Counter()
    second = _nth(patients, 1)
    for r, c, d in second:
        found = re.search(
            r"Kidney biopsy (\S+): (\d+) glomeruli, mesangial IgA deposits, Oxford score "
            r"M([01]) E([01]) S([01]) T([012]) C([01])\. IgA nephropathy, CKD (G\d\w?) (A\d) by",
            d.facts["impression"],
        )
        assert found, d.facts["impression"]
        on, glomeruli, *scores, stage, category = found.groups()
        assert on == c.biopsy.strftime("%d/%m/%Y") and 12 <= int(glomeruli) <= 30
        marked.update(k for k, s in zip("MESTC", scores, strict=True) if s != "0")
        assert (stage, category) == staged(Context(r, d.written.date()))
    for key, share in {"M": 0.28, "E": 0.11, "S": 0.70, "T": 0.21, "C": 0.11}.items():
        assert near(marked[key], len(second), share), (key, marked[key], len(second))


def test_the_second_letter_never_says_consider(patients: Found) -> None:
    """The GP's side reads that word (advice.py), and would start a second one."""
    for r, c, d in _nth(patients, 1):
        advised = d.facts["recommendations"][0]
        taking = "acei_arb" in _taken(r, d.written.date())
        assert advised.startswith("Continue the ACE" if taking else "Please start an ACE")
        for letter in _letters(r):
            assert "acei_arb" not in advice._nephrologist_advises(r, letter)
        ours = [m for m in c.started if m.drug_class == "acei_arb"]
        later = [
            m for m in r.medications if m.drug_class == "acei_arb" and m.started >= c.diagnosis
        ]
        assert later == ours if ours else len(later) <= 1


def test_prednisolone_only_where_the_rule_allows(patients: Found) -> None:
    allowed = given = 0
    for r, c, d in _nth(patients, 2):
        day = d.written.date()
        latest = {
            k: [x.value for e, x in results(r, k) if e.collected.date() <= day][-1]
            for k in ("uacr", "egfr")
        }
        began = _taken(r, day).get("acei_arb")
        may = (
            latest["uacr"] > 70
            and latest["egfr"] >= 30
            and began is not None
            and (day - began).days >= 90
            and not r.has("type_2_diabetes")
            and "sglt2_inhibitor" not in _taken(r, day)
        )
        assert may or not c.steroid
        assert (STARTED in d.text) == c.steroid
        assert c.steroid == ("corticosteroid" in {m.drug_class for m in c.started})
        allowed += may
        given += c.steroid
    assert given and near(given, allowed, 0.4), (given, allowed)
    assert not any(c.steroid for r, _, c in patients.values() if len(_letters(r)) < 3)


def test_what_goes_with_prednisolone(patients: Found) -> None:
    for r, _, d in [x for x in _nth(patients, 2) if x[1].steroid]:
        day = d.written.date()
        ours = {m.drug: m for m in r.medications if m.started == day}
        prophylaxis = "trimethoprim + sulfamethoxazole" in ours
        assert "prednisolone" in ours and "calcium + colecalciferol" in ours
        assert prophylaxis != r.allergic_to("sulfonamide_antibiotics")
        beside = "trimethoprim with sulfamethoxazole, " if prophylaxis else ""
        assert f"started today, with {beside}calcium and vitamin D." in d.text
        assert ("sulfamethoxazole" in d.text) == prophylaxis
        # A stop the history does not reach is planned, not on record (`recorded_on`).
        last = day + timedelta(days=274)
        for m in ours.values():
            reached = last <= end_of(r)
            assert (m.stopped, m.planned_end) == ((last, None) if reached else (None, last))
            assert m.line in d.text
        # Every month while it lasts, by the working day after.
        for panel in ("creatinine", "haemoglobin"):
            days = [e.collected.date() for e, _ in results(r, panel)]
            for month in range(1, 10):
                due = day + timedelta(days=30 * month)
                if due + timedelta(days=5) < end_of(r):
                    assert any(due <= x <= due + timedelta(days=5) for x in days), (panel, month)


def test_no_sulfamethoxazole_with_an_allergy_to_sulfonamides(patients: Found) -> None:
    r, c, _ = next(x for x in _nth(patients, 2) if x[1].steroid)
    allergy = AllergyEntry(
        "sulfa antibiotics", "drug", "sulfonamide_antibiotics", "allergy", "rash",
        "patient_stated", r.person.born,
    )  # fmt: skip
    day, draws = c.letters[2], [0.5, 0.5, 0.5]
    with_it = immunosuppression(replace(r, allergies=()), day, draws)
    without = immunosuppression(replace(r, allergies=(allergy,)), day, draws)
    assert [m.drug for m in with_it] == [
        "prednisolone",
        "trimethoprim + sulfamethoxazole",
        "calcium + colecalciferol",
    ]
    assert [m.drug for m in without] == ["prednisolone", "calcium + colecalciferol"]
    advised = " ".join(_prednisolone(replace(c, started=tuple(without))))
    assert "with calcium and vitamin D." in advised and "sulfa" not in advised
    assert with_it[0].drugref and with_it[0].pbs_code == "1917X"
    assert with_it[1].pbs_code == "2951H" and with_it[1].drugref is None
    # ReportTriage weighs trimethoprim as a cause of a high potassium, by this key.
    assert with_it[1].concepts == ("antibiotic", "trimethoprim")


def test_no_sglt2_inhibitor_beside_or_after_prednisolone(patients: Found) -> None:
    suggested = followed = 0
    for r, c, d in _nth(patients, 2):
        day = d.written.date()
        begun = [m.started for m in r.medications if m.drug_class == "sglt2_inhibitor"]
        later = [x for x in begun if x >= day]
        assert not (c.steroid and (later or "SGLT2" in d.text))
        assert not (c.steroid and "sglt2_inhibitor" in _taken(r, day))
        assert not later or SUGGESTED in d.text
        suggested += SUGGESTED in d.text
        followed += bool(later)
    assert suggested > followed > 0


def test_nothing_is_dated_after_the_end(patients: Found) -> None:
    for r, _, c in patients.values():
        end = end_of(r)
        assert all(d.written.date() < end for d in r.documents)
        assert all(m.started < end for m in r.medications)
        assert r.has("iga_nephropathy") == r.has("ckd") == (c.diagnosis < end)


def test_a_history_that_ends_early(patients: Found) -> None:
    """One patient's course, with the history ending in each of its gaps: only what came before."""
    i, whole = next((i, c) for i, (_, _, c) in patients.items() if c.steroid)
    record, usual = draw_patient(replace(SPEC, glomerular_disease=0), i)
    record = replace(record, documents=())
    zone, onset = ZoneInfo("Australia/Sydney"), Onset(IGA, whole.first)
    written = {
        "-NOTE-GN1": lambda c: c.first,
        "-GNU-1": lambda c: c.urine,
        "-IMG-1": lambda c: c.ultrasound,
        "-NOTE-GN2": lambda c: c.results,
        "-LETTER-1": lambda c: c.letters[0],
        "-LETTER-2": lambda c: c.letters[1],
        "-NOTE-GN3": lambda c: c.diagnosis,
        "-LETTER-3": lambda c: c.letters[2],
    }
    seen = set()
    for end in sorted({day(whole) for day in written.values()} | {whole.biopsy, end_of(record)}):
        r, b = begun(SPEC.seed, record, usual, onset, 0.2, START, end)
        if b.glomerular is None:
            continue
        r, b = played(SPEC.seed, r, b, START, end, 60)
        c = b.glomerular
        assert c is not None
        episodes = _episodes(SPEC.seed, r, b, START, end)
        r = replace(r, episodes=with_serology(random.Random(1), r, c, episodes, end))
        documents = glomerular_documents(r, c, (), random.Random(1), zone, end)
        assert {d.id.removeprefix(r.person.id) for d in documents} == {
            name for name, day in written.items() if day(c) < end
        }
        assert r.has("iga_nephropathy") == r.has("ckd") == (c.diagnosis < end)
        assert all(m.started < end for m in c.started)
        assert not c.steroid or c.letters[2] < end
        seen.add(len(documents))
    assert seen == set(range(1, 9)), seen
