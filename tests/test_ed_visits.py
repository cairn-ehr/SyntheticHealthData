"""The emergency department's visits (cohort/ed_visits.py, data/ed.toml): the rate of each
presentation for a child of an age and sex, and the toml every later step reads. The design is
docs/superpowers/specs/2026-12-08-emergency-department-summaries-design.md, "The rate" and
"Presentations".
"""

from __future__ import annotations

import copy
import re
from collections import defaultdict
from datetime import date, datetime, time, timedelta
from math import sqrt
from string import ascii_uppercase
from typing import Any
from zoneinfo import ZoneInfo

import pytest

from synthetichealthdata.cohort import childdata
from synthetichealthdata.cohort.acute import BANDS, MONTH_DAYS
from synthetichealthdata.cohort.ed_summaries import alternatives, wording
from synthetichealthdata.cohort.ed_visits import (
    EdVisit,
    band_rate,
    busy_days,
    draw_ed_visits,
    given_mg,
    open_share,
    presentation_rate,
)
from synthetichealthdata.cohort.model import Clinician, PatientRecord, _years_between
from synthetichealthdata.cohort.spec import CohortSpec, parameters, stream
from synthetichealthdata.cohort.workdays import is_working_day
from tests.test_acute_tests import children_tested

CFG = childdata.ed()
CONDITIONS = childdata.conditions()
ACUTE = childdata.acute()
PRESENTATIONS = CFG["presentations"]
REQUIRED = {
    "label", "kind", "weights", "home", "referred", "triage", "stay_hours", "febrile",
    "history", "findings", "investigations", "department", "diagnosis", "advice", "follow_up",
    "gp",
}  # fmt: skip
OPTIONAL = {"months", "days", "condition", "given", "continues", "department_young"}
GP = {"history", "findings", "reason"}
# A `given` dose is by weight (mg_per_kg, at most max_mg) or by band (by_weight); either may
# have `from_years`, as may a `continues` regimen.
GIVEN = ({"drug", "mg_per_kg", "max_mg"}, {"drug", "by_weight"})
REGIMEN = {"share", "mg_per_kg", "max_mg", "times", "days"}
VISIT = {
    "arrival", "after_gp_hours", "childrens_hospital", "childrens", "general",
    "after_advice", "managed_days",
}  # fmt: skip
# The lists of wording a summary draws one of; see the header of ed.toml.
# With adults, so that a practice has several GPs (as tests/test_child_letters.py draws it).
SPEC = CohortSpec(seed=13, patients=1500)
ZONE = ZoneInfo("Australia/Sydney")
START = SPEC.as_of - timedelta(days=round(SPEC.history_years * 365.25))
USUAL_GP = parameters()["encounters"]["usual_gp"]
MANAGED = CFG["visit"]["managed_days"]
WORDING = (
    "history", "findings", "investigations", "department", "diagnosis", "advice", "follow_up",
)  # fmt: skip


def test_band_rate_matches_aihw() -> None:
    assert band_rate(2, "male", CFG) == CFG["rate"]["male"]["1-4"]
    assert band_rate(0, "female", CFG) == CFG["rate"]["female"]["under_1"]
    assert band_rate(4, "male", CFG) == CFG["rate"]["male"]["1-4"]
    assert band_rate(5, "male", CFG) == CFG["rate"]["male"]["5-9"]
    assert band_rate(17, "female", CFG) == CFG["rate"]["female"]["15-17"]


def test_under_5_rates_rebuild_the_aihw_0_4_rate() -> None:
    """Under 1 is a fifth of the 0-4 population: the two rates together are AIHW's 0-4 rate by
    sex, 645.3 and 534.6 per 1,000 (ED notes, section 1)."""
    for sex, aihw in (("male", 0.645), ("female", 0.535)):
        rate = CFG["rate"][sex]
        assert 0.2 * rate["under_1"] + 0.8 * rate["1-4"] == pytest.approx(aihw, abs=0.01)


def _open_in_year(p: dict[str, Any], years: int) -> float:
    """The fraction of a year of age a presentation's age span covers, months spread evenly."""
    if "days" in p:
        low, high = (d / MONTH_DAYS for d in p["days"])
    else:
        low, high = p.get("months", [0, 216])
    return max(0.0, min(high, 12 * years + 12) - max(low, 12 * years)) / 12


