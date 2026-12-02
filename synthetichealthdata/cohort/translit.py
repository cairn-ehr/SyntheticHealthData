"""Names in ASCII, as an Australian HL7 v2 message must carry them.

The ADRM allows only ASCII 32 to 126 in a message unless two sites agree otherwise
(HL7au:00048.1), its simplified REF profile allows nothing else (appendix 8, A8.6), and it
forbids the escape sequences that could carry other characters (section 3.1.1.5 and 3.1.1.6).
So a message carries a name as Medicare prints it on a card: in unaccented Latin letters. The
record keeps the name as the person writes it.

Accents are dropped by Unicode decomposition. Letters that do not decompose, and the Greek and
Cyrillic alphabets, are romanised from the tables below (Greek after ELOT 743, Cyrillic after
the BGN/PCGN system, both simplified). A character outside them becomes "?". The bundled name
lists hold ASCII names only, so the tables serve a name that comes from elsewhere.
"""

from __future__ import annotations

import unicodedata

LATIN = {
    "ð": "d", "đ": "d", "ø": "o", "ł": "l", "ı": "i", "ĸ": "k", "ß": "ss", "æ": "ae",
    "œ": "oe", "þ": "th",
}  # fmt: skip
GREEK = {
    "α": "a", "β": "v", "γ": "g", "δ": "d", "ε": "e", "ζ": "z", "η": "i", "θ": "th",
    "ι": "i", "κ": "k", "λ": "l", "μ": "m", "ν": "n", "ξ": "x", "ο": "o", "π": "p",
    "ρ": "r", "σ": "s", "ς": "s", "τ": "t", "υ": "y", "φ": "f", "χ": "ch", "ψ": "ps",
    "ω": "o",
}  # fmt: skip
CYRILLIC = {
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ж": "zh", "з": "z",
    "и": "i", "й": "y", "к": "k", "л": "l", "м": "m", "н": "n", "о": "o", "п": "p",
    "р": "r", "с": "s", "т": "t", "у": "u", "ф": "f", "х": "kh", "ц": "ts", "ч": "ch",
    "ш": "sh", "щ": "shch", "ъ": "", "ы": "y", "ь": "", "э": "e", "ю": "yu", "я": "ya",
}  # fmt: skip
PUNCTUATION = {
    "\u2013": "-", "\u2014": "-", "\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"',
    "\u2026": "...", "\u2265": ">=", "\u2264": "<=", "\u00d7": "x", "\u00b0": " degrees ",
    "\u00b5": "u", "\u00b2": "2", "\u00a0": " ",
}  # fmt: skip
"""Dashes, quotation marks, the ellipsis, comparison signs, the multiplication and degree
signs, the micro sign, superscript two and the no-break space."""
LETTERS = LATIN | GREEK | CYRILLIC


WHOLE = {"й": "y", "Й": "Y"}
"""Letters that Unicode would decompose into another letter and an accent, but that are a
letter of their own: Cyrillic short i."""
DIGRAPHS = {"ου": "ou", "αυ": "av", "ευ": "ev"}
"""Greek vowel pairs that are romanised together (ELOT 743)."""


def _cased(roman: str, like: str) -> str:
    return roman.capitalize() if like[:1].isupper() else roman


def to_ascii(text: str) -> str:
    """`text` in ASCII 32 to 126, keeping carriage returns and line feeds."""
    if text.isascii():
        return text
    for mark, plain in (PUNCTUATION | WHOLE).items():
        text = text.replace(mark, plain)
    # Decompose, drop the accents, then romanise what is left.
    bare = "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c))
    out: list[str] = []
    i = 0
    while i < len(bare):
        c = bare[i]
        pair = bare[i : i + 2]
        if c.isascii():
            out.append(c)
        elif pair.lower() in DIGRAPHS:
            out.append(_cased(DIGRAPHS[pair.lower()], pair))
            i += 1
        elif c.lower() in LETTERS:
            out.append(_cased(LETTERS[c.lower()], c))
        else:
            out.append("?")
        i += 1
    return "".join(out)
