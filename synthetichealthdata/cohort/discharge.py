"""Discharge summaries: a hospital's account of an admission, sent to the GP.

Written in the shape of an Australian public hospital discharge summary, by a resident
medical officer on behalf of the admitting consultant: diagnoses, presenting complaint,
clinical course, investigations, medicines on discharge with what changed, and follow-up.
The admission and its medicine changes are in the record (admissions._admit); this module
only describes them, so the summary can never disagree with what the GP's results show
afterwards.

GP actions are the triage-relevant part. Some are buried: stated in the clinical course
only, while the follow-up section asks for nothing more than a GP review. The facts record
each action and where it was placed. The clinical wording is illustrative, not guidance.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from datetime import timedelta
from typing import Any
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort.identity import HOSPITAL
from synthetichealthdata.cohort.model import (
    CEASED,
    Admission,
    Clinician,
    Document,
    MedicationEntry,
    PatientRecord,
)
from synthetichealthdata.cohort.rendering import (
    Context,
    _day,
    _listed,
    _moment,
    _person,
    patient_named,
)
from synthetichealthdata.cohort.spec import parameters

DIAGNOSES = {
    "heart_failure": "Acute decompensated heart failure",
    "acute_kidney_injury": "Acute kidney injury (prerenal), secondary to dehydration from "
    "gastroenteritis",
    "pneumonia": "Community-acquired pneumonia, {side} lower lobe",
}
UNITS = {
    "heart_failure": "Cardiology",
    "acute_kidney_injury": "General Medicine",
    "pneumonia": "General Medicine",
}
"""The oral step-down for moderate community-acquired pneumonia. Amoxicillin with clavulanic
acid is not recommended for it in Australia (Tucker, Aust Prescr 2024;47:80-4)."""


@dataclass(frozen=True)
class Added:
    """What a new condition that is found during the stay adds to its summary."""

    diagnosis: str | None
    """For the line "Additional diagnosis"; None where the summary does not name it."""
    course: tuple[str, ...]
    """Sentences of the clinical course."""
    investigations: tuple[str, ...]
    requests: tuple[dict[str, Any], ...]
    """What is asked of the GP, as `gp_actions` has it, each placed already."""
    follow_up: str | None
    """The line of the follow-up that has the requests; None where there are none."""
    started: tuple[tuple[MedicationEntry, str], ...]
    """The medicines started for it on the day of the discharge, each with what for."""
    stopped: tuple[MedicationEntry, ...]
    """Those stopped for one that started, also where the patient goes on with one."""
    results: dict[str, float]
    """What was measured for it, as `hospital_results` has it."""
    facts: dict[str, Any]


def _names(drugs: list[str]) -> str:
    if len(drugs) <= 1:
        return "".join(drugs)
    return ", ".join(drugs[:-1]) + " and " + drugs[-1]


def laid_out(
    record: PatientRecord,
    a: Admission,
    hospital: str,
    unit: str,
    consultant: Clinician,
    rmo: Clinician,
    diagnosis: str,
    additional: str | None,
    problems: list[str],
    presenting: str,
    course: list[str],
    investigations: list[str],
    medicines: list[str],
    changes: list[str],
    follow_up: list[str],
) -> str:
    """The text of a discharge summary of the admission `a`: the layout that every adult's has,
    whichever module writes it."""
    nights = (a.discharged - a.admitted).days
    return "\n".join(
        [
            f"{hospital.upper()}",
            "DISCHARGE SUMMARY",
            f"Patient: {patient_named(record, hospital, a.discharged)[0]}",
            f"Admitted: {_day(a.admitted)}  Discharged: {_day(a.discharged)}  "
            f"Length of stay: {nights} day{'' if nights == 1 else 's'}",
            f"Unit: {unit}, under Dr {consultant.given} {consultant.family}",
            f"GP: Dr {record.gp.given} {record.gp.family}, {record.gp.practice}",
            "",
            f"Principal diagnosis: {diagnosis}",
            *([f"Additional diagnosis: {additional}"] if additional else []),
            "Comorbidities:",
            *_listed(problems, "nil"),
            "",
            f"Presenting complaint: {presenting}",
            "",
            "Clinical course:",
            " ".join(course),
            "",
            "Investigations:",
            *_listed(investigations, "nil"),
            "",
            "Allergies and adverse reactions:",
            *_listed(Context(record, a.discharged).allergies(), "no known allergies"),
            "",
            "Medications on discharge:",
            *_listed(medicines, "nil regular"),
            "Medication changes:",
            *_listed(changes, "no changes to regular medicines"),
            "",
            "Follow-up:",
            *_listed(follow_up, "nil"),
            "",
            f"Dr {rmo.given} {rmo.family}, Resident Medical Officer, for Dr {consultant.given} "
            f"{consultant.family}, {unit}",
        ]
    )


def discharge_summary(
    ctx: Context,
    admission: Admission,
    rng: random.Random,
    zone: ZoneInfo,
    number: int,
    added: Added | None = None,
) -> Document:
    """The discharge summary of `admission`; `ctx` is the record on the discharge day. `added`:
    what a new condition found during the stay adds (fibrillation_summaries.py)."""
    record, a = ctx.record, admission
    p = record.person
    hospital = HOSPITAL.format(state=p.state)
    unit = UNITS[a.reason]
    rmo, consultant = _person(rng, hospital), _person(rng, hospital)
    stay = (a.discharged - a.admitted).days
    # What is found during the stay is no comorbidity, also where it is found on the first day.
    before = Context(record, a.admitted - timedelta(days=1 if added else 0))
    # The baseline is the GP's last result before the admission: a collection on the day
    # itself already shows the injury.
    latest = Context(record, a.admitted - timedelta(days=1)).results().get("creatinine")
    baseline_creatinine = round(latest[0].value) if latest else 90
    side = rng.choice(("left", "right"))
    diagnosis = DIAGNOSES[a.reason].format(side=side)

    started = [
        m for m in record.medications if m.drug_class in a.started and m.started == a.discharged
    ]
    stopped = [
        m for m in record.medications if m.drug_class in a.withheld and m.stopped == a.admitted
    ]
    # Withheld, to be recommenced; or stopped for good (an NSAID).
    withheld = [m for m in stopped if m.reason_stopped != CEASED]
    ceased = [m for m in stopped if m.reason_stopped == CEASED]
    course: list[str] = []
    # A patient who arrived unidentified: the summary says under what name and number the
    # hospital first held them, so that a reader can tie its earlier records to this one.
    placeholder = next(
        (
            x
            for x in record.registrations
            if x.kind == "unidentified" and x.valid_from == a.admitted
        ),
        None,
    )
    if placeholder is not None and placeholder.valid_to is not None:
        course.append(
            f"The patient arrived without identification and was registered as "
            f"{placeholder.family}, {placeholder.given} (hospital number {placeholder.id}); "
            f"identified on {_day(placeholder.valid_to)}, and the records were merged."
        )
    investigations: list[str] = []
    actions: list[dict[str, Any]] = []
    results: dict[str, Any] = {}
    extra_medicines: list[str] = []
    antibiotics: list[str] = []

    def action(key: str, text: str, term: str, within_days: int | None) -> None:
        actions.append({"key": key, "action": text, "term": term, "within_days": within_days})

    if a.reason == "heart_failure":
        days, gain = rng.randint(3, 10), round(rng.uniform(2, 6), 1)
        weight_in = round(rng.uniform(65, 115), 1)
        weight_out = round(weight_in - gain - rng.uniform(0, 1.5), 1)
        bnp = round(rng.uniform(2500, 15000), -2)
        # The admission says where the creatinine was on arrival and at discharge, so that
        # the GP's results afterwards start from there. The two draws are still taken, so
        # that the rest of the summary is what it was before the admission said so.
        drawn = rng.uniform(1.05, 1.3), rng.uniform(1.0, 1.2)
        in_factor, out_factor = a.creatinine_factors or drawn
        cr_in = round(baseline_creatinine * in_factor)
        cr_out = round(baseline_creatinine * out_factor)
        k_in = round(rng.uniform(3.6, 5.2), 1)
        presenting = (
            f"{days} days of increasing exertional breathlessness, orthopnoea and ankle "
            f"swelling, with weight gain of about {gain} kg."
        )
        course.append(
            "Treated with intravenous furosemide, with a good diuresis. Weight fell from "
            f"{weight_in} kg on admission to {weight_out} kg at discharge. Breathlessness "
            "settled, and the patient was mobilising independently on room air at discharge."
        )
        if started:
            course.append(f"{started[0].drug.capitalize()} was started for heart failure.")
            action(
                "repeat_euc",
                f"Please repeat EUC within 1 week, as {started[0].drug} was started.",
                "repeat EUC",
                7,
            )
        else:
            action("repeat_euc", "Please repeat EUC within 1 week after diuresis.", "repeat EUC", 7)
        investigations += [
            f"NT-proBNP {bnp:g} ng/L.",
            "Chest X-ray: cardiomegaly with pulmonary venous congestion and small bilateral "
            "pleural effusions.",
            f"Creatinine {cr_in} umol/L and potassium {k_in} mmol/L on admission; creatinine "
            f"{cr_out} umol/L at discharge.",
        ]
        results = {
            "nt_probnp_ng_l": bnp,
            "weight_kg": [weight_in, weight_out],
            "creatinine_umol_l": [cr_in, cr_out],
            "potassium_mmol_l": k_in,
        }
    elif a.reason == "acute_kidney_injury":
        # The admission says how high the creatinine went and where it was at discharge, so
        # that the GP's results afterwards start from there. The two draws are still taken,
        # so that the rest of the summary is what it was before the admission said so.
        drawn = (rng.uniform(2.0, 3.0), rng.uniform(1.2, 1.5))
        peak_factor, out_factor = a.creatinine_factors or drawn
        peak = round(baseline_creatinine * peak_factor)
        out = round(baseline_creatinine * out_factor)
        k_in = round(rng.uniform(4.8, 5.9) if withheld else rng.uniform(3.6, 5.0), 1)
        presenting = (
            f"{rng.randint(2, 4)} days of vomiting and diarrhoea, with reduced oral intake and "
            "light-headedness on standing."
        )
        course.append("Treated with intravenous fluids.")
        if withheld:
            names = _names([m.drug for m in withheld])
            verb = "was" if len(withheld) == 1 else "were"
            course.append(f"{names[0].upper() + names[1:]} {verb} withheld on admission.")
        course.append(
            f"Creatinine improved from {peak} to {out} umol/L (baseline {baseline_creatinine} "
            "umol/L). Diarrhoea settled, and the patient was eating and drinking normally at "
            "discharge."
        )
        action(
            "repeat_euc",
            "Please repeat EUC within 1 week to confirm kidney function is recovering.",
            "repeat EUC",
            7,
        )
        if ceased:
            names = _names([m.drug for m in ceased])
            course.append(f"{names[0].upper() + names[1:]} was stopped: NSAIDs should be avoided.")
            action("avoid_nsaids", "Please avoid NSAIDs in future.", "avoid NSAIDs", None)
        if withheld:
            action(
                "recommence_withheld",
                f"Please recommence {_names([m.drug for m in withheld])} once creatinine is "
                "back to baseline.",
                "recommence",
                None,
            )
        investigations += [
            f"Creatinine {peak} umol/L on admission (baseline {baseline_creatinine} umol/L), "
            f"{out} umol/L at discharge.",
            f"Potassium {k_in} mmol/L on admission.",
            "Faecal culture and PCR: no pathogens detected.",
        ]
        results = {
            "creatinine_umol_l": [peak, out],
            "baseline_creatinine_umol_l": baseline_creatinine,
            "potassium_mmol_l": k_in,
        }
    else:
        crp, wcc = round(rng.uniform(80, 280)), round(rng.uniform(11, 19), 1)
        # Ward-managed pneumonia at 65 and over: a point for age and at most one more. A score
        # of 3 or above is severe pneumonia, which this course does not describe.
        curb65 = 1 + rng.randint(0, 2) // 2
        presenting = (
            f"{rng.randint(2, 6)} days of fever, productive cough and {side}-sided pleuritic "
            "chest pain."
        )
        # The antibiotic is the first the patient has no allergy entry against.
        choices = parameters()["allergies"]["antibiotic_choice"]
        group, short_course = next(
            ((g, text) for g, text in choices.items() if not record.allergic_to(g)),
            list(choices.items())[-1],
        )
        antibiotic = short_course.split(" ")[0]
        if group == "penicillins":
            partner = "" if record.allergic_to("tetracyclines") else " and oral doxycycline"
            course.append(
                f"Treated with intravenous benzylpenicillin{partner}, stepped down to oral "
                f"{antibiotic} once afebrile. Oxygen was weaned to room air."
            )
        else:
            course.append(
                f"Treated with {antibiotic}, as a reaction to penicillin is recorded. Oxygen "
                "was weaned to room air."
            )
        antibiotics.append(antibiotic)
        if stay < 7:
            last_dose = a.discharged + timedelta(days=7 - stay)
            extra_medicines.append(
                f"{short_course}, to complete 7 days in total (last dose {_day(last_dose)}) "
                "[NEW, short course]"
            )
        else:
            course.append("The 7-day course of antibiotics was completed in hospital.")
        action(
            "repeat_chest_xray",
            "Please arrange a repeat chest X-ray in 6 weeks to confirm resolution.",
            "repeat chest X-ray",
            42,
        )
        investigations += [
            f"Chest X-ray: {side} lower lobe consolidation.",
            f"CRP {crp} mg/L, white cell count {wcc} x10^9/L. CURB-65 score {curb65}.",
            "Blood cultures: no growth at 5 days.",
        ]
        results = {"crp_mg_l": crp, "white_cell_count": wcc, "curb65": curb65}

    if added:
        course += added.course
        investigations += added.investigations
        results |= added.results
    buried_share = parameters()["admissions"]["buried_share"]
    weights = ", with daily weights" if a.reason == "heart_failure" else ""
    follow_up = [f"GP review within 1 week of discharge{weights}."]
    for x in actions:
        x["placement"] = "course_only" if rng.random() < buried_share else "follow_up"
        (course if x["placement"] == "course_only" else follow_up).append(x["action"])
    if a.reason == "heart_failure":
        follow_up.append("Cardiology outpatient review in 6 weeks.")
    if added and added.follow_up:
        actions += added.requests
        follow_up.append(added.follow_up)

    new_classes = {m.drug_class for m in started}
    began = [m for m, _ in added.started] if added else []
    new = {(m.drug, m.started) for m in began}  # the record's own may have an end by now
    no_more = list(added.stopped) if added else []
    discharge_medicines = [
        m.line + (" [NEW]" if m.drug_class in new_classes or (m.drug, m.started) in new else "")
        for m in record.taking(a.discharged)
        if m not in no_more
    ] + extra_medicines
    changes = (
        [f"NEW: {m.drug}, for heart failure." for m in started]
        + [f"WITHHELD: {m.drug}, during acute kidney injury." for m in withheld]
        + [f"CEASED: {m.drug}, after acute kidney injury." for m in ceased]
        + [f"NEW: {m.drug}, {why}." for m, why in (added.started if added else ())]
        + [f"CEASED: {m.drug}, not taken beside an anticoagulant." for m in no_more]
    )
    problems = [
        x for x in before.problems() if not (a.reason == "heart_failure" and x.startswith("Heart"))
    ]
    text = laid_out(
        record, a, hospital, unit, consultant, rmo, diagnosis, added.diagnosis if added else None,
        problems, presenting, course, investigations, discharge_medicines, changes, follow_up,
    )  # fmt: skip
    return Document(
        id=f"{p.id}-DS-{number}",
        kind="discharge_summary",
        written=_moment(rng, a.discharged, zone),
        author=rmo,
        recipient=record.gp,
        specialty=unit,
        title="Discharge summary",
        text=text,
        facts={
            "admission": {
                "reason": a.reason,
                "diagnosis": diagnosis,
                "hospital": hospital,
                "unit": unit,
                "admitted": a.admitted.isoformat(),
                "discharged": a.discharged.isoformat(),
                "length_of_stay_days": stay,
                "arrived_as": (
                    {
                        "family": placeholder.family,
                        "given": placeholder.given,
                        "hospital_number": placeholder.id,
                        "identified": placeholder.valid_to.isoformat(),
                    }
                    if placeholder is not None and placeholder.valid_to is not None
                    else None
                ),
            },
            "problems": problems,
            "medications": discharge_medicines,
            "allergies": ctx.allergies(),
            "antibiotics": antibiotics,
            "medication_changes": [
                {"drug": m.drug, "drug_class": m.drug_class, "change": "started"}
                for m in (*started, *began)
            ]
            + [{"drug": m.drug, "drug_class": m.drug_class, "change": "withheld"} for m in withheld]
            + [
                {"drug": m.drug, "drug_class": m.drug_class, "change": "ceased"}
                for m in (*ceased, *no_more)
            ],
            "hospital_results": results,
            "gp_actions": actions,
            **(added.facts if added else {}),
        },
    )
