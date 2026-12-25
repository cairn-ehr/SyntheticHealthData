"""The plan lines of a GP's note: what is planned for each condition the patient has, and
for a result out of range that no condition explains.

Illustrative wording for test data, not clinical guidance (see documents.py).
"""

from __future__ import annotations

from datetime import date

from synthetichealthdata.cohort import apsgn_adult
from synthetichealthdata.cohort.model import PatientRecord, Result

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
    held = {c.concept for c in record.conditions if c.active_on(day)}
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


def result_plans(
    record: PatientRecord, day: date, recent: dict[str, Result], repeat_uacr: bool = False
) -> list[str]:
    """What a review says of an added test outside its interval. Illustrative wording, not
    guidance. A man, or a woman of 50 or more, with a low ferritin is referred to look for
    a source of bleeding (Pasricha et al., Med J Aust 2010;193:525-32,
    doi:10.5694/j.1326-5377.2010.tb04038.x). `repeat_uacr`: the latest albumin/creatinine ratio
    is a first raised one that the GP repeats (`kidney_albuminuria.repeated`)."""
    out = []
    person = record.person
    held = {c.concept for c in record.conditions if c.active_on(day)}

    def flagged(analyte: str, flag: str) -> bool:
        return analyte in recent and recent[analyte].flag == flag

    # KDIGO 2024: kidney disease is what has lasted three months, so the repeat is at three and not
    # before (kidney_albuminuria.py). Where the GP leaves a first raised ratio to the next yearly
    # one, the note says nothing of it. With kidney disease on record the note's line for it asks
    # for the next uACR.
    if repeat_uacr and "ckd" not in held:
        childhood = apsgn_adult.CONCEPT in held
        history = ", post-streptococcal glomerulonephritis in childhood" if childhood else ""
        out.append(f"uACR raised{history}: repeat uACR in 3 months, CKD if it stays raised.")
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
