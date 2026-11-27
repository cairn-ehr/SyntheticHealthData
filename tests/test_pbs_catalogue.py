from __future__ import annotations

import random
from pathlib import Path

import pytest

from synthetichealthdata.pbs import PbsCatalogue, authority_code_for, fix_pbs_codes
from tests.refdata.conftest import make_zip

ITEMS = """li_item_id,drug_name,li_form,program_code,pbs_code,benefit_type_code
a,Perindopril,Tablet containing perindopril erbumine 4 mg,GE,13371R,R
b,Perindopril,Tablet containing perindopril erbumine 4 mg,GE,13371R,R
c,Perindopril,Tablet containing perindopril erbumine 8 mg,GE,13372T,R
d,Empagliflozin,Tablet 10 mg,GE,10206E,S
e,Empagliflozin,Tablet 25 mg,GE,10202Y,S
f,Amitriptyline,Tablet containing amitriptyline hydrochloride 10 mg,GE,2417F,U
"""
RELS = """res_code,pbs_code,benefit_type_code
16157_16220_R,10206E,S
16203_15311_R,10206E,S
17001_17001_R,10206E,S
14238_14238_R,13371R,R
"""
RESTRICTIONS = """res_code,authority_method,treatment_of_code,li_html_text
16157_16220_R,STREAMLINED,16220,<h1>Schedule</h1><p>Diabetes mellitus type 2</p>
16203_15311_R,STREAMLINED,15311,<h1>Schedule</h1><p>Diabetes mellitus type 2 with insulin</p>
17001_17001_R,STREAMLINED,17001,<h1>Schedule</h1><p>Chronic heart failure</p>
14238_14238_R,RESTRICTED,14238,<h1>Schedule</h1><p>The condition must be hypertension</p>
"""


@pytest.fixture
def catalogue(tmp_path: Path) -> PbsCatalogue:
    bundle = tmp_path / "2026-10-01-PBS-API-CSV-files.zip"
    bundle.write_bytes(
        make_zip(
            {
                "tables_as_csv/items.csv": ITEMS,
                "tables_as_csv/item-restriction-relationships.csv": RELS,
                "tables_as_csv/restrictions.csv": RESTRICTIONS,
            }
        )
    )
    return PbsCatalogue.from_zip(bundle, schedule="2026-10-01")


def test_one_item_per_code_and_streamlined_codes_only(catalogue: PbsCatalogue) -> None:
    assert sorted(catalogue.items) == ["10202Y", "10206E", "13371R", "13372T", "2417F"]
    codes = [c.code for c in catalogue.items["10206E"].streamlined]
    assert codes == ["16220", "15311", "17001"]
    assert catalogue.items["13371R"].streamlined == ()
    assert catalogue.items["10206E"].streamlined[0].indication == "Diabetes mellitus type 2"


def test_invented_codes_become_real_ones_matching_the_strength(catalogue: PbsCatalogue) -> None:
    text = "Continue perindopril 8 mg mane (PBS code: 73219). Review in 3 months."
    fixed, [change] = fix_pbs_codes(text, catalogue)
    assert fixed == "Continue perindopril 8 mg mane (PBS code: 13372T). Review in 3 months."
    assert change.drug == "perindopril"


def test_claims_without_a_listed_medicine_are_removed(catalogue: PbsCatalogue) -> None:
    text = "Taking Losartan (PBS code: 74519) for blood pressure. PBS item 1234K noted."
    fixed, changes = fix_pbs_codes(text, catalogue)
    assert fixed == "Taking Losartan for blood pressure. noted."
    assert [c.replacement for c in changes] == ["", ""]


def test_text_without_claims_is_untouched(catalogue: PbsCatalogue) -> None:
    text = "Amitriptyline 10 mg nocte. BP 138/86."
    assert fix_pbs_codes(text, catalogue) == (text, [])


def test_medicine_named_too_far_back_does_not_claim_the_code(catalogue: PbsCatalogue) -> None:
    text = "Perindopril was stopped last year." + " " * 100 + "(PBS code: 99999)"
    fixed, [change] = fix_pbs_codes(text, catalogue)
    assert change.drug is None and "99999" not in fixed


def test_authority_code_follows_the_condition(catalogue: PbsCatalogue) -> None:
    note = "Started empagliflozin 10 mg daily. Authority {pbs_authority}."
    assert authority_code_for(note, catalogue, "type 2 diabetes mellitus") == "16220"
    assert authority_code_for(note, catalogue, "chronic heart failure") == "17001"
    assert authority_code_for(note, catalogue) == "16220"


def test_authority_code_without_a_streamlined_medicine_is_still_real(
    catalogue: PbsCatalogue,
) -> None:
    code = authority_code_for("Perindopril 4 mg.", catalogue, rng=random.Random(1))
    assert code in {"16220", "15311", "17001"}


def test_from_store_without_a_cached_schedule_is_none(tmp_path: Path) -> None:
    from synthetichealthdata.refdata.store import Store

    assert PbsCatalogue.from_store(Store(tmp_path / "empty")) is None


def test_invented_authority_codes_become_the_real_streamlined_code(
    catalogue: PbsCatalogue,
) -> None:
    text = (
        "Empagliflozin 10 mg daily, streamlined authority code 99999. "
        "Perindopril authority no. 12345."
    )
    fixed, changes = fix_pbs_codes(text, catalogue, "type 2 diabetes")
    assert fixed == "Empagliflozin 10 mg daily, streamlined authority code 16220. Perindopril."
    assert [c.drug for c in changes] == ["empagliflozin", "perindopril"]


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Perindopril 4 mg [PBS Code: X8AD].", "Perindopril 4 mg [PBS Code: 13371R]."),
        ("Perindopril 4 mg (PBS code: {pbs_code})", "Perindopril 4 mg (PBS code: 13371R)"),
        ("Perindopril 4 mg, PBS code is pending.", "Perindopril 4 mg, PBS code is pending."),
        ("Perindopril 4 mg, PBS item number 1234.", "Perindopril 4 mg, PBS item number 13371R."),
    ],
)
def test_claim_forms_models_write(catalogue: PbsCatalogue, text: str, expected: str) -> None:
    assert fix_pbs_codes(text, catalogue)[0] == expected


def test_the_real_placeholder_is_left_for_the_generator(catalogue: PbsCatalogue) -> None:
    text = "Empagliflozin 10 mg, authority code {pbs_authority}."
    fixed, _ = fix_pbs_codes(text, catalogue, "type 2 diabetes")
    assert fixed == text
