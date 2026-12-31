from __future__ import annotations

import json
import random
import re
import threading
from dataclasses import replace
from datetime import date, timedelta
from http.server import BaseHTTPRequestHandler, HTTPServer
from zoneinfo import ZoneInfo

import pytest

from synthetichealthdata.cohort import identifiers as ids
from synthetichealthdata.cohort.findings import catalogue, parse, plant
from synthetichealthdata.cohort.hl7 import encode_imaging, entity, organisation
from synthetichealthdata.cohort.hl7_codes import REF_CODES, SYNTHETIC_NOTE
from synthetichealthdata.cohort.hl7_letters import encode_letter, letter_messages
from synthetichealthdata.cohort.model import ConditionEntry, PatientRecord, Result
from synthetichealthdata.cohort.narrate import NUMBER, local_rewriter, missing_facts, narrate
from synthetichealthdata.cohort.note_plans import condition_plans, result_plans
from synthetichealthdata.cohort.rendering import CONDITION_NAMES, Context
from synthetichealthdata.cohort.reports import chest_xray, knee_xray
from synthetichealthdata.cohort.simulate import draw_cohort
from synthetichealthdata.cohort.spec import CohortSpec
from synthetichealthdata.cohort.translit import to_ascii


@pytest.fixture(scope="module")
def cohort():  # type: ignore[no-untyped-def]
    return draw_cohort(CohortSpec(seed=2, patients=300, child_share=0.0))


def test_documents_follow_the_record(cohort) -> None:  # type: ignore[no-untyped-def]
    kinds = {(d.kind, d.specialty) for r in cohort for d in r.documents}
    assert ("progress_note", None) in kinds
    assert ("specialist_letter", "Nephrology") in kinds
    assert ("imaging_report", "Diagnostic Radiology") in kinds
    for r in cohort:
        for d in r.documents:
            if d.specialty == "Nephrology" and d.kind == "specialist_letter":
                assert r.ckd_stage is not None or r.has("ckd")
            if d.specialty == "Cardiology":
                # Or the echocardiogram of atrial fibrillation that the GP found.
                echo = d.kind == "imaging_report" and r.irregular_from is not None
                assert r.has("heart_failure") or echo
            if d.specialty == "Endocrinology":
                assert r.has("type_2_diabetes")
            assert d.written.date() < CohortSpec(child_share=0.0).as_of
            assert d.written.utcoffset() is not None


def test_a_note_quotes_the_results_and_medicines_of_its_day(cohort) -> None:  # type: ignore[no-untyped-def]
    for r in cohort:
        for d in r.documents:
            if d.kind != "progress_note":
                continue
            if d.id.endswith("-NOTE-1"):  # the note of a new diabetes lists no medicines
                assert all(m.drug in d.text for m in r.taking(d.written.date()))
            for value in d.facts["results"].values():
                assert value in d.text
            if "hba1c_ngsp" in d.facts["results"]:
                pct, ifcc = d.facts["results"]["hba1c_ngsp"], d.facts["results"]["hba1c_ifcc"]
                assert f"HbA1c {pct}% ({ifcc} mmol/mol)" in d.text


def test_letters_never_list_medicines_not_yet_started(cohort) -> None:  # type: ignore[no-untyped-def]
    for r in cohort:
        for d in r.documents:
            if d.kind == "specialist_letter":
                day = d.written.date()
                # Not a medicine a hospital withheld and the GP restarted later: that one
                # was taken before, and may be listed.
                taken = {m.drug for m in r.medications if m.started <= day}
                later = [m.drug for m in r.medications if m.started > day and m.drug not in taken]
                listed = d.text.split("Current medications:")[1].split("Investigations:")[0]
                assert not any(re.search(rf"\b{re.escape(x)}\b", listed) for x in later)


def test_planted_findings_are_in_text_and_facts(cohort) -> None:  # type: ignore[no-untyped-def]
    imaging = [d for r in cohort for d in r.documents if d.kind == "imaging_report"]
    planted = [(d, f) for d in imaging for f in d.facts["findings"]]
    assert planted
    for d, f in planted:
        assert f["actionable"] != f["decoy"]
        body, conclusion = d.text.split("\nConclusion:\n")
        assert f["term"] in body.lower()
        if f["actionable"]:
            assert d.facts["incidental"] == f
        if f["key"] == "solid_renal_lesion":
            assert f"{f['size_cm']} cm solid" in body
            assert ("contrast-enhanced CT" in conclusion) == (f["placement"] == "conclusion")
    for d in imaging:
        if not any(f["actionable"] for f in d.facts["findings"]):
            assert d.facts["incidental"] is None


