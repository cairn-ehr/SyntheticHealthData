"""Skin sores (impetigo) in the children of a remote community: the visits, their notes, the
treatment, and the swab of sores that do not heal.

A child of a remote Aboriginal and Torres Strait Islander community is brought with infected skin
sores far more often than a child elsewhere, and is treated otherwise: usually with one injection
of penicillin (data/skin_sores.toml, which has the sources and the maintainer's ruling). So in a
remote practice these children have the visits of this module in place of the impetigo of
acute.toml (`without_impetigo`). An ordinary cohort has none of it.

One episode is up to four visits and a report, in this order:

1. the first visit (note `-SKIN-n`), with its treatment. Most sores heal and that is all;
2. in a few the child comes back unhealed (`-SKIN-nR`) and the sores are swabbed;
3. the laboratory reports a resistant Staphylococcus aureus (`-SWAB-n`);
4. the GP recalls the child and changes the antibiotic (`-SKIN-nC`), unless the result is missed,
   as a few are: it then stays in the record for a reader to find;
5. a week later the sores have healed (`-SKIN-nF`), if the child comes.

`first_visits` draws the days, from a stream of its own; `sores_record` writes each episode from a
stream of its own, so that no episode moves another. The design is
docs/superpowers/specs/2026-12-23-apsgn-design.md.
"""

from __future__ import annotations

import random
from collections.abc import Callable
from dataclasses import dataclass, replace
from datetime import date, datetime, time, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort.acute import MONTH_DAYS, _count, _years, band_of
from synthetichealthdata.cohort.courses import _course
from synthetichealthdata.cohort.growth import Growth, measure
from synthetichealthdata.cohort.model import (
    Clinician,
    Document,
    Encounter,
    MedicationEntry,
    Observation,
    PatientRecord,
)
from synthetichealthdata.cohort.nurse_visits import age_in_words
from synthetichealthdata.cohort.rendering import _day, _moment, _person, _planted_facts
from synthetichealthdata.cohort.visits import _poisson
from synthetichealthdata.cohort.workdays import working_day

INJECTION = "benzathine benzylpenicillin"
TABLETS = "trimethoprim + sulfamethoxazole"
CLINDAMYCIN = "clindamycin"
PRESENTATION = "skin_sores"
NUMBERS = ("no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine")


def without_impetigo(acute: dict[str, Any]) -> dict[str, Any]:
    """acute.toml without its impetigo: the mix of illnesses of a child whose skin sores are drawn
    here. The child's other illnesses share its small weight."""
    presentations = {k: p for k, p in acute["presentations"].items() if k != "impetigo"}
    return acute | {"presentations": presentations}


def with_medicines(acute: dict[str, Any], cfg: dict[str, Any]) -> dict[str, Any]:
    """acute.toml with the medicines of skin_sores.toml (`cfg`) beside its own, for the functions
    that write a child's prescription."""
    return acute | {"medicines": acute["medicines"] | cfg["medicines"]}


def first_visits(
    rng: random.Random,
    birth: date,
    start: date,
    end: date,
    taken: Callable[[date], bool],
    cfg: dict[str, Any],
) -> list[date]:
    """The days from `start` to before `end` on which the child is first seen with skin sores: a
    Poisson count in each 30 days at the rate of the child's age then, each on a working day that
    is not `taken`, and `apart_days` or more after the one before."""
    v = cfg["visits"]
    drawn = []
    block = start
    while block < end:
        length = min(30, (end - block).days)
        rate = v["per_year"][band_of(_years(birth, block))]
        for _ in range(_poisson(rng, rate * length / 365.25)):
            drawn.append(block + timedelta(days=rng.randrange(length)))
        block += timedelta(days=length)
    out: list[date] = []
    for day in sorted(drawn):
        if out:
            day = max(day, out[-1] + timedelta(days=v["apart_days"]))
        day = _free(day, taken, end)
        if day < end:
            out.append(day)
    return out


