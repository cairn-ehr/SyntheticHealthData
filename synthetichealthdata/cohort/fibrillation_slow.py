"""What the GP does about a slow pulse in an atrial fibrillation found during an adult's history
(issue 20; ruled 2027-01-02): the first time the medicine for the rate is reviewed and the pulse
taken again within two weeks; where it stays slow the medicine is reduced or stopped; and below 40
it is stopped that day and the cause is looked for.

The notes draw the pulse, in several modules, so the documents are written first. `next_answer`
then finds the first slow pulse in them that nobody has answered, and the patient is played again
with that `Answer` (`simulate.draw_patient`), until none is left. `with_answers` puts the answers
on the record and the course, `in_notes` into the notes that state the pulse, and `pulse_note`
writes the visits for the pulse alone. An answer changes nothing before its own day.

The design is docs/superpowers/specs/2027-01-02-slow-pulse-design.md; the values are in cohort.toml,
`[onset.atrial_fibrillation.slow]`. Wording for test data, not clinical guidance.
"""

from __future__ import annotations

import random
from dataclasses import replace
from datetime import date, timedelta
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort.fibrillation import (
    FOR_THE_RATE,
    NEW,
    SLOW,
    Answer,
    Course,
    Visit,
    _active,
    slowed,
)
from synthetichealthdata.cohort.fibrillation_notes import KEY, NO_RATE_CONTROL, _of, outside
from synthetichealthdata.cohort.kidney_diagnosis import free_day, span, with_started
from synthetichealthdata.cohort.kidney_notes import _note, printed
from synthetichealthdata.cohort.medicines import _strengths, at_strength, strength_of
from synthetichealthdata.cohort.model import Document, MedicationEntry, PatientRecord
from synthetichealthdata.cohort.onset_notes import _listed
from synthetichealthdata.cohort.physiology import Baseline
from synthetichealthdata.cohort.rendering import _day
from synthetichealthdata.cohort.repeats import kidney_disease
from synthetichealthdata.cohort.spec import stream

TESTS = {"EUC": "electrolytes", "TFT": "thyroid function"}
"""What is asked for below 40, beside an ECG and the cardiologist (ruled 2027-01-02)."""
SHOWN = (
    ("potassium", "potassium", " mmol/L"),
    ("creatinine", "creatinine", " umol/L"),
    ("tsh", "TSH", " mIU/L"),
)
"""Of those, the results that the next note quotes."""
AGAIN = "Pulse again within two weeks; to attend at once with a faint, dizziness or chest pain."
REFERRED = "Cardiology review requested: ?AV block."
REFERRED_AGAIN = "Cardiology review requested again: ?AV block."
CALLED = "Discussed with the cardiologist by phone today: "
ECG = "ECG today: atrial fibrillation, no acute ST changes. "

Spell = tuple[tuple[int, Answer], ...]
"""The slow pulses in a row before the one that is answered, each with its answer: a pulse that is
not slow ends it, and the next slow one is a new one."""


def next_answer(seed: int, record: PatientRecord, course: Course, end: date) -> Answer | None:
    """The answer to the first pulse in the notes of `record` that calls for one and has none: a
    slow one, or the one taken again after it. None where there is none. `record` and `course` have
    the answers before it already, and `end` is the last day of the record."""
    below, given = course.cfg["slow"]["below"], {a.day: a for a in course.answers}
    last, referred = None, False  # the answer after which the pulse is taken again
    spell: Spell = ()
    for day, pulse in _pulses(record, course):
        answer = given.get(day)
        # A visit of its own is still to come, where one was made.
        waits = last is not None and last.again is not None and day < last.again
        if answer is not None:
            referred |= answer.referred
            last = answer if answer.looks_again else None
        elif pulse < below or (last is not None and not waits):
            found = _answer(record, course, day, pulse, last, spell, referred)
            if not found.looks_again:
                return found
            if last is not None and waits and found.tests is None and not found.panels:
                return replace(found, again=last.again)
            return _followed(seed, record, course, found, end)
        spell = (*spell, (pulse, answer)) if answer is not None and pulse < below else ()
    return None


