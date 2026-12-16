"""The checks made of data/diabetes.toml when it is read (cohort/diabetes_checks.py, #95): a
wrong edit is refused with the table and the key it is in, and is not absorbed by a redraw or
left to fail deep in a draw."""

from __future__ import annotations

import copy
from typing import Any

import pytest

from synthetichealthdata.cohort import childdata, diabetes_checks
from synthetichealthdata.cohort.diabetes_checks import checked, problems
from tests.test_diabetes_course import _course

CFG = childdata.diabetes()


def _edited(path: str, value: Any) -> dict[str, Any]:
    """diabetes.toml with the value at the dotted `path` replaced by `value`."""
    cfg = copy.deepcopy(CFG)
    *tables, key = path.split(".")
    table = cfg
    for name in tables:
        table = table[name]
    assert key in table, path
    table[key] = value
    return cfg


def test_the_file_as_it_stands_has_no_problem() -> None:
    assert problems(CFG) == []
    assert checked(CFG) is CFG


@pytest.mark.parametrize(
    ("path", "value", "named"),
    [
        # The 97.5th centile under the median: until now absorbed by the redraws.
        ("abnormal.thyroid.subclinical_tsh.high", 5, "[abnormal.thyroid] subclinical_tsh"),
        # A median under the interval's upper limit at some age: most draws would be redrawn.
        ("abnormal.thyroid.subclinical_tsh.median", 7, "[abnormal.thyroid] subclinical_tsh"),
        ("abnormal.thyroid.overt_tsh.low", -1, "[abnormal.thyroid] overt_tsh.low"),
        ("abnormal.thyroid.overt_ft4.low", 12, "[abnormal.thyroid] overt_ft4"),
        # Until now a "math domain error" or a ZeroDivisionError that named no parameter.
        ("values.uacr.early.gsd", 0, "[values.uacr] early.gsd"),
        ("values.uacr.late.gsd", 1, "[values.uacr] late.gsd"),
        ("values.triglycerides.median", 0, "[values.triglycerides] median"),
        ("values.ttg_iga.cutoff", 0, "[values.ttg_iga] cutoff"),
        # The admission at diagnosis: severities that are not one whole, classes that overlap.
        ("admission.severity.mild", 0.5, "[admission] severity"),
        ("admission.results.ph.mild", [7.20, 7.35], "[admission.results] ph.mild"),
        ("admission.results.bicarbonate.severe", [2, 6], "[admission.results] bicarbonate.severe"),
        ("admission.results.ketones.none", [0.2, 3.5], "[admission.results] ketones.none"),
        ("values.ttg_iga.positive.gsd", 0.9, "[values.ttg_iga] positive.gsd"),
        # A positive serology's median at the cut-off: half the draws would be redrawn.
        ("values.ttg_iga.positive.median_times_cutoff", 1, "[values.ttg_iga] positive"),
        ("values.ttg_iga.negative", [3.0, 0.5], "[values.ttg_iga] negative"),
        ("values.iga.deficient", [0.06, 0.01], "[values.iga] deficient"),
        ("abnormal.coeliac.iga_deficient", 1.5, "[abnormal.coeliac] iga_deficient"),
    ],
)
def test_a_wrong_edit_is_named_by_its_table_and_key(path: str, value: Any, named: str) -> None:
    found = problems(_edited(path, value))
    assert any(named in line for line in found), found
    with pytest.raises(ValueError, match=r"diabetes\.toml"):
        checked(_edited(path, value))


def test_the_file_is_checked_when_it_is_read(monkeypatch: pytest.MonkeyPatch) -> None:
    """`childdata.diabetes()` refuses a file with a problem: no cohort is drawn from it."""
    wrong = ["[values.ldl] sd: 0 must be over 0"]
    monkeypatch.setattr(diabetes_checks, "problems", lambda _cfg: wrong)
    childdata.diabetes.cache_clear()
    try:
        with pytest.raises(ValueError, match=r"diabetes\.toml.*\[values\.ldl\] sd"):
            childdata.diabetes()
    finally:
        monkeypatch.undo()
        childdata.diabetes.cache_clear()
    assert childdata.diabetes() == CFG


def test_the_share_of_iga_deficient_children_is_the_file_s() -> None:
    """`[abnormal.coeliac].iga_deficient` is the share of children whose total IgA is under
    0.07 g/L at every coeliac screen. The file's 0.005 expects 7 of 1,500 children, too few to
    hold to, so the share is turned up to 0.3 here: the draw reads the file's value."""
    share, n = 0.3, 1500
    cfg = _edited("abnormal.coeliac.iga_deficient", share)
    screened = deficient = 0
    for seed in range(n):
        c = _course(seed, cfg=cfg)
        iga = [x.values["iga"] for x in c.at_diagnosis if x.test == "coeliac"]
        iga += [x.values["iga"] for v in c.visits for x in v.screen if x.test == "coeliac"]
        if not iga:
            continue
        screened += 1
        low = [value < 0.07 for value in iga]
        assert all(low) or not any(low)  # deficient at every screen, or at none
        deficient += low[0]
    assert screened > 0.9 * n
    assert abs(deficient / screened - share) < 3 * (share * (1 - share) / screened) ** 0.5
