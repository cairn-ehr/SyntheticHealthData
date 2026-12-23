"""The documents of a child's post-streptococcal glomerulonephritis (`apsgn.Case`): the clinic's
note of the day (`clinic_note`), the hospital's discharge summary (`summary`) and the GP's note
filing it (`filing_note`), the checks (`check_note`) and the review (`review_note`).

Each states what it is given and draws nothing but wording and the doctors' names, so a figure
in a note is always the record's. The wording is [wording] of data/apsgn.toml (`cfg`).
"""

from __future__ import annotations

import random
from datetime import date, datetime, timedelta
from typing import Any

from synthetichealthdata.cohort.adhd_letters import FILED_EARLY
from synthetichealthdata.cohort.apsgn import Case
from synthetichealthdata.cohort.apsgn_reports import value
from synthetichealthdata.cohort.child_results import from_quartiles
from synthetichealthdata.cohort.model import Clinician, Document, Episode, PatientRecord
from synthetichealthdata.cohort.nurse_visits import age_in_words
from synthetichealthdata.cohort.rendering import Context, _day, _person
from synthetichealthdata.cohort.ward_stays import WardStay
from synthetichealthdata.cohort.ward_summaries import medicine_lines, summary_lines
from synthetichealthdata.cohort.workdays import working_day

PRESENTATION = "apsgn"
"""`presentation` in the facts of the note, the summary and the reviews: no key of acute.toml
or ward.toml, whose illnesses and stays are drawn elsewhere."""


def dipstick(ratio: float, cfg: dict[str, Any]) -> str:
    """The dipstick's protein for an albumin/creatinine `ratio` in mg/mmol."""
    return str(next(p for low, p in reversed(cfg["blood"]["dipstick"]) if ratio >= low))


def _note(id_: str, title: str, at: datetime, gp: Clinician, lines: list[str],
          facts: dict[str, Any]) -> Document:  # fmt: skip
    return Document(
        id=id_,
        kind="progress_note",
        written=at,
        author=gp,
        title=title,
        text="\n".join(lines),
        facts={"presentation": PRESENTATION, **facts},
    )


def clinic_note(
    rng: random.Random,
    record: PatientRecord,
    case: Case,
    at: datetime,
    gp: Clinician,
    kg: float,
    temperature: float,
    pressure: tuple[int, int],
    ratio: float,
    injection: str,
    swab: bool,
    cfg: dict[str, Any],
) -> Document:
    """The clinic's note of the day the child is brought in, at `at` by `gp`. `kg` is the swollen
    child's weight, `ratio` the urine's albumin/creatinine ratio (the dipstick agrees with it),
    `injection` the penicillin's line and `swab` whether the sores are swabbed."""
    w, person = cfg["wording"], record.person
    age = age_in_words(person.birth_date, case.day)
    history = [w["face"].format(days=f"{rng.randint(2, 4)} days")] if case.face else []
    history.append(w["urine"] if case.visible_haematuria else w["no_urine"])
    if case.sores_seen:
        weeks = round((case.day - case.sores_seen).days / 7)
        history.append(w["sores_seen"].format(weeks=weeks, day=_day(case.sores_seen)))
    elif case.had_sores:
        history.append(w["sores_unseen"].format(weeks=case.sores_weeks))
    if case.throat_weeks:
        n = case.throat_weeks
        history.append(w["throat"].format(weeks=f"{n} week{'s' if n > 1 else ''}"))
    if not case.had_sores and not case.throat_weeks:
        history.append(w["neither"])
    history.append(w["none_else"])
    # The last weight on record, where it shows the fluid: under six months old, and less.
    before = [o for o in record.observations if o.kind == "weight" and o.taken < at
              and o.taken.date() > case.day - timedelta(days=183)]  # fmt: skip
    last = max(before, key=lambda o: o.taken, default=None)
    weight = f"Weight {kg:g} kg"
    if last is not None and last.value < kg:
        weight += f" ({last.value:g} kg on {_day(last.taken)})"
    (systolic, diastolic), high = pressure, case.over is not None
    bp = f"BP {systolic}/{diastolic} right arm"
    if high:
        bp += (f", repeated {systolic - 2}/{diastolic - 2} after 30 minutes: above the 95th centile"
               " for age")  # fmt: skip
    protein = dipstick(ratio, cfg)
    blood = "3+" if case.visible_haematuria else "2+"
    swelling = "Periorbital oedema. " if case.face else "Face not puffy. "
    swelling += "Swelling of both legs to mid-shin." if case.legs else "No leg swelling."
    skin = w["skin_healing"] if case.had_sores else w["skin_clear"]
    label = cfg["condition"]["label"].lower()
    # Only where the illness is notifiable is there a public health response (ruled 2026-12-19).
    notified = person.state in cfg["household"]["notifiable"]
    lines = [
        f"Age {age}. Seen with {rng.choice(w['with'])}.",
        f"History: {' '.join(history)}",
        f"Examination: {weight}. Temperature {temperature} C. {bp}. {swelling} Chest clear. {skin}"
        " Throat normal.",
        f"Urine dipstick: blood {blood}, protein {protein}, no nitrites.",
        f"Assessment: Probable {label}{', with hypertension' if high else ''}.",
        "Plan:",
        f" - {w['transfer'] if case.home else w['stays']}",
        " - Bloods: UEC, FBC, C3, C4, ASOT, anti-DNase B. Urine MCS and ACR."
        + (" Swab of two sores." if swab else ""),
        f" - {injection}, given today.",
        *([f" - {w['notified']}", f" - {w['household']}"] if notified else []),
    ]
    tests = ["bloods", "urine_culture", *(["wound_swab"] if swab else [])]
    return _note(f"{person.id}-GN-1", f"Probable {label}", at, gp, lines, {
        "age": age,
        "problems": [f"Probable {label}"],
        "visible_haematuria": case.visible_haematuria,
        "face": case.face,
        "hypertension": high,
        "over_p95": case.over or 0,
        "bp": f"{systolic}/{diastolic}",
        "dipstick": {"blood": blood, "protein": protein},
        "weight_kg": kg,
        "temperature_c": temperature,
        "medications": [injection],
        "tests": tests,
        "notified": notified,
        "referred_to": "hospital" if case.home else None,
    })  # fmt: skip


