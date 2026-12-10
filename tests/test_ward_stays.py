"""The ward's stays (cohort/ward_stays.py, data/ward.toml): the rate of admission of each
presentation, the course the ward gives and the hours it takes. The design is
docs/superpowers/specs/2026-12-08-children-admissions-design.md, "The rate" and "The stay".
"""

from __future__ import annotations

import copy
import random
from collections import Counter, defaultdict
from datetime import date, datetime, time, timedelta
from typing import Any
from zoneinfo import ZoneInfo

import pytest

from synthetichealthdata.cohort import childdata
from synthetichealthdata.cohort import children as child_draw
from synthetichealthdata.cohort.ed_visits import (
    _ACU,
    _open_on,
    busy_days,
    childrens_hospital,
    managed_by_illness,
    presentation_rate,
)
from synthetichealthdata.cohort.model import Clinician, PatientRecord, _years_between
from synthetichealthdata.cohort.spec import CohortSpec, parameters, stream
from synthetichealthdata.cohort.ward_stays import (
    WardStay,
    admission_rate,
    draw_course,
    draw_stays,
    stay_hours,
)
from synthetichealthdata.cohort.workdays import is_working_day
from tests.test_acute_tests import children_tested

ED = childdata.ed()
WARD = childdata.ward()
CONDITIONS = childdata.conditions()
PRESENTATIONS = WARD["presentations"]
# The lists of wording a summary draws one of, by one index for all; see the header of ward.toml.
WORDING = ("course", "investigations", "diagnosis", "recommendations", "information")
SEXES = ("male", "female")


