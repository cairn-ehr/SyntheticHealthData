"""Emergency department summaries (cohort/ed_summaries.py), the branches a summary takes by the
child's age, the presentation and the as-of date; and the adult readers, which pass by only a
summary marked as the department's. test_ed_summaries.py's cohort, drawn once more here."""

from __future__ import annotations

import re
from dataclasses import replace

import pytest

from synthetichealthdata.cohort.acute import _years as _age
from synthetichealthdata.cohort.ed_summaries import department_line, wording
from synthetichealthdata.cohort.ed_visits import EdVisit
from synthetichealthdata.cohort.model import Document, PatientRecord
from synthetichealthdata.cohort.narrate import narrate
from synthetichealthdata.cohort.rendering import _day
from synthetichealthdata.cohort.reports import further_reports
from synthetichealthdata.cohort.spec import parameters, stream
from synthetichealthdata.cohort.visits import visits
from tests.test_ed_summaries import (
    ED,
    HISTORY_START,
    SPEC,
    ZONE,
    Drawn,
    _ed,
    _summaries,
    _with_emergency_summary,
)
from tests.test_ed_summaries import drawn as _drawn
from tests.test_ed_summaries import without as _without

# test_ed_summaries.py's fixtures, by the names its tests take.
without = _without
drawn = _drawn

ED_DOC = ("-ED-", "-EDR-", "-EDF-")


def _visit_summaries(x: Drawn) -> list[tuple[EdVisit, Document]]:
    return list(zip(x.visits, _summaries(x.after), strict=True))


def test_an_asthma_course_under_6_is_given_in_the_department(drawn: list[Drawn]) -> None:
    """ed.toml's asthma, under 6 (`young`, test_ward_rulings.py): a child sent home on
    prednisolone, for 1 to 3 days, was given it in the department; one sent home on none was
    given salbutamol alone, and no course is started or filed. A course of one day reads
    "once", as acute.py writes any single dose (test_acute.py holds the wording by days)."""
    young = courses = 0
    for x in drawn:
        for v, s in _visit_summaries(x):
            day = v.arrived.date()
            if v.presentation != "asthma" or _age(x.before.person.birth_date, day) >= 6:
                continue
            young += 1
            e = s.facts["emergency"]
            new = set(x.after.medications) - set(x.before.medications)
            started = [m for m in new if m.drug == "prednisolone" and m.started == day]
            if e["continues"] is None:
                assert e["given"] in ED["presentations"]["asthma"]["department_young"], s.id
                assert "Prednisolone" not in e["given"] and "no new medicines." in s.text
                assert not started, s.id
                continue
            assert "Prednisolone" in e["given"] and e["continues"].startswith("prednisolone")
            assert re.search(r" (once|once daily for [23] days)$", e["continues"]), s.id
            courses += 1
    assert young > courses > 0


def test_an_asthma_review_is_sooner_after_a_course(drawn: list[Drawn]) -> None:
    """The maintainer, 2026-12-11: a child sent home on prednisolone is reviewed within 3 days
    (`follow_up_course`), any other within a week. None is a severe attack: that is the
    ward's, reviewed the next day (test_ward_rulings.py)."""
    p = ED["presentations"]["asthma"]
    seen = set()
    for x in drawn:
        for v, s in _visit_summaries(x):
            if v.presentation == "asthma":
                e = s.facts["emergency"]
                expected = p["follow_up_course"] if e["continues"] else p["follow_up"]
                assert e["follow_up"] in expected and f"Follow-up: {e['follow_up']}" in s.text
                seen.add(e["continues"] is None)
    assert seen == {True, False}
    assert all("3 days" in w for w in p["follow_up_course"])
    assert all("a week" in w for w in p["follow_up"])


