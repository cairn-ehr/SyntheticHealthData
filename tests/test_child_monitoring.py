"""The HbA1c's two units (cohort/child_monitoring.py). A child's HbA1c reports and letters are
tested with the diabetes course (test_diabetes_reports.py, test_diabetes_letters.py)."""

from __future__ import annotations

import pytest

from synthetichealthdata.cohort.child_monitoring import REASON, ngsp


def test_ngsp_by_the_master_equation() -> None:
    # 48 mmol/mol is 6.5%, 53 is 7.0%, 64 is 8.0%: the IFCC-NGSP master equation.
    assert ngsp(48) == pytest.approx(6.5, abs=0.05)
    assert ngsp(53) == pytest.approx(7.0, abs=0.05)
    assert ngsp(64) == pytest.approx(8.0, abs=0.05)
    assert REASON == "diabetes review"