def _years_open(p: dict[str, Any]) -> range:
    """The years of age a presentation's span touches: [0, 18) if it has none."""
    if "days" in p:
        low, high = (d / 365.25 for d in p["days"])
    else:
        low, high = (m / 12 for m in p.get("months", [0, 216]))
    return range(int(low), int(-(-high // 1)))


def test_admission_rate_is_the_complement_of_home() -> None:
    """For a presentation of ed.toml the ward admits at the rate the department does not send
    home: the department's rate of going home x (1 - home) / home ("The rate")."""
    shared = [key for key in PRESENTATIONS if key in ED["presentations"]]
    assert len(shared) == 9
    for key in shared:
        home = ED["presentations"][key]["home"]
        for years in _years_open(ED["presentations"][key]):
            for sex in SEXES:
                admitted = admission_rate(key, years, sex, ED, WARD, CONDITIONS)
                went_home = presentation_rate(key, years, sex, ED, CONDITIONS)
                assert admitted * home == pytest.approx(went_home * (1 - home)), (key, years)
                assert admitted > 0 or went_home == 0, (key, years)


def test_the_newborn_is_always_admitted_and_never_sent_home() -> None:
    """Every febrile infant of 28 days or under is admitted (admission notes, section 3): the
    newborn's fever, in two presentations split at RCH's 22 days, is ward.toml's alone, 4c never
    draws it, and it comes only in the first year."""
    spans = {"newborn_fever": [0, 22], "newborn_fever_late": [22, 29]}
    for key, days in spans.items():
        assert key not in ED["presentations"]
        newborn = PRESENTATIONS[key]
        assert newborn["home"] == 0
        assert newborn["days"] == days
        for sex in SEXES:
            assert admission_rate(key, 0, sex, ED, WARD, CONDITIONS) > 0
            for years in range(1, 18):
                assert admission_rate(key, years, sex, ED, WARD, CONDITIONS) == 0
    # The two share FIDO's 0.3 by days of age.
    weights = sum(PRESENTATIONS[key]["weights"]["0-4"] for key in spans)
    assert weights == pytest.approx(0.3)


def test_the_infant_not_settling_comes_only_from_the_review() -> None:
    """Route 4 alone brings the infant whose pneumonia is not settling: it has no rate."""
    assert "pneumonia_not_settling" not in ED["presentations"]
    assert "weights" not in PRESENTATIONS["pneumonia_not_settling"]
    # Amoxicillin to 7 days in all, counting the GP's doses at home ("The stay").
    amoxicillin = PRESENTATIONS["pneumonia_not_settling"]["courses"]["intravenous"]["continues"]
    assert (amoxicillin["total_days"], amoxicillin["counting_home"]) == (7, True)
    for years in (0, 5):
        rate = admission_rate("pneumonia_not_settling", years, "male", ED, WARD, CONDITIONS)
        assert rate == 0


def test_every_course_share_sums_to_one_and_every_wording_list_is_even() -> None:
    """One index is drawn per stay: within a course every list of wording has the same length N
    or length 1 (as ed_summaries.alternatives), and so do the history and the GP's note it is
    read with (ed.toml's, or the presentation's own). An alternative of `recommendations` is a
    list of rows [who acts, what]. "{iv}" is the only placeholder, in every course line of a
    course with `iv` and in no other line."""
    assert len(PRESENTATIONS) == 12
    for key, p in PRESENTATIONS.items():
        courses = p["courses"]
        assert sum(c["share"] for c in courses.values()) == pytest.approx(1), key
        told = ED["presentations"].get(key, p)
        notes = [told["history"], *told.get("gp", {}).values()]
        for name, c in courses.items():
            lists = [c[w] for w in WORDING]
            assert len({len(w) for w in lists + notes} - {1}) <= 1, (key, name)
            for rows in c["recommendations"]:
                assert rows and all(who in ("GP", "Hospital team") for who, _ in rows), key
            lists[WORDING.index("recommendations")] = [
                what for rows in c["recommendations"] for _, what in rows
            ]
            for line in (line for w in lists for line in w):
                assert isinstance(line, str) and line, (key, name)
                assert "{" not in line.replace("{iv}", ""), (key, name, line)
            for line in (line for w in lists[1:] for line in w):
                assert "{iv}" not in line, (key, name, line)
            assert all(("{iv}" in line) == ("iv" in c) for line in c["course"]), (key, name)


def test_every_continued_drug_is_an_acute_medicine() -> None:
    """A medicine the ward sends home joins the medicine list as acute.toml's does, so its drug
    must be one acute.toml writes; an intravenous drug is text only."""
    medicines = childdata.acute()["medicines"]
    regimen = {"drug", "mg_per_kg", "max_mg", "times", "total_days"}
    for key, p in PRESENTATIONS.items():
        for name, c in p["courses"].items():
            if "continues" in c:
                assert set(c["continues"]) - {"young", "counting_home"} == regimen, (key, name)
                assert c["continues"]["drug"] in medicines, (key, name)
                # A dose by weight band can be none: "Finish the course" with none sent home.
                assert "by_weight" not in medicines[c["continues"]["drug"]], (key, name)
                if "young" in c["continues"]:
                    young = c["continues"]["young"]
                    assert set(young) == {"below_months", "mg_per_kg", "max_mg", "times"}
            for drug in c.get("iv", []):
                assert drug["drug"] not in medicines, (key, name)


def test_stay_hours_stay_in_their_rows() -> None:
    rng = random.Random(4)
    for key, p in PRESENTATIONS.items():
        for name, c in p["courses"].items():
            rows = c["stay_hours"]
            assert sum(share for _, _, share in rows) == pytest.approx(1), (key, name)
            assert all(0 < low < high for low, high, _ in rows), (key, name)
            low, high = min(r[0] for r in rows), max(r[1] for r in rows)
            for _ in range(200):
                assert low <= stay_hours(rng, c) <= high, (key, name)


def test_draw_course_draws_by_share() -> None:
    rng = random.Random(7)
    p = PRESENTATIONS["infant_fever"]
    drawn = Counter(draw_course(rng, p) for _ in range(4000))
    assert set(drawn) == set(p["courses"])
    for name, c in p["courses"].items():
        assert drawn[name] / 4000 == pytest.approx(c["share"], abs=0.03), name


# Drawing the stays: routes 1 and 2, and the newborn ("Routes and days" in the design).

SPEC = CohortSpec(seed=13, patients=1500)
ZONE = ZoneInfo("Australia/Sydney")
START = SPEC.as_of - timedelta(days=round(SPEC.history_years * 365.25))
USUAL_GP = parameters()["encounters"]["usual_gp"]
ACUTE = childdata.acute()


@pytest.fixture(scope="module")
def drawn() -> list[tuple[PatientRecord, tuple[WardStay, ...]]]:
    """Every child of the cohort with the stays drawn for them over the history. The records
    are those after the department (`ed_record`), so that 4c's visits are in them, and before
    the ward (left out); a practice's GPs are the doctors seen at it, as tests/test_ed_routes.py
    draws them."""
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(child_draw, "ward_record", lambda _rng, r, *_: r)
        cohort = children_tested(SPEC)
    gps: dict[str, set[Clinician]] = defaultdict(set)
    for r in cohort:
        gps[r.gp.practice].add(r.gp)
        gps[r.gp.practice].update(e.clinician for e in r.encounters if e.clinician.role == "doctor")
    children = [r for r in cohort if _years_between(r.person.birth_date, SPEC.as_of) < 18]
    return [(r, _draw(r, tuple(sorted(gps[r.gp.practice], key=repr)))) for r in children]


def _start(r: PatientRecord) -> date:
    return max(START, r.person.birth_date)


def _childrens(r: PatientRecord) -> bool:
    return childrens_hospital(stream(SPEC.seed, "test", r.person.id, "ed"), ED)


def _draw(
    r: PatientRecord,
    gps: tuple[Clinician, ...],
    as_of: date = SPEC.as_of,
    ed: dict[str, Any] = ED,
    ward: dict[str, Any] = WARD,
) -> tuple[WardStay, ...]:
    rng = stream(SPEC.seed, "test", r.person.id, "ward")
    return draw_stays(
        rng, r, gps, ZONE, _start(r), as_of, _childrens(r), ed, ward, CONDITIONS, USUAL_GP, ACUTE
    )


def _days(first: datetime, last: datetime) -> set[date]:
    """The calendar days from `first` to `last`, both in."""
    return {first.date() + timedelta(days=k) for k in range((last.date() - first.date()).days + 1)}


def _department_days(r: PatientRecord) -> set[date]:
    """The days of 4c's department visits, arrival to departure."""
    out: set[date] = set()
    for d in r.documents:
        if "emergency" in d.facts:
            e = d.facts["emergency"]
            out |= _days(
                datetime.fromisoformat(e["arrived"]), datetime.fromisoformat(e["departed"])
            )
    return out


def test_no_stay_crosses_an_encounter_a_department_visit_or_another_stay(drawn) -> None:  # type: ignore[no-untyped-def]
    """Checked on the stays drawn, and again with every presentation twenty times as common, so
    that stays fall on the GP's and the department's days and on each other's often enough for
    the drop to be seen. A stay on the GP's advice (route 3) lies inside its own illness's
    managed days, not another's; route 4, from the review's own visit, is checked in
    tests/test_ward_routes.py."""
    ed, ward = copy.deepcopy(ED), copy.deepcopy(WARD)
    for p in [*ed["presentations"].values(), *ward["presentations"].values()]:
        p["weights"] = {band: 20 * w for band, w in p.get("weights", {}).items()}
    seen = 0
    for r, stays in drawn:
        encounters, managed = busy_days(r, ED["visit"]["managed_days"])
        closed = encounters | managed | _department_days(r)
        by_illness = managed_by_illness(r, ED["visit"]["managed_days"])
        for drawn_stays in (stays, _draw(r, (r.gp,), ed=ed, ward=ward)):
            taken: set[date] = set()
            for s in drawn_stays:
                days = _days(s.arrived, s.discharged)
                if s.route == "advised":
                    own = _ACU.search(s.follows or "")
                    assert own is not None
                    others = (d for n, d in by_illness.items() if n != own[1])
                    advised = encounters | _department_days(r) | set().union(*others)
                    assert not days & advised, (r.person.id, s)
                elif s.route != "review":
                    assert not days & closed, (r.person.id, s)
                assert not days & taken, (r.person.id, s)
                taken |= days
                seen += 1
            assert list(drawn_stays) == sorted(drawn_stays, key=lambda s: s.arrived)
    assert seen > 200


def _told_by(s: WardStay, end: datetime) -> bool:
    """Whether the record at `end` (midnight of the as-of date) can tell of the stay: discharged
    before it, or sent by the GP before it and still in hospital (#96; what the record then
    holds is tests/test_referrals_in_progress.py's)."""
    sent = s.route == "referred" and s.gp_seen is not None and s.gp_seen < end
    return s.discharged < end or sent


def test_no_stay_is_discharged_on_or_after_as_of_but_a_referral_s(drawn) -> None:  # type: ignore[no-untyped-def]
    end = datetime.combine(SPEC.as_of, time(), ZONE)
    for r, stays in drawn:
        assert all(_start(r) <= s.arrived.date() and _told_by(s, end) for s in stays)


def test_a_stay_follows_its_course(drawn) -> None:  # type: ignore[no-untyped-def]
    """The hours from arrival to discharge lie in the course's rows, on 5 minutes, day or night
    (test_ward_rulings.py). The child reaches the ward `ward_after_hours` after arriving, and is
    discharged from the hospital the department named."""
    for r, stays in drawn:
        names = (WARD["ward"]["childrens"], WARD["ward"]["general"])
        for s in stays:
            p = PRESENTATIONS[s.presentation]
            told = ED["presentations"].get(s.presentation, p)
            rows = p["courses"][s.course]["stay_hours"]
            low, high = min(row[0] for row in rows), max(row[1] for row in rows)
            hours = (s.discharged - s.arrived) / timedelta(hours=1)
            assert low - 1 / 24 <= hours <= high + 1 / 24, (s.presentation, s.course, hours)
            assert s.arrived.minute % 5 == 0 and s.discharged.minute % 5 == 0
            ward_hours = (s.admitted - s.arrived) / timedelta(hours=1)
            a, b = WARD["ward"]["ward_after_hours"]
            assert a - 1 / 24 <= ward_hours <= b + 1 / 24
            assert s.admitted < s.discharged
            assert s.triage in {c for c, _ in told["triage"]}
            assert s.hospital == names[not _childrens(r)].format(state=r.person.state)
            assert (s.follows is None) == (s.route in ("direct", "referred"))
            assert (s.presentation == "pneumonia_not_settling") == (s.route == "review")
            if s.route in ("direct", "referred"):  # in the presentation's age span and condition
                assert _open_on(told, r, s.arrived.date()), (s.presentation, s.arrived)


def test_a_referral_is_on_a_working_day_and_arrives_after_the_gp(drawn) -> None:  # type: ignore[no-untyped-def]
    """Drawn again with every presentation referred, so that the cohort's few stays bring
    enough referrals to check; a direct stay names no GP. Routes 3 and 4 are not referrals."""
    ed, ward = copy.deepcopy(ED), copy.deepcopy(WARD)
    for p in [*ed["presentations"].values(), *ward["presentations"].values()]:
        p["referred"] = 1
    direct = [s for _, stays in drawn for s in stays if s.route == "direct"]
    assert direct and all(s.gp is None and s.gp_seen is None for s in direct)
    referred = 0
    for r, _ in drawn:
        for s in _draw(r, (r.gp,), ed=ed, ward=ward):
            if s.route in ("advised", "review"):
                continue
            assert s.route == "referred" and s.gp == r.gp and s.gp_seen is not None
            assert s.gp_seen.date() == s.arrived.date() and is_working_day(s.gp_seen.date())
            assert time(8) <= s.gp_seen.time() <= time(17, 45) and s.gp_seen.minute % 15 == 0
            low, high = ED["visit"]["after_gp_hours"]
            hours = (s.arrived - s.gp_seen) / timedelta(hours=1)
            assert low - 1 / 24 <= hours <= high + 1 / 24
            referred += 1
    assert referred > 10


def test_a_referral_names_the_childs_gp_at_usual_gp_else_another_of_the_practice(drawn) -> None:  # type: ignore[no-untyped-def]
    """#86: the GP who sends a child in is one of the practice's GPs, the child's own at the
    rate of `usual_gp`, within 4 standard errors of a binomial share. Drawn again with every
    presentation referred and twenty times as common, with each practice's GPs as the fixture
    gathers them, so that enough referrals have another GP to choose."""
    ed, ward = copy.deepcopy(ED), copy.deepcopy(WARD)
    for p in [*ed["presentations"].values(), *ward["presentations"].values()]:
        p["referred"] = 1
        p["weights"] = {band: 20 * w for band, w in p.get("weights", {}).items()}
    gps: dict[str, set[Clinician]] = defaultdict(set)
    for r, _ in drawn:
        gps[r.gp.practice].add(r.gp)
        gps[r.gp.practice].update(e.clinician for e in r.encounters if e.clinician.role == "doctor")
    n = own = 0
    for r, _ in drawn:
        practice = tuple(sorted(gps[r.gp.practice], key=repr))
        if len(practice) < 2:
            continue
        for s in _draw(r, practice, ed=ed, ward=ward):
            if s.route != "referred":
                continue
            assert s.gp in practice, (r.person.id, s.gp)
            n += 1
            own += s.gp == r.gp
    assert n > 100
    assert own / n == pytest.approx(USUAL_GP, abs=4 * (USUAL_GP * (1 - USUAL_GP) / n) ** 0.5)


def test_a_newborn_stay_is_inside_its_days_and_the_history(drawn) -> None:  # type: ignore[no-untyped-def]
    """Drawn again with the newborn's fevers a hundred times as common, so that the cohort's
    few newborns bring enough of them to check."""
    ward = copy.deepcopy(WARD)
    keys = ("newborn_fever", "newborn_fever_late")
    for key in keys:
        p = ward["presentations"][key]
        p["weights"] = {band: 100 * w for band, w in p["weights"].items()}
    counts: Counter[str] = Counter()
    for r, _ in drawn:
        for s in _draw(r, (r.gp,), ward=ward):
            if s.presentation not in keys:
                continue
            age = (s.arrived.date() - r.person.birth_date).days
            low, high = PRESENTATIONS[s.presentation]["days"]
            assert low <= age < high, (s.presentation, age)
            assert _start(r) <= s.arrived.date()
            assert _told_by(s, datetime.combine(SPEC.as_of, time(), ZONE))
            counts[s.presentation] += 1
    assert all(counts[key] > 2 for key in keys), counts


def test_moving_as_of_only_drops_later_stays(drawn) -> None:  # type: ignore[no-untyped-def]
    """Every draw is made whatever the as-of date: an earlier one keeps a prefix of the same
    stays, whole, and leaves the stream where the later one does."""
    checked = 0
    for r, _ in drawn:
        full = _draw(r, (r.gp,))
        if not full:
            continue
        checked += 1
        as_of = full[0].discharged.date() + timedelta(days=1)
        a = stream(SPEC.seed, "test", r.person.id, "ward")
        b = stream(SPEC.seed, "test", r.person.id, "ward")
        args = (_start(r), as_of, _childrens(r), ED, WARD, CONDITIONS, USUAL_GP, ACUTE)
        cut = draw_stays(a, r, (r.gp,), ZONE, *args)
        again = draw_stays(b, r, (r.gp,), ZONE, *args[:1], SPEC.as_of, *args[2:])
        assert again == full
        assert cut == full[: len(cut)] and cut
        assert all(_told_by(s, datetime.combine(as_of, time(), ZONE)) for s in cut)
        assert a.getstate() == b.getstate()
    assert checked > 10


def test_routes_3_and_4_draw_on_streams_of_their_own(drawn, monkeypatch) -> None:  # type: ignore[no-untyped-def]
    """Routes 3 and 4 take a set of draws per note of the record, so how many they take moves
    with the as-of date: they draw on streams of their own, and leave the child's stream (which
    the summaries draw on next) where it would be had they drawn nothing."""
    import synthetichealthdata.cohort.ward_stays as ward_stays

    r, _ = drawn[0]
    args = (_start(r), SPEC.as_of, _childrens(r), ED, WARD, CONDITIONS, USUAL_GP, ACUTE)
    a = stream(SPEC.seed, "test", r.person.id, "ward")
    draw_stays(a, r, (r.gp,), ZONE, *args)

    def greedy(rng: random.Random, *_: Any) -> list[WardStay]:
        rng.random()
        return []

    monkeypatch.setattr(ward_stays, "advised_stays", greedy)
    monkeypatch.setattr(ward_stays, "review_stays", greedy)
    b = stream(SPEC.seed, "test", r.person.id, "ward")
    draw_stays(b, r, (r.gp,), ZONE, *args)
    assert a.getstate() == b.getstate()


def test_no_history_no_stays(drawn) -> None:  # type: ignore[no-untyped-def]
    r, _ = drawn[0]
    assert _draw(r, (r.gp,), as_of=_start(r)) == ()
