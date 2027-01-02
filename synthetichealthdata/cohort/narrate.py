"""Optional: rewrite a templated document in freer clinical prose with a local language model.

The model only rewords. The facts come from the record and stay in the facts sidecar. A rewrite
is accepted only if it keeps every number, name, medicine, allergy and problem the template
states (and a discharge summary's diagnosis, and in a nurse's note each dose's brand, number,
batch and site together, and every centile), and adds no number, no brand and no character the
template does not use. Otherwise the template text is kept, and the document says why. That way
a model can make the text read like a person wrote it, but it can never change a result, invent a
code or drop an incidental finding.

Only local models are used here, through any OpenAI-compatible server (oMLX, ollama, LM
Studio, llama.cpp, vLLM). The documents are synthetic, but keeping generation local means no
account or key is needed.
"""

from __future__ import annotations

import json
import re
import urllib.request
from collections import Counter
from dataclasses import replace
from typing import Protocol

from synthetichealthdata.cohort import childdata
from synthetichealthdata.cohort.model import Document, Person

# A full stop after a number ends the sentence; only a digit after it makes a decimal.
NUMBER = re.compile(r"(?<![\w.])\d+(?:\.\d+)?(?!\w|\.\d)")
ORDINAL = re.compile(r"\b\d+(?:st|nd|rd|th)\b")
# A vaccine in a nurse's "Outstanding:" line: "(Infanrix hexa dose 2, Diphtheria, tetanus dose 4)",
# whose label may hold parentheses of its own ("varicella (chickenpox)").
OWED = re.compile(r"(?:\(|, )((?:[^()]|\([^()]*\))+?) dose \d+")
DOSE = re.compile(r"\bdose \d+\b")
INSTRUCTIONS = """You are an experienced Australian {author}. Rewrite the {kind} below the way
you would really write it: in your own words and your usual layout. You may turn lists into
sentences, merge or reorder sections and vary the phrasing. Use Australian spelling. Where
you refer to the patient with a pronoun, use {pronouns}.

A program checks your text against the original, so:
- Copy every number and date exactly as written, in the same format. Add no number of your own.
- Keep every name of a person or an organisation exactly as spelled.
- Name every medicine, vaccine, allergy, problem, result and finding in the same words as the
  original, and keep every batch and injection site. Keep a vaccine's brand, dose number, batch
  and site together in one sentence. You may add an abbreviation after a term, never instead of
  it.
- Add no medicine, result, finding, code or advice that is not in the original.
- Plain text only: no markdown, no bold, no special symbols. Keep units as written.

Answer with the rewritten text only.

{text}
"""


class Rewriter(Protocol):
    def __call__(self, prompt: str) -> str: ...


