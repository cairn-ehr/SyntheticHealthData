"""Past medicines and the allergy list (issue 20), against [past_medicines] and [allergies]."""

from __future__ import annotations

import random
from collections import Counter
from dataclasses import replace
from datetime import date

import pytest

from synthetichealthdata.cohort.history import (
    ANAPHYLAXIS,
    adverse_effects,
    past_medicines,
    with_adrenaline_device,
)
from synthetichealthdata.cohort.medicines import _past_entry, class_drugs, substance_moiety
from synthetichealthdata.cohort.model import (
    CEASED,
    WITHHELD,
    AllergyEntry,
    Document,
    MedicationEntry,
)
from synthetichealthdata.cohort.narrate import missing_facts
from synthetichealthdata.cohort.rendering import allergy_line
from synthetichealthdata.cohort.simulate import draw_cohort
from synthetichealthdata.cohort.spec import CohortSpec, parameters
from tests.test_fibrillation import _record

SPEC = CohortSpec(seed=5, patients=4000, child_share=0.0)
ARBS = {"candesartan", "irbesartan", "olmesartan", "telmisartan", "valsartan"}


@pytest.fixture(scope="module")
def cohort():  # type: ignore[no-untyped-def]
    return draw_cohort(SPEC)


def _past(record):  # type: ignore[no-untyped-def]
    return [
        m for m in record.medications if m.stopped and m.reason_stopped not in (WITHHELD, CEASED)
    ]


def test_medicines_were_stopped_and_replaced_in_the_stated_shares(cohort) -> None:  # type: ignore[no-untyped-def]
    switched = {r["drug_class"]: r for r in parameters()["past_medicines"]["switched"]}
    on_arb = [r for r in cohort if any(m.stopped is None and m.drug in ARBS for m in r.medications)]
    coughed = sum(any(m.reason_stopped == "cough" for m in r.medications) for r in on_arb)
    assert coughed / len(on_arb) == pytest.approx(switched["acei_arb"]["share"], abs=0.025)
    on_statin = [
        r
        for r in cohort
        if any(m.stopped is None and m.drug_class == "statin" for m in r.medications)
    ]
    changed = sum(any(m.drug_class == "statin" for m in _past(r)) for r in on_statin)
    assert changed / len(on_statin) == pytest.approx(switched["statin"]["share"], abs=0.04)
    for rule in parameters()["past_medicines"]["ceased"]:
        without = [
            r
            for r in cohort
            if r.has(rule["condition"])
            and not any(
                m.stopped is None and m.drug_class == rule["drug_class"] for m in r.medications
            )
            and not any(m.reason_stopped == WITHHELD for m in r.medications)
        ]
        took = sum(any(m.drug_class == rule["drug_class"] for m in _past(r)) for r in without)
        assert took / len(without) == pytest.approx(rule["share"], abs=0.05), rule["drug_class"]


def test_a_replaced_medicine_is_another_drug_and_ends_when_the_next_starts(cohort) -> None:  # type: ignore[no-untyped-def]
    seen = 0
    # Unless the GP's medicine for atrial fibrillation gave way to the same drug at another dose.
    dose_changed = parameters()["onset"]["atrial_fibrillation"]["reason_dose_changed"]
    for r in cohort:
        # What the patient takes, or took until a hospital withheld it.
        current = {
            m.drug_class: m
            for m in r.medications
            if m.stopped is None or m.reason_stopped == WITHHELD
        }
        for m in _past(r):
            assert m.started < m.stopped <= (r.person.death_date or SPEC.as_of)
            now = current.get(m.drug_class)
            if now is not None:
                assert now.drug != m.drug or m.reason_stopped == dose_changed
                assert m.stopped <= now.started
                seen += 1
            if m.reason_stopped == "cough":
                assert m.drug in {"perindopril", "ramipril"} and now is not None
                assert now.drug in ARBS
    assert seen > 200


def test_no_direct_oral_anticoagulant_starts_before_its_pbs_listing(cohort) -> None:  # type: ignore[no-untyped-def]
    listed = parameters()["past_medicines"]["listed"]
    assert listed == {
        "rivaroxaban": date(2013, 8, 1),
        "apixaban": date(2013, 9, 1),
        "dabigatran": date(2013, 9, 1),
    }
    for r in cohort:
        for m in r.medications:
            if m.drug in listed:
                assert m.started >= listed[m.drug], (r.person.id, m)
            if m.drug == "warfarin" and m.reason_stopped and "direct oral" in m.reason_stopped:
                assert any(x.drug in listed and x.started == m.stopped for x in r.medications)
        # INR is not monitored after warfarin stops.
        stopped = [m.stopped for m in r.medications if m.drug == "warfarin" and m.stopped]
        if stopped and not any(m.drug == "warfarin" and not m.stopped for m in r.medications):
            assert not any(
                p.code == "INR" and e.collected.date() >= max(stopped)
                for e in r.episodes
                for p in e.panels
            )


