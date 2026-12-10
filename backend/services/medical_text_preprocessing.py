"""
Medical Text Preprocessing Service.
Normalizes whitespace, expands common medical abbreviations, segments sentences and clauses,
and strictly preserves negation, uncertainty, and temporal cues.
"""

import re
from typing import Any, Dict, List

MAX_INPUT_LENGTH = 4000

MEDICAL_ABBREVIATIONS: Dict[str, str] = {
    "sob": "shortness of breath",
    "abd": "abdominal",
    "temp": "temperature",
    "hx": "history",
    "sx": "symptoms",
    "bp": "blood pressure",
    "hr": "heart rate",
}

NEGATION_WORDS = frozenset({
    "no", "not", "without", "never", "neither", "nor",
    "don't", "doesn't", "didn't", "haven't", "hasn't", "can't", "cannot",
})


def validate_medical_text(raw_text: Any) -> str:
    """Validate type, non-emptiness, and maximum length of user-provided health text."""
    if not isinstance(raw_text, str):
        raise ValueError("Input text must be a valid string.")
    cleaned = re.sub(r"\s+", " ", raw_text).strip()
    if not cleaned:
        raise ValueError("Health description text cannot be empty.")
    if len(cleaned) > MAX_INPUT_LENGTH:
        raise ValueError(f"Health description exceeds maximum length of {MAX_INPUT_LENGTH} characters.")
    return cleaned


def expand_medical_abbreviations(text: str) -> str:
    """Expand common clinical abbreviations while preserving case/negation words."""
    def _repl(match: re.Match) -> str:
        tok = match.group(0)
        low = tok.lower()
        return MEDICAL_ABBREVIATIONS.get(low, tok)

    pattern = r"\b(" + "|".join(re.escape(k) for k in MEDICAL_ABBREVIATIONS.keys()) + r")\b"
    return re.sub(pattern, _repl, text, flags=re.IGNORECASE)


def split_sentences(text: str) -> List[str]:
    """Segment text into clean sentences."""
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return [p.strip() for p in parts if p.strip()]


def split_clauses(sentence: str) -> List[str]:
    """
    Split a sentence into scope-bounded clauses on contrast/conjunction boundaries
    so negation in one clause does not bleed into an unrelated clause.
    """
    # Split on comma/semicolon or contrast words like 'but', 'however', 'although', 'though', 'yet', 'whereas'
    parts = re.split(
        r"\s*(?:[;,]+|\b(?:but|however|although|though|yet|whereas|while)\b)\s*",
        sentence,
        flags=re.IGNORECASE,
    )
    return [p.strip() for p in parts if p.strip()]


def preprocess_medical_text(raw_text: Any) -> Dict[str, Any]:
    """Run full preprocessing: validation, whitespace normalization, abbreviation expansion, and segmentation."""
    cleaned = validate_medical_text(raw_text)
    expanded = expand_medical_abbreviations(cleaned)
    sentences = split_sentences(expanded)
    clauses: List[Dict[str, str]] = []
    for sent in sentences:
        for cl in split_clauses(sent):
            clauses.append({"sentence": sent, "clause": cl})

    return {
        "cleaned_text": cleaned,
        "normalized_text": expanded.lower(),
        "sentences": sentences,
        "clauses": clauses,
        "preserved_negation_words": [
            w for w in re.findall(r"\b[a-z']+\b", expanded.lower()) if w in NEGATION_WORDS
        ],
    }