def _free(day: date, taken: Callable[[date], bool], end: date) -> date:
    """The first working day from `day` on that is not `taken`, or one not before `end`: every
    day may be taken, as an antibiotic still running at the as-of date has no end."""
    day = working_day(day)
    while day < end and taken(day):
        day = working_day(day + timedelta(days=1))
    return day


def _on(day: date) -> str:
    return f"{day.day} {day:%B %Y}"


@dataclass(frozen=True)
class Course:
    """How one episode is treated, drawn before anything is written."""

    first: str
    """The first medicine, a key of [regimens]."""
    unhealed: bool
    """Whether the child comes back with sores that have not healed."""
    second: str
    """The medicine a resistant strain is treated with."""
    clindamycin_resistant: bool
    """Whether the strain also resists clindamycin, as the swab reports."""


def draw_course(rng: random.Random, years: int, kg: float, cfg: dict[str, Any]) -> Course:
    """The treatment of an episode of a child of `years` and `kg`. Every draw is taken, whatever
    the earlier ones gave."""
    shares = next(r["shares"] for r in reversed(cfg["first"]) if years >= r["from_years"])
    first = rng.choices(list(shares), list(shares.values()))[0]
    u = cfg["unhealed"]
    fails, resists, choice = rng.random() < u["share"], rng.random(), rng.random()
    heavy = kg >= u["clindamycin_from_kg"]
    if first == TABLETS:  # what did not heal on them is not given them again
        return Course(first, fails and heavy, CLINDAMYCIN, clindamycin_resistant=False)
    resistant = resists < u["clindamycin_resistant"]
    # The share given it is of all strains, so more of those that are susceptible.
    given = heavy and not resistant and choice < u["clindamycin"] / (1 - u["clindamycin_resistant"])
    return Course(first, fails, CLINDAMYCIN if given else TABLETS, resistant)


def swab_report(
    rng: random.Random,
    record: PatientRecord,
    zone: ZoneInfo,
    taken: date,
    number: int,
    site: str,
    course: Course,
    gp: Clinician,
    cfg: dict[str, Any],
) -> Document:
    """The culture of sores swabbed on `taken`, reported two or three days later to `gp`: a
    Staphylococcus aureus resistant to flucloxacillin, the report's actionable finding."""
    s, told = cfg["swab"], course.first.replace(" + ", " with ")
    resistant, susceptible = list(s["resistant"]), list(s["susceptible"])
    if course.first == TABLETS:
        resistant.append(susceptible.pop(susceptible.index(told)))
    (resistant if course.clindamycin_resistant else susceptible).append(CLINDAMYCIN)
    microbiologist = _person(rng, record.laboratory)
    lines = [
        "WOUND SWAB MICROSCOPY AND CULTURE",
        f"Specimen: Swab of skin sores, {site}. Collected {_day(taken)}.",
        f"Clinical notes: Skin sores not healed after {told}.",
        f"Microscopy: {s['microscopy']}",
        f"Culture: {s['organism']} +++.",
        f"Susceptible: {', '.join(susceptible)}.",
        f"Resistant: {', '.join(resistant)}.",
        f"Comment: {s['comment']}",
        f"Reported by Dr {microbiologist.given} {microbiologist.family}, microbiologist.",
    ]
    finding = {
        "key": "mrsa",
        "finding": f"{s['organism']} resistant to flucloxacillin",
        "term": s["organism"].lower(),
        "actionable": True,
        "decoy": False,
        "placement": "conclusion",
    }
    return Document(
        id=f"{record.person.id}-SWAB-{number}",
        kind="pathology_report",
        written=_moment(rng, working_day(taken + timedelta(days=rng.randint(2, 3))), zone),
        author=microbiologist,
        recipient=gp,
        specialty="Microbiology",
        title="Wound swab microscopy and culture",
        text="\n".join(lines),
        facts={
            "section": "MB",
            "procedure": "SWABMCS",
            "collected": taken.isoformat(),
            "outcome": "mrsa",
            "organism": s["organism"],
            "susceptible": susceptible,
            "resistant": resistant,
            **_planted_facts([finding]),
        },
    )


