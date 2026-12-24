"""Further narrative reports a GP receives (issue 27): plain films, CT, the histology of an
excised skin lesion, and urine microscopy and culture.

Imaging is where incidental findings are commonest, and histology and culture are where a
routine request brings an answer that needs action. Each report is rendered from the record
on its day and carries a facts sidecar, as in documents.py. Findings are planted from
synthetichealthdata/data/imaging_findings.toml (findings.py); the outcomes of a urine culture
are in [reports.urine_culture] of cohort.toml, because a culture's answer is the report
itself and not something beside it.

Who has which report, and how often, are knobs for test data ([reports] in cohort.toml).
The wording is illustrative and for clinical review; no priority band is generated.
"""

from __future__ import annotations

import random
from datetime import date, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort.findings import plant
from synthetichealthdata.cohort.identity import IMAGING
from synthetichealthdata.cohort.model import Clinician, Document, PatientRecord
from synthetichealthdata.cohort.rendering import _day, _moment, _person, _planted_facts
from synthetichealthdata.cohort.workdays import working_day

SKIN_SITES = ("left forearm", "right forearm", "upper back", "left cheek", "right shin", "scalp")
SKIN_LESIONS = {
    # diagnosis: (weight, clinical note, microscopic description, conclusion, state)
    "basal cell carcinoma": (
        0.35,
        "Pearly papule, ?BCC.",
        "Sections show a nodular basal cell carcinoma arising from the epidermis, with "
        "peripheral palisading and stromal retraction. No perineural invasion.",
        "Nodular basal cell carcinoma.",
        {"carcinoma"},
    ),
    "squamous cell carcinoma": (
        0.15,
        "Scaly nodule on sun-damaged skin, ?SCC.",
        "Sections show a well differentiated squamous cell carcinoma arising in sun-damaged "
        "skin. No perineural or lymphovascular invasion.",
        "Well differentiated squamous cell carcinoma.",
        {"carcinoma"},
    ),
    "compound naevus": (
        0.25,
        "Changing pigmented lesion.",
        "Sections show a compound melanocytic naevus, with maturation of naevus cells with depth.",
        "Compound melanocytic naevus.",
        {"benign", "naevus"},
    ),
    "seborrhoeic keratosis": (
        0.25,
        "Pigmented warty lesion.",
        "Sections show a seborrhoeic keratosis, with acanthosis and horn cysts.",
        "Seborrhoeic keratosis.",
        {"benign"},
    ),
}


def _pick(rng: random.Random, weights: dict[str, float]) -> str:
    keys = sorted(weights)
    return rng.choices(keys, weights=[weights[k] for k in keys])[0]


def _imaging(
    record: PatientRecord,
    rng: random.Random,
    zone: ZoneInfo,
    day: date,
    number: int,
    title: str,
    lines: list[str],
    facts: dict[str, Any],
) -> Document:
    radiologist = _person(rng, IMAGING.format(state=record.person.state))
    text = "\n".join(
        [*lines, f"Reported by Dr {radiologist.given} {radiologist.family}, radiologist."]
    )
    return Document(
        id=f"{record.person.id}-IMG-{number}",
        kind="imaging_report",
        written=_moment(rng, day, zone),
        author=radiologist,
        recipient=record.gp,
        specialty="Diagnostic Radiology",
        title=title,
        text=text,
        facts=facts,
    )


def chest_xray(
    record: PatientRecord,
    rng: random.Random,
    zone: ZoneInfo,
    day: date,
    number: int,
    pneumonia_side: str | None = None,
) -> Document:
    """A chest X-ray: the follow-up of a pneumonia (`pneumonia_side`), or a film in COPD."""
    held = {c.concept for c in record.conditions if c.active_on(day)}
    if pneumonia_side:
        history = "Community-acquired pneumonia 6 weeks ago. Follow-up to confirm resolution."
        lungs = f"The {pneumonia_side} lower zone consolidation seen on admission has resolved."
        end = f"Resolution of the {pneumonia_side} lower lobe pneumonia."
    elif "copd" in held:
        history = "Chronic obstructive pulmonary disease. Increased breathlessness."
        lungs = (
            "The lungs are hyperinflated, with flattened hemidiaphragms. No focal consolidation."
        )
        end = (
            "Hyperinflated lungs, in keeping with chronic obstructive pulmonary disease. No "
            "acute abnormality."
        )
    else:
        history = "Cough. Exclude focal abnormality."
        lungs = "The lungs are clear."
        end = "No acute cardiopulmonary abnormality."
    findings = [
        ("lungs", lungs),
        ("pleura", "No pleural effusion or pneumothorax."),
        (
            "heart",
            "The heart is enlarged." if "heart_failure" in held else "Heart size is normal.",
        ),
        ("bones", "No acute bony abnormality."),
    ]
    state = {"after_pneumonia" if pneumonia_side else "routine"}
    body, conclusion, planted = plant("chest_xray", rng, findings, [("lungs", end)], state)
    lines = [
        "CHEST X-RAY",
        f"Clinical history: {history}",
        "Technique: PA and lateral views.",
        "Findings:",
        *body,
        "Conclusion:",
        *conclusion,
    ]
    facts = {
        "modality": "XR",
        "section": "RAD",
        "procedure": "CXR",
        "indication": "pneumonia follow-up" if pneumonia_side else "respiratory symptoms",
        **_planted_facts(planted),
    }
    return _imaging(record, rng, zone, day, number, "Chest X-ray", lines, facts)


