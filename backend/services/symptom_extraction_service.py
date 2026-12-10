"""
Structured Symptom Extraction Service.
Combines documented-vocabulary NER with clause-scoped negation, uncertainty,
resolution, and subject-attribution classification.
"""

import re
from typing import Any, Dict, List, Optional
from backend.services.medical_ner_service import find_symptom_mentions_in_clause
from backend.services.negation_detection_service import classify_symptom_assertion

_LOCAL_SEVERITY_PATTERNS = [
    ("very severe", r"\bvery\s+severe\b"),
    ("severe", r"\bsevere\b"),
    ("moderate", r"\bmoderate\b"),
    ("mild", r"\bmild\b"),
]


def _extract_local_severity(clause: str, span_start: int) -> Optional[str]:
    """Bind severity only when explicitly stated immediately before the symptom mention."""
    pre = clause[max(0, span_start - 25):span_start].lower()
    for label, pat in _LOCAL_SEVERITY_PATTERNS:
        if re.search(pat, pre):
            return label
    return None


_ANAPHORIC_RESOLVED_RE = re.compile(
    r"\b(?:it|that|this|they|symptoms?)\s+(?:has|have|had)?\s*(?:resolved|stopped|subsided|gone\s+away|cleared\s+up|ended)\b",
    flags=re.IGNORECASE,
)


def extract_structured_symptoms(clauses: List[Dict[str, str]]) -> List[Dict[str, Any]]:
    """Extract normalized symptoms with assertion status, subject, local severity, and context."""
    extracted: List[Dict[str, Any]] = []
    seen = set()

    for idx, item in enumerate(clauses):
        sentence = item["sentence"]
        clause = item["clause"]
        next_clause_same_sent = (
            clauses[idx + 1]["clause"]
            if idx + 1 < len(clauses) and clauses[idx + 1]["sentence"] == sentence
            else ""
        )
        mentions = find_symptom_mentions_in_clause(clause)
        for m in mentions:
            status, subject = classify_symptom_assertion(clause, m["start"], m["end"])
            if status == "present" and next_clause_same_sent and _ANAPHORIC_RESOLVED_RE.search(next_clause_same_sent):
                status = "resolved"
            local_sev = _extract_local_severity(clause, m["start"])
            key = (m["normalized_name"], status, subject)
            if key in seen:
                continue
            seen.add(key)
            extracted.append({
                "original_phrase": m["original_phrase"],
                "normalized_name": m["normalized_name"],
                "status": status,
                "subject": subject,
                "severity": local_sev,
                "confidence": None,
                "extraction_method": "documented_vocabulary",
                "context": sentence,
            })

    return extracted