@pytest.mark.parametrize("drug", ["apixaban", "dabigatran", "rivaroxaban"])
def test_a_direct_anticoagulant_begun_before_its_listing_was_warfarin_until_then(drug: str) -> None:
    """On a hand-made record: few of the cohort have had atrial fibrillation since before 2013."""
    cfg, begun, end = parameters()["past_medicines"], date(2010, 6, 1), SPEC.as_of
    listed = cfg["listed"][drug]
    for seed in range(20):
        for started in (begun, listed):
            now = _past_entry(drug, "anticoagulant", started)
            record = replace(_record(age=80, has=["atrial_fibrillation"]), medications=(now,))
            rng = random.Random(seed)
            after = past_medicines(rng, record, cfg, class_drugs(), _past_entry, end).medications
            if started == listed:
                assert after == (now,)
                continue
            warfarin, direct = after
            assert (warfarin.drug, warfarin.started) == ("warfarin", begun)
            assert warfarin.reason_stopped == "changed to a direct oral anticoagulant"
            assert direct == replace(now, started=warfarin.stopped)
            assert 0 <= (direct.started - listed).days <= cfg["changed_within_days"]


def test_the_allergy_list_follows_its_parameters(cohort) -> None:  # type: ignore[no-untyped-def]
    cfg = parameters()["allergies"]
    n = len(cohort)
    status = Counter(r.allergy_status for r in cohort)
    assert status["not_asked"] / n == pytest.approx(cfg["not_asked"], abs=0.02)
    assert 0.17 < status["recorded"] / n < 0.30
    for r in cohort:
        assert (r.allergy_status == "recorded") == bool(r.allergies)
    # Penicillin: 9.3% of South Australian adults (Yuson 2022).
    assert sum(r.allergic_to("penicillins") for r in cohort) / n == pytest.approx(0.09, abs=0.02)
    women = [r for r in cohort if r.person.sex == "female"]
    men = [r for r in cohort if r.person.sex == "male"]
    assert sum(bool(r.allergies) for r in women) / len(women) > 1.2 * sum(
        bool(r.allergies) for r in men
    ) / len(men)
    entries = [a for r in cohort for a in r.allergies]
    drawn = [a for a in entries if a.group is not None]
    unknown = sum(a.reaction is None for a in drawn if a.group == "penicillins")
    penicillin = sum(a.group == "penicillins" for a in drawn)
    assert unknown / penicillin == pytest.approx(
        cfg["reactions"]["antibiotic"]["not known"], abs=0.08
    )
    assert {a.kind for a in entries} == {"allergy", "adverse_effect"}
    assert {a.category for a in entries} == {"drug", "food", "other"}
    for a in entries:
        assert a.recorded <= SPEC.as_of
        if a.severity is not None:
            assert a.reaction is not None
        if a.reaction == "anaphylaxis" and a.severity:
            assert a.severity == "severe"
        # A single drug with a UNII is coded; a group, a food or a combination is not.
        if a.group is not None:
            assert a.drugref == (substance_moiety(a.substance) if a.category == "drug" else None)
    assert any(a.drugref for a in drawn) and any(a.drugref is None for a in drawn)
    assert substance_moiety("amoxicillin") and substance_moiety("penicillin") is None
    # No WHO INN in GSRS, and a drugref moiety all the same since its gate was widened.
    assert substance_moiety("morphine") == "300238c2-d957-56ad-98e0-0c5b93204fef"


def test_an_adult_with_food_anaphylaxis_holds_an_adrenaline_device(cohort) -> None:  # type: ignore[no-untyped-def]
    """Every adult whose food allergy is recorded as anaphylaxis has one 300 microgram device,
    from the day the first such entry was recorded (the maintainer, 2026-12-16, #105), and
    nobody else has one."""
    held = coded = 0
    for r in cohort:
        days = [a.recorded for a in r.allergies if a.group == "foods" and a.reaction == ANAPHYLAXIS]
        devices = [m for m in r.medications if m.drug_class == "adrenaline_autoinjector"]
        assert [(m.started, m.stopped) for m in devices] == ([(min(days), None)] if days else [])
        assert r.medications == tuple(sorted(r.medications, key=lambda m: (m.started, m.drug)))
        for m in devices:
            assert (m.drug, m.strength, m.pbs_code) == ("adrenaline", "300 micrograms", "8698T")
            coded += m.drugref is not None
        held += len(devices)
    assert held > 5 and coded


