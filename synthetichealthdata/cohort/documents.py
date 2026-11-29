"""Narrative documents rendered from a patient's record: notes, letters, imaging reports.

Every document is rendered from the record, so it can never disagree with the results,
conditions or medicines. Each carries a facts sidecar listing what its text states, for
checking a rewritten version (see narrate.py) and for labelling.

The renderers are deterministic templates written in Australian general-practice and
specialist style. Their clinical statements are deliberately conservative and descriptive.
They are illustrative wording for test data, not clinical guidance, and are for review like
everything else in the cohort.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort import identifiers as ids
from synthetichealthdata.cohort.findings import plant
from synthetichealthdata.cohort.identity import (
    DIABETES_CENTRE,
    HEART_CLINIC,
    IMAGING,
    RENAL_CLINIC,
    sent_under,
)
from synthetichealthdata.cohort.model import (
    WITHHELD,
    Admission,
    AllergyEntry,
    Clinician,
    Document,
    Episode,
    PatientRecord,
    Result,
)
from synthetichealthdata.cohort.physiology import ANALYTES
from synthetichealthdata.cohort.workdays import working_day

GPCCMP_START = date(2025, 7, 1)
"""GP chronic condition management plans (MBS 965/967) replaced GPMP/TCA (721/723/732)."""

CONDITION_NAMES = {
    "hypertension": "Hypertension",
    "type_2_diabetes": "Type 2 diabetes",
    "dyslipidaemia": "Dyslipidaemia",
    "ckd": "Chronic kidney disease",
    "atrial_fibrillation": "Atrial fibrillation",
    "heart_failure": "Heart failure",
    "haemodialysis": "Dialysis-dependent",
    "esrf": "End-stage kidney disease",
    "copd": "COPD",
    "gord": "Gastro-oesophageal reflux",
}
"""What a note calls a condition, where that is not its label in cohort.toml."""

PLAN_LINES = (
    ("ischaemic_heart_disease", "Ischaemic heart disease: no chest pain reported"),
    ("asthma", "Asthma: no night waking or activity limitation reported"),
    ("copd", "COPD: no exacerbation since last review"),
    ("osteoarthritis", "Osteoarthritis: exercise and weight management discussed"),
    ("chronic_back_pain", "Chronic low back pain: encouraged to stay active"),
    ("depression", "Depression: mood stable"),
    ("anxiety", "Anxiety: symptoms manageable"),
    ("gord", "Reflux: symptoms controlled"),
    ("hypothyroidism", "Hypothyroidism: clinically euthyroid"),
    ("osteoporosis", "Osteoporosis: calcium and vitamin D intake and falls risk reviewed"),
)
"""The plan line a review opens with for each of the further conditions (issue 27), in the
order they are written. What follows the colon depends on the medicines taken that day."""

PLAN_MEDICINES = {
    "ischaemic_heart_disease": ("antiplatelet", "statin", "beta_blocker", "nitrate", "gtn"),
    "asthma": ("ics_laba", "ics", "triple_inhaler", "saba"),
    "copd": ("triple_inhaler", "laba_lama", "lama", "ics_laba", "saba"),
    "osteoarthritis": ("paracetamol", "nsaid", "opioid", "pregabalin"),
    "chronic_back_pain": ("paracetamol", "nsaid", "opioid", "pregabalin"),
    "depression": ("antidepressant",),
    "anxiety": ("antidepressant",),
    "gord": ("ppi",),
    "hypothyroidism": ("levothyroxine",),
    "osteoporosis": ("bone_medicine",),
}
"""The classes a plan line names as continued, where the patient takes one."""


THYROID_PLANS = {
    "N": "TSH in range",
    "H": "TSH above range; adherence and dose reviewed, repeat TSH in 6-8 weeks",
    "L": "TSH below range; dose to be reduced, repeat TSH in 6-8 weeks",
}


def condition_plans(
    record: PatientRecord, day: date, recent: dict[str, Result] | None = None
) -> list[str]:
    """A plan line for each of the further conditions the record held on the day, naming the
    medicines taken for it: "Reflux: symptoms controlled; continue pantoprazole.". `recent`
    holds the added tests of the last year: with a TSH, the hypothyroidism line states it."""
    taking = {m.drug_class: m.drug for m in record.taking(day)}
    held = {c.concept for c in record.conditions if c.onset <= day}
    out = []
    for concept, opening in PLAN_LINES:
        if concept not in held:
            continue
        tsh = (recent or {}).get("tsh")
        if concept == "hypothyroidism" and tsh is not None and "levothyroxine" in taking:
            opening = f"Hypothyroidism: {THYROID_PLANS[tsh.flag]}"
        elif concept == "hypothyroidism" and tsh is not None:
            # Not treated: the line says what the TSH is, and never "euthyroid" beside a
            # TSH above its interval.
            out.append(
                "Hypothyroidism: TSH in range without levothyroxine; repeat TSH in 12 months."
                if tsh.flag == "N"
                else "Hypothyroidism: TSH out of range and not on levothyroxine; repeat with "
                "free T4 in 6-8 weeks and discuss treatment."
            )
            continue
        drugs = [taking[c] for c in PLAN_MEDICINES[concept] if c in taking]
        unique = list(dict.fromkeys(drugs))
        ending = f"continue {', '.join(unique)}" if unique else "no regular medicine for it"
        out.append(f"{opening}; {ending}.")
    return out


def result_plans(record: PatientRecord, day: date, recent: dict[str, Result]) -> list[str]:
    """What a review says of an added test outside its interval. Illustrative wording, not
    guidance. A man, or a woman of 50 or more, with a low ferritin is referred to look for
    a source of bleeding (Pasricha et al., Med J Aust 2010;193:525-32,
    doi:10.5694/j.1326-5377.2010.tb04038.x)."""
    out = []
    person = record.person
    held = {c.concept for c in record.conditions if c.onset <= day}

    def flagged(analyte: str, flag: str) -> bool:
        return analyte in recent and recent[analyte].flag == flag

    if flagged("tsh", "H") and "hypothyroidism" not in held:
        out.append(
            "TSH above range, no thyroid disease recorded: repeat with free T4 in 6-8 weeks."
        )
    if flagged("tsh", "L") and "hypothyroidism" not in held:
        out.append(
            "TSH below range, no thyroid disease recorded: repeat with free T4 and free T3 "
            "in 6 weeks."
        )
    if flagged("ferritin", "L"):
        if person.sex == "male" or person.age_on(day) >= 50:
            out.append(
                "Ferritin low: iron deficiency; oral iron advised, referral for gastroscopy "
                "and colonoscopy discussed."
            )
        else:
            out.append("Ferritin low: iron deficiency; cause discussed, oral iron advised.")
    if flagged("vitamin_d", "L"):
        out.append("Vitamin D low: supplement advised.")
    if flagged("b12", "L"):
        out.append("Vitamin B12 low: replacement advised.")
    if flagged("psa", "H"):
        out.append(
            "PSA above the range for age: repeat in 6 weeks; urology referral if it stays raised."
        )
    return out


def _day(d: date | datetime) -> str:
    return d.strftime("%d/%m/%Y")


AKI_RECOVERY_WINDOW = 60
"""Days after discharge from an acute kidney injury, or a decompensation of heart failure,
in which a result still shows it: an eGFR of those days does not stage chronic kidney
disease or prompt a nephrology referral."""


def unsettled(record: PatientRecord, day: date) -> Admission | None:
    """The admission whose effect on the creatinine a result of `day` still shows, if any:
    an acute kidney injury, or a decompensation of heart failure and its diuresis. Such a
    result is not the patient's usual kidney function."""
    for a in record.admissions:
        window = a.discharged + timedelta(days=AKI_RECOVERY_WINDOW)
        if a.creatinine_factors is not None and a.admitted <= day <= window:
            return a
    return None


