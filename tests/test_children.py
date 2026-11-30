from __future__ import annotations

import hashlib

from synthetichealthdata.cohort.simulate import CohortSpec, draw_cohort


def _adult_digest(records) -> str:  # type: ignore[no-untyped-def]
    """What this work must not move. Clinicians are left out: they gain a field."""
    kept = [
        (r.person, r.conditions, r.medications, r.allergies, r.episodes, r.observations,
         [(d.id, d.written, d.text) for d in r.documents],
         [(e.id, e.when, e.mode, e.reason) for e in r.encounters],
         [(a.admitted, a.discharged) for a in r.admissions], r.registrations)
        for r in records
    ]  # fmt: skip
    return hashlib.sha256(repr(kept).encode()).hexdigest()


def test_without_children_the_cohort_is_what_it_was() -> None:
    records = draw_cohort(CohortSpec(seed=3, patients=120, identity_noise=1.0))
    assert (
        _adult_digest(records) == "148f16b25d9afeae6f9a764349c667d61bd0d50cc0ccd1e4038cc9172c1d3482"
    )
