"""The HbA1c of a child with type 1 diabetes: its two units, and why the blood was taken.

A child's HbA1c is measured at each visit to the diabetes team (diabetes_course.py). It reaches
the GP in the clinic's letter after the visit (diabetes_letters.py) and, where a laboratory
collected the blood, as a laboratory report copied to the GP (diabetes_reports.py). A child's
HbA1c has no reference interval (analytes.py), so no result is flagged. The research is in
"research_notes/Children, November 2026/paediatric_reports.md", section 3.
"""

from __future__ import annotations

REASON = "diabetes review"
"""Why the blood was taken, as the Episode records it: an adult's diabetes review says the same."""


def ngsp(ifcc: float) -> float:
    """HbA1c in % (NGSP) from mmol/mol (IFCC), by the master equation, as physiology.py."""
    return 0.0915 * ifcc + 2.15