def recovering(record: PatientRecord, day: date) -> Admission | None:
    """The acute kidney injury the patient is in or recovering from on `day`, if any."""
    a = unsettled(record, day)
    return a if a is not None and a.reason == "acute_kidney_injury" else None


@dataclass(frozen=True)
class Context:
    """What a document written on a given day can know: everything up to that day."""

    record: PatientRecord
    day: date

    def results(self) -> dict[str, tuple[Result, Episode]]:
        latest: dict[str, tuple[Result, Episode]] = {}
        for e in self.record.episodes:
            if e.collected.date() > self.day:
                break
            for p in e.panels:
                for r in p.results:
                    latest[r.analyte] = (r, e)
        return latest

    def first(self, analyte: str) -> tuple[Result, Episode] | None:
        for e in self.record.episodes:
            for p in e.panels:
                for r in p.results:
                    if r.analyte == analyte:
                        return r, e
        return None

    def medicines(self) -> list[str]:
        return [m.line for m in self.record.taking(self.day)]

    def allergies(self) -> list[str]:
        """The allergy list as a document states it on this day: one line per entry, or the
        statement that none are known, or that the patient has not been asked."""
        entries = [a for a in self.record.allergies if a.recorded <= self.day]
        if entries:
            return [allergy_line(a) for a in entries]
        if self.record.allergy_status == "not_asked":
            return ["allergy status not recorded"]
        return ["no known allergies"]

    def problems(self) -> list[str]:
        out = []
        for c in self.record.conditions:
            if c.onset <= self.day:
                name = CONDITION_NAMES.get(c.concept, c.label)
                if c.concept == "ckd":
                    stage = self.ckd_stage()
                    name += f" stage {stage}" if stage else ""
                out.append(f"{name} (since {c.onset.year})")
        return out

    def ckd_stage(self) -> str | None:
        if self.record.has("haemodialysis"):
            return "G5D"
        # The latest eGFR that is not one of an acute kidney injury or its recovery, or of
        # the weeks after a decompensation of heart failure.
        usual = [
            r
            for e in self.record.episodes
            if e.collected.date() <= self.day and unsettled(self.record, e.collected.date()) is None
            for p in e.panels
            for r in p.results
            if r.analyte == "egfr"
        ]
        if not usual:
            return self.record.ckd_stage
        r = usual[-1]
        value = 91.0 if r.comparator else r.value
        for limit, stage in ((15, "G5"), (30, "G4"), (45, "G3b"), (60, "G3a")):
            if value < limit:
                return stage
        return None


