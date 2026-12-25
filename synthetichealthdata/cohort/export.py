"""Write a cohort: the laboratory feed, each patient's record context, and a manifest."""

from __future__ import annotations

import json
from dataclasses import asdict
from datetime import date, datetime
from pathlib import Path
from typing import Any

from synthetichealthdata.cohort.database import write_database
from synthetichealthdata.cohort.hl7 import authority, encode_feed
from synthetichealthdata.cohort.hl7_codes import (
    COMMENT_LOINC,
    LOINC,
    PATIENT_AUTHORITY,
    PROFILES,
    REF_CODES,
    REF_SNOMED,
)
from synthetichealthdata.cohort.hl7_letters import encode_letters
from synthetichealthdata.cohort.identity import KINDS
from synthetichealthdata.cohort.medicines import calibration_medicines
from synthetichealthdata.cohort.model import Document, PatientRecord
from synthetichealthdata.cohort.prevalence import CHRONIC, calibration
from synthetichealthdata.cohort.spec import CohortSpec, parameters, remote_parameters
from synthetichealthdata.refdata.grants import load_grants
from synthetichealthdata.refdata.profiles import cautions

ICD11_ENTITY = "http://id.who.int/icd/entity"
DRUGREF = "drugref-moiety"
PATIENT_SYSTEM = "urn:synthetichealthdata:patient"
IHI_SYSTEM = "http://ns.electronichealth.net.au/id/hi/ihi/1.0"
MEDICARE_SYSTEM = "http://ns.electronichealth.net.au/id/medicare-number"
FORMAT = 1


def heart_failure_type(record: PatientRecord) -> str | None:
    """reduced or preserved ejection fraction, for a patient with heart failure."""
    if record.heart_failure_reduced is None:
        return None
    return "reduced" if record.heart_failure_reduced else "preserved"


def context_of(record: PatientRecord) -> dict[str, Any]:
    """What the health record knows about a patient besides their results.

    Shaped for a ReportTriage context reader: conditions and medicines carry ReportTriage's
    concept keys, an ICD-11 entity or a drugref moiety unless the row was left uncoded
    ([coding] in cohort.toml), and start dates.
    """
    p = record.person
    return {
        "provenance": "synthetic",
        "patient": {
            "id": p.id,
            "person_id": p.id,
            "identifiers": [
                {"system": PATIENT_SYSTEM, "value": p.id, "hl7": f"{PATIENT_AUTHORITY}^MR"},
                *([{"system": IHI_SYSTEM, "value": p.ihi}] if p.ihi else []),
                *([{"system": MEDICARE_SYSTEM, "value": p.medicare}] if p.medicare else []),
            ],
            "family": p.family,
            "given": p.given,
            "middle": p.middle,
            "sex": p.sex,
            "gender": p.gender,
            "preferred_name": p.preferred_name,
            "next_of_kin": asdict(p.next_of_kin) if p.next_of_kin else None,
            "birth_date": p.birth_date.isoformat(),
            "birth_precision": p.birth_precision,
            "relative_of": p.relative_of,
            "relation": p.relation,
            "death_date": p.death_date.isoformat() if p.death_date else None,
            "state": p.state,
            "indigenous_status": p.indigenous_status,
            "concession_card": p.concession_card,
        },
        "gp": {k: v for k, v in asdict(record.gp).items() if k != "role"},
        "conditions": [
            {
                "concepts": [c.concept],
                "label": c.label,
                "coding": {"system": ICD11_ENTITY, "code": c.icd11_entity}
                if c.icd11_entity
                else None,
                "onset": c.onset.isoformat(),
                "resolved": c.resolved.isoformat() if c.resolved else None,
                "active": c.resolved is None,
            }
            for c in record.conditions
        ],
        "medications": [
            {
                "drug": m.drug,
                "concepts": list(m.concepts),
                "coding": {"system": DRUGREF, "code": m.drugref} if m.drugref else None,
                "pbs_item": m.pbs_code,
                "form": m.form,
                "strength": m.strength,
                "directions": m.directions,
                "started": m.started.isoformat(),
                "stopped": m.stopped.isoformat() if m.stopped else None,
                "reason_stopped": m.reason_stopped,
                "active": m.stopped is None,
            }
            for m in record.medications
        ],
        "allergy_status": record.allergy_status,
        "allergies": [
            {
                "substance": a.substance,
                "category": a.category,
                "group": a.group,
                "kind": a.kind,
                "reaction": a.reaction,
                "severity": a.severity,
                "source": a.source,
                "recorded": a.recorded.isoformat(),
                "coding": {"system": DRUGREF, "code": a.drugref} if a.drugref else None,
            }
            for a in record.allergies
        ],
        "registrations": [
            {
                "n": n,
                "person_id": p.id,
                "kind": r.kind,
                "holder": r.holder,
                "id": r.id,
                "hl7": f"{authority(r.holder)}^MR",
                "family": r.family,
                "given": r.given,
                "middle": r.middle,
                "sex": r.sex,
                "birth": r.birth,
                "ihi": r.ihi,
                "medicare": r.medicare,
                "street": r.street,
                "suburb": r.suburb,
                "state": r.state,
                "postcode": r.postcode,
                "valid_from": r.valid_from.isoformat() if r.valid_from else None,
                "valid_to": r.valid_to.isoformat() if r.valid_to else None,
                "differences": list(r.differences),
            }
            for n, r in enumerate(record.registrations, 1)
        ],
        "encounters": [
            {
                "id": v.id,
                "occurred": v.when.isoformat(),
                "clinician": v.clinician.titled,
                "mode": v.mode,
                "reason": v.reason,
                "document_id": v.document_id,
            }
            for v in record.encounters
        ],
        "observations": [
            {
                "taken": o.taken.isoformat(),
                "kind": o.kind,
                "value": o.value,
                "value2": o.value2,
                "unit": o.unit,
                "encounter_id": o.encounter_id,
                "document_id": o.document_id,
            }
            for o in record.observations
        ],
        "risk_factors": [
            {
                "recorded": x.recorded.isoformat(),
                "kind": x.kind,
                "status": x.status,
                "encounter_id": x.encounter_id,
            }
            for x in record.risk_factors
        ],
        "heart_failure_type": heart_failure_type(record),
        "ckd_stage_at_start": record.ckd_stage,
        "immunisation_status": record.immunisation_status,
        "immunisations": [
            {
                "given": i.given.isoformat(),
                "vaccine": i.vaccine,
                "label": i.label,
                "dose": i.dose,
                "point": i.point,
                "brand": i.brand,
                "setting": i.setting,
                "batch": i.batch,
                "site": i.site,
                "given_by": i.given_by.titled if i.given_by else None,
                "encounter_id": i.encounter_id,
            }
            for i in record.immunisations
        ],
        "collections": [
            {
                "id": e.id,
                "registration": None if e.registration is None else e.registration + 1,
                "collected": e.collected.isoformat(),
                "panels": [x.code for x in e.panels],
                "reasons": list(e.reasons),
                "requested_by": (e.requested_by or record.gp).titled,
            }
            for e in record.episodes
        ],
    }


