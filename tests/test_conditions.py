"""The further conditions of issue 27, their medicines and what the record says of them."""

from __future__ import annotations

from collections import Counter

import pytest

from synthetichealthdata.cohort.medicines import moiety_of, strength_of, substance_moiety
from synthetichealthdata.cohort.model import PatientRecord
from synthetichealthdata.cohort.physiology import Baseline
from synthetichealthdata.cohort.prevalence import CHRONIC
from synthetichealthdata.cohort.simulate import draw_patient
from synthetichealthdata.cohort.spec import CohortSpec, parameters

SPEC = CohortSpec(seed=7, patients=2500, child_share=0.0)
FURTHER = CHRONIC[6:]


@pytest.fixture(scope="module")
def drawn() -> list[tuple[PatientRecord, Baseline]]:
    return [draw_patient(SPEC, i) for i in range(1, SPEC.patients + 1)]


def _classes(record: PatientRecord) -> set[str]:
    return {m.drug_class for m in record.medications}


def test_each_further_condition_is_in_the_cohort_with_its_code_and_medicines(drawn) -> None:  # type: ignore[no-untyped-def]
    assert FURTHER[0] == "ischaemic_heart_disease" and len(FURTHER) == 10
    cfg = parameters()
    held = Counter(c.concept for r, _ in drawn for c in r.conditions)
    for concept in FURTHER:
        assert held[concept] > 40, concept
        assert cfg["conditions"][concept]["icd11_entity"].isdigit()
        assert concept in cfg["treatment"] and concept in cfg["treatment_targets"]
    taken = Counter(m.drug_class for r, _ in drawn for m in r.medications)
    for wanted in cfg["treatment_targets"].values():
        for drug_class in wanted:
            assert taken[drug_class] > 5, drug_class
    # Every group and regimen names conditions and classes that exist.
    for group, regimen in cfg["treatment_regimen"].items():
        rule = cfg["treatment_groups"][group]
        assert set(rule["with"]) | set(rule.get("without", ())) <= set(CHRONIC)
        assert set(regimen) <= set(cfg["medicines"]) and sum(regimen.values()) <= 1


def test_the_cohort_is_no_longer_mostly_cardiometabolic(drawn) -> None:  # type: ignore[no-untyped-def]
    """Most adults on a practice's books have one of the sixteen conditions, so drawing
    patients with a condition no longer makes the cohort old and male (issue 27: women
    were 48% of it, and 56.6% of BEACH's encounters)."""
    women = sum(r.person.sex == "female" for r, _ in drawn) / len(drawn)
    assert women == pytest.approx(0.56, abs=0.03)
    only_further = sum(
        bool(r.conditions) and all(c.concept in FURTHER for c in r.conditions) for r, _ in drawn
    )
    assert only_further / len(drawn) > 0.25


def test_at_most_one_maintenance_inhaler_and_the_right_one(drawn) -> None:  # type: ignore[no-untyped-def]
    maintenance = {"ics_laba", "ics", "lama", "laba_lama", "triple_inhaler"}
    seen: Counter[str] = Counter()
    for r, _ in drawn:
        inhalers = _classes(r) & maintenance
        assert len(inhalers) <= 1, r.person.id
        if not (r.has("asthma") or r.has("copd")):
            assert not inhalers and "saba" not in _classes(r)
        if r.has("asthma"):
            # Asthma is never treated with a long-acting bronchodilator and no corticosteroid.
            assert not inhalers & {"lama", "laba_lama"}, r.person.id
            if not r.has("copd"):
                assert "triple_inhaler" not in inhalers
        if r.has("copd") and not r.has("asthma"):
            assert "ics" not in inhalers
            seen.update(inhalers or {"none"})
    alone = sum(seen.values())
    # 47.3% of general-practice patients with COPD alone were on no maintenance inhaler in
    # 2016 (PBS post-market review of COPD medicines, 2017).
    assert seen["none"] / alone == pytest.approx(0.45, abs=0.12)