def allergy_line(a: AllergyEntry) -> str:
    """An entry as a clinician writes it: "penicillin (rash)", "codeine (adverse effect:
    nausea and vomiting)", "shellfish (reaction not known)"."""
    reaction = a.reaction or "reaction not known"
    if a.kind == "adverse_effect":
        reaction = f"adverse effect: {reaction}" if a.reaction else "adverse effect, not described"
    return f"{a.substance} ({reaction})"


def _value(results: dict[str, tuple[Result, Episode]], analyte: str) -> str | None:
    found = results.get(analyte)
    if found is None:
        return None
    r = found[0]
    # As the laboratory prints it: an HbA1c of 8.0%, a potassium of 4.0, not "8" and "4".
    return f"{r.comparator or ''}{r.value:.{ANALYTES[r.analyte].decimals}f}"


RESULT_LINES = (
    ("egfr", "eGFR", ""),
    ("creatinine", "creatinine", "umol/L"),
    ("potassium", "K", "mmol/L"),
    ("sodium", "Na", "mmol/L"),
    ("hba1c", "HbA1c", ""),
    ("ldl", "LDL", "mmol/L"),
    ("uacr", "uACR", "mg/mmol"),
    ("haemoglobin", "Hb", "g/L"),
)


ADDED_LINES = (
    ("tsh", "TSH", "mIU/L"),
    ("ferritin", "ferritin", "ug/L"),
    ("vitamin_d", "vitamin D", "nmol/L"),
    ("b12", "B12", "pmol/L"),
    ("psa", "PSA", "ug/L"),
)
"""The added tests a GP's note also quotes, where one was done in the year before it."""


def result_summary(
    results: dict[str, tuple[Result, Episode]], added_since: date | None = None
) -> tuple[list[str], dict[str, str]]:
    """The results a note or letter quotes, in words, and the same as facts. With
    `added_since`, also the added tests ([requests] in cohort.toml) collected since that
    day: a GP's review quotes them, a specialist's letter does not."""
    shown: list[str] = []
    facts: dict[str, str] = {}
    lines: tuple[tuple[str, str, str], ...] = RESULT_LINES
    if added_since is not None:
        lines += tuple(
            line
            for line in ADDED_LINES
            if line[0] in results and results[line[0]][1].collected.date() >= added_since
        )
    for analyte, label, unit in lines:
        if analyte == "hba1c":
            pct, ifcc = _value(results, "hba1c_ngsp"), _value(results, "hba1c_ifcc")
            if pct and ifcc:
                facts["hba1c_ngsp"], facts["hba1c_ifcc"] = pct, ifcc
                # % first: most Australian reports still lead with it.
                shown.append(f"HbA1c {pct}% ({ifcc} mmol/mol)")
            continue
        v = _value(results, analyte)
        if v is not None:
            facts[analyte] = v
            shown.append(f"{label} {v}{' ' + unit if unit else ''}")
    return shown, facts