def _prevalence(p: dict[str, Any], band: str, sex: str) -> float:
    """The band's prevalence of the presentation's condition, 1 where it has none."""
    if "condition" not in p:
        return 1.0
    rows = CONDITIONS["conditions"][p["condition"]]["prevalence"][sex]
    first = int(band.split("-")[0])
    return float(next(value for start, _, value in rows if start == first))


def test_the_mix_is_kept_for_a_presentation_open_to_few() -> None:
    """Over the children of a band, each year of age alike, each presentation comes at its
    weight x home of the band's average rate, however few of them it is open to: an infant's
    fever, open to 2 months of 60, comes as often over 0-4 as its weight says, not more
    because the rate under 1 is the band's highest."""
    for band, low in BANDS:
        ages = range(low, low + 5 if low < 15 else 18)
        for sex in ("male", "female"):
            average = sum(band_rate(y, sex, CFG) for y in ages) / len(ages)
            for key, p in PRESENTATIONS.items():
                drawn = (
                    sum(
                        presentation_rate(key, y, sex, CFG, CONDITIONS) * _open_in_year(p, y)
                        for y in ages
                    )
                    / len(ages)
                    * _prevalence(p, band, sex)
                )
                wanted = average * p["weights"].get(band, 0.0) * p["home"] / 100
                assert drawn == pytest.approx(wanted, rel=0.01), (band, sex, key)


def test_asthma_is_open_to_children_with_asthma() -> None:
    assert open_share("asthma", "5-9", "male", CFG, CONDITIONS) == 0.131
    assert open_share("asthma", "15-17", "female", CFG, CONDITIONS) == 0.11


def test_a_span_is_its_share_of_the_band() -> None:
    """Bronchiolitis is open under 24 months, 24 of the 60 months of 0-4; a fever at 29 to 90
    days to about a thirtieth of them; and neither to an older band."""
    assert open_share("bronchiolitis", "0-4", "female", CFG, CONDITIONS) == pytest.approx(0.4)
    fever = open_share("infant_fever", "0-4", "male", CFG, CONDITIONS)
    assert fever == pytest.approx((90 - 29) / 30.4375 / 60)
    assert open_share("bronchiolitis", "5-9", "male", CFG, CONDITIONS) == 0.0
    assert presentation_rate("bronchiolitis", 6, "male", CFG, CONDITIONS) == 0.0


def test_every_presentation_is_complete() -> None:
    medicines = childdata.acute()["medicines"]
    bands = {band for band, _ in BANDS}
    assert len(PRESENTATIONS) == 17
    for key, p in PRESENTATIONS.items():
        assert set(p) >= REQUIRED, (key, REQUIRED - set(p))
        assert p["kind"] in ("illness", "injury"), key
        assert set(p["weights"]) <= bands, key
        assert not ("months" in p and "days" in p), key
        assert 0 < p["home"] <= 1 and 0 < p["referred"] < 1, key
        assert 0 <= p["febrile"] <= 1, key
        assert sum(share for _, share in p["triage"]) == pytest.approx(1), key
        assert {category for category, _ in p["triage"]} <= {1, 2, 3, 4, 5}, key
        low, high = p["stay_hours"]
        assert 0 < low <= high, key
        for drug, regimen in p.get("continues", {}).items():
            assert drug in medicines, (key, drug)
            assert set(regimen) - {"from_years"} == REGIMEN, (key, drug)
        if "given" in p:
            assert set(p["given"]) - {"from_years"} in GIVEN, key
            kgs = [least for least, _ in p["given"].get("by_weight", [])]
            assert kgs == sorted(kgs), key
    asthma = PRESENTATIONS["asthma"]
    assert asthma["condition"] == "asthma"
    # RCH, Acute asthma: "Avoid steroids" at first under 6.
    assert asthma["given"]["from_years"] == 6
    assert asthma["continues"]["prednisolone"]["from_years"] == 6
    # Otitis media carries the antibiotic of the row it was split from; URTI none.
    assert "continues" not in PRESENTATIONS["urti"]
    assert "amoxicillin" in PRESENTATIONS["otitis_media"]["continues"]
    # The fever of an infant takes its weight from the viral illness of 0-4 (9 -> 8).
    assert PRESENTATIONS["viral"]["weights"]["0-4"] + PRESENTATIONS["infant_fever"]["weights"][
        "0-4"
    ] == pytest.approx(9)