def _pulses(record: PatientRecord, course: Course) -> list[tuple[date, int]]:
    """Each day from the diagnosis on with a note of the GP that states a pulse, and the pulse: that
    of the first note of the day."""
    found: dict[date, int] = {}
    for d in record.documents:
        if _states_a_pulse(d, course):
            found.setdefault(d.written.date(), d.facts["pulse"])
    return sorted(found.items())


def _states_a_pulse(d: Document, course: Course) -> bool:
    began = course.diagnosed
    return (
        d.kind == "progress_note"
        and "pulse" in d.facts
        and bool(began and d.written.date() >= began)
    )


def _answer(
    record: PatientRecord,
    course: Course,
    day: date,
    pulse: int,
    last: Answer | None,
    spell: Spell,
    referred: bool,
) -> Answer:
    """What the GP does on `day` about `pulse`, after the answer `last`, if the pulse is taken again
    for that one, and after the slow pulses `spell`. `referred`: a cardiologist's review has been
    asked for before, in this spell or an earlier one."""
    cfg = course.cfg["slow"]
    taken = [m for m in record.taking(day) if m.drug_class in FOR_THE_RATE]
    names = _listed([m.drug for m in taken]) if taken else ""
    if pulse >= cfg["below"]:
        assert last is not None
        return Answer(day, _settled(pulse, names, last))
    waited_for = any(a.referred for _, a in spell)
    refer = REFERRED_AGAIN if referred else REFERRED
    if pulse < cfg["far_below"] and (taken or all(p >= cfg["far_below"] for p, _ in spell)):
        since = last.day if last is not None else day
        done, panels, coming = _asked(record, course, day, since)
        tests = _listed([TESTS[code] for code in panels]) if panels else ""
        line = f"Slow ventricular rate today ({pulse})"
        if not taken:
            line += ", no medicine that slows it. "
        elif _failing(record, taken, day):
            line += f" on {names}. {CALLED}stop {names} today. "
        else:
            line += f" on {names}: stop {names} today. "
        line += "" if done else ECG
        line += f"{tests[0].upper()}{tests[1:]} requested. " if tests else ""
        line += "Cardiology review awaited." if waited_for else refer
        return Answer(
            day,
            f"{line} {AGAIN}",
            stopped=tuple(m.drug for m in taken),
            rise=_rise(record, course, taken, day, 1.0),
            looks_again=True,
            referred=not waited_for,
            tests=coming,
            panels=panels,
        )
    if taken and spell:
        return _changed(record, course, day, pulse, taken)
    if taken:
        dose = "dose" if len(taken) == 1 else "doses"
        reviewed = "medicine" if len(taken) == 1 else "medicines"
        line = f"Slow ventricular rate today ({pulse}) on {names}: {reviewed} reviewed, "
        return Answer(day, f"{line}{dose} unchanged for now. {AGAIN}", looks_again=True)
    if waited_for:
        waiting = last is not None and last.again is not None and day < last.again
        line = f"Ventricular rate still slow ({pulse}): cardiology review awaited."
        return Answer(day, line, looks_again=waiting)
    if not spell:
        line = f"Slow ventricular rate today ({pulse}), no medicine that slows it. {AGAIN}"
        return Answer(day, line, looks_again=True)
    line = f"Ventricular rate still slow ({pulse}), no medicine that slows it. {refer}"
    return Answer(day, line, referred=True)


