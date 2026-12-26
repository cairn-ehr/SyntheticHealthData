from __future__ import annotations

import json
import sqlite3
from datetime import date
from pathlib import Path
from typing import Any

import pytest

from synthetichealthdata.cohort.database import APPLICATION_ID, FORMAT, content_digest
from synthetichealthdata.cohort.export import write_cohort
from synthetichealthdata.cohort.simulate import draw_cohort
from synthetichealthdata.cohort.spec import CohortSpec

SPEC = CohortSpec(seed=3, patients=40, child_share=0.0)


@pytest.fixture(scope="module")
def written(tmp_path_factory: pytest.TempPathFactory) -> tuple[Path, list[Any]]:
    out = tmp_path_factory.mktemp("cohort")
    records = draw_cohort(SPEC)
    write_cohort(records, SPEC, out, letters_hl7=True)
    return out, records


@pytest.fixture(scope="module")
def written_mixed(tmp_path_factory: pytest.TempPathFactory) -> tuple[Path, list[Any]]:
    out = tmp_path_factory.mktemp("mixed")
    spec = CohortSpec(seed=5, patients=300)
    records = draw_cohort(spec)
    write_cohort(records, spec, out, letters_hl7=True)
    return out, records


def _open(out: Path) -> sqlite3.Connection:
    db = sqlite3.connect(f"file:{out / 'cohort.sqlite'}?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    return db


def test_the_file_says_it_is_synthetic(written) -> None:  # type: ignore[no-untyped-def]
    out, _ = written
    db = _open(out)
    assert db.execute("PRAGMA application_id").fetchone()[0] == APPLICATION_ID
    assert db.execute("PRAGMA user_version").fetchone()[0] == FORMAT
    row = dict(db.execute("SELECT * FROM manifest").fetchone())
    assert row.pop("id") == 1 and row.pop("database_format") == FORMAT
    manifest = json.loads((out / "manifest.json").read_text())
    assert {
        k: json.loads(v) if k in ("spec", "documents", "imaging_findings", "files",
                                  "parameters", "medicines", "cautions", "notices",
                                      "registrations", "children") else v
        for k, v in row.items()
    } == manifest  # fmt: skip
    mem = sqlite3.connect(":memory:")
    mem.executescript(
        "".join(
            r[0] + ";" for r in db.execute("SELECT sql FROM sqlite_master WHERE name='manifest'")
        )
    )
    with pytest.raises(sqlite3.IntegrityError):
        mem.execute(
            "INSERT INTO manifest VALUES (1, 2, 1, 'g', 'real', '{}', 'compatible', 0, 0, 0, 0, "
            "0, 0, '{}', 0, '{}', 0, 0, '{}', 0, '{}', '{}', '', '{}', '{}', '[]', '[]', '')"
        )
    assert not list(out.glob("*.partial"))


def test_messages_are_the_feed_byte_for_byte(written) -> None:  # type: ignore[no-untyped-def]
    out, _ = written
    rows = _open(out).execute("SELECT hl7 FROM feed").fetchall()
    assert b"".join(r[0] for r in rows) == (out / "feed.hl7").read_bytes()


def test_letter_messages_are_letters_hl7_byte_for_byte(written) -> None:  # type: ignore[no-untyped-def]
    out, records = written
    db = _open(out)
    rows = db.execute("SELECT hl7 FROM letter_message ORDER BY seq").fetchall()
    assert b"".join(r[0] for r in rows) == (out / "letters.hl7").read_bytes()
    letters = {
        d.id
        for r in records
        for d in r.documents
        if d.kind in ("specialist_letter", "discharge_summary")
    }
    assert letters
    assert {r[0] for r in db.execute("SELECT document_id FROM letter_message")} == letters
    feed = (out / "feed.hl7").read_text(encoding="utf-8")
    assert "REF^I12" not in feed


def test_letters_hl7_is_written_only_when_asked(tmp_path: Path) -> None:
    spec = CohortSpec(seed=3, patients=5, child_share=0.0)
    records = draw_cohort(spec)
    write_cohort(records, spec, tmp_path, letters_hl7=True)
    assert (tmp_path / "letters.hl7").is_file()
    manifest = write_cohort(records, spec, tmp_path)
    assert not (tmp_path / "letters.hl7").exists() and "letters.hl7" not in manifest["files"]


def _titled(db: sqlite3.Connection, clinician_id: int) -> str:
    given, family, role = db.execute(
        "SELECT given, family, role FROM clinician WHERE id = ?", (clinician_id,)
    ).fetchone()
    return f"{given} {family}, RN" if role == "practice_nurse" else f"Dr {given} {family}"


def _context(db: sqlite3.Connection, pid: str) -> dict[str, Any]:
    p = db.execute("SELECT * FROM patient WHERE id = ?", (pid,)).fetchone()
    gp = db.execute(
        "SELECT family, given, provider_number, hpii, practice FROM clinician WHERE id = ?",
        (p["gp_id"],),
    ).fetchone()

    def q(sql: str) -> list[sqlite3.Row]:
        return db.execute(sql, (pid,)).fetchall()

    return {
        "provenance": "synthetic",
        "patient": {
            "id": pid,
            "person_id": p["person_id"],
            "identifiers": [
                {
                    "system": i["system"],
                    "value": i["value"],
                    **({"hl7": i["hl7"]} if i["hl7"] else {}),
                }
                for i in q("SELECT * FROM patient_identifier WHERE patient_id = ? ORDER BY n")
            ],
            "family": p["family"],
            "given": p["given"],
            "middle": p["middle"],
            "sex": p["sex"],
            "gender": p["gender"],
            "preferred_name": p["preferred_name"],
            "next_of_kin": json.loads(p["next_of_kin"]) if p["next_of_kin"] else None,
            "birth_date": p["birth_date"],
            "birth_precision": p["birth_precision"],
            "relative_of": p["relative_of"],
            "relation": p["relation"],
            "death_date": p["death_date"],
            "state": p["state"],
            "indigenous_status": p["indigenous_status"],
            "concession_card": p["concession_card"],
        },
        "gp": dict(gp),
        "conditions": [
            {
                "concepts": [c["concept"]],
                "label": c["label"],
                "coding": {"system": "http://id.who.int/icd/entity", "code": c["icd11_entity"]}
                if c["icd11_entity"]
                else None,
                "onset": c["onset"],
                "resolved": c["resolved"],
                "active": c["resolved"] is None,
            }
            for c in q("SELECT * FROM condition WHERE patient_id = ? ORDER BY n")
        ],
        "medications": [
            {
                "drug": m["drug"],
                "concepts": [
                    k[0]
                    for k in db.execute(
                        "SELECT concept FROM medication_concept WHERE patient_id = ? "
                        "AND medication_n = ? ORDER BY n",
                        (pid, m["n"]),
                    )
                ],
                "coding": {"system": "drugref-moiety", "code": m["drugref"]}
                if m["drugref"]
                else None,
                "pbs_item": m["pbs_item"],
                "form": m["form"],
                "strength": m["strength"],
                "directions": m["directions"],
                "started": m["started"],
                "stopped": m["stopped"],
                "reason_stopped": m["reason_stopped"],
                "active": m["stopped"] is None,
            }
            for m in q("SELECT * FROM medication WHERE patient_id = ? ORDER BY n")
        ],
        "allergy_status": p["allergy_status"],
        "allergies": [
            {
                "substance": a["substance"],
                "category": a["category"],
                "group": a["substance_group"],
                "kind": a["kind"],
                "reaction": a["reaction"],
                "severity": a["severity"],
                "source": a["source"],
                "recorded": a["recorded"],
                "coding": {"system": "drugref-moiety", "code": a["drugref"]}
                if a["drugref"]
                else None,
            }
            for a in q("SELECT * FROM allergy WHERE patient_id = ? ORDER BY n")
        ],
        "registrations": [
            {
                # A sqlite3.Row iterates over its values, so its keys are asked for.
                **{k: x[k] for k in x.keys() if k != "patient_id"},  # noqa: SIM118
                "differences": json.loads(x["differences"]),
            }
            for x in q("SELECT * FROM registration WHERE patient_id = ? ORDER BY n")
        ],
        "risk_factors": [
            {k: x[k] for k in ("recorded", "kind", "status", "encounter_id")}
            for x in q("SELECT * FROM risk_factor WHERE patient_id = ? ORDER BY n")
        ],
        "encounters": [
            {
                "id": v["id"],
                "occurred": v["occurred"],
                "clinician": _titled(db, v["clinician_id"]),
                "mode": v["mode"],
                "reason": v["reason"],
                "document_id": v["document_id"],
            }
            for v in q("SELECT * FROM encounter WHERE patient_id = ? ORDER BY occurred, id")
        ],
        "observations": [
            {
                "taken": o["taken"],
                "kind": o["kind"],
                "value": o["value"],
                "value2": o["value2"],
                "unit": o["unit"],
                "encounter_id": o["encounter_id"],
                "document_id": o["document_id"],
            }
            for o in q("SELECT * FROM observation WHERE patient_id = ? ORDER BY n")
        ],
        "heart_failure_type": p["heart_failure_type"],
        "ckd_stage_at_start": p["ckd_stage_at_start"],
        "immunisation_status": p["immunisation_status"],
        "immunisations": [
            {
                **{
                    k: i[k]
                    for k in (
                        "given",
                        "vaccine",
                        "label",
                        "dose",
                        "point",
                        "brand",
                        "setting",
                        "batch",
                        "site",
                    )
                },
                "given_by": _titled(db, i["given_by_id"]) if i["given_by_id"] else None,
                "encounter_id": i["encounter_id"],
            }
            for i in q("SELECT * FROM immunisation WHERE patient_id = ? ORDER BY n")
        ],
        "collections": [
            {
                "id": c["id"],
                "registration": c["registration_n"],
                "collected": c["collected"],
                "panels": [
                    x[0]
                    for x in db.execute(
                        "SELECT code FROM panel WHERE collection_id = ? ORDER BY n", (c["id"],)
                    )
                ],
                "reasons": json.loads(c["reasons"]),
                "requested_by": _titled(db, c["requested_by_id"]),
            }
            for c in q("SELECT * FROM collection WHERE patient_id = ? ORDER BY collected, id")
        ],
    }


@pytest.mark.parametrize("fixture", ["written", "written_mixed"])
def test_the_text_files_are_what_the_database_gives(fixture, request) -> None:  # type: ignore[no-untyped-def]
    out, _ = request.getfixturevalue(fixture)
    db = _open(out)
    lines = [json.loads(line) for line in (out / "context.jsonl").read_text().splitlines()]
    assert [_context(db, c["patient"]["id"]) for c in lines] == lines
    documents = [json.loads(line) for line in (out / "documents.jsonl").read_text().splitlines()]
    rows = db.execute(
        "SELECT d.*, a.given || ' ' || a.family || "
        "CASE a.role WHEN 'practice_nurse' THEN ', RN, ' ELSE ', ' END || a.practice AS a, "
        "a.role AS role, "
        "r.given || ' ' || r.family AS r FROM document d JOIN clinician a ON a.id = d.author_id "
        "LEFT JOIN clinician r ON r.id = d.recipient_id"
    )
    from_db = {
        d["id"]: {
            "provenance": "synthetic",
            "id": d["id"],
            "patient_id": d["patient_id"],
            "registration": d["registration_n"],
            "kind": d["kind"],
            "specialty": d["specialty"],
            "written": d["written"],
            "author": d["a"] if d["role"] == "practice_nurse" else "Dr " + d["a"],
            "recipient": "Dr " + d["r"] if d["r"] else None,
            "title": d["title"],
            "text": d["text"],
            "facts": json.loads(d["facts"]),
        }
        for d in rows
    }
    assert {d["id"]: d for d in documents} == from_db


def test_views_answer_the_common_questions(written) -> None:  # type: ignore[no-untyped-def]
    out, records = written
    db = _open(out)
    manifest = json.loads((out / "manifest.json").read_text())
    assert (
        db.execute("SELECT count(*) FROM incidental_finding").fetchone()[0]
        == (manifest["incidental_findings"])
        == db.execute("SELECT count(*) FROM imaging_finding WHERE actionable").fetchone()[0]
    )
    assert {r[0] for r in db.execute("SELECT provider_number FROM gp")} == {
        r.gp.provider_number for r in records
    }
    for r in records:
        for e in r.episodes:
            taking = db.execute(
                "SELECT drug FROM collection_medication WHERE collection_id = ?", (e.id,)
            ).fetchall()
            assert [t[0] for t in taking] == [m.drug for m in r.taking(e.collected.date())]
            held = db.execute(
                "SELECT concept FROM collection_condition WHERE collection_id = ?", (e.id,)
            ).fetchall()
            day = e.collected.date()
            assert [h[0] for h in held] == [c.concept for c in r.conditions if c.active_on(day)]


def _digest(out: Path) -> str:
    return str(json.loads((out / "manifest.json").read_text())["content_digest"])


@pytest.mark.parametrize("fixture", ["written", "written_mixed"])
def test_same_seed_same_digest(fixture, request, tmp_path: Path) -> None:  # type: ignore[no-untyped-def]
    out, _ = request.getfixturevalue(fixture)
    stored = _digest(out)
    assert content_digest(_open(out)) == stored
    spec = SPEC if fixture == "written" else CohortSpec(seed=5, patients=300)
    write_cohort(draw_cohort(spec), spec, tmp_path / "again")
    assert _digest(tmp_path / "again") == stored
    other = CohortSpec(seed=4, patients=40, child_share=0.0)
    write_cohort(draw_cohort(other), other, tmp_path / "other")
    assert _digest(tmp_path / "other") != stored


def test_format_7_holds_children_their_nurse_and_their_immunisations(written_mixed) -> None:  # type: ignore[no-untyped-def]
    out, records = written_mixed
    db = _open(out)
    assert db.execute("PRAGMA user_version").fetchone()[0] == FORMAT
    given = sum(len(r.immunisations) for r in records)
    assert db.execute("SELECT count(*) FROM immunisation").fetchone()[0] == given > 0
    child_id = next(r.person.id for r in records if len(r.immunisations) > 1)
    newest_first = [
        row[0]
        for row in db.execute(
            "SELECT given FROM immunisation_history WHERE patient_id = ?", (child_id,)
        )
    ]
    assert newest_first == sorted(newest_first, reverse=True) and len(newest_first) > 1
    assert (
        db.execute("SELECT count(*) FROM clinician WHERE role = 'practice_nurse'").fetchone()[0] > 0
    )
    assert db.execute("SELECT count(*) FROM patient WHERE relation = 'child'").fetchone()[0] > 0
    assert (
        db.execute("SELECT count(*) FROM observation WHERE kind = 'head_circumference'").fetchone()[
            0
        ]
        > 0
    )
    assert {r[0] for r in db.execute("SELECT DISTINCT immunisation_status FROM patient")} >= {
        "recorded",
        "not_applicable",
    }
    manifest = json.loads((out / "manifest.json").read_text())
    assert manifest["children"]["total"] == sum(
        r.person.age_on(date(2026, 11, 1)) < 18 for r in records
    )
    assert 0 < manifest["children"]["with_parent_in_cohort"] <= manifest["children"]["total"]
    assert manifest["immunisations"] == given
    assert manifest["relatives"] == sum(r.person.relation in ("twin", "same_name") for r in records)


def test_a_nurses_note_names_her_and_her_practice(written_mixed) -> None:  # type: ignore[no-untyped-def]
    out, _ = written_mixed
    db = _open(out)
    nurse_notes = [
        d
        for d in map(json.loads, (out / "documents.jsonl").read_text().splitlines())
        if "-IMM-" in d["id"]
    ]
    assert nurse_notes
    for d in nurse_notes:
        name, practice = d["author"].split(", RN, ")
        assert name and practice
        row = db.execute(
            "SELECT c.role, c.provider_number, c.practice FROM document d "
            "JOIN clinician c ON c.id = d.author_id WHERE d.id = ?",
            (d["id"],),
        ).fetchone()
        assert (row["role"], row["provider_number"], row["practice"]) == (
            "practice_nurse",
            "",
            practice,
        )


def test_an_immunisation_visit_is_that_childs_on_that_day(written_mixed) -> None:  # type: ignore[no-untyped-def]
    out, _ = written_mixed
    db = _open(out)
    linked = db.execute(
        "SELECT i.patient_id, i.given, e.patient_id AS ep, substr(e.occurred, 1, 10) AS day "
        "FROM immunisation i JOIN encounter e ON e.id = i.encounter_id"
    ).fetchall()
    assert linked
    assert db.execute(
        "SELECT count(*) FROM immunisation WHERE encounter_id IS NOT NULL"
    ).fetchone()[0] == len(linked)
    assert all(r["patient_id"] == r["ep"] and r["given"] == r["day"] for r in linked)


def test_the_gp_view_lists_no_nurse(written_mixed) -> None:  # type: ignore[no-untyped-def]
    out, _ = written_mixed
    db = _open(out)
    assert not db.execute(
        "SELECT 1 FROM gp g JOIN clinician c ON c.id = g.clinician_id "
        "WHERE c.role = 'practice_nurse'"
    ).fetchall()


def test_the_database_refuses_what_a_nurse_or_a_dose_cannot_be(
    written_mixed, tmp_path: Path
) -> None:  # type: ignore[no-untyped-def]
    out, _ = written_mixed
    copy = tmp_path / "cohort.sqlite"
    copy.write_bytes((out / "cohort.sqlite").read_bytes())
    db = sqlite3.connect(copy)
    for change in (
        "UPDATE clinician SET provider_number = '2426621B' WHERE role = 'practice_nurse'",
        "UPDATE clinician SET provider_number = '' WHERE role = 'doctor'",
        "UPDATE immunisation SET dose = 0",
        "UPDATE immunisation SET batch = 'AB1234' WHERE batch IS NULL",
        "UPDATE immunisation SET encounter_id = NULL WHERE encounter_id IS NOT NULL",
        "UPDATE immunisation SET batch = NULL WHERE site IS NOT NULL",
        "INSERT INTO immunisation SELECT patient_id, n + 1000, given, vaccine, label, dose, point, "
        "brand, setting, batch, site, given_by_id, encounter_id FROM immunisation",
    ):
        with pytest.raises(sqlite3.IntegrityError):
            db.execute(change)


def test_every_table_but_the_manifest_is_in_the_digest(written_mixed) -> None:  # type: ignore[no-untyped-def]
    from synthetichealthdata.cohort.database_schema import KEYS

    tables = {r[0] for r in _open(written_mixed[0]).execute(
        "SELECT name FROM sqlite_master WHERE type = 'table'"
    )}  # fmt: skip
    assert set(KEYS) == tables - {"manifest"}


def test_format_9_holds_a_child_s_acute_visits_courses_and_temperatures(written_mixed) -> None:  # type: ignore[no-untyped-def]
    out, records = written_mixed
    db = _open(out)
    assert db.execute("PRAGMA user_version").fetchone()[0] == FORMAT >= 9
    temperatures = sum(1 for r in records for o in r.observations if o.kind == "temperature")
    query = "SELECT count(*) FROM observation WHERE kind = 'temperature' AND unit = 'Cel'"
    assert db.execute(query).fetchone()[0] == temperatures > 0
    as_of = CohortSpec().as_of
    query = (
        "SELECT count(*) FROM medication m JOIN patient p ON p.id = m.patient_id "
        "WHERE m.reason_stopped = 'course completed' AND p.birth_date > ?"
    )
    child = as_of.replace(year=as_of.year - 18).isoformat()
    assert db.execute(query, (child,)).fetchone()[0] > 0
    reasons = {row[0] for row in db.execute("SELECT DISTINCT reason FROM encounter")}
    assert {"acute illness", "review", "immunisation"} <= reasons