def test_every_wording_list_draws_with_one_index() -> None:
    """One index is drawn per visit: every list of a presentation has the same length N or
    length 1, so that the site of a wound or the kind of a fracture is the same in every
    section. The only placeholder is {dose}, in every department line of a presentation with a
    `given` dose and in none without. A presentation whose dose may not be given (`from_years`,
    `by_weight`) has `department_young`, without it, for a child given none."""
    for key, p in PRESENTATIONS.items():
        young = p.get("department_young", [])
        lists = [p[name] for name in WORDING] + [p["gp"][name] for name in sorted(GP)]
        lists += [young] if young else []
        lengths = {len(w) for w in lists} - {1}
        assert len(lengths) <= 1, (key, [len(w) for w in lists])
        for line in (line for w in lists for line in w):
            assert isinstance(line, str) and line, key
            assert "{" not in line.replace("{dose}", ""), (key, line)
        for line in (line for w in lists if w is not p["department"] for line in w):
            assert "{dose}" not in line, (key, line)
        assert all(("{dose}" in line) == ("given" in p) for line in p["department"]), key
        withheld = "given" in p and bool({"from_years", "by_weight"} & set(p["given"]))
        assert ("department_young" in p) == withheld, key


def test_the_department_history_agrees_with_the_gp_note() -> None:
    """Route 2: the carer's account in the summary of a child the GP sent must not contradict the
    GP's referral note of the same day, at any index of the wording: on intake ("drinking well"
    where the GP wrote "not drinking") or on onset (a start "today", "since this morning" or
    "since last night" where the GP wrote "since yesterday" or a number of days)."""
    for key, p in PRESENTATIONS.items():
        for i in range(alternatives(p)):
            words = wording(p, i)
            gp = " ".join(v for k, v in words.items() if k.startswith("gp.")).lower()
            history = words["history"].lower()
            if "not drinking" in gp:
                assert "drinking well" not in history, (key, i)
            if re.search(r"since yesterday|\bdays\b", gp):
                assert not re.search(r"since this morning|since last night|\btoday\b", history), (
                    key, i,
                )  # fmt: skip


ADVISED = ("bronchiolitis", "croup", "asthma", "pneumonia")
"""The presentations a GP's safety net sends to the department (route 3)."""


def test_a_route_3_history_states_no_onset() -> None:
    """A child sent on the GP's advice was seen by the GP for this illness 1 to 3 days before, so
    the history of a presentation route 3 can bring states no onset (ed.toml's header)."""
    onset = re.compile(r"since|today|this morning|tonight|overnight|yesterday|\bdays?\b")
    for key in ADVISED:
        for line in PRESENTATIONS[key]["history"]:
            assert not onset.search(line.lower()), (key, line)


def test_the_arrival_curve_covers_the_day() -> None:
    """The arrival rows tile 00:00 to 24:00 with shares that sum to 1, and give the after-hours
    share the header states (18:00 to 05:59: 0.44, Crilly 2024's)."""
    rows = CFG["visit"]["arrival"]
    assert [low for low, _, _ in rows] == [0] + [high for _, high, _ in rows[:-1]]
    assert rows[-1][1] == 24
    assert sum(share for *_, share in rows) == pytest.approx(1)
    assert sum(s for low, high, s in rows if low >= 18 or high <= 6) == pytest.approx(0.44)


def test_a_dose_by_weight_is_rounded_and_capped() -> None:
    croup = PRESENTATIONS["croup"]["given"]
    assert given_mg(croup, 13.4, 2) == 2.0  # 0.15 x 13.4 = 2.01
    assert given_mg(croup, 90.0, 5) == 12.0
    assert given_mg({"mg_per_kg": 1, "max_mg": 50}, 23.46, 7) == 23.5


def test_a_dose_by_band_is_the_heaviest_band_reached() -> None:
    """Ondansetron by RCH's bands: none under 8 kg, 2 mg to 15 kg, 4 mg to 30, then 8 mg."""
    ondansetron = PRESENTATIONS["gastroenteritis"]["given"]
    doses = [given_mg(ondansetron, kg, 3) for kg in (7.9, 8.0, 14.9, 15.0, 29.9, 30.0, 70.0)]
    assert doses == [None, 2.0, 2.0, 4.0, 4.0, 8.0, 8.0]


def test_no_steroid_for_asthma_under_6() -> None:
    asthma = PRESENTATIONS["asthma"]
    assert given_mg(asthma["given"], 18.0, 5) is None
    assert given_mg(asthma["given"], 21.0, 6) == 21.0
    assert given_mg(asthma["continues"]["prednisolone"], 18.0, 5) is None


