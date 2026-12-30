"""What the review of atrial fibrillation that the GP finds does about its echocardiogram
(cohort/fibrillation_notes.py, issue 20). Ruled 2026-12-30: "the note should repeat the findings and
action should be taken"."""

from __future__ import annotations

from dataclasses import replace

import pytest

from synthetichealthdata.cohort import findings
from synthetichealthdata.cohort.fibrillation_notes import ACTIONS
from synthetichealthdata.cohort.scans import conclusion
from synthetichealthdata.cohort.simulate import draw_patient
from synthetichealthdata.cohort.spec import CohortSpec

SPEC = CohortSpec(seed=4, patients=20000, child_share=0.0)


def _review(seed: int, index: int) -> tuple[str, str]:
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
    text, said = _review(seed, index)
    assert f"{said[0].lower()}{said[1:]} Left atrium" in text
    assert f"\n - {action}\n" in text


def test_a_normal_echocardiogram_asks_for_nothing() -> None:
    text, said = _review(8, 12738)
    # The same words, with the atrium joined to the sentence before it.
    assert said[1:].lower() in text.lower().replace("), ", "). ") and "cardiology" not in text


def test_every_finding_of_an_echocardiogram_that_asks_for_action_has_one() -> None:
    assert set(ACTIONS) == {e.key for e in findings.catalogue().studies["echo"].actionable}