def test_two_food_anaphylaxes_bring_one_device_and_a_drug_brings_none(cohort) -> None:  # type: ignore[no-untyped-def]
    def entry(substance: str, group: str, reaction: str, day: date) -> AllergyEntry:
        return AllergyEntry(substance, "food", group, "allergy", reaction, "documented", day)

    def device(day: date) -> MedicationEntry:
        return MedicationEntry("adrenaline", "adrenaline_autoinjector", (), day)

    plain = replace(cohort[0], medications=())
    peanut = entry("peanut", "foods", ANAPHYLAXIS, date(2020, 5, 1))
    nuts = entry("tree nuts", "foods", ANAPHYLAXIS, date(2019, 5, 1))
    both = with_adrenaline_device(replace(plain, allergies=(nuts, peanut)), device)
    assert both.medications == (device(date(2019, 5, 1)),)
    for other in (
        entry("penicillin", "penicillins", ANAPHYLAXIS, date(2020, 5, 1)),
        entry("peanut", "foods", "urticaria", date(2020, 5, 1)),
    ):
        assert with_adrenaline_device(replace(plain, allergies=(other,)), device).medications == ()


def test_a_medicine_stopped_for_an_adverse_effect_is_on_the_allergy_list(cohort) -> None:  # type: ignore[no-untyped-def]
    effects = adverse_effects(parameters()["past_medicines"])
    assert {"cough", "muscle aches", "ankle swelling"} <= effects
    seen = 0
    for r in cohort:
        reacted = {(m.drug, m.reason_stopped) for m in r.medications if m.reason_stopped in effects}
        listed = {(a.substance, a.reaction) for a in r.allergies if a.group is None}
        assert reacted == listed, r.person.id
        seen += len(reacted)
        for a in r.allergies:
            if a.group is None:
                assert a.kind == "adverse_effect" and a.source == "documented"
        # A class stopped for an adverse effect is not started again in hospital.
        for m in r.medications:
            if m.reason_stopped in effects:
                assert not any(
                    x.drug_class == m.drug_class and x.started >= m.stopped and x.drug == m.drug
                    for x in r.medications
                    if x is not m
                )
    assert seen > 120


def test_documents_state_the_allergy_list_and_hospitals_respect_it(cohort) -> None:  # type: ignore[no-untyped-def]
    entry = AllergyEntry(
        "codeine", "drug", "opioids", "adverse_effect", "nausea", "documented", date(2020, 1, 1)
    )
    assert allergy_line(entry) == "codeine (adverse effect: nausea)"
    notes = given = 0
    for r in cohort:
        for d in r.documents:
            if d.kind == "discharge_summary" or d.id.endswith("-NOTE-1"):
                emergency = "emergency" in d.facts  # whose layout has them on one line
                heading = "Allergies: " if emergency else "Allergies and adverse reactions:"
                assert heading in d.text
                day = d.written.date()
                known = [a for a in r.allergies if a.recorded <= day]
                if known:
                    assert d.facts["allergies"] == [allergy_line(a) for a in known]
                    assert all(a.substance in d.text for a in known)
                    notes += 1
                elif r.allergy_status == "not_asked":
                    assert d.facts["allergies"] == ["allergy status not recorded"]
                else:
                    assert d.facts["allergies"] == ["no known allergies"]
            if d.facts.get("admission", {}).get("reason") == "pneumonia":
                (antibiotic,) = d.facts["antibiotics"]
                given += 1
                if r.allergic_to("penicillins"):
                    assert (
                        antibiotic != "amoxicillin"
                        and "amoxicillin"
                        not in d.text.replace("Allergies", "").split("Medications on discharge:")[1]
                    )
                    assert "benzylpenicillin" not in d.text
                else:
                    assert antibiotic == "amoxicillin"
                if r.allergic_to("tetracyclines"):
                    assert antibiotic != "doxycycline" and "oral doxycycline" not in d.text
    assert notes > 300 and given > 30


def test_a_rewrite_that_drops_an_allergy_is_rejected() -> None:
    doc = Document(
        id="X", kind="progress_note", written=None, author=None, title="t",  # type: ignore[arg-type]
        text="Allergies: penicillin (rash). BP 120/80.",
        facts={"allergies": ["penicillin (rash)"]},
    )  # fmt: skip
    assert missing_facts(doc, "Allergic to penicillin, rash. BP 120/80.") == []
    assert missing_facts(doc, "BP 120/80.") == ["allergy dropped: penicillin"]
    none = Document(
        id="Y", kind="progress_note", written=None, author=None, title="t",  # type: ignore[arg-type]
        text="No known allergies.", facts={"allergies": ["no known allergies"]},
    )  # fmt: skip
    assert missing_facts(none, "Nil known allergies.") == ["allergy dropped: no known allergies"]