def knee_xray(
    record: PatientRecord, rng: random.Random, zone: ZoneInfo, day: date, number: int
) -> Document:
    side = rng.choice(("left", "right"))
    grade = rng.choice(("Mild", "Moderate", "Severe"))
    findings = [
        ("joint_space", f"{grade} narrowing of the medial tibiofemoral joint space."),
        ("osteophytes", "Marginal osteophytes at the medial and patellofemoral compartments."),
        ("effusion", "No joint effusion."),
        (
            "bones",
            # Not "normal" where the record holds osteoporosis.
            "The bones are osteopenic. No fracture."
            if any(c.concept == "osteoporosis" and c.active_on(day) for c in record.conditions)
            else "Bone density is normal. No fracture.",
        ),
    ]
    conclusion = [("joint_space", f"{grade} medial compartment and patellofemoral osteoarthritis.")]
    body, end, planted = plant("knee_xray", rng, findings, conclusion, set())
    lines = [
        f"X-RAY {side.upper()} KNEE",
        "Clinical history: Osteoarthritis. Increasing knee pain.",
        "Technique: Weight-bearing AP, lateral and skyline views.",
        "Findings:",
        *body,
        "Conclusion:",
        *end,
    ]
    facts = {
        "modality": "XR",
        "section": "RAD",
        "procedure": "XRKNEE",
        "side": side,
        "grade": grade.lower(),
        **_planted_facts(planted),
    }
    return _imaging(record, rng, zone, day, number, f"X-ray {side} knee", lines, facts)


def ct_lumbar_spine(
    record: PatientRecord, rng: random.Random, zone: ZoneInfo, day: date, number: int
) -> Document:
    side = rng.choice(("left", "right"))
    findings = [
        ("alignment", "Normal lumbar lordosis and alignment."),
        ("discs", "Disc height loss with broad-based disc bulges at L4/5 and L5/S1."),
        (
            "canal",
            f"No high-grade central canal stenosis. Mild {side} foraminal narrowing at L5/S1.",
        ),
        ("bones", "No fracture."),
        ("retroperitoneum", "The imaged retroperitoneum is unremarkable."),
    ]
    conclusion = [
        (
            "discs",
            "Degenerative disc disease at L4/5 and L5/S1, without high-grade canal stenosis.",
        )
    ]
    # An aortic aneurysm or a renal mass is a finding of later life.
    state = {"aged_55_or_over"} if record.person.age_on(day) >= 55 else set()
    body, end, planted = plant("ct_lumbar", rng, findings, conclusion, state)
    lines = [
        "CT LUMBAR SPINE",
        f"Clinical history: Chronic low back pain with {side} leg pain. Assess for nerve root "
        "compression.",
        "Technique: Non-contrast helical CT of the lumbar spine.",
        "Findings:",
        *body,
        "Conclusion:",
        *end,
    ]
    facts = {
        "modality": "CT",
        "section": "CT",
        "procedure": "CTLSPINE",
        **_planted_facts(planted),
    }
    return _imaging(record, rng, zone, day, number, "CT lumbar spine", lines, facts)


def _pathologist(rng: random.Random, record: PatientRecord) -> Clinician:
    return _person(rng, record.laboratory)