def summary(
    rng: random.Random,
    record: PatientRecord,
    case: Case,
    stay: WardStay,
    note: Document,
    clinic: tuple[Episode, Episode],
    dry: float,
    usual: float,
    cfg: dict[str, Any],
) -> Document:
    """The discharge summary of `stay`, which `note` sent the child to. `clinic` is what the
    health centre took that day: the summary quotes what was reported by the discharge. `dry` is
    the child's weight without the fluid and `usual` the child's own healthy creatinine."""
    w, s, person = cfg["wording"], cfg["stay"], record.person
    state = cfg["follow_up"]["states"][person.state]
    first, serology = clinic
    home = stay.discharged
    arrival = value(first, "creatinine")
    assert arrival is not None and stay.gp is not None
    peak = round(arrival * max(1.0, from_quartiles(rng, *cfg["blood"]["creatinine_rise"])))
    last = round(min(peak, usual + max(0.0, peak - usual) * rng.uniform(*s["rise_left"])))
    nights = (home.date() - stay.arrived.date()).days
    most = nights - 1
    diuretic = min(rng.randint(*s["frusemide_days"]), most)
    lowering = min(rng.randint(*s["nifedipine_days"]), most)
    diuretic = diuretic if rng.random() < s["frusemide"] else 0
    lowering = lowering if case.over is not None else 0
    given = [f"{name} for {n} day{'s' if n > 1 else ''}"
             for name, n in (("frusemide", diuretic), ("nifedipine", lowering)) if n]  # fmt: skip
    rose = (f"Creatinine rose to {peak} umol/L on day 2 and was {last} umol/L on discharge."
            if peak > arrival else
            f"Creatinine did not rise above its {peak} umol/L of arrival and was {last} umol/L on"
            " discharge.")  # fmt: skip
    course = ["Fluid and salt restriction."]
    if given:
        course.append(f"{', '.join(given)}.".capitalize())
    course += [rose, "Blood pressure normal without medicine for 24 hours.",
               f"Weight on discharge {dry:g} kg."]  # fmt: skip
    c3 = asot = dnase = None
    if serology.issued <= home:
        c3, asot, dnase = (value(serology, k) for k in ("c3", "asot", "anti_dnase_b"))
        assert c3 is not None
        told = f"C3 {c3:.2f} g/L, ASOT {asot:g} U/mL, anti-DNase B {dnase:g} U/mL."
    else:
        told = "Complement and streptococcal antibodies not yet reported."
    raised = any(r.flag == "H" for p in serology.panels if p.code == "STREP" for r in p.results)
    confirmed = c3 is not None and raised
    diagnosis = f"{cfg['condition']['label']} ({'confirmed' if confirmed else 'probable'})."
    reasons = [name for name, there in (("puffy face", case.face),
                                        ("dark urine", case.visible_haematuria),
                                        ("high blood pressure", case.over is not None))
               if there]  # fmt: skip
    checks = [w["review_weekly"], w["review_bloods"]] if state["weekly"] else [w["review_nt"]]
    recommendations = [["health centre", x] for x in (*checks, w["long"])]
    injected = note.facts["medications"][0]
    systolic = note.facts["bp"]
    swollen = "Puffy face. " if case.face else ""
    # As the clinic's note told it, without its last sentences (who else is unwell).
    history = note.text.split("History: ")[1].split("\n")[0].removesuffix(" " + w["none_else"])
    allergies = Context(record, stay.arrived.date()).allergies()
    usual_medicines = [m.line for m in record.medications
                       if m.active_on(home.date()) and m.line != injected]  # fmt: skip
    doctors = _person(rng, stay.hospital), _person(rng, stay.hospital)
    lines = summary_lines(
        record,
        stay,
        {"label": " and ".join(filter(None, (", ".join(reasons[:-1]), reasons[-1]))).capitalize()},
        {
            "diagnosis": diagnosis,
            "recommendations": recommendations,
            "history": history,
            "information": w["information"],
            "investigations": f"Taken at the health centre on {_day(note.written)}: creatinine"
            f" {arrival:g} umol/L, potassium {value(first, 'potassium')} mmol/L. {told}",
        },
        f"Weight {note.facts['weight_kg']:g} kg. BP {systolic} at the health centre. {swollen}"
        f"Given there: {injected}.",
        " ".join(course),
        medicine_lines(None, None, None, usual_medicines),
        allergies,
        doctors,
    )
    return Document(
        id=f"{person.id}-GNW-1",
        kind="discharge_summary",
        written=home,
        author=doctors[0],
        title="Discharge summary",
        text="\n".join(lines),
        facts={
            # The keys of any ward summary of a child (ward_summaries.py), then the stay's own.
            "ward": {
                "route": stay.route,
                "presentation": PRESENTATION,
                "course": stay.course,
                "hospital": stay.hospital,
                "arrived": stay.arrived.isoformat(),
                "admitted": stay.admitted.isoformat(),
                "discharged": home.isoformat(),
                "triage": stay.triage,
                "temperature_c": None,
                "weight_kg": note.facts["weight_kg"],
                "diagnosis": diagnosis,
                "iv": None,
                "continues": None,
                "stopped": None,
                "recommendations": recommendations,
                "answers": note.id,
                "follows": None,
                "frusemide_days": diuretic,
                "nifedipine_days": lowering,
                "creatinine_peak": peak,
                "creatinine_home": last,
                "c3": c3,
                "confirmed": confirmed,
            },
            "medications": usual_medicines,
            "allergies": allergies,
        },
        recipient=stay.gp,
        specialty="Paediatrics",
    )