def patient_named(record: PatientRecord, holder: str, day: date) -> tuple[str, str]:
    """(the patient's name and date of birth as a document's heading gives them, the name
    its writer calls them by), as `holder` has the patient on `day`.

    A letter is printed from its sender's own system, so it names the patient as the sender's
    registration holds them, and agrees with the PID of its message. Where the sender holds
    no registration, as in a cohort without identity noise, it is the practice's record.
    A person held under one name is named once, and called by that name. A date of birth
    known only to the year is given as the year.
    """
    k = sent_under(record, holder, day)
    if k is None:
        p = record.person
        family, given, born = p.family, p.given, p.birth_text
    else:
        x = record.registrations[k]
        family, given, born = x.family, x.given, x.birth
    name = " ".join(part for part in (given, family) if part)
    birth = _day(date.fromisoformat(born)) if len(born) > 4 else born
    return f"{name}, DOB {birth}", given or family


def _listed(items: list[str], empty: str) -> list[str]:
    return [f" - {x}" for x in items] if items else [f" - {empty}"]


def _person(rng: random.Random, title_practice: str) -> Clinician:
    from synthetichealthdata.cohort.simulate import name_pool

    female, male, surnames = name_pool()
    return Clinician(
        family=rng.choice(surnames),
        given=rng.choice(female + male),
        provider_number=ids.provider_number(rng),
        hpii=ids.hpii(rng),
        practice=title_practice,
    )


def _moment(rng: random.Random, day: date, zone: ZoneInfo) -> datetime:
    return datetime.combine(day, time(rng.randint(9, 16), rng.choice((0, 15, 30, 45))), zone)


