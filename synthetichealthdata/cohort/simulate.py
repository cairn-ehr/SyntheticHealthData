"""Draw a synthetic general-practice cohort: people, conditions, medicines and their tests.

Deterministic: the same seed always gives the same cohort, and each patient is drawn from a
stream of its own, so changing the size of a cohort never changes the patients already in it.

`draw_patient` puts an adult's record together, in an order that matters (a later step never
changes the draws of an earlier one). The steps themselves are in modules of their own:

- `spec`: the cohort's specification, parameters and random streams;
- `prevalence`: which chronic conditions;
- `people`: the person, their practice and household;
- `medicines`: what they take, at what strength, with which codes;
- `admissions`: a hospital admission and its medicine changes;
- `record_past`: the past of the record: earlier medicines, admissions, registrations,
  doses, allergies and the adrenaline device;
- `monitoring`: pathology collections and their results;
- `adult_onset`: type 2 diabetes found during the history, and `onset_notes`, its notes;
- `kidney_onset`: chronic kidney disease found during it, and `kidney_notes`, its documents;
- `albuminuria_level`: who has a urine albumin every year and how high it usually is, and
  `kidney_albuminuria`, the kidney disease it shows during the history;
- `glomerular`: who gets IgA nephropathy during it, `glomerular_course`, what it
  brings, and `glomerular_notes`, its documents;
- `fibrillation_course`: atrial fibrillation that the GP or a hospital finds during it, and
  `fibrillation_documents`, its documents;
- `one_consultation`: the yearly review and a course's note of the same day as one;
- `apsgn_adult`: an adult of a remote community who had a kidney disease as a child;
- `kidney_cause`: stage 5 on record once those results confirm it, and a named cause;
- `advice`: a medicine started on a specialist's letter;
- `risk_factors`: whether they smoke, given all that, and what the practice recorded of it.

Children are drawn in `children`.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from zoneinfo import ZoneInfo

from synthetichealthdata.cohort import (
    adult_onset,
    advice,
    albuminuria_level,
    apsgn_adult,
    childdata,
    fibrillation,
    fibrillation_course,
    fibrillation_slow,
    fibrillation_summaries,
    glomerular_course,
    kidney_albuminuria,
    kidney_cause,
    kidney_diagnosis,
    kidney_onset,
    remote,
    risk_factors,
)
from synthetichealthdata.cohort import identifiers as ids
from synthetichealthdata.cohort.advice import _started_on_metformin
from synthetichealthdata.cohort.children import draw_child, with_households
from synthetichealthdata.cohort.documents import documents_for
from synthetichealthdata.cohort.extras import draw_extras
from synthetichealthdata.cohort.fibrillation_documents import fibrillation_documents
from synthetichealthdata.cohort.glomerular_notes import cultures, glomerular_documents
from synthetichealthdata.cohort.identity import registrations
from synthetichealthdata.cohort.kidney_notes import kidney_documents
from synthetichealthdata.cohort.medicines import _medicines
from synthetichealthdata.cohort.model import (
    ConditionEntry,
    Episode,
    PatientRecord,
)
from synthetichealthdata.cohort.monitoring import _episodes
from synthetichealthdata.cohort.one_consultation import one_consultation
from synthetichealthdata.cohort.onset_notes import beside_the_notes, onset_notes
from synthetichealthdata.cohort.people import _draw_self, _enrol, _person, _relative
from synthetichealthdata.cohort.physiology import Baseline, draw_baseline, draw_chemistry
from synthetichealthdata.cohort.prevalence import prevalence
from synthetichealthdata.cohort.record_past import with_past
from synthetichealthdata.cohort.reports import further_reports
from synthetichealthdata.cohort.sending import addressed, sent_under
from synthetichealthdata.cohort.spec import (
    STREET_KINDS,
    STREETS,
    ZONES,
    CohortSpec,
    _band,
    is_child,
    name_pool,
    parameters,
    stream,
)
from synthetichealthdata.cohort.visits import untreated_pressure, visits


def draw_patient(spec: CohortSpec, index: int) -> tuple[PatientRecord, Baseline]:
    history_start = spec.as_of - timedelta(days=round(spec.history_years * 365.25))
    related = _relative(spec, index)
    rng, age, sex, has, stage = _draw_self(spec, index, related[2:] if related else None)
    practice, gp, laboratory, home = _enrol(spec, index, index - 1 if related else None)
    person = _person(
        spec, index, rng, sex, age, home, history_start, related[:2] if related else None
    )
    # Everything after a death is left out: the record ends on that day.
    end = person.death_date or spec.as_of
    cfg = parameters()["conditions"]
    own = remote.rates(spec, index - 1 if related else index) or {}
    found_cfg = parameters()["onset"]["type_2_diabetes"] | own.get("onset", {}).get(
        "type_2_diabetes", {}
    )
    found: adult_onset.Onset | None = None
    begun: fibrillation.Onset | None = None  # atrial fibrillation found in the history
    crosses: date | None = None  # the day the eGFR of a patient at stage 3a crosses 60
    onsets: dict[str, date] = {}
    for concept, present in has.items():
        if not present:
            continue
        # Most conditions predate the history. Their tests, physiology and documents run
        # from the history's first day, so an onset inside the history would leave
        # collections ("diabetes review") and letters dated before the diagnosis they are
        # about. Those in `may_begin_in_history` have no such tests: the same draw is spread
        # over the whole of the patient's adult years, up to 25, so some begin during the
        # history. One that would begin after the patient died begins before the history.
        longest = min(25.0, max(1.0, age - 18))
        room = max(1.0, longest - spec.history_years)
        drawn = rng.uniform(0.1, room)
        years_before = spec.history_years + drawn
        place = (drawn - 0.1) / (room - 0.1) if room > 0.1 else 1.0
        if concept == kidney_diagnosis.CONCEPT and stage == "G3a":
            crosses = kidney_onset.day_drawn(
                place, age, sex, history_start, end, prevalence(concept, sex, age, own), own
            )
        if concept == adult_onset.CONCEPT:
            # A few are diagnosed during the history, at the published rate: the same draw
            # says whether and when. The course puts the condition on record (adult_onset).
            days = (end - history_start).days
            has_it = prevalence(concept, sex, age, own)
            likely = adult_onset.chance(age, sex, days / 365.25, has_it, found_cfg)
            if place < likely:
                due = history_start + timedelta(days=int(place / likely * days))
                found = adult_onset.draw(stream(spec.seed, "diabetes onset", index), due, found_cfg)
                continue
        if concept == fibrillation.CONCEPT:
            # When it began comes from yearly rates (onset_age), by the same draw.
            # The later of the real date of birth and the recorded one: 18 by both.
            born = max(person.born, person.birth_date)
            begun, years_before = fibrillation_course.begins(
                spec, index, age, sex, place, years_before, end, born, practice.locality.city
            )
            if begun is not None:
                continue
        if concept in parameters()["may_begin_in_history"]:
            anywhere = 0.1 + (drawn - 0.1) / (room - 0.1) * (longest - 0.1)
            if spec.as_of - timedelta(days=round(anywhere * 365.25)) < end - timedelta(days=60):
                years_before = anywhere
        onsets[concept] = spec.as_of - timedelta(days=round(years_before * 365.25))
    # Kidney disease, then kidney failure, then dialysis: never the other way round.
    if "esrf" in onsets:
        onsets["esrf"] = max(onsets["ckd"], onsets["esrf"])
    if "haemodialysis" in onsets:
        onsets["haemodialysis"] = max(onsets["esrf"], onsets["haemodialysis"])
    # Kidney disease that crosses 60 in the history is put on record by its course
    # (kidney_onset).
    if crosses:
        del onsets[kidney_diagnosis.CONCEPT]
    conditions = [
        ConditionEntry(concept, cfg[concept]["label"], cfg[concept].get("icd11_entity"), onset)
        for concept, onset in onsets.items()
    ]
    baseline = draw_baseline(rng, sex, age, stage, has.get("type_2_diabetes", False))
    if crosses:
        baseline = kidney_onset.crossing(baseline, history_start, crosses)
    chemistry = draw_chemistry(
        stream(spec.seed, "chemistry", index),
        sex,
        age,
        stage,
        has.get("type_2_diabetes", False),
        has.get("dyslipidaemia", False),
        diabetic_hba1c=(
            parameters()["hba1c"]["untreated_mean"],
            parameters()["hba1c"]["untreated_sd"],
        ),
        diabetic_range=(
            parameters()["hba1c"]["untreated_range"][0],
            parameters()["hba1c"]["untreated_range"][1],
        ),
        diabetic_triglyceride_factor=parameters()["diabetes"]["triglyceride_factor"],
        diabetic_hdl_shift=parameters()["diabetes"]["hdl_shift"],
        diabetic_uacr_factor=parameters()["diabetes"]["uacr_factor"],
        diabetic_cholesterol_shift=parameters()["diabetes"]["cholesterol_shift"],
    )
    extras = draw_extras(stream(spec.seed, "extras", index), sex, age)
    baseline = replace(baseline, chemistry=chemistry, extras=extras)
    # The kind of heart failure and the usual blood pressure, each from a stream of its own.
    heart = stream(spec.seed, "heart", index)
    failing = cfg["heart_failure"]
    reduced = bool(has.get("heart_failure")) and heart.random() < failing["reduced_share"]
    lvef = heart.randint(*failing["lvef_reduced" if reduced else "lvef_preserved"])
    egfr_now = baseline.egfr - baseline.egfr_decline * spec.history_years
    # The kind of a condition that narrows its treatment.
    kinds: frozenset[str] = frozenset(
        {"heart_failure_reduced" if reduced else "heart_failure_preserved"}
        if has.get("heart_failure")
        else ()
    )
    # What is taken from the start: nothing for a condition that is yet to be found.
    unfound = {
        adult_onset.CONCEPT: found is not None,
        kidney_diagnosis.CONCEPT: crosses is not None,
        fibrillation.CONCEPT: begun is not None,
    }
    treated = {c: present and not unfound.get(c, False) for c, present in has.items()}
    medications = _medicines(
        rng,
        treated,
        onsets,
        end,
        history_start,
        egfr_now,
        chemistry.hba1c if treated.get("type_2_diabetes") else None,
        kinds,
        own.get("treatment"),
    )
    known = stream(spec.seed, "identity", index, "registrations")
    former = practice.catchment[known.randrange(len(practice.catchment))]
    former_street = f"{known.randint(1, 240)} {known.choice(STREETS)} {known.choice(STREET_KINDS)}"
    old_home = (former_street, former.suburb, former.state, former.postcode)
    record = PatientRecord(
        person=person,
        gp=gp,
        laboratory=laboratory,
        untreated_bp=untreated_pressure(
            stream(spec.seed, "pressure", index),
            bool(has.get("hypertension")),
            parameters()["blood_pressure"],
        ),
        heart_failure_reduced=reduced if has.get("heart_failure") else None,
        lvef=lvef if has.get("heart_failure") else None,
        registrations=registrations(
            known,
            person,
            _band(age),
            practice.name,
            laboratory,
            ids.luhn_number(known, 8),
            f"{person.id}D",
            spec.identity_noise,
            parameters()["identity"],
            name_pool()[2],
            old_home,
            history_start,
            end,
        ),
        conditions=tuple(sorted(conditions, key=lambda c: (c.onset, c.concept))),
        medications=medications,
        ckd_stage=None if crosses else stage,
    )
    record, begun = with_past(
        spec, index, record, baseline, age, old_home, history_start, end, begun
    )
    # An admission for the atrial fibrillation itself: its summary is the course's.
    by = begun.hospital if begun is not None else None
    stay = by.arrived if by is not None and by.route == "admission" else None
    # Who smokes, and a medicine some take to stop: before the documents, which list it.
    smokes = risk_factors.smoking(
        stream(spec.seed, "risk factors", index), age, sex, has, own or None
    )

    def quitting(record: PatientRecord) -> PatientRecord:
        again = stream(spec.seed, "quitting", person.id)  # the same draws at every call
        return risk_factors.with_course(
            again, record, smokes, own or None, egfr_now, history_start, end
        )

    record = quitting(record)
    # Who has a urine albumin/creatinine ratio every year, how high it usually is, and the
    # course that follows it (issue 134): from a stream of its own.
    ratio = stream(spec.seed, "albuminuria", person.id)
    diabetic = bool(has.get(adult_onset.CONCEPT))
    community = own.get("albuminuria")
    yearly, baseline = albuminuria_level.usual(
        ratio, record, baseline, age, diabetic, stage, history_start, community
    )
    if own:  # an Aboriginal or Torres Strait Islander adult of a remote community (issue 120)
        childhood = stream(spec.seed, "childhood apsgn", person.id)
        record, baseline = apsgn_adult.with_history(
            childhood, record, baseline, age, childdata.apsgn()
        )
    record, baseline = kidney_albuminuria.followed(
        ratio, record, baseline, yearly, diabetic, history_start, community
    )
    play = kidney_onset.played
    # A glomerular disease that shows during the history (issue 120, part D).
    if found is None and begun is None:
        high = prevalence("hypertension", sex, age, own)
        record, baseline = glomerular_course.drawn(
            spec, record, baseline, age, high, history_start, end
        )
        if baseline.glomerular is not None:
            play = glomerular_course.played
            egfr_now = baseline.egfr - baseline.egfr_decline * spec.history_years
    zone = ZoneInfo(ZONES.get(person.state, "Australia/Sydney"))

    def with_diabetes(
        record: PatientRecord,
        alone: kidney_diagnosis.Course | None,
        kidney: kidney_diagnosis.Course | None,
        baseline: Baseline,
    ) -> tuple[PatientRecord, Baseline]:
        """The record and usual values of a patient whose diabetes is found in the history.
        `kidney`: the course of kidney disease found in it too, whose tests and changes to
        the record the course of diabetes reads; `alone`: that course as it would be were
        the diabetes not found. `baseline`: the usual values, with the course of atrial
        fibrillation found in it, if any."""
        if found is None:
            return record, baseline

        def measured(r: PatientRecord, c: adult_onset.Course) -> tuple[Episode, ...]:
            # The day the diabetes is found on is chosen beside `alone`: nothing that follows
            # from finding it can then move the routine collection it is found at.
            k = kidney if c.tests else alone
            r = kidney_diagnosis.applied(r, k) if k is not None else r
            usual = replace(baseline, diabetes=c, kidney=k)
            return _episodes(spec.seed, r, usual, history_start, end)

        rare = stream(spec.seed, "diabetes course", person.id)
        row = cfg[adult_onset.CONCEPT]
        uncoded = parameters()["coding"]["uncoded_conditions"][adult_onset.CONCEPT]
        entity = None if rare.random() < uncoded else row["icd11_entity"]
        record, unfolded = adult_onset.unfold(
            found,
            record,
            found_cfg,
            end,
            measured,
            rare,
            ConditionEntry(adult_onset.CONCEPT, row["label"], entity, found.due),
            lambda r, day: _started_on_metformin(
                stream(spec.seed, "metformin", person.id), r, day, egfr_now
            ),
        )
        return record, replace(baseline, diabetes=unfolded)

    def others(
        record: PatientRecord, f: fibrillation.Course | None
    ) -> tuple[PatientRecord, Baseline]:
        """The record and usual values with the courses of diabetes and kidney disease found in
        the history (the diabetes not yet, at first), beside `f`, that of atrial fibrillation."""
        usual = replace(baseline, fibrillation=f)
        return kidney_onset.beside(
            lambda alone, k: with_diabetes(record, alone, k, usual),
            lambda r, u: play(spec.seed, r, u, history_start, end, egfr_now),
            record,
            replace(usual, diabetes=adult_onset.Course(found, found_cfg) if found else None),
        )

    def played(record: PatientRecord, usual: Baseline) -> tuple[PatientRecord, Baseline]:
        """The same with the course of atrial fibrillation, from its start."""
        assert begun is not None
        return fibrillation_course.played(
            spec.seed, begun, record, usual, history_start, end, egfr_now
        )

    def once(
        record: PatientRecord, answers: tuple[fibrillation.Answer, ...]
    ) -> tuple[PatientRecord, Baseline]:
        """The record's tests and documents, from its conditions and medicines, and the usual
        values they were measured from. `answers`: what the GP does about slow pulses."""
        record, usual = fibrillation_course.beside(begun, others, played, record)
        record, usual = fibrillation_slow.with_answers(record, usual, answers)
        diabetes = usual.diabetes
        episodes = _episodes(spec.seed, record, usual, history_start, end)
        if usual.glomerular is not None:
            taken = stream(spec.seed, "glomerular values", person.id, "serology")
            episodes = glomerular_course.with_serology(
                taken, record, usual.glomerular, episodes, end
            )
        # Each collection is sent under the laboratory's registration of the day, if any.
        record = replace(
            record,
            episodes=tuple(
                replace(e, registration=sent_under(record, record.laboratory, e.collected.date()))
                for e in episodes
            ),
        )
        # Stage 5 kidney disease goes on record once these results confirm it, and the named
        # cause of advanced kidney disease with it: before the documents, which state both.
        record = kidney_cause.on_record(record, spec.seed, history_start, end)
        letters_from = date.min
        if diabetes is not None and diabetes.diagnosed:
            letters_from = diabetes.diagnosed + timedelta(days=found_cfg["no_letter_days"])
        asked = kidney_albuminuria.repeated(usual.kidney)
        echoed = usual.fibrillation.echo if usual.fibrillation is not None else None
        for_these = stream(spec.seed, "documents", person.id)
        during = fibrillation_summaries.added(record, usual.fibrillation)
        written = documents_for(
            record, for_these, zone, end, letters_from, asked, echoed, stay, during,
            aside=[a.tests for a in answers if a.tests and "EUC" in a.panels],
        )  # fmt: skip
        if diabetes is not None:
            notes = onset_notes(
                record, diabetes, stream(spec.seed, "diabetes notes", person.id), zone
            )
            lasts = {v.tests[-1] for v in diabetes.visits}
            written = (*beside_the_notes(written, record, lasts), *notes)
        if usual.glomerular is not None:
            for_these = stream(spec.seed, "glomerular notes", person.id)
            written = glomerular_documents(record, usual.glomerular, written, for_these, zone, end)
        elif usual.kidney is not None:
            for_these = stream(spec.seed, "kidney notes", person.id)
            written = kidney_documents(record, usual.kidney, written, for_these, zone, end)
        if usual.fibrillation is not None:
            for_these = stream(spec.seed, "fibrillation notes", person.id)
            written = fibrillation_documents(
                record, usual.fibrillation, written, for_these, zone, end
            )
        written = one_consultation(written)
        if usual.fibrillation is not None:
            written = fibrillation_slow.in_notes(record, written, usual.fibrillation)
        record = replace(record, documents=written)
        # Plain films, CT, histology and urine cultures, from a stream of their own, so that
        # the documents above are what they were without them.
        further = further_reports(
            record,
            stream(spec.seed, "reports", person.id),
            zone,
            history_start,
            end,
            _band(age),
            parameters()["reports"],
        )
        if usual.glomerular is not None:
            for_urine = stream(spec.seed, "glomerular notes", person.id, "cultures")
            further = cultures(usual.glomerular, further, for_urine)
        record = replace(
            record,
            documents=tuple(sorted((*record.documents, *further), key=lambda d: d.written)),
        )
        # Each document is sent under its sender's registration, and the registrations of
        # those who sent nothing are dropped.
        return addressed(record), usual

    def course(record: PatientRecord) -> tuple[PatientRecord, Baseline]:
        """`once`, and again for each slow pulse in the notes that the GP has to answer."""
        answers: tuple[fibrillation.Answer, ...] = ()
        while True:
            drawn, usual = once(record, answers)
            f = usual.fibrillation
            answer = f and fibrillation_slow.next_answer(spec.seed, drawn, f, end)
            if not answer:
                return drawn, usual
            answers = (*answers, answer)

    if crosses:
        # Now that the medicines are known: 60 as measured on those of the day.
        baseline = kidney_onset.crossing(baseline, history_start, crosses, record)
    held = frozenset({c for c, present in has.items() if present} | kinds)
    first, usual = advice.followed(
        stream(spec.seed, "advice", person.id),
        record,
        course,
        lambda r, entry: risk_factors.beside_advised(r, entry, quitting),
        held,
        egfr_now,
        end,
    )
    record = visits(
        stream(spec.seed, "visits", person.id),
        first,
        practice.gps,
        age,
        zone,
        history_start,
        end,
        parameters()["encounters"],
        parameters()["blood_pressure"],
    )
    asked = stream(spec.seed, "risk factors recorded", person.id)
    return risk_factors.recorded(asked, record, smokes, age, own or None), usual


def draw_cohort(spec: CohortSpec) -> list[PatientRecord]:
    drawn = (draw_child(spec, i) if is_child(spec, i) else draw_patient(spec, i)[0]
             for i in range(1, spec.patients + 1))  # fmt: skip
    return with_households(spec, list(drawn))  # a remote community's households (issue 120)