def medicine_provenance() -> dict[str, str]:
    """Where each class's drug choice came from: PBS dispensing, or the illustrative weights."""
    calibrated = calibration_medicines()
    return {
        cls: (
            f"pbs-date-of-supply {calibrated[cls]['release']} "
            + (
                "(items and strengths; drug weights from cohort.toml)"
                if calibrated[cls].get("listed")
                else "(prescription shares)"
            )
            if cls in calibrated
            else "illustrative (synthetichealthdata/data/cohort.toml)"
        )
        for cls in parameters()["medicines"]
    }


def parameter_provenance(remote: str | None = None) -> dict[str, str]:
    """Where each condition's prevalence came from: an ABS table, or the illustrative values;
    and where the smoking of adults did.
    In a `remote` cohort, also where the rates of its Aboriginal and Torres Strait Islander
    patients came from ([rates] of remote.toml)."""
    calibrated = calibration()
    conditions = parameters()["conditions"]

    def where(concept: str) -> str:
        if concept in calibrated:
            return f"{calibrated[concept]['source']} ({calibrated[concept]['measure']})"
        if "source" in conditions[concept]:
            return str(conditions[concept]["source"])
        return "illustrative (synthetichealthdata/data/cohort.toml)"

    found = {concept: where(concept) for concept in CHRONIC}
    found["smoking"] = str(parameters()["risk_factors"]["smoking"]["source"])
    if remote is not None:
        rates = remote_parameters()["rates"]
        smoking = {"smoking": remote_parameters()["risk_factors"]["smoking"]}
        for concept, row in (rates["prevalence"] | rates["times_national"] | smoking).items():
            found[concept] += f"; Aboriginal and Torres Strait Islander patients: {row['source']}"
    return found


def document_of(record: PatientRecord, d: Document) -> dict[str, Any]:
    return {
        "provenance": "synthetic",
        "id": d.id,
        "patient_id": record.person.id,
        "registration": None if d.registration is None else d.registration + 1,
        "kind": d.kind,
        "specialty": d.specialty,
        "written": d.written.isoformat(),
        "author": f"{d.author.titled}, {d.author.practice}",
        "recipient": (f"Dr {d.recipient.given} {d.recipient.family}" if d.recipient else None),
        "title": d.title,
        "text": d.text,
        "facts": d.facts,
    }