def filing_note(letter: Document, record: PatientRecord, cfg: dict[str, Any]) -> Document:
    """The GP's note filing the discharge summary `letter` on the next working day."""
    w = cfg["wording"]
    weekly = cfg["follow_up"]["states"][record.person.state]["weekly"]
    filed = working_day(letter.written.date() + timedelta(days=1))
    at = datetime.combine(filed, FILED_EARLY, letter.written.tzinfo)
    lines = [
        f"Correspondence: discharge summary of {_day(letter.written)},"
        f" {letter.facts['ward']['hospital']}.",
        f"{cfg['condition']['label']}: added to the problem list.",
        w["filed_weekly" if weekly else "filed_nt"],
    ]
    return _note(letter.id.replace("-GNW-", "-GNF-"), "Correspondence: discharge summary", at,
                 record.gp, lines, {"condition": PRESENTATION, "visit": "correspondence",
                                    "letter": letter.id})  # fmt: skip


def _results(new: list[Episode]) -> list[str]:
    """What the clinic's first reports found, one line for each of `new`."""
    lines = []
    for e in new:
        flags = {r.analyte: r.flag for p in e.panels for r in p.results}
        if "c3" in flags:
            told = {"L": " (low)", "H": " (high)", "HH": " (high)"}
            line = ", ".join(
                f"{name} {value(e, key):g} {unit}{told.get(flags[key], '')}"
                for key, name, unit in (("c3", "C3", "g/L"), ("asot", "ASOT", "U/mL"),
                                        ("anti_dnase_b", "anti-DNase B", "U/mL"))
            )  # fmt: skip
        else:
            line = (f"creatinine {value(e, 'creatinine'):g} umol/L, potassium"
                    f" {value(e, 'potassium')} mmol/L")  # fmt: skip
        lines.append(f"Results: {line}.")
    return lines


