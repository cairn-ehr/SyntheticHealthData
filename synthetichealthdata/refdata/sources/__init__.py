"""Every source this tool knows. Add a source by adding it to all_sources()."""

from __future__ import annotations

from synthetichealthdata.refdata.sources.hl7au import Hl7AuFhirTestData
from synthetichealthdata.refdata.sources.loinc import Loinc
from synthetichealthdata.refdata.sources.ncts import ncts_sources
from synthetichealthdata.refdata.sources.pbs import PbsScheduleCsv
from synthetichealthdata.refdata.spec import Restrictions, Source


def all_sources() -> dict[str, Source]:
    sources: list[Source] = [PbsScheduleCsv(), *ncts_sources(), Loinc(), Hl7AuFhirTestData()]
    registry = {s.id: s for s in sources}
    assert len(registry) == len(sources), "source ids must be unique"
    return registry


def known_restrictions() -> dict[str, Restrictions]:
    return {sid: s.restrictions for sid, s in all_sources().items()}
