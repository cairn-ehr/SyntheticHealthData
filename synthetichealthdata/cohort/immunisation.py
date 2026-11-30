"""A child's immunisations since birth, each dose under the schedule of the day it fell due.

The schedule is the dated table of immunisation.toml (`childdata.schedule()`): a row applies to
doses due in [from, until). A child is one kind for life: on time, late, partial (some doses never
given) or none. The doses of one schedule point are given together, on a working day after a
log-normal delay. A practice dose given within the history carries a batch and a site; one given
before it is a register entry with less detail. The knobs are [immunisation] in children.toml; the
research is in "research_notes/Children, November 2026/immunisation.md".

Every random number a dose needs is drawn whether or not it is used, so that the history's start
changes the detail of the entries only, never which doses there are or when.
"""

from __future__ import annotations

import math
import random
import string
from collections.abc import Callable, Sequence
from datetime import date, timedelta
from typing import Any

from synthetichealthdata.cohort.childdata import influenza
from synthetichealthdata.cohort.model import Immunisation
from synthetichealthdata.cohort.workdays import working_day

KINDS = ("on_time", "late", "partial", "none")
_SITES = ("anterolateral thigh", "deltoid")


def due(
    birth: date, indigenous: bool, state: str, on: date, rows: Sequence[dict[str, Any]]
) -> list[dict[str, Any]]:
    """The schedule rows this child was due by `on`, each with its "due" date, oldest first."""
    out = []
    for r in rows:
        who = r.get("who", "all")
        if (who == "indigenous" and not indigenous) or (who == "non_indigenous" and indigenous):
            continue
        if state not in r.get("states", (state,)):
            continue
        day = birth + timedelta(days=r["due_days"])
        if day <= on and r.get("from", day) <= day < r.get("until", date.max):
            out.append({**r, "due": day})
    return sorted(out, key=lambda r: r["due"])


def _pick(u: float, weights: dict[str, float]) -> str:
    for name, share in weights.items():
        u -= share
        if u < 0:
            return name
    return name  # rounding: the last


def _batch(rng: random.Random) -> str:
    """Two capital letters and four digits: never a real batch number."""
    letters = "".join(rng.choice(string.ascii_uppercase) for _ in range(2))
    return f"{letters}{rng.randrange(10000):04d}"


def _site(given: date, birth: date, left: bool, oral: bool) -> str | None:
    if oral:
        return None
    muscle = _SITES[0] if (given - birth).days < 365 else _SITES[1]
    return f"{'left' if left else 'right'} {muscle}"


def _in_force(table: dict[str, Any], year: int) -> Any:
    """The entry of `table` (keyed by season year as text) in force in `year`."""
    return table[max(k for k in table if int(k) <= year)]


def draw_immunisations(
    rng: random.Random,
    birth: date,
    indigenous: bool,
    state: str,
    history_start: date,
    end: date,
    cfg: dict[str, Any],
    rows: Sequence[dict[str, Any]],
) -> tuple[tuple[Immunisation, ...], str]:
    """The child's doses given by `end`, oldest first, and the status of their record."""
    kind = _pick(rng.random(), cfg["kinds"])
    declined = rng.random() < cfg["declined_of_none"]
    elsewhere = rng.random() < cfg["elsewhere"][state]
    median, sigma = cfg["delay_days"].get(kind, (0, 0))
    practice = "other_provider" if elsewhere else "practice"
    entries: list[Immunisation] = []

    def add(
        r: dict[str, Any], given: date, setting: str, brand: str, batch: str, left: bool
    ) -> None:
        detail = setting == "practice" and given >= history_start
        entries.append(
            Immunisation(
                given=given,
                vaccine=r["vaccine"],
                label=r["label"],
                dose=r["dose"],
                point=r["point"],
                brand=brand,
                setting=setting,
                batch=batch if detail else None,
                site=_site(given, birth, left, r.get("oral", False)) if detail else None,
            )
        )

    delays: dict[tuple[str, date], float] = {}
    for r in due(birth, indigenous, state, end, rows):
        group = (r["point"], r["due"])
        if group not in delays:
            delays[group] = median * math.exp(sigma * rng.gauss(0, 1))
        given_u, recorded_u = rng.random(), rng.random()
        brand, batch, left = _pick(rng.random(), r["brands"]), _batch(rng), rng.random() < 0.5
        setting = r.get("setting", "practice")
        if setting == "hospital":
            given, wanted = r["due"], given_u < cfg["birth_dose"]
        else:
            given = working_day(r["due"] + timedelta(days=round(delays[group])))
            wanted = not (kind == "partial" and given_u < cfg["skip"]["partial"])
        if setting == "school":
            wanted = wanted and recorded_u < cfg["school_recorded"]
        if kind == "none" or not wanted or given > end:
            continue
        if (given - birth).days > r.get("max_days", math.inf):
            continue
        add(r, given, practice if setting == "practice" else setting, brand, batch, left)

    _draw_influenza(rng, birth, end, cfg, kind != "none", practice, add)
    entries.sort(key=lambda i: (i.given, i.vaccine, i.dose))
    if kind == "none":
        return (), "declined" if declined else "none_recorded"
    return tuple(entries), "recorded" if entries else "none_recorded"


