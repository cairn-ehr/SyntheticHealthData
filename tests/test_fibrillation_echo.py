"""The echocardiogram of atrial fibrillation that the GP finds (issue 20). Ruled 2027-01-01: every
new atrial fibrillation has one, however recent the last, and it looks for an atrial thrombus; the
routine one of heart failure is then not done within 24 months after it."""

from __future__ import annotations

import re
from datetime import timedelta
from itertools import pairwise

import pytest

from synthetichealthdata.cohort.model import Document, PatientRecord
from synthetichealthdata.cohort.rendering import _day
from synthetichealthdata.cohort.scans import conclusion
from synthetichealthdata.cohort.simulate import draw_patient
from synthetichealthdata.cohort.spec import CohortSpec
from tests.fibrillation_cohort import CFG, forced_on_all

REQUEST = "Echocardiogram requested (left ventricular function, left atrial size, atrial thrombus)."
NONE_SEEN = (
    "No atrial thrombus is seen; transthoracic images do not exclude one in the left atrial "
    "appendage."
)


def _echoes(r: PatientRecord) -> list[Document]:
    return [d for d in r.documents if d.facts.get("procedure") == "ECHO"]


def test_every_new_atrial_fibrillation_has_an_echocardiogram_asked_for() -> None:
    had_one = 0
    for r, c in forced_on_all():
        assert c.diagnosed is not None
        first = next(d for d in r.documents if d.id.endswith("-NOTE-AF1"))
        assert REQUEST in first.text, first.id
        days = [d.written.date() for d in _echoes(r)]
        if c.echo is not None:
            assert any(c.diagnosed <= day <= c.echo for day in days), r.person.id
            had_one += any(day < c.diagnosed for day in days)
    assert had_one > 5


def test_no_routine_one_follows_within_24_months() -> None:
    quotes = 0
    for r, c in forced_on_all():
        assert c.diagnosed is not None
        after = sorted(d.written.date() for d in _echoes(r) if d.written.date() >= c.diagnosed)
        for a, b in pairwise(after):
            assert (b - a).days > CFG["echo_recent_days"], r.person.id
        # The cardiologist's letter quotes one that is on record.
        for d in r.documents:
            if quoted := re.search(r"on echocardiogram of (\d\d/\d\d/\d{4})", d.text):
                assert quoted[1] in {_day(e.written) for e in _echoes(r)}, d.id
                quotes += 1
    assert quotes > 10


@pytest.mark.parametrize(("seed", "index"), [(4, 7787), (7, 12307)])
def test_the_routine_one_days_later_gives_way_and_the_letter_quotes_the_first(
    seed: int, index: int
) -> None:
    """Each had two within days until 2027-01-01."""
    r, usual = draw_patient(CohortSpec(seed=seed, patients=20000, child_share=0.0), index)
    c = usual.fibrillation
    assert c is not None and c.echo is not None
    assert [d.written.date() for d in _echoes(r)] == [c.echo]
    (letter,) = [d for d in r.documents if d.specialty == "Cardiology" and "-LETTER-" in d.id]
    assert f"on echocardiogram of {_day(c.echo)}." in letter.text


def test_it_looks_for_an_atrial_thrombus_and_no_other_echocardiogram_does() -> None:
    new = other = 0
    for r, c in forced_on_all():
        assert c.diagnosed is not None
        until = c.echo or c.diagnosed + timedelta(days=CFG["echo_days"][1] + 7)
        for d in _echoes(r):
            if c.diagnosed <= d.written.date() <= until:
                new += 1
                assert NONE_SEEN in d.text, d.id
                assert "Indication: New atrial fibrillation" in d.text, d.id
                assert "atrial thrombus." in d.text.split("\n")[1], d.id
                failing = any(x.concept == "heart_failure" for x in r.conditions)
                assert ("heart failure" in d.text.split("\n")[1]) == failing, d.id
            else:
                other += 1
                assert "atrial thrombus" not in d.text, d.id
    assert new > 200 and other > 5


def test_the_images_are_numbered_without_a_gap() -> None:
    for r, _ in forced_on_all():
        ids = [d.id for d in _echoes(r)]
        assert len(ids) == len(set(ids)), r.person.id
        numbers = sorted(int(d.id.split("-IMG-")[1]) for d in r.documents if "-IMG-" in d.id)
        assert numbers == list(range(1, len(numbers) + 1)), r.person.id


def test_what_an_earlier_one_found_is_still_there() -> None:
    """A stenosis does not go away: until 2027-01-01 no patient had two reports to compare."""
    compared = planted = 0
    for r, c in forced_on_all():
        assert c.diagnosed is not None
        scans = _echoes(r)
        if len(scans) < 2 or scans[0].written.date() >= c.diagnosed:
            continue
        before, new = scans[0], scans[1]
        compared += 1
        planted += bool(before.facts["findings"])
        assert new.facts["findings"] == before.facts["findings"], new.id
        assert new.facts["incidental"] == before.facts["incidental"], new.id
        assert conclusion(new) == conclusion(before), new.id
        old, now = (d.text.split("Findings:\n")[1].split("\n") for d in (before, new))
        now.remove(NONE_SEEN)
        changed = [(a, b) for a, b in zip(old, now, strict=True) if a != b]
        kinds = {a.split(":")[0] for a, _ in changed}
        assert {x for x in kinds if not x.startswith("Reported by")} == {
            "Diastolic function",
            "Left atrium",
        }, new.id
    assert compared > 10 and planted > 3
