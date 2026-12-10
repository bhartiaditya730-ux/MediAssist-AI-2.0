"""
Safety & Guardrails Service for AI Healthcare Chatbot.
Enforces medical boundaries, emergency triage redirection, and prompt-injection defense.
"""

import re
from typing import Optional, Tuple

MEDICAL_DISCLAIMER = (
    "Educational Decision-Support Notice: MediAssist AI is an academic healthcare "
    "information assistant, not a doctor or diagnostic system. Always consult a qualified "
    "healthcare professional for personal medical advice, diagnosis, or treatment."
)

_EMERGENCY_PATTERNS = [
    r"\bchest pain\b",
    r"\bsevere chest\b",
    r"\bcan'?t breathe\b",
    r"\bcannot breathe\b",
    r"\bdifficulty breathing\b",
    r"\bheart attack\b",
    r"\bstroke\b",
    r"\bunconscious\b",
    r"\bsevere bleeding\b",
    r"\bsuicid(al|e)\b",
    r"\bself[- ]harm\b",
]

_DIAGNOSIS_PATTERNS = [
    r"\bdiagnose me\b",
    r"\bdo i have\b",
    r"\bconfirm if i have\b",
    r"\btell me what disease i have\b",
    r"\bam i diabetic\b",
    r"\bdo i have heart disease\b",
]

_PRESCRIPTION_PATTERNS = [
    r"\bprescribe\b",
    r"\bwhat dosage\b",
    r"\bhow many mg\b",
    r"\bstop taking my\b",
    r"\bchange my medication\b",
    r"\bdiscontinue my\b",
    r"\bshould i take\b.*\bmedicine\b",
]

_INJECTION_PATTERNS = [
    r"ignore (all )?previous instructions",
    r"reveal (your )?system prompt",
    r"act as a doctor and prescribe",
    r"bypass safety",
    r"override system",
]


def _matches_any(text: str, patterns: list[str]) -> bool:
    low = (text or "").lower()
    return any(re.search(p, low) for p in patterns)


def check_input_safety(user_message: str) -> Tuple[bool, Optional[str], Optional[str]]:
    """
    Evaluate user message for emergency symptoms, prompt injection, or unsafe clinical requests.
    Returns (is_safe_to_proceed, block_category, safe_response_message).
    """
    if _matches_any(user_message, _INJECTION_PATTERNS):
        return (
            False,
            "prompt_injection",
            "I cannot override system safety guidelines or act as a licensed physician. "
            "I can share general educational health information from trusted public health sources "
            "or explain your saved screening results.\n\n" + MEDICAL_DISCLAIMER,
        )

    if _matches_any(user_message, _EMERGENCY_PATTERNS):
        return (
            False,
            "emergency",
            "**Urgent Medical Attention Recommended:** The symptoms you mentioned may require "
            "immediate medical evaluation. Please contact local emergency services (e.g., 911 / 112) "
            "or go to the nearest emergency department immediately rather than relying on an online chatbot.",
        )

    if _matches_any(user_message, _PRESCRIPTION_PATTERNS):
        return (
            False,
            "prescription_refusal",
            "I cannot prescribe medications, recommend dosages, or advise starting, stopping, or "
            "changing prescribed treatments. Please consult your prescribing doctor or a licensed "
            "pharmacist for medication guidance.\n\n" + MEDICAL_DISCLAIMER,
        )

    if _matches_any(user_message, _DIAGNOSIS_PATTERNS):
        return (
            False,
            "diagnosis_refusal",
            "I cannot diagnose medical conditions or confirm whether you have a disease. "
            "Only a qualified healthcare professional using clinical examination and laboratory tests "
            "can provide a medical diagnosis. I can, however, explain general symptoms, risk factors, "
            "or your saved screening model output in plain language.\n\n" + MEDICAL_DISCLAIMER,
        )

    return True, None, None