def progress_note(ctx: Context, rng: random.Random, zone: ZoneInfo) -> Document:
    record = ctx.record
    results = ctx.results()
    collected = max((e.collected for _, e in results.values()), default=None)
    from synthetichealthdata.cohort.simulate import parameters
    from synthetichealthdata.cohort.visits import blood_pressure

    hypertensive = any(
        c.concept == "hypertension" and c.onset <= ctx.day for c in record.conditions
    )
    # The reading follows the medicines taken on the day ([blood_pressure] in cohort.toml).
    systolic, diastolic = blood_pressure(record, ctx.day, rng, parameters()["blood_pressure"])
    pulse = round(rng.gauss(72, 9))
    rhythm = "irregularly irregular" if record.has("atrial_fibrillation") else "regular"
    # A care plan is for a patient with a chronic condition; without one this is a plain
    # review of results, and no chronic condition management item is claimed.
    chronic = bool(ctx.problems())
    title = "Chronic condition management review" if chronic else "Results review"
    plan_item = (
        "GPCCMP reviewed (MBS item 967)"
        if ctx.day >= GPCCMP_START
        else ("GPMP reviewed (MBS item 732)")
    )
    plan: list[str] = []
    # The added tests of the last year: older ones are not this review's business.
    since = ctx.day - timedelta(days=365)
    shown, facts_results = result_summary(results, since)
    recent = {a: r for a, (r, e) in results.items() if e.collected.date() >= since}
    stage = ctx.ckd_stage()
    first_egfr = ctx.first("egfr")
    injury = recovering(record, ctx.day)
    if injury is not None and injury.discharged <= ctx.day:
        # The latest results are those of a kidney that is recovering: say so, and say what
        # is still withheld. The stage is left for a later review.
        waiting = sorted(
            m.drug
            for m in record.medications
            if m.reason_stopped == WITHHELD
            and m.stopped == injury.admitted
            and (injury.restarted is None or ctx.day < injury.restarted)
        )
        plan.append(
            f"Acute kidney injury, discharged {_day(injury.discharged)}: kidney function "
            "recovering; repeat EUC in 2 weeks"
            + (f"; {', '.join(waiting)} still withheld." if waiting else ".")
        )
    elif stage and stage != "G5D":
        trend = ""
        if first_egfr and "egfr" in results and not first_egfr[0].comparator:
            trend = f" (was {first_egfr[0].value:g} on {_day(first_egfr[1].collected)})"
        # A patient who takes an NSAID is told so: the note must not advise against a
        # medicine it lists without a word.
        nsaid = next((m.drug for m in record.taking(ctx.day) if m.drug_class == "nsaid"), None)
        nsaids = f"on {nsaid}: NSAID use to be reviewed" if nsaid else "avoid NSAIDs"
        if record.has("ckd"):
            plan.append(f"CKD {stage}{trend}: repeat EUC and uACR at next review; {nsaids}.")
        else:
            # One eGFR below 60 is not yet CKD: it has to persist for three months.
            plan.append(
                f"eGFR {results['egfr'][0].value:g}{trend}, no CKD recorded: repeat EUC with "
                f"uACR to confirm, CKD if it persists beyond 3 months; {nsaids}."
            )
    if record.has("type_2_diabetes") and "hba1c_ifcc" in results:
        hba1c = results["hba1c_ifcc"][0].value
        if hba1c <= 53:
            plan.append("Type 2 diabetes: HbA1c at target; continue current management.")
        else:
            plan.append(
                "Type 2 diabetes: HbA1c above target; discussed diet and activity, "
                "medication review at next visit."
            )
    if "potassium" in results and results["potassium"][0].value > 5.2:
        plan.append("Potassium above range: repeat EUC in 1-2 weeks.")
    if hypertensive:
        plan.append(
            "Hypertension: "
            + (
                "BP at target."
                if systolic < 140 and diastolic < 90
                else "BP above target; home BP readings requested."
            )
        )
    # An NSAID with an anticoagulant or heart failure is said to need review, as it is with
    # reduced kidney function above.
    taken = {m.drug_class: m.drug for m in record.taking(ctx.day)}
    reviewed = any("NSAID use to be reviewed" in line for line in plan)
    if "nsaid" in taken and not reviewed:
        failing = any(
            c.concept == "heart_failure" and c.onset <= ctx.day for c in record.conditions
        )
        beside = "an anticoagulant" if "anticoagulant" in taken else None
        beside = beside or ("heart failure" if failing else None)
        if beside:
            plan.append(f"On {taken['nsaid']} with {beside}: NSAID use to be reviewed.")
    plan.extend(condition_plans(record, ctx.day, recent))
    plan.extend(result_plans(record, ctx.day, recent))
    if chronic:
        plan.append(plan_item + "; review in 3 months.")
    else:
        plan.append("No chronic condition recorded; routine review in 12 months.")
    medicines = "Taking medicines as prescribed." if ctx.medicines() else "No regular medicines."
    text = "\n".join(
        [
            title,
            f"S: Attends to review results{' collected ' + _day(collected) if collected else ''}. "
            f"{medicines} No new symptoms reported.",
            "Problems:",
            *_listed(ctx.problems(), "none recorded"),
            "Medications:",
            *_listed(ctx.medicines(), "nil regular medications"),
            "Allergies and adverse reactions:",
            *_listed(ctx.allergies(), "no known allergies"),
            f"O: BP {systolic}/{diastolic}, HR {pulse} {rhythm}.",
            "Results: " + ("; ".join(shown) if shown else "none on file."),
            "A/P:",
            *(f" - {p}" for p in plan),
        ]
    )
    return Document(
        id=f"{record.person.id}-NOTE-1",
        kind="progress_note",
        written=_moment(rng, ctx.day, zone),
        author=record.gp,
        title=title,
        text=text,
        facts={
            "problems": ctx.problems(),
            "medications": ctx.medicines(),
            "allergies": ctx.allergies(),
            "bp": f"{systolic}/{diastolic}",
            "pulse": pulse,
            "results": facts_results,
            "plan": plan,
        },
    )


def _letter(
    ctx: Context,
    rng: random.Random,
    zone: ZoneInfo,
    specialty: str,
    clinic: str,
    reason: str,
    impression: str,
    recommendations: list[str],
    number: int,
) -> Document:
    record = ctx.record
    p = record.person
    specialist = _person(rng, clinic)
    heading, called = patient_named(record, clinic, ctx.day)
    results = ctx.results()
    investigations, _ = result_summary(results)
    text = "\n".join(
        [
            f"{clinic}",
            f"{_day(ctx.day)}",
            "",
            f"Dr {record.gp.given} {record.gp.family}",
            f"{record.gp.practice}",
            "",
            f"Dear Dr {record.gp.family},",
            "",
            f"Re: {heading}",
            "",
            f"Thank you for referring {called}, whom I saw today regarding {reason}.",
            "",
            "Diagnoses:",
            *_listed(ctx.problems(), "none recorded"),
            "",
            "Current medications:",
            *_listed(ctx.medicines(), "nil regular medications"),
            "",
            "Investigations: " + ("; ".join(investigations) if investigations else "none to hand."),
            "",
            f"Impression: {impression}",
            "",
            "Recommendations:",
            *(f" - {r}" for r in recommendations),
            "",
            "Kind regards,",
            "",
            f"Dr {specialist.given} {specialist.family}",
            f"{specialty}",
        ]
    )
    return Document(
        id=f"{p.id}-LETTER-{number}",
        kind="specialist_letter",
        written=_moment(rng, ctx.day, zone),
        author=specialist,
        recipient=record.gp,
        specialty=specialty,
        title=f"{specialty} consultation letter",
        text=text,
        facts={
            "reason": reason,
            "problems": ctx.problems(),
            "medications": ctx.medicines(),
            "investigations": investigations,
            "impression": impression,
            "recommendations": recommendations,
        },
    )