def skin_histology(
    record: PatientRecord, rng: random.Random, zone: ZoneInfo, excised: date, number: int
) -> Document:
    """The histology of a skin lesion the GP excised on `excised`, reported a few days later."""
    diagnosis = _pick(rng, {k: v[0] for k, v in SKIN_LESIONS.items()})
    _, clinical, microscopic, summary, state = SKIN_LESIONS[diagnosis]
    site = rng.choice(SKIN_SITES)
    lesion = rng.randint(4, 14)
    margin, deep = round(rng.uniform(1.0, 4.0), 1), round(rng.uniform(1.5, 5.0), 1)
    # An ellipse wide enough for the lesion and the margin on each side, three times as long.
    width = lesion + round(2 * margin) + 1
    carcinoma = "carcinoma" in state
    findings = [
        ("microscopic", microscopic),
        (
            "margins",
            f"The tumour is completely excised: the nearest peripheral margin is {margin} mm and "
            f"the deep margin {deep} mm."
            if carcinoma
            else "The lesion is completely excised.",
        ),
    ]
    conclusion = [("microscopic", summary), ("margins", "Completely excised.")]
    body, end, planted = plant("skin_histology", rng, findings, conclusion, set(state))
    # The diagnosis first, then whether it is out: a planted diagnosis is added last.
    end = sorted(end, key=lambda line: line == "Completely excised.")
    reported = working_day(excised + timedelta(days=rng.randint(3, 7)))
    pathologist = _pathologist(rng, record)
    text = "\n".join(
        [
            "HISTOPATHOLOGY",
            f"Specimen: Skin, {site}, excision. Collected {_day(excised)}.",
            f"Clinical notes: {clinical}",
            f"Macroscopic: An ellipse of skin {3 * width} x {width} x {rng.randint(4, 8)} mm "
            f"bearing a {lesion} mm lesion.",
            "Microscopic:",
            *body,
            "Diagnosis:",
            f"Skin, {site}, excision:",
            *end,
            f"Reported by Dr {pathologist.given} {pathologist.family}, anatomical pathologist.",
        ]
    )
    return Document(
        id=f"{record.person.id}-PATH-{number}",
        kind="pathology_report",
        written=_moment(rng, reported, zone),
        author=pathologist,
        recipient=record.gp,
        specialty="Anatomical Pathology",
        title="Histopathology: skin excision",
        text=text,
        facts={
            "section": "SP",
            "procedure": "HISTO",
            "site": site,
            "collected": excised.isoformat(),
            "clinical_diagnosis": diagnosis,
            **_planted_facts(planted),
        },
    )


def urine_culture(
    record: PatientRecord,
    rng: random.Random,
    zone: ZoneInfo,
    collected: date,
    number: int,
    cfg: dict[str, Any],
    specimen: str = "Midstream urine",
    notes: str = "Dysuria and frequency.",
    casts: str | None = None,
    red_cells: int | None = None,
) -> Document:
    """Urine microscopy and culture, reported two or three days after collection. The outcome
    is one of [[reports.urine_culture.results]]: no growth, a contaminated specimen, or an
    organism with its susceptibilities. A culture with a significant organism is the
    report's actionable finding. `specimen` and `notes` are a child's (acute_tests.py).
    `casts` is what the microscopy says of casts where the request asks for them ("none
    seen"): the urine sent at a new diagnosis of kidney disease (kidney_notes.py). `red_cells`
    is their count there, in 10^6/L, where it is raised: then the finding of a sterile urine."""
    outcomes = {o["key"]: o for o in cfg["results"]}
    outcome = outcomes[_pick(rng, {k: float(o["weight"]) for k, o in outcomes.items()})]
    organism = outcome.get("organism")
    if organism:
        microscopy = (
            f"Leucocytes {rng.randint(11, 50) * 10} x10^6/L. Erythrocytes {rng.randint(1, 8) * 10} "
            "x10^6/L. Squamous epithelial cells <10 x10^6/L."
        )
    elif outcome.get("contaminated"):
        microscopy = (
            f"Leucocytes {rng.randint(1, 4) * 10} x10^6/L. Erythrocytes <10 x10^6/L. Squamous "
            f"epithelial cells {rng.randint(4, 10) * 10} x10^6/L."
        )
    else:
        microscopy = (
            f"Leucocytes <10 x10^6/L. Erythrocytes {red_cells or '<10'} x10^6/L. Squamous "
            "epithelial cells <10 x10^6/L."
        )
    if casts is not None:
        microscopy += f" Casts: {casts}."
    lines = [f"Microscopy: {microscopy}", f"Culture: {outcome['culture']}"]
    susceptible, resistant = outcome.get("susceptible", []), outcome.get("resistant", [])
    if susceptible:
        lines.append("Susceptible: " + ", ".join(susceptible) + ".")
    if resistant:
        lines.append("Resistant: " + ", ".join(resistant) + ".")
    if outcome.get("comment"):
        lines.append(f"Comment: {outcome['comment']}")
    finding = None
    if organism or outcome.get("contaminated"):
        finding = {
            "key": outcome["key"],
            "finding": outcome["finding"],
            "term": outcome["term"],
            "actionable": bool(organism),
            "decoy": not organism,
            "placement": "conclusion",
        }
    elif red_cells:
        finding = {
            "key": "red_cells",
            "finding": f"Red cells in the urine, {red_cells} x10^6/L",
            "term": f"erythrocytes {red_cells}",
            "actionable": True,
            "decoy": False,
            "placement": "conclusion",
        }
    reported = working_day(collected + timedelta(days=rng.randint(2, 3)))
    microbiologist = _pathologist(rng, record)
    text = "\n".join(
        [
            "URINE MICROSCOPY AND CULTURE",
            f"Specimen: {specimen}. Collected {_day(collected)}.",
            f"Clinical notes: {notes}",
            *lines,
            f"Reported by Dr {microbiologist.given} {microbiologist.family}, microbiologist.",
        ]
    )
    return Document(
        id=f"{record.person.id}-PATH-{number}",
        kind="pathology_report",
        written=_moment(rng, reported, zone),
        author=microbiologist,
        recipient=record.gp,
        specialty="Microbiology",
        title="Urine microscopy and culture",
        text=text,
        facts={
            "section": "MB",
            "procedure": "URINEMCS",
            "collected": collected.isoformat(),
            "outcome": outcome["key"],
            "organism": organism,
            "susceptible": susceptible,
            "resistant": resistant,
            **_planted_facts([finding] if finding else []),
        },
    )


