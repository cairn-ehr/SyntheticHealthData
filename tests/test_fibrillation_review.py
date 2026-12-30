"""What the review of atrial fibrillation that the GP finds does about its echocardiogram
(cohort/fibrillation_notes.py, issue 20). Ruled 2026-12-30: "the note should repeat the findings and
action should be taken"."""

from __future__ import annotations

import random
from dataclasses import replace
from zoneinfo import ZoneInfo

import pytest

from synthetichealthdata.cohort import findings
from synthetichealthdata.cohort.fibrillation import FOR_THE_RATE
from synthetichealthdata.cohort.fibrillation_notes import ACTIONS, _review
from synthetichealthdata.cohort.scans import conclusion
from synthetichealthdata.cohort.simulate import draw_patient
from synthetichealthdata.cohort.spec import CohortSpec
from tests.fibrillation_cohort import before_end, forced, forced_on_all

SPEC = CohortSpec(seed=4, patients=20000, child_share=0.0)


def _reviewed(seed: int, index: int) -> tuple[str, str]:
    """The review, and the conclusion of the echocardiogram it is about."""
    r, _ = draw_patient(replace(SPEC, seed=seed), index)
    (note,) = [d for d in r.documents if d.title == "Atrial fibrillation: review"]
    on = note.facts["results"]["echocardiogram"]
    (scan,) = [d for d in r.documents if d.facts.get("procedure") == "ECHO"
               and f"{d.written:%d/%m/%Y}" == on]  # fmt: skip
    return note.text, conclusion(scan)


@pytest.mark.parametrize(
    ("seed", "index", "action"),
    [
        (4, 4277, ACTIONS["severe_aortic_stenosis"]),
        (7, 13581, "Ejection fraction 29% with new atrial fibrillation: cardiology review "
                   "requested."),
    ],
)  # fmt: skip
def test_the_review_repeats_the_conclusion_and_acts_on_it(
    seed: int, index: int, action: str
) -> None:
    text, said = _reviewed(seed, index)
    assert f"{said[0].lower()}{said[1:]} Left atrium" in text
    assert f"\n - {action}\n" in text


def test_a_normal_echocardiogram_asks_for_nothing() -> None:
    text, said = _reviewed(8, 12738)
    # The same words, with the atrium joined to the sentence before it.
    assert said[1:].lower() in text.lower().replace("), ", "). ") and "cardiology" not in text


def test_every_finding_of_an_echocardiogram_that_asks_for_action_has_one() -> None:
    assert set(ACTIONS) == {e.key for e in findings.catalogue().studies["echo"].actionable}


@pytest.mark.parametrize("key", sorted(ACTIONS))
@pytest.mark.parametrize("placement", ["conclusion", "findings_only"])
def test_a_finding_that_the_conclusion_leaves_out_stays_unremarked(
    monkeypatch: pytest.MonkeyPatch, key: str, placement: str
) -> None:
    """Whether a reader sees it is what it is there to test (call 21 of the design)."""
    r, _, c = forced(monkeypatch, 1353, before_end(500))
    (scan,) = [d for d in r.documents if d.facts.get("procedure") == "ECHO"]
    planted = replace(
        scan, facts={**scan.facts, "incidental": {"key": key, "placement": placement}}
    )
    zone = ZoneInfo("Australia/Sydney")
    note = _review(r, c, before_end(400), 3, planted, random.Random(1), zone)
    said = {k for k, action in ACTIONS.items() if action in note.text}
    assert said == ({key} if placement == "conclusion" else set())


def test_the_sentences_that_go_by_the_patient_are_there_for_them_alone() -> None:
    seen = dict.fromkeys(("asthma", "on file", "booked", "have", "has", "well"), 0)
    for r, c in forced_on_all():
        notes = {d.title: d for d in r.documents if "-NOTE-AF" in d.id}
        first, day = notes["New diagnosis: atrial fibrillation"], c.diagnosed
        assert day is not None
        echoes = [d for d in r.documents if d.facts.get("procedure") == "ECHO"]
        for_the_rate = [m for m in c.started if m.drug_class == "rate_ccb"]
        assert ("(asthma: no beta blocker)" in first.text) == bool(for_the_rate)
        seen["asthma"] += bool(for_the_rate)
        at_once = "to attend at once with chest pain, breathlessness or a faint."
        assert (at_once in first.text) == (c.onset.symptom is None)
        seen["well"] += c.onset.symptom is None
        asked = len(c.visits) > 1 and c.visits[1].kind == "results"
        if asked:
            assert "Review with results in one week" in first.text
        if (results := notes.get("Atrial fibrillation: results")) is not None:
            on_file = "Echocardiogram requested." not in first.text
            on = results.written.date()
            waits = not on_file and not any(day <= d.written.date() <= on for d in echoes)
            assert ("Review at 4 to 6 weeks." in results.text) == on_file, r.person.id
            assert ("Echocardiogram booked. Review when" in results.text) == waits, r.person.id
            seen["on file"] += on_file
            seen["booked"] += waits
        if (review := notes.get("Atrial fibrillation: review")) is not None and c.onset.symptom:
            slowed = any(m.drug_class in FOR_THE_RATE for m in c.started)
            verb = "have" if c.onset.symptom == "palpitations" else "has"
            settled = f"{c.onset.symptom.capitalize()} {verb} settled."
            assert (settled in review.text) == slowed, r.person.id
            seen[verb] += slowed
    assert all(seen.values()), seen
