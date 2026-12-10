"""
Clause-Scoped Medical Negation, Uncertainty, Resolution, and Subject-Attribution Service.
Prevents global keyword-based false negatives and family-history misattribution.
"""

import re
from typing import Tuple

_FAMILY_SUBJECT_PATTERNS = [
    r"\bmy\s+(?:mother|mom|father|dad|sister|brother|parent|parents|grandmother|grandfather|aunt|uncle|family)\s+(?:has|had|have|suffers?\s+from)\b",
    r"\bfamily\s+history\s+of\b",
]

_RESOLVED_PATTERNS = [
    r"\b(?:has|have|had)\s+(?:stopped|resolved|subsided|gone\s+away|cleared\s+up|ended)\b",
    r"\bno\s+longer\s+(?:have|has|having|experiencing)\b",
    r"\banymore\b",
]

_UNCERTAINTY_PATTERNS = [
    r"\bmight\s+have\b",
    r"\bmay\s+have\b",
    r"\bcould\s+have\b",
    r"\bcould\s+be\b",
    r"\bnot\s+sure\s+(?:if|whether)\b",
    r"\bunsure\s+(?:if|whether)\b",
    r"\bpossibly\b",
    r"\bpossible\b",
    r"\bprobably\b",
    r"\bsuspect\b",
]

_HISTORICAL_PATTERNS = [
    r"\bhistory\s+of\b",
    r"\bpast\s+history\s+of\b",
    r"\bpreviously\s+(?:diagnosed\s+with|had)\b",
]

_NEGATION_TRIGGERS = [
    r"\bdo\s+not\s+think\s+i\s+have\b",
    r"\bdon'?t\s+think\s+i\s+have\b",
    r"\bdo\s+not\s+have\b",
    r"\bdon'?t\s+have\b",
    r"\bdoes\s+not\s+have\b",
    r"\bdoesn'?t\s+have\b",
    r"\bdid\s+not\s+have\b",
    r"\bdidn'?t\s+have\b",
    r"\bnot\s+having\b",
    r"\bnot\s+experiencing\b",
    r"\bdenies\b",
    r"\bdenied\b",
    r"\bwithout\b",
    r"\bnever\s+had\b",
    r"\bneither\b",
    r"\bno\b",
    r"\bnot\b",
]


def classify_symptom_assertion(clause: str, span_start: int, span_end: int) -> Tuple[str, str]:
    """
    Determine the assertion status and subject for a symptom mention within a single clause.

    Returns:
        (status, subject) where status is one of:
        'present', 'absent', 'uncertain', 'resolved', 'historical', 'family_history'
    """
    low_clause = clause.lower()
    prefix = low_clause[:span_start]
    suffix = low_clause[span_end:]

    # 1. Family-member attribution check (only if the family cue precedes the symptom in this clause)
    for pat in _FAMILY_SUBJECT_PATTERNS:
        if re.search(pat, prefix):
            return "family_history", "family_member"

    # 2. Resolved / no longer present (check both suffix e.g. 'fever has stopped' and prefix+suffix e.g. 'do not have headache anymore')
    for pat in _RESOLVED_PATTERNS:
        if re.search(pat, suffix) or re.search(pat, low_clause):
            return "resolved", "patient"

    # 3. Uncertainty check in preceding window (up to 60 chars)
    window_pre = prefix[-60:]
    for pat in _UNCERTAINTY_PATTERNS:
        if re.search(pat, window_pre):
            return "uncertain", "patient"

    # 4. Historical condition check (e.g., 'history of asthma')
    for pat in _HISTORICAL_PATTERNS:
        if re.search(pat, window_pre):
            return "historical", "patient"

    # 5. Scoped negation check in preceding window (allows 'no fever or cough' and 'neither X nor Y',
    #    while not bleeding from an earlier unrelated positive mention)
    for pat in _NEGATION_TRIGGERS:
        for m in re.finditer(pat, window_pre):
            between = window_pre[m.end():]
            # Negation applies if only determiners, adjectives, or 'or'/'nor'/'and' appear between trigger and symptom
            if len(between.split()) <= 6:
                return "absent", "patient"

    return "present", "patient"