def sores_record(
    streams: Callable[..., random.Random],
    record: PatientRecord,
    growth: Growth,
    gps: tuple[Clinician, ...],
    zone: ZoneInfo,
    start: date,
    as_of: date,
    cfg: dict[str, Any],
    acute: dict[str, Any],
    growth_cfg: dict[str, Any],
    usual_gp: float,
    uncoded: float,
) -> PatientRecord:
    """The record with the child's skin sores from `start` to before `as_of`: the visits and their
    notes, the medicines and the swabs. `streams("days")` gives the stream of the days and
    `streams(n)` that of the n-th episode. `cfg` is skin_sores.toml and `acute` acute.toml;
    `usual_gp` and `uncoded` are as in acute_visits.py.

    No visit falls on a day the child is seen or away, and no episode begins while the child is
    on an antibiotic."""
    person = record.person
    cfg_acute = with_medicines(acute, cfg)
    words, others = cfg["wording"], [g for g in gps if g != record.gp]
    busy = {e.when.date() for e in record.encounters} | record.kept_free
    antibiotics = [m for m in record.medications if m.drug_class == "antibiotic"]
    days = first_visits(
        streams("days"),
        person.birth_date,
        start,
        as_of,
        lambda d: d in busy or any(m.active_on(d) for m in antibiotics),
        cfg,
    )
    busy |= set(days)
    encounters: list[Encounter] = []
    observations: list[Observation] = []
    documents: list[Document] = []
    medications: list[MedicationEntry] = []

    def episode(n: int, day: date) -> None:
        """Write the n-th episode, first seen on `day`, into the four lists above."""
        rng = streams(n)
        name = f"{person.id}-SKIN-{n}"
        years = _years(person.birth_date, day)
        months = (day - person.birth_date).days / MONTH_DAYS
        kg = measure(growth, person.sex, months, rng, growth_cfg)["weight"]
        gp = record.gp
        if others and rng.random() >= usual_gp:
            gp = others[rng.randrange(len(others))]
        course = draw_course(rng, years, kg, cfg)
        site = rng.choices(cfg["sites"], [s["weight"] for s in cfg["sites"]])[0]
        carer = f", with {rng.choice(cfg['visits']['with'])}" if years < 12 else ""

        def write(suffix: str, on: date, title: str, reason: str, lines: list[str], weighed: bool,
                  facts: dict[str, Any]) -> None:  # fmt: skip
            """The visit on `on`, its note (this episode's id with `suffix`) and the weight."""
            clock = time(rng.randint(8, 17), rng.choice((0, 15, 30, 45)))
            at = datetime.combine(on, clock, zone)
            visit, note = f"{person.id}-S{len(encounters) + 1:03d}", name + suffix
            encounters.append(Encounter(visit, at, gp, "in_person", reason, note))
            if weighed:
                observations.append(Observation(at, "weight", kg, "kg", None, visit, note))
            documents.append(
                Document(
                    id=note,
                    kind="progress_note",
                    written=at,
                    author=gp,
                    title=title,
                    text="\n".join(lines),
                    facts={
                        "presentation": PRESENTATION,
                        "problems": [words["label"]],
                        "temperature_c": None,
                        "weight_kg": kg if weighed else None,
                        "medications": [],
                        **facts,
                    },
                )
            )

        def treat(drug: str, on: date) -> tuple[MedicationEntry, list[str]]:
            """The course of `drug` begun on `on`, in the record, and the lines of its plan."""
            regimen = cfg["regimens"][drug]
            new = _course(rng, drug, regimen, kg, years, on, True, cfg_acute, uncoded)
            assert new is not None  # every medicine here is given at every weight it is drawn at
            medications.append(new)
            lines = [f"{new.line}, given today." if drug == INJECTION else f"{new.line}."]
            return new, lines + ([words["empty_stomach"]] if drug == "flucloxacillin" else [])

        # 1. The first visit.
        first, plan = treat(course.first, day)
        plan.append(words["care"])
        if rng.random() < acute["visits"]["safety_net"]:
            plan.append(words["advice"])
        ill = _count(rng.randint(*cfg["visits"]["days_ill"]), "day")
        history = " ".join(
            x for x in (site["history"].format(days=ill), rng.choice(words["began"])) if x
        )
        found = site["findings"].format(
            count=NUMBERS[rng.randint(3, 9)].capitalize(), pus=NUMBERS[rng.randint(1, 2)]
        )
        age = age_in_words(person.birth_date, day)
        seen_with = f" Seen{carer.replace(',', '')}." if carer else ""
        write("", day, words["label"], "acute illness",
              [f"Age {age}.{seen_with}", f"History: {history} No fever.",
               f"Examination: Weight {kg:g} kg. {found} {words['clear']}",
               f"Assessment: {words['label']}.", "Plan:", *[f" - {x}" for x in plan]],
              True, {"age": age, "medications": [first.line], "tests": [],
                     "safety_net": words["advice"] in plan, "review_due": None})  # fmt: skip

        # 2. Back with sores that have not healed, and the swab. The later draws are taken at
        # their own steps: this episode's stream ends with it.
        if not course.unhealed:
            return
        taken = busy.__contains__
        back = _free(day + timedelta(days=rng.randint(*cfg["unhealed"]["back_days"])), taken, as_of)
        if back >= as_of:
            return
        busy.add(back)
        before = {
            INJECTION: f"Penicillin injection {(back - day).days} days ago.",
        }.get(course.first, f"{course.first.replace(' + ', ' with ').capitalize()} finished.")
        write("R", back, f"Review: {words['label']}", "review",
              [f"Review of skin sores{carer}, seen {_on(day)}.",
               f"History: {before} {words['unhealed']}",
               f"Examination: Weight {kg:g} kg. Two crusted sores with pus on the"
               f" {site['back']}. No oedema. Afebrile.",
               "Plan:", f" - {words['swab']}", f" - {words['care']}"],
              True, {"review_of": name, "settling": False, "tests": ["wound_swab"]})  # fmt: skip

        # 3. The report, and whether the GP acts on it.
        report = swab_report(rng, record, zone, back, n, site["back"], course, gp, cfg)
        reported = report.written.date()
        missed = rng.random() < acute["results"]["missed"]
        if reported >= as_of:
            return
        documents.append(report)
        answer = _free(reported + timedelta(days=1), taken, as_of)
        if missed or answer >= as_of:
            return

        # 4. The recall and the second medicine.
        busy.add(answer)
        second, plan = treat(course.second, answer)
        due = _free(answer + timedelta(days=cfg["unhealed"]["review_days"]), taken, as_of)
        write("C", answer, f"Results: {words['label']}", "results review",
              [f"Recalled for a result: skin sores, seen {_on(back)}.",
               f"Results: {cfg['swab']['says']}", f"Examination: Weight {kg:g} kg.",
               "Plan:", *[f" - {x}" for x in plan],
               f" - Review in {_count((due - answer).days, 'day')}."],
              True, {"first_visit": name, "result_of": report.id, "action": "switch",
                     "medications": [second.line], "review_due": due.isoformat()})  # fmt: skip

        # 5. The review of the change, if the child comes.
        if rng.random() >= acute["visits"]["review_attended"] or due >= as_of:
            return
        busy.add(due)
        write("F", due, f"Review: {words['label']}", "review",
              [f"Review of skin sores, treated {_on(answer)}.",
               f"Examination: {words['healed']}", "Plan:", f" - {words['done']}"],
              False, {"review_of": f"{name}C", "settling": True})  # fmt: skip

    for n, day in enumerate(days, 1):
        episode(n, day)

    # A course still running at the as-of date is current: its end is not yet in the record.
    entries = [m.recorded_on(as_of) for m in medications]
    return replace(
        record,
        medications=tuple(sorted((*record.medications, *entries), key=lambda m: m.started)),
        encounters=tuple(sorted((*record.encounters, *encounters), key=lambda e: e.when)),
        observations=tuple(
            sorted((*record.observations, *observations), key=lambda o: (o.taken, o.kind))
        ),
        documents=tuple(sorted((*record.documents, *documents), key=lambda d: d.written)),
    )