def further_reports(
    record: PatientRecord,
    rng: random.Random,
    zone: ZoneInfo,
    history_start: date,
    as_of: date,
    band: int,
    cfg: dict[str, Any],
) -> tuple[Document, ...]:
    """The plain films, CT, histology and urine cultures of a patient's history
    ([reports] in cohort.toml), oldest first. They are numbered after the documents the
    record already has."""
    span = (as_of - history_start).days
    numbers = {
        "imaging": sum(d.kind == "imaging_report" for d in record.documents),
        "pathology": sum(d.kind == "pathology_report" for d in record.documents),
    }
    out: list[Document] = []

    def number(kind: str) -> int:
        numbers[kind] += 1
        return numbers[kind]

    def in_hospital(day: date) -> bool:
        """Whether the patient is in hospital that day, or within six weeks of leaving: a GP
        does not excise a lesion, send a urine or order a film for a long-standing problem
        then, and a film so soon after a pneumonia would not be clear."""
        return any(
            a.admitted <= day <= a.discharged + timedelta(days=42) for a in record.admissions
        )

    def some_day() -> date | None:
        """A working day in the history, with a week left for the report to come back and
        not around a hospital admission."""
        if span < 45:
            return None
        day = working_day(history_start + timedelta(days=rng.randint(14, span - 14)))
        return day if day < as_of - timedelta(days=8) and not in_hospital(day) else None

    # The repeat chest X-ray a discharge summary asks for, six weeks after pneumonia.
    for summary in record.documents:
        if (
            summary.kind != "discharge_summary"
            or "emergency" in summary.facts
            or "ward" in summary.facts
        ):
            # An emergency department or ward summary of a child has no admission; any other
            # summary without one is an error and must fail.
            continue
        admission = summary.facts["admission"]
        if admission["reason"] != "pneumonia":
            continue
        wanted, when = rng.random(), rng.randint(38, 52)
        day = working_day(date.fromisoformat(admission["discharged"]) + timedelta(days=when))
        if wanted < cfg["chest_xray_after_pneumonia"] and day < as_of:
            side = "left" if "left" in admission["diagnosis"] else "right"
            out.append(chest_xray(record, rng, zone, day, number("imaging"), side))
    studies = (
        ("copd", "chest_xray_with_copd", chest_xray),
        ("osteoarthritis", "knee_xray_with_osteoarthritis", knee_xray),
        ("chronic_back_pain", "ct_lumbar_with_back_pain", ct_lumbar_spine),
    )
    onset = {c.concept: c.onset for c in record.conditions}
    for concept, share, render in studies:
        wanted, scanned = rng.random(), some_day()
        # Not before the condition it is for was diagnosed.
        known = scanned is not None and concept in onset and onset[concept] <= scanned
        if known and wanted < cfg[share] and scanned is not None:
            out.append(render(record, rng, zone, scanned, number("imaging")))
    # A skin excision or a urine culture in any year of the history.
    sex = record.person.sex
    year = 0
    while history_start + timedelta(days=365 * (year + 1)) <= as_of:
        start = history_start + timedelta(days=365 * year)
        excised, cultured = rng.random(), rng.random()
        days = [working_day(start + timedelta(days=rng.randint(0, 350))) for _ in range(2)]
        free = [not in_hospital(day) for day in days]
        if (
            excised < cfg["skin_excision_yearly"][band]
            and days[0] < as_of - timedelta(days=10)
            and free[0]
        ):
            out.append(skin_histology(record, rng, zone, days[0], number("pathology")))
        # No midstream urine from a patient on dialysis.
        yearly = 0.0 if record.has("haemodialysis") else cfg["urine_culture"]["yearly"][sex][band]
        if cultured < yearly and days[1] < as_of - timedelta(days=5) and free[1]:
            out.append(
                urine_culture(record, rng, zone, days[1], number("pathology"), cfg["urine_culture"])
            )
        year += 1
    return tuple(sorted(out, key=lambda d: (d.written, d.id)))