def test_every_key_is_read() -> None:
    """A key of ed.toml that no step reads would mislead whoever edits it."""
    assert set(CFG) == {"rate", "visit", "presentations"}
    assert set(CFG["rate"]) == {"male", "female"}
    for sex in ("male", "female"):
        assert set(CFG["rate"][sex]) == {"under_1", "1-4", "5-9", "10-14", "15-17"}
    assert set(CFG["visit"]) == VISIT
    for key, p in PRESENTATIONS.items():
        assert set(p) <= REQUIRED | OPTIONAL, (key, set(p) - REQUIRED - OPTIONAL)
        assert set(p["gp"]) == GP, key


# Drawing the visits: routes 1 and 2 ("Routes" in the design).


@pytest.fixture(scope="module")
def drawn() -> list[tuple[PatientRecord, tuple[EdVisit, ...]]]:
    """Every child of the cohort with the visits drawn for them over the history. A practice's
    GPs are the doctors seen at it in the cohort (the record does not hold the practice)."""
    cohort = children_tested(SPEC)
    gps: dict[str, set[Clinician]] = defaultdict(set)
    for r in cohort:
        gps[r.gp.practice].add(r.gp)
        gps[r.gp.practice].update(e.clinician for e in r.encounters if e.clinician.role == "doctor")
    children = [r for r in cohort if _years_between(r.person.birth_date, SPEC.as_of) < 18]
    return [(r, _draw(r, tuple(sorted(gps[r.gp.practice], key=repr)))) for r in children]


def _start(r: PatientRecord) -> date:
    return max(START, r.person.birth_date)


def _draw(
    r: PatientRecord, gps: tuple[Clinician, ...], as_of: date = SPEC.as_of
) -> tuple[EdVisit, ...]:
    rng = stream(SPEC.seed, "test", r.person.id, "ed")
    return draw_ed_visits(rng, r, gps, ZONE, _start(r), as_of, CFG, CONDITIONS, USUAL_GP, ACUTE)


def test_no_visit_on_a_gp_day_or_inside_a_managed_illness(drawn) -> None:  # type: ignore[no-untyped-def]
    seen = 0
    for r, visits in drawn:
        gp_days, managed = busy_days(r, MANAGED)
        for v in visits:
            # Route 3 lies in its own illness's managed days, but not in a practice day.
            assert v.arrived.date() not in (gp_days if v.route == "advised" else gp_days | managed)
            seen += 1
    assert seen > 100


def test_managed_days_run_from_the_first_note_to_the_last_contact(drawn) -> None:  # type: ignore[no-untyped-def]
    """Every first note of an acute illness starts managed days; a later note of it (a review
    -R, a result contact -C or a telephone call -T) extends them when later than
    `managed_days` on."""
    longer = 0
    for r, _ in drawn:
        _, managed = busy_days(r, MANAGED)
        notes = {d.id: d for d in r.documents if "-ACU-" in d.id}
        for nid, d in notes.items():
            first = notes[nid.rstrip(ascii_uppercase)].written.date()
            last = max(first + timedelta(MANAGED), d.written.date())
            assert {first, last, first + timedelta(MANAGED)} <= managed
            longer += last > first + timedelta(MANAGED)
    assert longer > 0


def test_one_visit_a_day(drawn) -> None:  # type: ignore[no-untyped-def]
    for _, visits in drawn:
        days = [v.arrived.date() for v in visits]
        assert len(days) == len(set(days))
        assert list(visits) == sorted(visits, key=lambda v: v.arrived)


def test_each_visit_is_inside_its_age_bound_and_condition(drawn) -> None:  # type: ignore[no-untyped-def]
    """Drawn again with an infant's fever and asthma made fifty times as common, so that the
    cohort has enough of the two to check."""
    cfg = copy.deepcopy(CFG)
    for key in ("infant_fever", "asthma"):
        p = cfg["presentations"][key]
        p["weights"] = {band: 50 * w for band, w in p["weights"].items()}
    counts: dict[str, int] = defaultdict(int)
    for r, _ in drawn:
        birth = r.person.birth_date
        rng = stream(SPEC.seed, "test", r.person.id, "ed")
        visits = draw_ed_visits(
            rng, r, (r.gp,), ZONE, _start(r), SPEC.as_of, cfg, CONDITIONS, 1, ACUTE
        )
        for v in visits:
            if v.route == "advised":  # the GP has seen the illness: no age bound or condition
                continue
            p, day = PRESENTATIONS[v.presentation], v.arrived.date()
            age = (day - birth).days
            if "days" in p:
                assert p["days"][0] <= age < p["days"][1]
            low, high = p.get("months", [0, 216])
            assert low <= age / MONTH_DAYS < high
            if "condition" in p:
                assert any(c.concept == p["condition"] and c.active_on(day) for c in r.conditions)
            assert _start(r) <= day < SPEC.as_of
            counts[v.presentation] += 1
    assert counts["infant_fever"] > 5 and counts["asthma"] > 20