def _draw_influenza(
    rng: random.Random,
    birth: date,
    end: date,
    cfg: dict[str, Any],
    takes: bool,
    setting: str,
    add: Callable[..., None],
) -> None:
    """Yearly influenza from 6 months to under 5 years: two doses in a child's first season while
    young enough, then one."""
    flu = influenza()
    first, last = flu["months"]
    youngest, oldest = flu["ages_days"]
    vaccinated_before = False
    for year in range(flu["from"].year, end.year + 1):
        opens = max(date(year, first, 1), birth + timedelta(days=youngest))
        closes = min(
            date(year, last + 1, 1) - timedelta(days=1), birth + timedelta(days=oldest - 1)
        )
        if opens > closes:
            continue
        u, offset_u, brand_u = rng.random(), rng.random(), rng.random()
        batches, sides = (_batch(rng), _batch(rng)), (rng.random() < 0.5, rng.random() < 0.5)
        if not takes or u >= cfg["influenza_uptake"]:
            continue
        given = working_day(opens + timedelta(days=round(offset_u * (closes - opens).days)))
        if given > end:
            continue
        row = {"vaccine": "influenza", "label": "Influenza", "point": f"influenza {year}"}
        brand = _pick(brand_u, _in_force(flu["brands"], year))
        add({**row, "dose": 1}, given, setting, brand, batches[0], sides[0])
        two = (given - birth).days < _in_force(flu["two_doses_under_days"], year)
        second = working_day(given + timedelta(days=28))
        if not vaccinated_before and two and second <= end:
            add({**row, "dose": 2}, second, setting, brand, batches[1], sides[1])
        vaccinated_before = True


def fully_immunised(
    entries: Sequence[Immunisation],
    birth: date,
    indigenous: bool,
    state: str,
    months: int,
    rows: Sequence[dict[str, Any]],
) -> bool:
    """Every dose the register counts that was due by `months` of age was given by that age plus
    three months."""
    age = birth + timedelta(days=round(months * 365.25 / 12))
    deadline = birth + timedelta(days=round((months + 3) * 365.25 / 12))
    given = {(i.vaccine, i.dose) for i in entries if i.given <= deadline}
    return all(
        (r["vaccine"], r["dose"]) in given
        for r in due(birth, indigenous, state, age, rows)
        if r.get("register", True)
    )


def next_due(
    entries: Sequence[Immunisation],
    birth: date,
    indigenous: bool,
    state: str,
    after: date,
    rows: Sequence[dict[str, Any]],
) -> tuple[date, str] | None:
    """The date and schedule point of the first dose due after `after` not yet given."""
    given = {(i.vaccine, i.dose) for i in entries}
    for r in due(birth, indigenous, state, date.max, rows):
        if r["due"] > after and (r["vaccine"], r["dose"]) not in given:
            return r["due"], r["point"]
    return None