def test_medicines_that_are_not_taken_together_or_below_their_limit(drawn) -> None:  # type: ignore[no-untyped-def]
    assert ["anticoagulant", "antiplatelet"] in parameters()["prescribing"]["not_together"]
    for r, b in drawn:
        current = {m.drug_class for m in r.medications if m.stopped is None}
        assert not {"anticoagulant", "antiplatelet"} <= current, r.person.id
        if "nsaid" in _classes(r):
            assert b.egfr - b.egfr_decline * SPEC.history_years >= 30
    # An NSAID with reduced kidney function does occur, and the note says so: it never
    # advises against a medicine it lists.
    reviewed = 0
    for r, _ in drawn:
        for d in r.documents:
            if not d.id.endswith("-NOTE-1"):
                continue
            on_nsaid = any(m.drug_class == "nsaid" for m in r.taking(d.written.date()))
            assert ("NSAID use to be reviewed" in d.text) <= on_nsaid
            assert not ("avoid NSAIDs" in d.text and on_nsaid), r.person.id
            reviewed += "NSAID use to be reviewed" in d.text
    assert reviewed > 3


def test_a_combination_states_its_strengths_in_the_order_of_its_name() -> None:
    codeine = "Tablet containing codeine phosphate hemihydrate 30 mg with paracetamol 500 mg"
    assert strength_of(codeine, "paracetamol + codeine") == "500 mg/30 mg"
    triple = (
        "Powder for oral inhalation in breath actuated device containing fluticasone furoate "
        "100 micrograms with umeclidinium 62.5 micrograms (as bromide) and vilanterol 25 "
        "micrograms (as trifenatate) per dose, 30 doses"
    )
    assert (
        strength_of(triple, "fluticasone furoate + umeclidinium + vilanterol")
        == "100 micrograms/62.5 micrograms/25 micrograms"
    )
    arni = "Tablet containing sacubitril 48.6 mg with valsartan 51.4 mg"
    assert strength_of(arni, "sacubitril + valsartan") == "49 mg/51 mg"
    # One substance: the first strength, whatever else the form mentions.
    salbutamol = "Pressurised inhalation 100 micrograms (as sulfate) per dose with dose counter"
    assert strength_of(salbutamol, "salbutamol") == "100 micrograms"
    assert strength_of("Tablet 40 mg") == "40 mg"


def test_directions_follow_the_drug_and_its_form(drawn) -> None:  # type: ignore[no-untyped-def]
    by_drug: dict[str, set[tuple[str | None, str | None, str | None]]] = {}
    for r, _ in drawn:
        for m in r.medications:
            by_drug.setdefault(m.drug, set()).add((m.form, m.strength, m.directions))
    assert all(d == "inhaled as needed" for _, _, d in by_drug["salbutamol"])
    # A patch has no strength: its PBS item gives what it contains, not a dose.
    for form, strength, directions in by_drug["buprenorphine"]:
        assert form and form.startswith("Transdermal patch") and strength is None
        assert directions == "one patch weekly"
    for form, strength, directions in by_drug["glyceryl trinitrate"]:
        patch = bool(form and "patch" in form)
        assert (strength is None) == patch
        assert ("patch" in (directions or "")) == patch
    for form, _, directions in by_drug["paracetamol"]:
        slow = bool(form and "modified release" in form)
        assert directions == f"2 tablets {'three' if slow else 'four'} times daily" + (
            "" if slow else " as needed"
        )
    assert (
        "Injection 60 mg in 1 mL pre-filled syringe",
        "60 mg",
        "subcutaneously every 6 months",
    ) in (by_drug["denosumab"])
    lines = {m.line for r, _ in drawn for m in r.medications}
    assert "levothyroxine 100 micrograms in the morning before food" in lines
    # Directions that go with the form.
    naproxen = by_drug.get("naproxen", set())
    assert naproxen
    for form, _, directions in naproxen:
        slow = bool(form and "sustained release" in form)
        assert directions == ("daily" if slow else "twice daily")
    assert "tiotropium 2.5 micrograms 2 inhalations once daily" in lines
    assert "tiotropium 18 micrograms inhaled once daily" in lines
    assert not any(x.startswith("budesonide 1 mg inhaled") for x in lines)
    assert "budesonide + formoterol 200 micrograms/6 micrograms inhaled twice daily" in lines