def test_a_visit_states_its_hospital_triage_and_stay(drawn) -> None:  # type: ignore[no-untyped-def]
    for r, visits in drawn:
        assert len({v.hospital for v in visits}) <= 1  # one hospital for the child
        for v in visits:
            p = PRESENTATIONS[v.presentation]
            names = (CFG["visit"]["childrens"], CFG["visit"]["general"])
            assert v.hospital in {n.format(state=r.person.state) for n in names}
            assert v.triage in {c for c, _ in p["triage"]}
            low, high = p["stay_hours"]
            stay = (v.departed - v.arrived) / timedelta(hours=1)
            assert low - 1 / 24 <= stay <= high + 1 / 24
            assert v.arrived.minute % 5 == 0 and v.departed.minute % 5 == 0
            assert (v.follows is not None) == (v.route == "advised")


def test_a_referral_is_on_a_working_day_after_the_gp_visit(drawn) -> None:  # type: ignore[no-untyped-def]
    referred = other = 0
    for r, visits in drawn:
        for v in visits:
            if v.route == "direct":
                assert v.gp is None and v.gp_seen is None
                continue
            if v.route == "advised":
                continue
            assert v.route == "referred"
            assert v.gp is not None and v.gp_seen is not None
            assert v.gp_seen < v.arrived and v.gp_seen.date() == v.arrived.date()
            assert is_working_day(v.gp_seen.date())
            assert time(8) <= v.gp_seen.time() <= time(17, 45) and v.gp_seen.minute % 15 == 0
            hours = (v.arrived - v.gp_seen) / timedelta(hours=1)
            low, high = CFG["visit"]["after_gp_hours"]
            assert low - 1 / 24 <= hours <= high + 1 / 24
            referred += 1
            other += v.gp != r.gp
    assert referred > 5 and 0 < other < referred


def _expected(r: PatientRecord) -> dict[tuple[str, str], float]:
    """The visits a child is expected to make over the history, by (kind, route): each
    presentation's rate on each day it is open to the child, less the days the drop rules take
    (a GP day, a managed illness, and for a referral a day that is not a working day). The few
    dropped as a second visit of a day, or for departing on or after the as-of date, are not
    taken off."""
    birth, sex = r.person.birth_date, r.person.sex
    gp_days, managed = busy_days(r, MANAGED)
    out: dict[tuple[str, str], float] = defaultdict(float)
    day = _start(r)
    while day < SPEC.as_of:
        if day not in gp_days | managed:
            years, age = _years_between(birth, day), (day - birth).days
            for key, p in PRESENTATIONS.items():
                low, high = (
                    p["days"]
                    if "days" in p
                    else (m * MONTH_DAYS for m in p.get("months", [0, 216]))
                )
                if not low <= age < high:
                    continue
                if "condition" in p and not any(
                    c.concept == p["condition"] and c.active_on(day) for c in r.conditions
                ):
                    continue
                rate = presentation_rate(key, years, sex, CFG, CONDITIONS) / 365.25
                out[p["kind"], "direct"] += rate * (1 - p["referred"])
                out[p["kind"], "referred"] += rate * p["referred"] * is_working_day(day)
        day += timedelta(days=1)
    return out