def _asked(
    record: PatientRecord, course: Course, day: date, since: date
) -> tuple[bool, tuple[str, ...], date | None]:
    """What there is on `day` to find the cause by, and what the GP asks for: whether the visit has
    its ECG already; the panels to ask for; and the day of a collection in the coming week that
    brings such a test anyway, or that the panels can go with. Not asked for is a test of that week,
    one of the week before or done `since` the last answer, and a thyroid test as recent as at the
    diagnosis (`recent_test_days`). Nothing at the diagnosis, which has its own tests."""
    if day == course.diagnosed:
        return True, (), None
    week = timedelta(days=7)
    tested = [
        (e.collected.date(), {p.code for p in e.panels}) for e in course.known(record.episodes)
    ]
    planned = [(on, {*panels}) for on, panels, why in course.collections if why == NEW]
    coming = [(on, panels) for on, panels in (*planned, *tested) if day < on <= day + week]
    from_day = {
        "EUC": min(since, day - week),
        "TFT": day - timedelta(days=course.cfg["recent_test_days"]),
    }
    there = {code for _, panels in coming for code in panels}
    there |= {code for on, panels in tested for code in panels & TESTS.keys()
              if from_day[code] <= on <= day}  # fmt: skip
    ask = tuple(code for code in TESTS if code not in there)
    days = {on for on, panels in coming if panels & TESTS.keys()}
    days |= {on for on, _ in planned if ask and day < on <= day + week}
    note = next(
        d for d in record.documents if _states_a_pulse(d, course) and d.written.date() == day
    )
    return (
        "ECG (in practice)" in note.text,
        ask,
        min(days, default=None),
    )


def _settled(pulse: int, names: str, last: Answer) -> str:
    """The line of a pulse that is no longer slow, after the answer `last`."""
    if last.stopped:
        gone = _listed(list(last.stopped))
        stays = "it stays" if len(last.stopped) == 1 else "they stay"
        was = "was" if len(last.stopped) == 1 else "were"
        since = f" since {gone} {was} stopped: {stays} off."
        return f"Ventricular rate {pulse}{since}" + (f" Continue {names}." if names else "")
    lower = " on the lower dose" if last.reduced else ""
    return f"Ventricular rate {pulse}{lower}, no longer slow." + (
        f" Continue {names}." if names else ""
    )


def _changed(
    record: PatientRecord, course: Course, day: date, pulse: int, taken: list[MedicationEntry]
) -> Answer:
    """A pulse that stays slow on the medicines `taken`. One of them changes, the one the course or
    its hospital started before the patient's own: it stops at its starting dose, and a higher dose
    is reduced by one step. In heart failure the GP calls the cardiologist about a beta blocker, and
    one that was started for the rate is reduced too, where it can be."""
    ours = {(m.drug, m.started) for m in course.started}
    first = min(taken, key=lambda m: ((m.drug, m.started) not in ours, m.drug))
    failing = _failing(record, [first], day)
    starting = (first.drug, first.started) in ours and not failing
    lower = None if starting else _lower(first, day, course.cfg["slow"]["halved"])
    if lower is None:
        does = f"stop {first.drug}."
    else:
        to = " ".join(x for x in (lower.strength, lower.directions) if x)
        does = f"{first.drug} reduced to {to}."
    if failing:
        line = f"Ventricular rate still slow ({pulse}). {CALLED}{does}"
    else:
        line = f"Ventricular rate still slow ({pulse}): {does}"
    left = [m for m in taken if m is not first]
    part = 1.0 if lower is None and not left else 0.5
    return Answer(
        day,
        f"{line} {AGAIN}",
        stopped=() if lower else (first.drug,),
        reduced=lower,
        rise=_rise(record, course, [first], day, part),
        looks_again=True,
    )


def _failing(record: PatientRecord, medicines: list[MedicationEntry], day: date) -> bool:
    """Whether one of `medicines` is a beta blocker that treats heart failure too."""
    beta = any(m.drug_class == "beta_blocker" for m in medicines)
    return beta and "heart_failure" in _active(record, day)


def _lower(m: MedicationEntry, day: date, halved: list[str]) -> MedicationEntry | None:
    """The medicine from `day` on at the next lower strength, or at the lowest as half a tablet
    where its tablets are `halved`; None where it has no lower dose."""
    options = {strength_of(o["form"], m.drug) for o in _strengths().get(m.drug, [])}
    below = [s for s in options if s and m.strength and _amount(s) < _amount(m.strength)]
    new = replace(m, started=day, stopped=None, reason_stopped=None, check_after=None)
    if below:
        return at_strength(new, max(below, key=_amount), m.directions)
    if m.drug in halved and m.strength and m.directions and not m.directions.startswith("half"):
        return at_strength(new, m.strength, f"half a tablet {m.directions}")
    return None


def _amount(strength: str) -> float:
    return float(strength.split()[0])


