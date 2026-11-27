"""Every source this tool knows. Add a source by adding it to all_sources()."""

from __future__ import annotations

from synthetichealthdata.refdata.grants import Grant, load_grants
from synthetichealthdata.refdata.sources.abs import abs_sources
from synthetichealthdata.refdata.sources.hl7au import Hl7AuFhirTestData
from synthetichealthdata.refdata.sources.loinc import Loinc
from synthetichealthdata.refdata.sources.ncts import ncts_sources
from synthetichealthdata.refdata.sources.pbs import PbsDateOfSupply, PbsScheduleCsv
from synthetichealthdata.refdata.spec import Restrictions, Source


def all_sources() -> dict[str, Source]:
    sources: list[Source] = [
        PbsScheduleCsv(),
        PbsDateOfSupply(),
        *ncts_sources(),
        Loinc(),
        Hl7AuFhirTestData(),
        *abs_sources(),
    ]
    registry = {s.id: s for s in sources}
    assert len(registry) == len(sources), "source ids must be unique"
    return registry


def effective_restrictions(source: Source, grants: dict[str, Grant] | None = None) -> Restrictions:
    """A source's restrictions, relaxed by any permission the project holds for it."""
    grant = (load_grants() if grants is None else grants).get(source.id)
    return grant.apply(source.restrictions) if grant else source.restrictions


def known_restrictions() -> dict[str, Restrictions]:
    grants = load_grants()
    return {sid: effective_restrictions(s, grants) for sid, s in all_sources().items()}
