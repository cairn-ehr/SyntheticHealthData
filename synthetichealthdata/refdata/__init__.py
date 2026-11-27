"""Licence-gated reference data for synthetic health record generation.

Restricted sources (the PBS Schedule, SNOMED CT-AU and AMT, RCPA SPIA, the full LOINC release)
cannot be bundled with this AGPL project. This package lets each user fetch them locally after
reading and accepting the licensor's own terms, records that acceptance against the exact
wording, keeps the files outside any repository, and carries each source's restrictions
forward so that a generated corpus can be checked before it is published.
"""

from synthetichealthdata.refdata.profiles import Profile, ProfileViolation, require, violations
from synthetichealthdata.refdata.service import Outcome, Refdata
from synthetichealthdata.refdata.spec import Restrictions, Source
from synthetichealthdata.refdata.store import Release, Store

__all__ = [
    "Outcome",
    "Profile",
    "ProfileViolation",
    "Refdata",
    "Release",
    "Restrictions",
    "Source",
    "Store",
    "require",
    "violations",
]