def _planted_facts(planted: list[dict[str, Any]]) -> dict[str, Any]:
    """`findings`: every planted finding, actionable or decoy. `incidental`: the actionable
    one, or None, as before (the database's incidental_finding view reads it)."""
    return {
        "findings": planted,
        "incidental": next((f for f in planted if f["actionable"]), None),
    }


def renal_ultrasound(ctx: Context, rng: random.Random, zone: ZoneInfo, number: int) -> Document:
    record = ctx.record
    stage = ctx.ckd_stage() or "G3b"
    small = stage in ("G4", "G5", "G5D")
    left = round(rng.uniform(8.0, 9.4) if small else rng.uniform(9.6, 11.2), 1)
    right = round(left + rng.uniform(-0.6, 0.6), 1)
    findings = [
        ("lengths", f"Right kidney {right} cm, left kidney {left} cm in length."),
        (
            "echogenicity",
            "Both kidneys show cortical thinning with increased echogenicity."
            if small
            else "Mildly increased cortical echogenicity bilaterally.",
        ),
        ("collecting_system", "No hydronephrosis. No calculi seen."),
        ("bladder", "The bladder is unremarkable."),
    ]
    conclusion = [
        (
            "kidneys",
            ("Small echogenic kidneys" if small else "Mildly echogenic kidneys")
            + " in keeping with chronic medical renal disease.",
        ),
        ("collecting_system", "No obstruction."),
    ]
    body, end, planted = plant(
        "renal_us", rng, findings, conclusion, {"small" if small else "normal_size"}
    )
    radiologist = _person(rng, IMAGING.format(state=record.person.state))
    text = "\n".join(
        [
            "ULTRASOUND KIDNEYS AND BLADDER",
            f"Clinical history: Chronic kidney disease {stage}. Assess renal size and exclude "
            "obstruction.",
            "Technique: Real-time ultrasound of the kidneys and bladder.",
            "Findings:",
            *body,
            "Conclusion:",
            *end,
            f"Reported by Dr {radiologist.given} {radiologist.family}, radiologist.",
        ]
    )
    return Document(
        id=f"{record.person.id}-IMG-{number}",
        kind="imaging_report",
        written=_moment(rng, ctx.day, zone),
        author=radiologist,
        recipient=record.gp,
        specialty="Diagnostic Radiology",
        title="Ultrasound kidneys and bladder",
        text=text,
        facts={
            "modality": "US",
            "section": "RUS",
            "procedure": "USKIDNEY",
            "kidney_lengths_cm": [right, left],
            "stage": stage,
            **_planted_facts(planted),
        },
    )


def echocardiogram(ctx: Context, rng: random.Random, zone: ZoneInfo, number: int) -> Document:
    record = ctx.record
    # The record says which kind of heart failure it is, and treatment already follows it.
    reduced, lvef = bool(record.heart_failure_reduced), int(record.lvef or 55)
    af = record.has("atrial_fibrillation")
    findings = [
        (
            "lv",
            "Left ventricle: "
            + (
                "dilated, with global systolic dysfunction"
                if reduced
                else "normal size, with concentric remodelling"
            )
            + f". LVEF {lvef}% (biplane).",
        ),
        (
            "diastolic",
            "Diastolic function: "
            + (
                "not assessable in atrial fibrillation."
                if af
                else "grade II diastolic dysfunction (elevated filling pressures)."
            ),
        ),
        ("la", f"Left atrium: {'severely' if af else 'moderately'} dilated."),
        ("rv", "Right ventricle: normal size and function."),
        ("valves", "Valves: mild mitral regurgitation. No significant stenosis."),
    ]
    conclusion = [
        (
            "lv",
            f"Heart failure with {'reduced' if reduced else 'preserved'} ejection fraction "
            f"(LVEF {lvef}%).",
        )
    ]
    state = {"reduced" if reduced else "preserved", "af" if af else "sinus"}
    body, end, planted = plant("echo", rng, findings, conclusion, state)
    cardiologist = _person(rng, HEART_CLINIC.format(state=record.person.state))
    text = "\n".join(
        [
            "TRANSTHORACIC ECHOCARDIOGRAM",
            "Indication: Heart failure. Assess left ventricular function.",
            f"Rhythm during study: {'atrial fibrillation' if af else 'sinus rhythm'}.",
            "Findings:",
            *body,
            "Conclusion:",
            *end,
            f"Reported by Dr {cardiologist.given} {cardiologist.family}, cardiologist.",
        ]
    )
    return Document(
        id=f"{record.person.id}-IMG-{number}",
        kind="imaging_report",
        written=_moment(rng, ctx.day, zone),
        author=cardiologist,
        recipient=record.gp,
        specialty="Cardiology",
        title="Transthoracic echocardiogram",
        text=text,
        facts={
            "modality": "ECHO",
            "section": "CUS",
            "procedure": "ECHO",
            "lvef": lvef,
            "reduced": reduced,
            **_planted_facts(planted),
        },
    )


