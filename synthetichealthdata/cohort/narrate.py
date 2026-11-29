"""Optional: rewrite a templated document in freer clinical prose with a local language model.

The model only rewords. The facts come from the record and stay in the facts sidecar. A
rewrite is accepted only if it keeps every number, medicine, allergy and problem the template states
and adds no number of its own. Otherwise the template text is kept, and the document says
why. That way a model can make the text read like a person wrote it, but it can never change
a result, invent a code or drop an incidental finding.

Only local models are used here (ollama). The documents are synthetic, but keeping
generation local means no account or key is needed.
"""

from __future__ import annotations

import re
from dataclasses import replace
from typing import Protocol

from synthetichealthdata.cohort.model import Document

NUMBER = re.compile(r"(?<![\w.])\d+(?:\.\d+)?(?![\w.])")
INSTRUCTIONS = """Rewrite the following {kind} as an experienced Australian {author} would write it,
in natural clinical prose with Australian spelling and the usual abbreviations. Keep every
number, date, medicine, dose, diagnosis and finding exactly as given. Do not add any number,
code, result, medicine or finding that is not in the text. Keep the same sections. Answer with
the rewritten text only.

{text}
"""


class Rewriter(Protocol):
    def __call__(self, prompt: str) -> str: ...


def ollama_rewriter(model: str) -> Rewriter:
    import ollama  # type: ignore[import-not-found]  # optional: uv sync --extra generate

    def rewrite(prompt: str) -> str:
        reply = ollama.generate(model=model, prompt=prompt, stream=False)["response"]
        return re.sub(r"<think>.*?</think>", "", str(reply), flags=re.DOTALL).strip()

    return rewrite


def missing_facts(doc: Document, text: str) -> list[str]:
    """What a rewrite lost or added, compared with the templated text ([] if nothing)."""
    problems: list[str] = []
    original = set(NUMBER.findall(doc.text))
    rewritten = set(NUMBER.findall(text))
    if lost := sorted(original - rewritten):
        problems.append("numbers dropped: " + ", ".join(lost))
    if added := sorted(rewritten - original):
        problems.append("numbers added: " + ", ".join(added))
    lowered = text.lower()
    for medicine in doc.facts.get("medications", []):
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
    for action in doc.facts.get("gp_actions", []):
        if action["term"].lower() not in lowered:
            problems.append(f"GP action dropped: {action['key']}")
    for finding in doc.facts.get("findings", []):
        if finding["term"].lower() not in lowered:
            kind = "incidental finding" if finding["actionable"] else "decoy"
            problems.append(f"{kind} dropped: {finding['finding']}")
    return problems


AUTHORS = {
    "progress_note": "general practitioner",
    "specialist_letter": "specialist physician",
    "imaging_report": "radiologist",
    "pathology_report": "pathologist",
    "discharge_summary": "hospital resident medical officer",
}


def narrate(doc: Document, rewrite: Rewriter) -> Document:
    prompt = INSTRUCTIONS.format(
        kind=doc.title.lower(), author=AUTHORS.get(doc.kind, "clinician"), text=doc.text
    )
    text = rewrite(prompt)
    problems = missing_facts(doc, text)
    if problems:
        return replace(
            doc,
            facts={**doc.facts, "narration": "template; rewrite rejected: " + "; ".join(problems)},
        )
    return replace(doc, text=text, facts={**doc.facts, "narration": "rewritten, facts checked"})