def test_a_combination_inhaler_is_uncoded_and_single_drugs_are_coded(drawn) -> None:  # type: ignore[no-untyped-def]
    cfg = parameters()["coding"]
    for r, _ in drawn:
        for m in r.medications:
            if " + " in m.drug and m.drug != "insulin aspart + insulin aspart protamine":
                assert m.drug in cfg["uncoded_combinations"] and m.drugref is None
    assert moiety_of("tiotropium") and moiety_of("budesonide + formoterol") is None
    # Substances drugref admits without a WHO INN since its gate was widened.
    for substance in ("morphine", "codeine", "aspirin", "levothyroxine"):
        assert substance_moiety(substance), substance


def test_the_allergy_list_does_not_contradict_the_new_medicines(drawn) -> None:  # type: ignore[no-untyped-def]
    agents = parameters()["allergies"]["agents"]
    assert agents["opioids"]["not_with_classes"] == ["opioid"]
    opioid_entries = nsaid_entries = 0
    for r, _ in drawn:
        groups = {a.group for a in r.allergies}
        opioid_entries += "opioids" in groups
        nsaid_entries += "nsaids" in groups
        if "opioid" in _classes(r):
            assert "opioids" not in groups, r.person.id
        if "nsaid" in _classes(r) or any(m.drug == "aspirin" for m in r.medications):
            assert "nsaids" not in groups, r.person.id
    assert opioid_entries > 20 and nsaid_entries > 10


def test_the_note_has_a_plan_for_each_condition_naming_its_medicines(drawn) -> None:  # type: ignore[no-untyped-def]
    openings = {
        "gord": "Reflux:",
        "depression": "Depression:",
        "asthma": "Asthma:",
        "osteoporosis": "Osteoporosis:",
        "ischaemic_heart_disease": "Ischaemic heart disease:",
    }
    seen: Counter[str] = Counter()
    for r, _ in drawn:
        note = next((d for d in r.documents if d.id.endswith("-NOTE-1")), None)
        if note is None:
            continue
        day = note.written.date()
        taking = {m.drug_class: m.drug for m in r.taking(day)}
        held = {c.concept for c in r.conditions if c.onset <= day}
        for concept, opening in openings.items():
            if concept not in held:
                assert opening not in note.text
                continue
            [line] = [x for x in note.facts["plan"] if x.startswith(opening)]
            assert f" - {line}" in note.text
            seen[concept] += 1
        if "gord" in held:
            [line] = [x for x in note.facts["plan"] if x.startswith("Reflux:")]
            ending = (
                f"continue {taking['ppi']}." if "ppi" in taking else "no regular medicine for it."
            )
            assert line.endswith(ending)
    assert all(seen[c] > 20 for c in openings)


def test_findings_of_the_review_stay_fixed(drawn) -> None:  # type: ignore[no-untyped-def]
    """An independent review of 2026-11-29 found each of these in the cohort."""
    from synthetichealthdata.cohort.admissions import _treated_for

    # A kind of heart failure stands for heart failure, so its onset counts for a beta blocker.
    assert "heart_failure" in _treated_for()["beta_blocker"]
    assert not any("reduced" in c or "preserved" in c for c in _treated_for()["beta_blocker"])
    untreated = said = 0
    for r, _ in drawn:
        current = {m.drug_class: m.drug for m in r.medications if m.stopped is None}
        # Regular paracetamol is not taken beside paracetamol with codeine.
        if current.get("opioid") == "paracetamol + codeine":
            assert "paracetamol" not in current
        # Ticagrelor is not taken alone for years, and budesonide is not nebulised.
        assert current.get("antiplatelet") != "ticagrelor"
        assert not any("Nebuliser" in (m.form or "") for m in r.medications)
        for d in r.documents:
            if not d.id.endswith("-NOTE-1"):
                continue
            taking = {m.drug_class for m in r.taking(d.written.date())}
            if "TSH" in d.facts["results"] or "tsh" in d.facts["results"]:
                line = next((x for x in d.facts["plan"] if x.startswith("Hypothyroidism:")), None)
                if line and "levothyroxine" not in taking:
                    untreated += 1
                    assert "euthyroid" not in line and "TSH" in line
            if "nsaid" in taking and "anticoagulant" in taking:
                said += 1
                assert "NSAID use to be reviewed" in d.text
    assert untreated + said > 0