def planted_counts(records: list[PatientRecord]) -> dict[str, int]:
    """Planted imaging findings: actionable (of which buried) and decoys."""
    planted = [f for r in records for d in r.documents for f in d.facts.get("findings", [])]
    return {
        "actionable": sum(1 for f in planted if f["actionable"]),
        "actionable_buried": sum(
            1 for f in planted if f["actionable"] and f["placement"] == "findings_only"
        ),
        "decoys": sum(1 for f in planted if f["decoy"]),
    }


def write_cohort(
    records: list[PatientRecord],
    spec: CohortSpec,
    out: Path,
    letters_hl7: bool = False,
    hl7_profile: str = "strict",
) -> dict[str, Any]:
    """Write the cohort to `out`. The letters as REF^I12 are always in cohort.sqlite; with
    `letters_hl7` they are also written to letters.hl7, which a laboratory reader given the
    whole directory would count as rejected messages. `hl7_profile` is "strict", the default,
    or "compatible" (see synthetichealthdata.cohort.hl7)."""
    if hl7_profile not in PROFILES:
        raise ValueError(f"hl7_profile must be one of {PROFILES}, not {hl7_profile!r}")
    strict = hl7_profile == "strict"
    out.mkdir(parents=True, exist_ok=True)
    folder = out / "documents"
    folder.mkdir(exist_ok=True)
    with (out / "documents.jsonl").open("w", encoding="utf-8") as f:
        for record in records:
            for d in record.documents:
                f.write(json.dumps(document_of(record, d), ensure_ascii=False) + "\n")
                (folder / f"{d.id}.txt").write_text(
                    f"SYNTHETIC DATA. It describes no real person.\n\n{d.text}\n",
                    encoding="utf-8",
                )
    (out / "feed.hl7").write_text(encode_feed(records, strict), encoding="ascii", newline="")
    letters = out / "letters.hl7"
    if letters_hl7:
        letters.write_text(encode_letters(records, strict), encoding="ascii", newline="")
    else:
        letters.unlink(missing_ok=True)
    with (out / "context.jsonl").open("w", encoding="utf-8") as f:
        for record in records:
            f.write(json.dumps(context_of(record), ensure_ascii=False) + "\n")
    manifest = {
        "format": FORMAT,
        "generator": "synthetichealthdata.cohort",
        "provenance": "synthetic",
        "spec": {
            k: (v.isoformat() if isinstance(v, date | datetime) else v)
            for k, v in asdict(spec).items()
        },
        "hl7_profile": hl7_profile,
        "patients": len(records),
        "practices": len({r.gp.practice for r in records}),
        "gps": len({r.gp for r in records}),
        "deceased": sum(1 for r in records if r.person.death_date),
        "registrations": {
            kind: sum(1 for r in records for x in r.registrations if x.kind == kind)
            for kind in KINDS
        },
        "relatives": sum(1 for r in records if r.person.relation in ("twin", "same_name")),
        "children": {
            # A child whose parent is not in the cohort has no `relation`: age tells them apart.
            "total": sum(1 for r in records if r.person.age_on(spec.as_of) < 18),
            "with_parent_in_cohort": sum(
                1 for r in records if r.person.relation == "child" and r.person.relative_of
            ),
        },
        "immunisations": sum(len(r.immunisations) for r in records),
        "encounters": sum(len(r.encounters) for r in records),
        "collections": sum(len(r.episodes) for r in records),
        "reports": sum(len(e.panels) for r in records for e in r.episodes),
        "documents": {
            kind: sum(1 for r in records for d in r.documents if d.kind == kind)
            for kind in (
                "progress_note",
                "specialist_letter",
                "imaging_report",
                "pathology_report",
                "discharge_summary",
            )
        },
        "incidental_findings": sum(
            1 for r in records for d in r.documents if d.facts.get("incidental")
        ),
        "imaging_findings": planted_counts(records),
        "files": {
            "feed.hl7": "HL7 v2.4 ORU^R01 (ADRM 2021.1), one message per collection or imaging "
            "report, oldest first, in ASCII",
            **(
                {
                    "letters.hl7": "HL7 v2.4 REF^I12, one message per specialist letter or "
                    "discharge summary to the GP, oldest first; kept apart from feed.hl7, "
                    "which a laboratory reader takes whole"
                }
                if letters_hl7
                else {}
            ),
            "context.jsonl": "one line per patient: conditions, medicines, visits, "
            "observations, collections and a child's immunisations",
            "documents.jsonl": "one line per document (the GP's or the practice nurse's "
            "progress notes, specialist letters, imaging reports, discharge summaries), with the "
            "facts it states; imaging reports are also in feed.hl7, letters and discharge "
            "summaries in cohort.sqlite as REF^I12",
            "documents/": "each document as plain text",
            "cohort.sqlite": "the whole cohort in one SQLite file, the same rows as the files "
            "above; see docs/cohort.md",
        },
        "labels": "none: expected priority bands are clinical judgements and are not generated",
        "parameters": parameter_provenance(spec.remote),
        "medicines": medicine_provenance(),
        "cautions": [
            *cautions(["pbs-date-of-supply"] if calibration_medicines() else [], load_grants()),
            *(
                [
                    "The letters carry SNOMED CT-AU document type codes (hl7_profile strict). "
                    "This project's decision (2026-12-01) is that a data set carrying them may "
                    "be shared provided it is synthetic and holds no real patient data, as "
                    "every cohort written here is; the decision does not cover a data set that "
                    "real patient data has been added to. A recipient needs the SNOMED CT-AU "
                    "licence (see notices)."
                ]
                if strict
                else []
            ),
        ],
        "notices": [
            *(
                [
                    "Condition prevalence derived from Australian Bureau of Statistics, "
                    "National Health Survey 2022 and National Health Measures Survey 2022-24, "
                    "licensed under CC BY 4.0."
                ]
                if calibration()
                else []
            ),
            "Where patients and practices are placed, Aboriginal and Torres Strait Islander "
            "status, and the probability of death are derived from Australian Bureau of "
            "Statistics data (Census 2021; National, state and territory population, March "
            "2026; Estimates of Aboriginal and Torres Strait Islander Australians, June 2021; "
            "Life expectancy 2022-2024; Patient Experiences 2024-25), licensed under CC BY 4.0. "
            "Concession card shares are derived from Department of Social Services, Benefit and "
            "Payment Recipient Demographics, June 2025, licensed under CC BY 3.0 AU. The age "
            "mix of patients and the number of GPs follow Department of Health, Disability and "
            "Ageing, General Practice Workforce providing Primary Care services in Australia, "
            "2025.",
            "Given names are those of Government of South Australia, Attorney-General's "
            "Department, Popular Baby Names, 1944 to 2013, licensed under CC BY 4.0. Surnames "
            "are from United States Census Bureau, Frequently Occurring Surnames from the 2010 "
            "Census (public domain). A given name and a surname are drawn separately: any "
            "likeness to a real person is chance.",
            "Atrial fibrillation prevalence by age and sex from Ball J et al., Estimating the "
            "current and future prevalence of atrial fibrillation in the Australian adult "
            "population, Med J Aust 2015;202(1):32-35 (Box 1). Anticoagulation share in AF from "
            "Bezabhe WM et al., Front Pharmacol 2021;12:586370, licensed under CC BY 4.0.",
            "Treatment shares are estimates for 2025 from PBS utilisation reports, the ABS "
            "National Health Survey 2022 and published Australian studies, carried forward by "
            "PBS Date of Supply data (docs/cohort.md, Treatment in 2025).",
            "CKD review intervals follow the clinical action plans of Kidney Health Australia, "
            "Chronic Kidney Disease (CKD) Management in Primary Care, 5th edition, 2024.",
            "Diabetes management goal shares (HbA1c, lipids, albumin/creatinine ratio) the "
            "cohort is tuned to are from Australian Bureau of Statistics, National Health "
            "Measures Survey 2022-24, licensed under CC BY 4.0.",
            "Contains LOINC codes ("
            + ", ".join(
                sorted(
                    {*LOINC.values(), COMMENT_LOINC}
                    if strict
                    else {*LOINC.values(), *(c for c, _ in REF_CODES.values())}
                )
            )
            + "). LOINC is "
            "copyright Regenstrief Institute, Inc. and the LOINC Committee and is available at no "
            "cost under the license at http://loinc.org/license.",
            *(
                [
                    "Contains SNOMED CT-AU codes ("
                    + ", ".join(sorted(c for c, _ in REF_SNOMED.values()))
                    + "). This material includes SNOMED Clinical Terms (SNOMED CT), which is "
                    "used by permission of SNOMED International. SNOMED CT-AU is licensed in "
                    "Australia through the National Clinical Terminology Service; a recipient "
                    "needs that licence."
                ]
                if strict
                else []
            ),
            "ICD-11 entity codes © World Health Organization, used under CC BY-ND 3.0 IGO; each "
            "is given with its entity URI base http://id.who.int/icd/entity.",
            "Children's weight, length and head circumference to 24 months follow the WHO Child "
            "Growth Standards, © World Health Organization, used with acknowledgement "
            "(https://www.who.int/tools/child-growth-standards); weight, stature and BMI from 24 "
            "months follow the CDC 2000 growth charts, National Center for Health Statistics, "
            "Centers for Disease Control and Prevention (public domain).",
            "Identifiers (IHI, Medicare, provider numbers) are syntactically valid but synthetic; "
            "no range is reserved for synthetic data, so they must stay beside a SYNTHETIC marker.",
        ],
    }
    manifest["content_digest"] = write_database(
        records, manifest, out / "cohort.sqlite", strict=strict
    )
    (out / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return manifest