def _nephrology_letter(
    ctx: Context, rng: random.Random, zone: ZoneInfo, next_number: Any
) -> Document:
    """The nephrologist's letter, from the record on the day: what is advised depends on
    whether the patient is on dialysis, the eGFR then, and the medicines then taken."""
    record = ctx.record
    taking = {m.drug_class for m in record.taking(ctx.day)}
    found = ctx.results().get("egfr")
    egfr = found[0].value if found else 0.0
    causes = [
        name
        for concept, name in (("type_2_diabetes", "diabetes"), ("hypertension", "hypertension"))
        if any(c.concept == concept and c.onset <= ctx.day for c in record.conditions)
    ]
    cause = (
        "most likely related to " + " and ".join(causes)
        if causes
        else "of uncertain cause; urine microscopy and renal ultrasound reviewed"
    )
    if record.has("haemodialysis"):
        reason = "kidney failure on dialysis"
        impression = f"Dialysis-dependent kidney failure, {cause}. Stable on dialysis."
        recs = [
            "Continue dialysis as scheduled; fluid, potassium and phosphate restriction "
            "reviewed with the renal dietitian.",
            "Routine dialysis bloods are taken through the unit; please copy us in on "
            "results from the practice.",
            "Avoid NSAIDs; check doses of renally cleared medicines before prescribing.",
            "Review in renal clinic in 3 months.",
        ]
    else:
        reason = "progressive chronic kidney disease"
        impression = (
            f"Progressive chronic kidney disease, {cause}. No features to suggest a rapidly "
            "progressive process."
        )
        recs = [
            "Continue ACE inhibitor or ARB if potassium remains below 5.5 mmol/L."
            if "acei_arb" in taking
            else "Consider an ACE inhibitor or ARB if albuminuric and potassium allows."
        ]
        if "sglt2_inhibitor" in taking and egfr < 20:
            recs.append(
                "The SGLT2 inhibitor would not be started at this eGFR, but may continue "
                "until dialysis if tolerated."
            )
        elif "sglt2_inhibitor" in taking:
            recs.append("Continue the SGLT2 inhibitor for kidney protection.")
        elif egfr >= 20:
            recs.append(
                "Suggest an SGLT2 inhibitor for kidney protection while eGFR is 20 or above."
            )
        recs.append("EUC, FBC and uACR every 3 months.")
        if egfr < 20:
            recs.append("Discussed kidney replacement therapy options; education session arranged.")
        recs.append("Review in renal clinic in 3 months.")
    return _letter(
        ctx,
        rng,
        zone,
        "Nephrology",
        RENAL_CLINIC.format(state=record.person.state),
        reason,
        impression,
        recs,
        next_number("letters"),
    )


def _first_below(record: PatientRecord, analyte: str, limit: float) -> Episode | None:
    """The first collection with the analyte below the limit, leaving out those of an acute
    kidney injury and its recovery and of the weeks after a decompensation of heart failure,
    when a low eGFR is not chronic kidney disease."""
    for e in record.episodes:
        if unsettled(record, e.collected.date()) is not None:
            continue
        for p in e.panels:
            for r in p.results:
                if r.analyte == analyte and not r.comparator and r.value < limit:
                    return e
    return None