def test_moving_as_of_keeps_the_documents_written_before_it(drawn: list[Drawn]) -> None:
    """Every draw is made before anything is left out (`ed_record`'s docstring): with an earlier
    as-of date, the department's documents are those of the full run written before it, word
    for word and fact for fact."""
    moved = 0
    for x in [x for x in drawn if len(x.visits) > 1][:40]:
        as_of = x.visits[len(x.visits) // 2].arrived.date()
        full = {d.id: d for d in x.after.documents if any(k in d.id for k in ED_DOC)}
        early = [d for d in _ed(x.before, x.gps, as_of).documents if any(k in d.id for k in ED_DOC)]
        assert {d.id for d in early} == {i for i, d in full.items() if d.written.date() < as_of}
        for d in early:
            assert (d.text, d.facts, d.written) == (
                full[d.id].text,
                full[d.id].facts,
                full[d.id].written,
            )
            moved += 1
    assert moved > 0


def test_the_department_line_writes_the_dose_or_the_young_line() -> None:
    """A dose by mg/kg is written in; a dose by weight band is the band's; a child lighter than
    the first band, or younger than `from_years`, has `department_young`'s line."""
    presentations = ED["presentations"]

    def line(key: str, kg: float, years: int) -> str:
        p = presentations[key]
        return department_line(p, wording(p, 0), kg, years)

    assert "Dexamethasone 1.8 mg orally" in line("croup", 12, 2)  # 0.15 mg/kg
    assert "Ondansetron 4 mg orally" in line("gastroenteritis", 20, 5)  # 15 to 30 kg
    assert line("gastroenteritis", 6, 0) == presentations["gastroenteritis"]["department_young"][0]
    assert line("asthma", 15, 4) == presentations["asthma"]["department_young"][0]
    assert "Prednisolone 30 mg orally" in line("asthma", 30, 8)
    for key, kg, years in (("croup", 12, 2), ("gastroenteritis", 6, 0), ("asthma", 30, 8)):
        assert "{dose}" not in line(key, kg, years) and "None" not in line(key, kg, years)


def test_no_temperature_for_an_injury(drawn: list[Drawn]) -> None:
    """A presentation that brings no fever (`febrile` 0: the injuries) states no temperature in
    its summary or the GP's referral note, and the GP's visit records none."""
    injuries = 0
    for x in drawn:
        for v, s in _visit_summaries(x):
            if ED["presentations"][v.presentation]["febrile"]:
                continue
            injuries += 1
            assert s.facts["emergency"]["temperature_c"] is None and "Temperature" not in s.text
            referral = s.facts["emergency"]["answers"]
            if referral:
                note = next(d for d in x.after.documents if d.id == referral)
                assert note.facts["temperature_c"] is None and "Temperature" not in note.text
                taken = [o for o in x.after.observations if o.document_id == referral]
                assert {o.kind for o in taken} == {"weight"}
    assert injuries > 0


def test_a_departure_past_midnight_states_its_day(drawn: list[Drawn]) -> None:
    late = 0
    for x in drawn:
        for v, s in _visit_summaries(x):
            if v.departed.date() == v.arrived.date():
                assert f"Departed {v.departed:%H:%M}." in s.text
                continue
            late += 1
            assert f"Departed {_day(v.departed)} {v.departed:%H:%M}." in s.text
    assert late > 0


def test_a_medicine_continued_is_not_listed_again_as_usual(drawn: list[Drawn]) -> None:
    continued = 0
    for x in drawn:
        for s in _summaries(x.after):
            if "already started by the GP" not in s.text:
                continue
            continued += 1
            usual = next(t for t in s.text.splitlines() if t.startswith("Usual medicines:"))
            assert s.facts["emergency"]["continues"] not in usual, s.id
    assert continued > 0


def _without_admission() -> PatientRecord:
    """An adult record whose admission summary has lost its "admission" facts: not the
    department's (no "emergency"), so malformed."""
    plain, _, _ = _with_emergency_summary()
    summary = next(d for d in plain.documents if d.kind == "discharge_summary")
    broken = replace(summary, facts={k: v for k, v in summary.facts.items() if k != "admission"})
    return replace(plain, documents=tuple(broken if d is summary else d for d in plain.documents))


def test_an_admission_summary_without_its_admission_is_an_error() -> None:
    """The readers pass by a summary marked as the department's, and fail loudly on any other
    without an admission rather than silently dropping its observations and repeat X-ray."""
    record = _without_admission()
    with pytest.raises(KeyError, match="admission"):
        further_reports(
            record, stream(SPEC.seed, "reports", record.person.id), ZONE, HISTORY_START,
            SPEC.as_of, 3, parameters()["reports"],
        )  # fmt: skip
    with pytest.raises(KeyError, match="admission"):
        visits(
            stream(SPEC.seed, "visits", record.person.id), record, (), 50, ZONE, HISTORY_START,
            SPEC.as_of, parameters()["encounters"], parameters()["blood_pressure"],
        )  # fmt: skip


def test_the_narrator_is_told_the_summary_is_a_registrar_s(drawn: list[Drawn]) -> None:
    """narrate.py tells the rewriter who wrote the document: the department's registrar, not
    the hospital resident who writes an admission's summary."""
    summary = _summaries(drawn[0].after)[0]
    prompts: list[str] = []
    narrate(summary, lambda prompt: prompts.append(prompt) or summary.text)
    assert "emergency medicine registrar" in prompts[0]
    assert "resident medical officer" not in prompts[0]