def _rise(
    record: PatientRecord, course: Course, changed: list[MedicationEntry], day: date, part: float
) -> float:
    """How much faster the later pulses are for this `part` of the medicines for the rate taken
    away: of what they took off (`pulse_fall`) and earlier answers have not given back. What
    `fibrillation.pulse` gives back by itself, once none is taken, is not in it. 0 where the
    medicines `changed` had not lowered the rate that the pulse goes by: that of the ECG, or on
    leaving the hospital, which has one in it that a stay for heart failure started."""
    if not changed or record.irregular_from is None:
        return 0.0
    found, _, begun, later, raised = record.irregular_from
    fall, falling = course.cfg["pulse_fall"], slowed(record, day)
    in_it = begun is not None and later < course.cfg["rate_treated_from"]
    hospital = course.onset.hospital
    left = hospital.left if hospital and hospital.left else found - timedelta(days=1)
    ours = {(m.drug, m.started) for m in course.started}
    others = [m for m in changed if (m.drug, m.started) not in ours]
    if not (falling or in_it or any(m.started <= left for m in others)):
        return 0.0
    remains = fall - sum(rise for _, rise in raised)
    return float(part * remains) if part < 1 else float(remains - (fall if falling else 0))


def _followed(
    seed: int, record: PatientRecord, course: Course, answer: Answer, end: date
) -> Answer:
    """`answer` with the day the pulse is taken again and that of the tests, each None from `end`
    on. A visit that is due anyway within that time serves for the pulse, but not for tests."""
    cfg, day = course.cfg["slow"], answer.day
    rng = stream(seed, "fibrillation slow pulse", record.person.id, day)
    wait, until = span(rng.random(), cfg["again_days"]), rng.random()
    collected = answer.tests
    if collected is None and answer.panels:
        collected = free_day(record, day + span(until, course.cfg["collected_days"]))
    latest = day + timedelta(days=cfg["again_days"][1])
    notes = {on for on, _ in _pulses(record, course)}
    again = None
    if collected or not any(day < on <= latest for on in notes):
        taken = notes | {e.collected.date() for e in record.episodes}
        again = free_day(record, day + wait)
        while again in taken or (collected and again <= collected + timedelta(days=2)):
            again = free_day(record, again + timedelta(days=1))
    return replace(
        answer,
        tests=collected if collected and collected < end else None,
        again=again if again and again < end else None,
    )


def with_answers(
    record: PatientRecord, usual: Baseline, answers: tuple[Answer, ...]
) -> tuple[PatientRecord, Baseline]:
    """`record` and its usual values with these answers: the medicines that stop or are reduced, the
    pulse that rises for it, and the tests and visits that follow. Once one is stopped for a slow
    pulse, the record starts no other for the rate, unless a hospital does."""
    course = usual.fibrillation
    if course is None or not answers:
        return record, usual
    for a in answers:
        gone = (*a.stopped, *((a.reduced.drug,) if a.reduced else ()))
        why = course.cfg["slow"]["reason_reduced" if a.reduced else "reason_stopped"]
        record = replace(
            record,
            medications=tuple(
                replace(m, stopped=a.day, reason_stopped=why)
                if m.drug in gone and m.drug_class in FOR_THE_RATE and m.active_on(a.day)
                else m
                for m in record.medications
            ),
        )
        if a.reduced is not None:
            record = with_started(record, a.reduced, course.cfg)
        if a.stopped:
            record = replace(
                record,
                medications=tuple(
                    m
                    for m in record.medications
                    if m.drug_class not in FOR_THE_RATE
                    or m.started <= a.day
                    or any(m.started == x.discharged for x in record.admissions)
                ),
            )
    assert record.irregular_from is not None
    raised = tuple((a.day, a.rise) for a in answers if a.rise)
    record = replace(record, irregular_from=(*record.irregular_from[:4], raised))
    course = replace(
        course,
        answers=answers,
        collections=(
            *course.collections,
            *((a.tests, a.panels, SLOW) for a in answers if a.tests and a.panels),
        ),
        visits=(*course.visits, *_visits(answers)),
    )
    return record, replace(usual, fibrillation=course)