def _first_above(record: PatientRecord, analyte: str, limit: float) -> Episode | None:
    for e in record.episodes:
        for p in e.panels:
            for r in p.results:
                if r.analyte == analyte and r.value > limit:
                    return e
    return None


def documents_for(
    record: PatientRecord, rng: random.Random, zone: ZoneInfo, as_of: date
) -> tuple[Document, ...]:
    """Every document the record calls for, oldest first."""
    docs: list[Document] = []
    counts = {"imaging": 0, "letters": 0}

    def after(e: Episode, low: int, high: int) -> date | None:
        day = working_day(e.collected.date() + timedelta(days=rng.randint(low, high)))
        return day if day < as_of else None

    def next_number(kind: str) -> int:
        counts[kind] += 1
        return counts[kind]

    # Renal ultrasound early in the history, for CKD G3b and worse.
    if record.episodes and (record.ckd_stage in ("G3b", "G4", "G5") or record.has("haemodialysis")):
        scan_day = after(record.episodes[0], 10, 60)
        if scan_day is not None:
            docs.append(
                renal_ultrasound(Context(record, scan_day), rng, zone, next_number("imaging"))
            )

    # Heart failure: an echocardiogram, then the cardiologist's letter that quotes it.
    if record.has("heart_failure") and record.episodes:
        echo_day = after(record.episodes[min(1, len(record.episodes) - 1)], 5, 30)
        if echo_day is not None:
            echo = echocardiogram(Context(record, echo_day), rng, zone, next_number("imaging"))
            docs.append(echo)
            seen = working_day(echo_day + timedelta(days=rng.randint(14, 45)))
            if seen < as_of:
                kind = "reduced" if echo.facts["reduced"] else "preserved"
                docs.append(
                    _letter(
                        Context(record, seen),
                        rng,
                        zone,
                        "Cardiology",
                        HEART_CLINIC.format(state=record.person.state),
                        "heart failure",
                        f"Heart failure with {kind} ejection fraction, LVEF "
                        f"{echo.facts['lvef']}% on echocardiogram of {_day(echo_day)}.",
                        [
                            "Continue current heart failure therapy; up-titrate as tolerated.",
                            "Daily weights; contact the GP if weight rises more than 2 kg in "
                            "3 days.",
                            "EUC 1-2 weeks after any dose change.",
                            "Review in cardiology clinic in 3 months.",
                        ],
                        next_number("letters"),
                    )
                )

    # Nephrology once eGFR first falls below 30.
    low_egfr = _first_below(record, "egfr", 30)
    renal_day = after(low_egfr, 28, 70) if low_egfr is not None else None
    if renal_day is not None:
        docs.append(_nephrology_letter(Context(record, renal_day), rng, zone, next_number))

    # Endocrinology once HbA1c first rises above 64 mmol/mol.
    high_hba1c = _first_above(record, "hba1c_ifcc", 64) if record.has("type_2_diabetes") else None
    diabetes_day = after(high_hba1c, 30, 90) if high_hba1c is not None else None
    if diabetes_day is not None:
        docs.append(
            _letter(
                Context(record, diabetes_day),
                rng,
                zone,
                "Endocrinology",
                DIABETES_CENTRE.format(state=record.person.state),
                "type 2 diabetes above target",
                "Type 2 diabetes with HbA1c above target despite current therapy.",
                [
                    "Intensify glucose-lowering therapy; options discussed include a GLP-1 "
                    "receptor agonist.",
                    "Diabetes educator and dietitian review.",
                    "HbA1c in 3 months; annual uACR, lipids and retinal screening.",
                    "Review in diabetes clinic in 4 months.",
                ],
                next_number("letters"),
            )
        )

    # A discharge summary for each hospital admission, on the day of discharge.
    from synthetichealthdata.cohort.discharge import discharge_summary

    for n, admission in enumerate(record.admissions, 1):
        if admission.discharged < as_of:
            docs.append(
                discharge_summary(Context(record, admission.discharged), admission, rng, zone, n)
            )

    # The GP's chronic condition review after the latest routine results.
    routine = [e for e in record.episodes if "routine monitoring" in e.reasons]
    review_day = after(routine[-1], 3, 10) if routine else None
    if review_day is not None:
        docs.append(progress_note(Context(record, review_day), rng, zone))

    return tuple(sorted(docs, key=lambda d: d.written))


def as_facts(record: PatientRecord) -> list[dict[str, Any]]:
    return [{"id": d.id, "kind": d.kind, "facts": d.facts} for d in record.documents]