def check_note(
    record: PatientRecord,
    n: int,
    at: datetime,
    since: date,
    gp: Clinician,
    daily: bool,
    kg: float,
    swollen: bool,
    pressure: tuple[int, int],
    first: Document,
    new: list[Episode],
    more: str,
) -> Document:
    """The n-th check of the blood pressure and the urine, `daily` for a child kept in the
    community at first and then weekly. `first` is the clinic's note of the diagnosis, on the day
    `since`; `swollen` whether fluid is left; `new` the reports that came in since the child was
    last seen; `more` the last line of the plan. Blood on the dipstick fades over the weeks, and
    protein with it."""
    weeks = (at.date() - since).days // 7
    dip = first.facts["dipstick"]
    blood = dip["blood"] if weeks < 1 else "2+" if weeks < 4 else "1+"
    protein = dip["protein"] if weeks < 1 else "1+" if weeks < 3 else "none"
    dark = weeks < 1 and first.facts["visible_haematuria"]
    urine = "Urine still dark." if dark else "Urine a normal colour."
    systolic, diastolic = pressure
    when = "" if weeks < 1 else f", week {weeks}"
    lines = [
        f"Check after post-streptococcal glomerulonephritis{when}.",
        f"History: {'Swelling going down' if swollen else 'Well'}. {urine}",
        f"Examination: Weight {kg:g} kg. BP {systolic}/{diastolic}."
        f" {'Less oedema than before' if swollen else 'No oedema'}.",
        f"Urine dipstick: blood {blood}, protein {protein}.",
        *_results(new),
        "Plan:",
        f" - {more}",
    ]
    return _note(f"{record.person.id}-GNC-{n}", "Check: post-streptococcal glomerulonephritis",
                 at, gp, lines, {"check": "daily" if daily else "weekly", "weight_kg": kg,
                                 "bp": f"{systolic}/{diastolic}",
                                 "dipstick": {"blood": blood, "protein": protein},
                                 "review_of": f"{record.person.id}-GN-1"})  # fmt: skip


def review_note(
    record: PatientRecord,
    at: datetime,
    since: date,
    gp: Clinician,
    kg: float,
    pressure: tuple[int, int],
    high: bool,
    blood: bool,
    results: Episode,
    cfg: dict[str, Any],
) -> Document:
    """The review at 6 to 8 weeks (12 in the Northern Territory) with its `results`. `high` is
    whether the blood pressure is still raised, `blood` whether the dipstick still finds blood.
    The child has recovered when the C3, the pressure and the protein are normal: blood under the
    microscope may last two years."""
    flags = {r.analyte: r.flag for p in results.panels for r in p.results}
    c3, ratio = value(results, "c3"), value(results, "uacr")
    low, protein = flags["c3"] == "L", flags["uacr"] == "H"
    plan = []
    if low:
        plan.append("C3 still low: discuss with the paediatric nephrologist, repeat in 4 weeks.")
    if high:
        plan.append("Blood pressure above the 95th centile: discuss with the paediatrician today.")
    if protein:
        plan.append("Repeat urine albumin/creatinine ratio in 3 months; refer if still there at 6.")
    recovered = not (low or high or protein)
    if recovered:
        plan.append("Recovered: removed from the active problems.")
    if blood:
        plan.append("Urine dipstick every 6 months until clear of blood, for up to 2 years.")
    systolic, diastolic = pressure
    weeks = round((at.date() - since).days / 7)
    lines = [
        f"Review {weeks} weeks after post-streptococcal glomerulonephritis.",
        "History: Well. Urine a normal colour.",
        f"Examination: Weight {kg:g} kg. BP {systolic}/{diastolic}. No oedema.",
        f"Urine dipstick: {'blood 1+' if blood else 'no blood'}.",
        f"Results of {_day(results.collected)}: creatinine {value(results, 'creatinine'):g} umol/L,"
        f" C3 {c3:.2f} g/L{' (low)' if low else ''}, urine albumin/creatinine ratio {ratio:g}"
        " mg/mmol.",
        "Plan:",
        *(f" - {x}" for x in plan),
    ]
    return _note(f"{record.person.id}-GNR-1", "Review: post-streptococcal glomerulonephritis", at,
                 gp, lines, {"review_of": f"{record.person.id}-GN-1", "result_of": results.id,
                             "bp": f"{systolic}/{diastolic}", "weight_kg": kg,
                             "c3_low": low, "protein": protein, "hypertension": high,
                             "haematuria": blood, "recovered": recovered})  # fmt: skip