def _visits(answers: tuple[Answer, ...]) -> list[Visit]:
    """The visits for the pulse alone, each once: a later answer can wait for the same one, or make
    another in its place."""
    days: dict[date, date | None] = {}
    for a in answers:
        if a.again:
            days = {on: tests for on, tests in days.items() if on <= a.day or on == a.again}
            days[a.again] = a.tests or days.get(a.again)
    return [Visit(day, "pulse", (on,) if on else ()) for day, on in sorted(days.items())]


def pulse_note(
    record: PatientRecord, course: Course, visit: Visit, n: int, rng: random.Random, zone: ZoneInfo
) -> Document:
    """The note of a visit for the pulse alone, with the results of the tests where some were asked
    for, and what is outside its interval of those no other visit reads. Its plan about the pulse
    comes with `in_notes`."""
    shown, facts, plan = None, {}, []
    for collected in visit.tests:
        results = _of(record, collected, tuple(TESTS))
        own = tuple(
            p for on, ps, why in course.collections if why == SLOW and on == collected for p in ps
        )
        quoted = [(key, f"{name} {{}}{unit}") for key, name, unit in SHOWN]
        facts = {r.analyte: printed(r) for key, _ in quoted for r in results if r.analyte == key}
        words = ", ".join(text.format(facts[key]) for key, text in quoted if key in facts)
        shown = f"{words} on {_day(collected)}."
        again = "to be repeated with the routine tests"
        ill = kidney_disease(record, collected)
        plan = outside(_of(record, collected, own), ill, f"on {_day(collected)}", again)
    return _note(
        record, n, visit.day, "Atrial fibrillation: pulse check",
        "Attends for a pulse check. No faint, dizziness or chest pain.",
        shown, plan, {"results": facts, **({} if visit.tests else {"visit": "consultation"})},
        rng, zone, key=KEY,
    )  # fmt: skip


def _slow_said(text: str) -> str:
    """`text` with the ventricular rate called slow where it says that it is controlled, or that it
    needs no control."""
    for words in ("rate controlled", NO_RATE_CONTROL):
        text = text.replace(words, "ventricular rate slow")
        text = text.replace(f"{words[0].upper()}{words[1:]}", "Ventricular rate slow")
    return text


def _still_listed(record: PatientRecord, d: Document, answer: Answer) -> Document:
    """The yearly review `d` with the medicines that `answer` stops at it in its list, which is of
    those that go on."""
    if "medications" not in d.facts or not answer.stopped:
        return d
    gone = [
        f"{m.line} (stopped today)"
        for m in record.medications
        if m.drug in answer.stopped and m.stopped == answer.day
    ]
    listed = [*d.facts["medications"], *gone]
    head, rest = d.text.split("\nMedications:\n", 1)
    _, after = rest.split("\nAllergies", 1)
    head = head.replace("No regular medicines.", "Taking medicines as prescribed.")
    lines = "\n".join(f" - {line}" for line in listed)
    text = f"{head}\nMedications:\n{lines}\nAllergies{after}"
    return replace(d, text=text, facts={**d.facts, "medications": listed})


def in_notes(
    record: PatientRecord, documents: tuple[Document, ...], course: Course
) -> tuple[Document, ...]:
    """`documents` with each answer as the last line of the plan of the note it is about, the first
    of its day that states a pulse. A rate that is slow is not called controlled there, nor in need
    of no control; the note of the diagnosis says why no medicine for it starts."""
    left = {a.day: a for a in course.answers}
    out = []
    for d in documents:
        answer = left.pop(d.written.date(), None) if _states_a_pulse(d, course) else None
        if answer is not None:
            d = _still_listed(record, d, answer)
            text, plan = d.text, list(d.facts["plan"])
            if d.facts["pulse"] < course.cfg["slow"]["below"] and answer.day != course.diagnosed:
                text, plan = _slow_said(text), [_slow_said(line) for line in plan]
            plan.append(answer.line)
            d = replace(d, text=f"{text}\n - {answer.line}", facts={**d.facts, "plan": plan})
        out.append(d)
    assert not left, f"{record.person.id}: no note has the answers of {sorted(left)}"
    return tuple(out)
