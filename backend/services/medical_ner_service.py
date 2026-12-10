"""
Medical Named Entity Recognition (NER) Service.
Extracts explicitly mentioned symptoms (via documented vocabulary + synonyms),
durations, severities, frequencies, body locations, medications, and temporal expressions.
"""

import re
from typing import Any, Dict, List

SYMPTOM_VOCABULARY: Dict[str, List[str]] = {
    "headache": ["headache", "headaches", "head pain", "migraine", "throbbing head"],
    "fever": ["fever", "fevers", "high temperature", "pyrexia", "febrile"],
    "cough": ["cough", "coughing", "dry cough", "wet cough", "productive cough"],
    "chest pain": ["chest pain", "chest discomfort", "chest tightness", "pain in chest"],
    "abdominal pain": ["abdominal pain", "stomach pain", "stomachache", "stomach ache", "belly pain", "tummy ache"],
    "dizziness": ["dizziness", "dizzy", "lightheaded", "lightheadedness", "vertigo"],
    "nausea": ["nausea", "nauseous", "feeling sick", "queasy"],
    "vomiting": ["vomiting", "vomit", "throwing up", "emesis"],
    "fatigue": ["fatigue", "fatigued", "tiredness", "exhaustion", "feeling tired", "weakness"],
    "shortness of breath": ["shortness of breath", "difficulty breathing", "breathlessness", "dyspnea", "hard to breathe"],
    "sore throat": ["sore throat", "throat pain", "scratchy throat"],
    "body ache": ["body ache", "body aches", "muscle pain", "muscle ache", "myalgia", "joint pain"],
    "runny nose": ["runny nose", "nasal congestion", "stuffy nose"],
    "diarrhea": ["diarrhea", "loose stools", "watery stools"],
    "skin rash": ["skin rash", "rash", "hives", "itchy skin"],
    "chills": ["chills", "shivering"],
    "palpitations": ["palpitations", "racing heart", "heart racing"],
    "asthma": ["asthma"],
    "diabetes": ["diabetes", "high blood sugar"],
}

_NUMBER_WORDS = {
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
    "seven": 7, "eight": 8, "nine": 9, "ten": 10, "several": None, "few": None,
}

_DURATION_PATTERNS = [
    r"\bfor\s+(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten|several|a\s+few)\s+(?:hour|hours|day|days|week|weeks|month|months|year|years)\b",
    r"\bsince\s+(?:yesterday|today|this\s+morning|last\s+(?:night|week|month|monday|tuesday|wednesday|thursday|friday|saturday|sunday))\b",
    r"\bfrom\s+last\s+(?:night|week|month|monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b",
    r"\bover\s+the\s+past\s+(?:\d+|few|several)\s+(?:hours|days|weeks|months)\b",
]

_SEVERITY_PATTERNS = [
    ("very severe", r"\bvery\s+severe\b"),
    ("severe", r"\bsevere\b"),
    ("moderate", r"\bmoderate\b"),
    ("mild", r"\bmild\b"),
]

_FREQUENCY_PATTERNS = [
    r"\boccasionally\b",
    r"\bfrequently\b",
    r"\bcontinuously\b",
    r"\bconstantly\b",
    r"\bintermittently\b",
    r"\bevery\s+(?:morning|evening|night|day|hour)\b",
    r"\b(?:once|twice|three\s+times)\s+(?:a\s+day|daily|a\s+week|weekly)\b",
]

_BODY_LOCATIONS = [
    "head", "chest", "abdomen", "stomach", "throat", "back", "lower back",
    "neck", "joint", "joints", "muscle", "muscles", "skin", "nose", "ear", "ears",
]

_MEDICATION_TERMS = [
    "ibuprofen", "paracetamol", "acetaminophen", "aspirin", "metformin",
    "insulin", "inhaler", "antibiotic", "antibiotics", "antihistamine", "naproxen",
]

_TEMPORAL_PATTERNS = [
    r"\byesterday\b",
    r"\btoday\b",
    r"\blast\s+(?:night|week|month|monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b",
    r"\bthis\s+(?:morning|afternoon|evening)\b",
    r"\brecently\b",
]


def get_symptom_vocabulary() -> Dict[str, List[str]]:
    """Return the documented symptom vocabulary and synonym mappings."""
    return {k: list(v) for k, v in SYMPTOM_VOCABULARY.items()}