def test_routes_and_rate_match_the_parameters(drawn) -> None:  # type: ignore[no-untyped-def]
    """Over the cohort, the visits per child-year are the parameters' rate less the dropped
    days, within 4 standard errors of a Poisson count; and the share of each kind's visits
    that is referred is the toml's, less the referrals that fall on a day off, within 4
    standard errors of a binomial share."""
    expected: dict[tuple[str, str], float] = defaultdict(float)
    seen: dict[tuple[str, str], int] = defaultdict(int)
    for r, visits in drawn:
        for k, e in _expected(r).items():
            expected[k] += e
        for v in visits:
            if v.route != "advised":  # route 3 is not counted against the rate
                seen[PRESENTATIONS[v.presentation]["kind"], v.route] += 1
    total, wanted = sum(seen.values()), sum(expected.values())
    assert total == pytest.approx(wanted, abs=4 * sqrt(wanted))
    for kind in ("illness", "injury"):
        n = seen[kind, "direct"] + seen[kind, "referred"]
        share = expected[kind, "referred"] / (expected[kind, "referred"] + expected[kind, "direct"])
        assert seen[kind, "referred"] / n == pytest.approx(
            share, abs=4 * sqrt(share * (1 - share) / n)
        )


def test_no_history_no_visits(drawn) -> None:  # type: ignore[no-untyped-def]
    r, _ = drawn[0]
    rng = stream(SPEC.seed, "test", r.person.id, "ed")
    assert (
        draw_ed_visits(rng, r, (r.gp,), ZONE, SPEC.as_of, SPEC.as_of, CFG, CONDITIONS, 1.0, ACUTE)
        == ()
    )


def test_moving_as_of_only_drops_later_visits(drawn) -> None:  # type: ignore[no-untyped-def]
    """Every draw is made whatever the as-of date: an earlier one keeps a prefix of the same
    visits, whole, and leaves the stream where the later one does. Only the child's own GP is
    passed: which GP a referral names is not what this checks."""
    checked = 0
    for r, _ in drawn:
        full = _draw(r, (r.gp,))
        if not full:
            continue
        checked += 1
        as_of = full[0].departed.date() + timedelta(days=1)
        a = stream(SPEC.seed, "test", r.person.id, "ed")
        b = stream(SPEC.seed, "test", r.person.id, "ed")
        cut = draw_ed_visits(
            a, r, (r.gp,), ZONE, _start(r), as_of, CFG, CONDITIONS, USUAL_GP, ACUTE
        )
        again = draw_ed_visits(
            b, r, (r.gp,), ZONE, _start(r), SPEC.as_of, CFG, CONDITIONS, USUAL_GP, ACUTE
        )
        assert again == full
        assert cut == full[: len(cut)] and cut
        assert all(v.departed < datetime.combine(as_of, time(), ZONE) for v in cut)
        assert a.getstate() == b.getstate()
    assert checked > 20


# Route 3: on the GP's advice.


def _notes(r: PatientRecord) -> dict[str, Any]:
    return {d.id: d for d in r.documents}


def test_an_advised_visit_follows_an_unreviewed_note_with_the_net(drawn) -> None:  # type: ignore[no-untyped-def]
    for r, visits in drawn:
        notes = _notes(r)
        for v in visits:
            if v.route != "advised":
                continue
            note = notes[v.follows]
            assert f"{note.id}R" not in notes and note.facts["safety_net"]
            assert (
                "emergency department"
                in ACUTE["presentations"][note.facts["presentation"]]["advice"]
            )
            assert v.gp == note.author and v.gp_seen == note.written
            assert 1 <= (v.arrived.date() - note.written.date()).days <= 3
            if note.facts["review_due"]:
                assert v.arrived.date() < date.fromisoformat(note.facts["review_due"])
            assert v.presentation in PRESENTATIONS


def test_no_advised_visit_after_an_attended_review(drawn) -> None:  # type: ignore[no-untyped-def]
    for r, visits in drawn:
        notes = _notes(r)
        for v in visits:
            assert v.route != "advised" or f"{v.follows}R" not in notes


def test_no_advised_visit_before_a_later_note_of_the_illness(drawn) -> None:  # type: ignore[no-untyped-def]
    """A later note of the illness (a result contact -C, a call -T, any suffix) written on or
    after the department day would not know of the visit: no such visit is drawn."""
    advised = 0
    for r, visits in drawn:
        for v in visits:
            if v.route != "advised":
                continue
            assert v.follows is not None
            of_illness = re.compile(re.escape(v.follows) + r"[A-Z]+$")
            notes = [d for d in r.documents if of_illness.match(d.id)]
            assert all(d.written.date() < v.arrived.date() for d in notes), v.follows
            advised += 1
    assert advised > 0


def test_some_advised_visits_are_drawn(drawn) -> None:  # type: ignore[no-untyped-def]
    assert sum(v.route == "advised" for _, visits in drawn for v in visits) > 0