BASE = [("lv", "LV."), ("valves", "Valves."), ("lengths", "Lengths."), ("echogenicity", "Echo."),
        ("collecting_system", "No hydronephrosis."), ("bladder", "Bladder.")]  # fmt: skip
ROUTINE = [("lv", "Routine."), ("collecting_system", "No obstruction.")]


BASE = [
    *BASE,
    *((slot, f"{slot}.") for slot in ("lungs", "bones", "osteophytes", "discs", "retroperitoneum")),
    ("microscopic", "Naevus."),
    ("margins", "Excised."),
]
STATES = {"reduced", "after_pneumonia", "carcinoma", "benign", "naevus", "aged_55_or_over"}


@pytest.mark.parametrize(
    "study", ["renal_us", "echo", "chest_xray", "knee_xray", "ct_lumbar", "skin_histology"]
)
def test_planted_shares_follow_the_catalogue(study: str) -> None:
    cat, rng, n = catalogue(), random.Random(7), 4000
    planted = [f for _ in range(n) for f in plant(study, rng, BASE, ROUTINE, STATES)[2]]
    actionable = [f for f in planted if f["actionable"]]
    buried = sum(1 for f in actionable if f["placement"] == "findings_only")
    assert abs(len(actionable) / n - cat.studies[study].actionable_share) < 0.02
    assert abs(sum(f["decoy"] for f in planted) / n - cat.studies[study].decoy_share) < 0.03
    # A finding marked `buried = false` is always in the conclusion.
    never = {e.key for e in cat.studies[study].actionable if not e.can_bury}
    can = [f for f in actionable if f["key"] not in never]
    assert not any(f["placement"] == "findings_only" for f in actionable if f["key"] in never)
    assert abs(buried / len(can) - cat.buried_share) < 0.08


def test_buried_actionable_finding_is_not_in_the_conclusion() -> None:
    rng = random.Random(3)
    base = [("lengths", "Lengths."), ("echogenicity", "Echo."),
            ("collecting_system", "No hydronephrosis."), ("bladder", "Bladder.")]  # fmt: skip
    routine = [("kidneys", "Echogenic kidneys."), ("collecting_system", "No obstruction.")]
    buried = 0
    for _ in range(2000):
        _, end, planted = plant("renal_us", rng, base, routine, {"small"})
        actionable = [f for f in planted if f["actionable"]]
        if not actionable:
            continue
        f = actionable[0]
        if f["placement"] == "findings_only":
            buried += 1
            assert f["term"] not in " ".join(end).lower()
        else:
            assert f["term"] in " ".join(end).lower()
        if f["key"] == "hydronephrosis":
            assert "No obstruction." not in end
    assert buried


def test_the_catalogue_rejects_a_template_it_cannot_fill() -> None:
    raw = {
        "shares": {"buried": 0.4, "decoy_in_conclusion": 0.5},
        "x": {
            "actionable": 0.1,
            "decoy": 0.1,
            "decoys": [{"key": "k", "finding": "f", "term": "cyst", "weight": 1,
                        "text": "A {size} cm cyst."}],
        },
    }  # fmt: skip
    with pytest.raises(ValueError, match="placeholders"):
        parse(raw)
    raw["x"]["decoys"][0]["text"] = "A small lesion."  # type: ignore[index]
    with pytest.raises(ValueError, match="term"):
        parse(raw)


def test_imaging_is_sent_as_an_imaging_oru(cohort) -> None:  # type: ignore[no-untyped-def]
    r, d = next((r, d) for r in cohort for d in r.documents if d.kind == "imaging_report")
    segments = encode_imaging(r, d).split("\r")
    obr = next(s for s in segments if s.startswith("OBR|")).split("|")
    assert obr[24] in ("RUS", "CUS", "RAD", "CT") and obr[25] == "F"
    # The reporting doctor is the principal result interpreter (OBR-32), not a filler field.
    assert obr[21] == "" and obr[32].startswith(d.author.provider_number + "&")
    text = [s.split("|") for s in segments if s.startswith("OBX|")]
    assert all(f[2] == "FT" and f[3] == "" for f in text)
    assert segments[0].split("|")[10] == "T"


def _unescape(field: str) -> str:
    out = field.replace("\\.br\\", "\n")
    for code, char in (("\\F\\", "|"), ("\\S\\", "^"), ("\\T\\", "&"), ("\\R\\", "~")):
        out = out.replace(code, char)
    return out.replace("\\E\\", "\\")