def find_symptom_mentions_in_clause(clause: str) -> List[Dict[str, Any]]:
    """Find all explicit symptom/condition vocabulary matches in a clause, preferring longest phrase matches."""
    low = clause.lower()
    raw_matches: List[Dict[str, Any]] = []

    for norm_name, synonyms in SYMPTOM_VOCABULARY.items():
        for syn in sorted(synonyms, key=len, reverse=True):
            for m in re.finditer(rf"\b{re.escape(syn)}\b", low):
                raw_matches.append({
                    "normalized_name": norm_name,
                    "original_phrase": clause[m.start():m.end()],
                    "start": m.start(),
                    "end": m.end(),
                })

    # Deduplicate overlapping spans (keep longest span)
    raw_matches.sort(key=lambda x: (x["start"], -(x["end"] - x["start"])))
    accepted: List[Dict[str, Any]] = []
    for cand in raw_matches:
        overlaps = any(
            not (cand["end"] <= a["start"] or cand["start"] >= a["end"])
            for a in accepted
        )
        if not overlaps:
            accepted.append(cand)
    return accepted


def _normalize_duration(phrase: str) -> str:
    low = phrase.lower()
    m = re.search(r"(\d+|one|two|three|four|five|six|seven|eight|nine|ten)\s+(hour|hours|day|days|week|weeks|month|months|year|years)", low)
    if m:
        num_tok, unit = m.group(1), m.group(2)
        num_val = int(num_tok) if num_tok.isdigit() else _NUMBER_WORDS.get(num_tok)
        if num_val is not None:
            unit_norm = unit.rstrip("s") + ("s" if num_val != 1 else "")
            return f"{num_val} {unit_norm}"
    return phrase.strip()


def extract_durations(text: str) -> List[Dict[str, str]]:
    found: List[Dict[str, str]] = []
    seen = set()
    for pat in _DURATION_PATTERNS:
        for m in re.finditer(pat, text, flags=re.IGNORECASE):
            orig = m.group(0).strip()
            key = orig.lower()
            if key not in seen:
                seen.add(key)
                found.append({"original_phrase": orig, "normalized": _normalize_duration(orig)})
    return found


def extract_severities(text: str) -> List[Dict[str, str]]:
    found: List[Dict[str, str]] = []
    seen = set()
    low = text.lower()
    for label, pat in _SEVERITY_PATTERNS:
        for m in re.finditer(pat, low):
            if label == "severe" and any(s["normalized"] == "very severe" for s in found):
                # Skip inner 'severe' match if already covered by 'very severe' at same span
                if re.search(r"\bvery\s+severe\b", low[max(0, m.start() - 5):m.end()]):
                    continue
            orig = text[m.start():m.end()].strip()
            if label not in seen:
                seen.add(label)
                found.append({"original_phrase": orig, "normalized": label})
    return found


def extract_frequencies(text: str) -> List[Dict[str, str]]:
    found: List[Dict[str, str]] = []
    seen = set()
    for pat in _FREQUENCY_PATTERNS:
        for m in re.finditer(pat, text, flags=re.IGNORECASE):
            orig = m.group(0).strip()
            if orig.lower() not in seen:
                seen.add(orig.lower())
                found.append({"original_phrase": orig, "normalized": orig.lower()})
    return found


def extract_body_locations(text: str) -> List[str]:
    low = text.lower()
    found: List[str] = []
    for loc in _BODY_LOCATIONS:
        if re.search(rf"\b{re.escape(loc)}\b", low):
            if loc not in found:
                found.append(loc)
    return found


def extract_medication_mentions(text: str) -> List[str]:
    low = text.lower()
    found: List[str] = []
    for med in _MEDICATION_TERMS:
        if re.search(rf"\b{re.escape(med)}\b", low):
            if med not in found:
                found.append(med)
    return found


def extract_temporal_expressions(text: str) -> List[str]:
    found: List[str] = []
    seen = set()
    for pat in _TEMPORAL_PATTERNS:
        for m in re.finditer(pat, text, flags=re.IGNORECASE):
            orig = m.group(0).strip()
            if orig.lower() not in seen:
                seen.add(orig.lower())
                found.append(orig)
    return found
