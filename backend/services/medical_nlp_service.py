"""
Medical NLP Orchestrator Service.
Coordinates preprocessing, symptom extraction, temporal/duration/severity/frequency/location NER,
safety validation, and structured JSON output without storing raw sensitive text or diagnosing.
"""

from typing import Any, Dict, List
from backend.services.medical_ner_service import (
    extract_body_locations,
    extract_durations,
    extract_frequencies,
    extract_medication_mentions,
    extract_severities,
    extract_temporal_expressions,
    get_symptom_vocabulary,
)
from backend.services.medical_text_preprocessing import preprocess_medical_text
from backend.services.safety_service import check_input_safety
from backend.services.symptom_extraction_service import extract_structured_symptoms

NLP_DISCLAIMER = (
    "This tool extracts information from health-related text for educational and organizational "
    "purposes. It does not diagnose diseases or replace professional medical advice."
)


def analyze_medical_text(raw_text: Any) -> Dict[str, Any]:
    """Run the complete offline Medical NLP extraction pipeline on user health text."""
    prep = preprocess_medical_text(raw_text)
    cleaned_text = prep["cleaned_text"]

    symptoms = extract_structured_symptoms(prep["clauses"])
    durations = extract_durations(cleaned_text)
    severities = extract_severities(cleaned_text)
    frequencies = extract_frequencies(cleaned_text)
    body_locations = extract_body_locations(cleaned_text)
    medication_mentions = extract_medication_mentions(cleaned_text)
    temporal_expressions = extract_temporal_expressions(cleaned_text)

    warnings: List[str] = []
    # Check for emergency keywords ONLY on present/uncertain patient symptoms
    present_or_uncertain_text = " ".join(
        s["original_phrase"]
        for s in symptoms
        if s["subject"] == "patient" and s["status"] in ("present", "uncertain")
    )
    is_safe, block_cat, safe_msg = check_input_safety(present_or_uncertain_text)
    if not is_safe and block_cat == "emergency" and safe_msg:
        warnings.append(safe_msg)

    limitations = [
        "Academic information-extraction prototype using documented vocabulary and clause-scoped rules.",
        "Unlisted medical terms or complex clinical narratives may not be extracted.",
        "No automated diagnosis, clinical validation, or treatment recommendation is performed.",
    ]

    return {
        "status": "success",
        "sentence_count": len(prep["sentences"]),
        "symptoms": symptoms,
        "duration": durations,
        "severity": severities,
        "frequency": frequencies,
        "body_locations": body_locations,
        "medication_mentions": medication_mentions,
        "temporal_expressions": temporal_expressions,
        "warnings": warnings,
        "limitations": limitations,
        "disclaimer": NLP_DISCLAIMER,
    }


def list_supported_symptom_vocabulary() -> Dict[str, Any]:
    """Return documented symptom vocabulary metadata."""
    vocab = get_symptom_vocabulary()
    return {
        "total_normalized_symptoms": len(vocab),
        "vocabulary": vocab,
    }