def test_letters_are_sent_as_ref_i12(cohort) -> None:  # type: ignore[no-untyped-def]
    letters = [(r, d) for r in cohort for d in r.documents if d.kind in REF_CODES]
    assert {d.kind for _, d in letters} == set(REF_CODES)
    for r, d in letters:
        segments = [s.split("|") for s in encode_letter(r, d).split("\r")]
        # The simplified REF profile's structure (appendix 8, A8.5): no NTE anywhere.
        assert [s[0] for s in segments] == ["MSH", "RF1", "PRD", "PRD", "PID", "OBR", "OBX", "PV1"]
        msh, rf1, author, recipient, _, obr, obx, pv1 = segments
        assert msh[8] == "REF^I12^REF_I12" and msh[9] == d.id and msh[10] == "T"
        assert msh[11].endswith("^HL7AU-OO-REF-SIMPLIFIED-201706&&L")
        assert msh[3] == organisation(d.author.practice) and msh[5] == organisation(r.gp.practice)
        assert rf1[6] == entity(d.id, d.author.practice) and obr[3] == rf1[6]
        assert rf1[3].startswith("DRF^" if d.kind == "discharge_summary" else "GRF^")
        assert author[1] == "AP^Authoring Provider^HL70286"
        assert author[7].split("~")[0] == f"{d.author.provider_number}^AUSHICPR^UPIN"
        assert recipient[1] == "IR^Intended Recipient^HL70286"
        routes = recipient[7].split("~")
        assert routes[0] == f"{r.gp.provider_number}^AUSHICPR^UPIN"
        assert routes[1] == f"{r.gp.hpii}@{ids.hpio_for(r.gp.practice)}^AUSHIC^NPIO"
        assert obr[4].split("^")[0] == REF_CODES[d.kind][0] and obr[24] == "PHY"
        assert obx[3] == "TXT^Display format in text^AUSPDI"
        assert obr[25] == "F" and obx[2] == "FT" and obx[11] == "F"
        assert pv1[2] == "O"
        # The display text is the synthetic marker, a blank line, and the document in ASCII.
        assert _unescape(obx[5]) == f"{SYNTHETIC_NOTE}\n\n{to_ascii(d.text)}"
    sent = [m[0] for m in letter_messages(cohort)]
    assert sent == sorted(sent) and len(sent) == len(letters)


def test_narration_keeps_a_faithful_rewrite(cohort) -> None:  # type: ignore[no-untyped-def]
    d = next(d for r in cohort for d in r.documents if d.kind == "progress_note")

    def faithful(prompt: str) -> str:
        return "Reviewed today. " + d.text

    out = narrate(d, faithful)
    assert out.text.startswith("Reviewed today.")
    assert out.facts["narration"] == "rewritten, facts checked"
    letter, patient = next(
        (d, r.person) for r in cohort for d in r.documents if d.kind == "specialist_letter"
    )
    prompts: list[str] = []

    def renaming(prompt: str) -> str:
        prompts.append(prompt)
        return letter.text.replace(patient.family, "Smith")

    out = narrate(letter, renaming, patient)
    pronouns = {"male": "he/him", "female": "she/her"}.get(patient.gender or "", "they/them")
    assert f"use {pronouns}." in prompts[0]
    assert out.text == letter.text and f"name changed: {patient.family}" in out.facts["narration"]


def test_local_rewriter_speaks_openai_chat_and_drops_thinking() -> None:
    seen: dict[str, object] = {}

    class Server(BaseHTTPRequestHandler):
        def do_POST(self) -> None:
            seen["path"] = self.path
            seen["body"] = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            reply = {"choices": [{"message": {"content": "<think>hm</think>\nBP 142/88."}}]}
            data = json.dumps(reply).encode()
            self.send_response(200)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *args: object) -> None:
            pass

    server = HTTPServer(("127.0.0.1", 0), Server)
    threading.Thread(target=server.handle_request, daemon=True).start()
    rewrite = local_rewriter("m", f"http://127.0.0.1:{server.server_port}/v1/")
    assert rewrite("note") == "BP 142/88."
    server.server_close()
    assert seen["path"] == "/v1/chat/completions"
    assert seen["body"] == {"model": "m", "messages": [{"role": "user", "content": "note"}]}