def local_rewriter(model: str, base_url: str) -> Rewriter:
    """Ask an OpenAI-compatible chat endpoint at base_url (for example http://127.0.0.1:8000/v1)."""
    url = base_url.rstrip("/") + "/chat/completions"

    def rewrite(prompt: str) -> str:
        body = {"model": model, "messages": [{"role": "user", "content": prompt}]}
        request = urllib.request.Request(
            url, json.dumps(body).encode(), {"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(request, timeout=600) as response:
            reply = json.load(response)["choices"][0]["message"]["content"] or ""
        # Some servers return a reasoning model's thinking inline rather than in its own field.
        return re.sub(r"<think>.*?</think>", "", str(reply), flags=re.DOTALL).strip()

    return rewrite


def _says(text: str, name: str) -> bool:
    return re.search(rf"\b{re.escape(name)}\b", text) is not None


def missing_facts(doc: Document, text: str, names: tuple[str, ...] = ()) -> list[str]:
    """What a rewrite lost or added, compared with the templated text ([] if nothing).

    names: the patient's names, which the document does not carry; the author's and the
    recipient's are taken from it. Only the names the template states are checked."""
    problems: list[str] = []
    people = [n for c in (doc.author, doc.recipient) if c for n in (c.given, c.family)]
    for name in dict.fromkeys(n for n in (*names, *people) if n and _says(doc.text, n)):
        if not _says(text, name):
            problems.append(f"name changed: {name}")
    if added := sorted({c for c in text if not c.isascii()} - set(doc.text)):
        problems.append("characters added: " + " ".join(f"U+{ord(c):04X}" for c in added))
    if "**" in text and "**" not in doc.text:
        problems.append("markdown added")
    original = set(NUMBER.findall(doc.text))
    rewritten = set(NUMBER.findall(text))
    if lost := sorted(original - rewritten):
        problems.append("numbers dropped: " + ", ".join(lost))
    if added := sorted(rewritten - original):
        problems.append("numbers added: " + ", ".join(added))
    lowered = text.lower()
    continued = [line for line in (doc.facts.get("continued"),) if line]
    for medicine in [*doc.facts.get("medications", []), *continued]:
        drug = medicine.split(" ")[0].lower()
        if drug not in lowered:
            problems.append(f"medicine dropped: {drug}")
    for allergy in doc.facts.get("allergies", []):
        substance = allergy.split(" (")[0].lower()
        if substance not in lowered:
            problems.append(f"allergy dropped: {substance}")
    for problem in doc.facts.get("problems", []):
        name = problem.split(" (since")[0].split(" stage")[0].lower()
        if name not in lowered:
            problems.append(f"problem dropped: {name}")
    if smoking := doc.facts.get("smoking"):
        status = smoking.split(" (")[0]
        if status not in lowered:
            problems.append(f"smoking status dropped: {status}")
    for action in doc.facts.get("gp_actions", []):
        if action["term"].lower() not in lowered:
            problems.append(f"GP action dropped: {action['key']}")
    for finding in doc.facts.get("findings", []):
        if finding["term"].lower() not in lowered:
            kind = "incidental finding" if finding["actionable"] else "decoy"
            problems.append(f"{kind} dropped: {finding['finding']}")
    # A discharge summary's diagnosis up to a comma, semicolon or bracket (most have none, so
    # all of it), a hyphen read as a space (#83).
    for holder in ("emergency", "ward", "admission"):
        if diagnosis := doc.facts.get(holder, {}).get("diagnosis"):
            head = re.split(r"[,;(]", diagnosis)[0].strip().lower()
            if head.replace("-", " ") not in lowered.replace("-", " "):
                problems.append(f"diagnosis dropped: {head}")
    if (new := doc.facts.get("new_condition")) and new["term"] not in lowered:
        problems.append(f"new condition dropped: {new['term']}")
    if "immunisations" in doc.facts:
        problems += _vaccine_facts(doc, text)
    return problems


def _vaccine_facts(doc: Document, text: str) -> list[str]:
    """What a rewrite of a nurse's note lost or changed: the brand, number, batch and site of a
    dose given, which must stay together in one line or sentence; a centile (NUMBER skips "16th"
    and "GW5566"); a dose number; a vaccine the note names as outstanding; that a dose is overdue
    or outstanding; or a brand it names that the note does not.

    shortcut: a rewrite that puts two doses in one sentence can still swap their sides or batches,
    and a renamed label is not seen; add each dose's label to the facts to close both."""
    problems: list[str] = []
    lowered, template = text.lower(), doc.text.lower()
    parts = re.split(r"\n|[.;](?=\s|$)", lowered)
    for dose in doc.facts["immunisations"]:
        stated = (dose["brand"], f"dose {dose['dose']}", dose["batch"], dose["site"])
        wanted = [x.lower() for x in stated if x]
        if not any(all(x in part for x in wanted) for part in parts):
            problems.append(f"dose changed: {dose['brand']} dose {dose['dose']}")
    for brand in childdata.brands():
        if brand.lower() in lowered and brand.lower() not in template:
            problems.append(f"brand added: {brand}")
    if Counter(DOSE.findall(template)) != Counter(DOSE.findall(lowered)):
        problems.append("dose numbers changed")
    before, after = Counter(ORDINAL.findall(doc.text)), Counter(ORDINAL.findall(text))
    if lost := sorted(before - after):
        problems.append("centiles dropped: " + ", ".join(lost))
    if added := sorted(after - before):
        problems.append("centiles added: " + ", ".join(added))
    for phrase in ("below the 1st", "above the 99th", "overdue", "outstanding"):
        if phrase in template and phrase not in lowered:
            problems.append(f"dropped: {phrase}")
    line = next((x for x in doc.text.splitlines() if x.startswith("Outstanding:")), "")
    for name in dict.fromkeys(OWED.findall(line)):
        if name.lower() not in lowered:
            problems.append(f"outstanding dose dropped: {name}")
    return problems


AUTHORS = {
    "progress_note": "general practitioner",
    "specialist_letter": "specialist physician",
    "imaging_report": "radiologist",
    "pathology_report": "pathologist",
    "discharge_summary": "hospital resident medical officer",
}
# Who signs a document of this kind from this specialty, where AUTHORS is wrong for it: a
# child's letters and summaries (#78). The adults' letters and summaries keep AUTHORS.
SIGNED_BY = {
    ("specialist_letter", "Orthopaedics"): "orthopaedic registrar",  # the fracture clinic
    ("specialist_letter", "Paediatrics"): "consultant paediatrician",
    ("specialist_letter", "Paediatric Endocrinology"): "paediatric endocrinologist",
    ("discharge_summary", "Paediatrics"): "paediatric resident",  # the ward
    ("discharge_summary", "Emergency medicine"): "emergency medicine registrar",
}


PRONOUNS = {"male": "he/him", "female": "she/her"}


def narrate(doc: Document, rewrite: Rewriter, patient: Person | None = None) -> Document:
    """patient: whom the document is about, for the names to keep and the pronouns to use."""
    gender = patient and (patient.gender or patient.sex)
    nurse = doc.author.role == "practice_nurse"
    author = SIGNED_BY.get((doc.kind, doc.specialty or ""), AUTHORS.get(doc.kind, "clinician"))
    prompt = INSTRUCTIONS.format(
        kind="immunisation note" if nurse else doc.title.lower(),
        author="practice nurse" if nurse else author,
        pronouns=PRONOUNS.get(gender or "", "they/them"),
        text=doc.text,
    )
    names = (patient.given, patient.family, patient.preferred_name or "") if patient else ()
    text = "\n".join(line.rstrip() for line in rewrite(prompt).splitlines())
    problems = missing_facts(doc, text, names)
    if problems:
        return replace(
            doc,
            facts={**doc.facts, "narration": "template; rewrite rejected: " + "; ".join(problems)},
        )
    return replace(doc, text=text, facts={**doc.facts, "narration": "rewritten, facts checked"})