def test_narration_rejects_a_rewrite_that_changes_a_fact(cohort) -> None:  # type: ignore[no-untyped-def]
    d = next(
        d
        for r in cohort
        for d in r.documents
        if d.kind == "progress_note" and NUMBER.search(d.text)
    )
    first = NUMBER.search(d.text)
    assert first is not None

    def careless(prompt: str) -> str:
        return d.text.replace(first.group(0), "999", 1)

    out = narrate(d, careless)
    assert out.text == d.text
    assert "rejected" in out.facts["narration"] and "999" in out.facts["narration"]


def test_missing_facts_checks_names_sentence_end_numbers_and_characters(cohort) -> None:  # type: ignore[no-untyped-def]
    d = next(d for r in cohort for d in r.documents if d.kind == "specialist_letter")
    patient = next(r.person for r in cohort if d in r.documents)
    names = (patient.given, patient.family)
    assert missing_facts(d, d.text, names) == []
    assert NUMBER.findall("eGFR 27.") == ["27"] and NUMBER.findall("K 4.8.") == ["4.8"]
    renamed = d.text.replace(d.author.family, d.author.family + "x")
    assert f"name changed: {d.author.family}" in missing_facts(d, renamed, names)
    assert f"name changed: {patient.family}" in missing_facts(
        d, d.text.replace(patient.family, "Smith"), names
    )
    # A name is checked only where the template states it as a word ("Ma" is not in "Marginal").
    inside = replace(d, text=f"{d.author.family}ia osteophytes.", facts={})
    assert missing_facts(inside, "Osteophytes.") == []
    assert missing_facts(d, d.text + "\n\u2265 **x**")[-2:] == [
        "characters added: U+2265",
        "markdown added",
    ]


def test_missing_facts_notices_a_dropped_finding(cohort) -> None:  # type: ignore[no-untyped-def]
    for d in (d for r in cohort for d in r.documents if d.facts.get("findings")):
        for f in d.facts["findings"]:
            trimmed = "\n".join(x for x in d.text.splitlines() if f["term"] not in x.lower())
            kind = "incidental finding" if f["actionable"] else "decoy"
            assert f"{kind} dropped: {f['finding']}" in missing_facts(d, trimmed)
        assert missing_facts(replace(d), d.text) == []


def test_a_resolved_condition_is_no_longer_a_problem() -> None:
    """Issue 58: a document lists the conditions current on its day, not every one ever
    recorded. A child's eczema or egg allergy resolves; so would an adult's condition."""
    record = next(r for r in draw_cohort(CohortSpec(seed=2, patients=20, child_share=0.0))
                  if r.has("hypertension"))  # fmt: skip
    entry = next(c for c in record.conditions if c.concept == "hypertension")
    ends = entry.onset + timedelta(days=400)
    record = replace(
        record,
        conditions=tuple(replace(c, resolved=ends) if c is entry else c for c in record.conditions),
    )
    named = CONDITION_NAMES["hypertension"]
    assert any(p.startswith(named) for p in Context(record, ends - timedelta(days=1)).problems())
    assert not any(p.startswith(named) for p in Context(record, ends).problems())


ENDS = date(2024, 6, 1)
ZONE = ZoneInfo("Australia/Sydney")
HIGH_TSH = {"tsh": Result("tsh", 9.0, "mIU/L", 0.4, 4.0, "H")}
READERS = {  # the condition each holds, and what it says while the condition is current
    "asthma plan": (
        "asthma",
        lambda r, d: any(p.startswith("Asthma") for p in condition_plans(r, d)),
    ),
    "TSH plan": ("hypothyroidism", lambda r, d: not result_plans(r, d, HIGH_TSH)),
    "chest film": (
        "heart_failure",
        lambda r, d: "enlarged" in chest_xray(r, random.Random(0), ZONE, d, 1).text,
    ),
    "knee film": (
        "osteoporosis",
        lambda r, d: "osteopenic" in knee_xray(r, random.Random(0), ZONE, d, 1).text,
    ),
}


@pytest.mark.parametrize("reader", READERS)
def test_a_reader_of_the_conditions_follows_the_resolved_date(reader: str) -> None:
    """Issue 58, for the plans and the films: a condition resolved on `ENDS` is held on the
    day before and not on that day."""
    concept, says = READERS[reader]
    adult: PatientRecord = draw_cohort(CohortSpec(seed=2, patients=1, child_share=0.0))[0]
    entry = ConditionEntry(concept, concept, None, ENDS - timedelta(days=900), ENDS)
    record = replace(adult, conditions=(entry,), medications=())
    assert says(record, ENDS - timedelta(days=1)) and not says(record, ENDS)
