"""
Contextual Medical NLP Service (Hybrid PubMedBERT + Task 16 Contextual Rules).
Never allows the transformer to silently override Task 16 negation, temporal,
resolution, or family-history attribution rules.
"""

from typing import Any, Dict, List
from backend.services.medical_nlp_service import NLP_DISCLAIMER, analyze_medical_text
from backend.services.transformer_classification_service import classify_medical_text
from backend.services.transformer_ner_service import extract_transformer_ner


def analyze_with_transformer_context(raw_text: Any) -> Dict[str, Any]:
    """
    Combine PubMedBERT sequence classification and BIO NER with Task 16
    negation, uncertainty, temporal, and family-attribution safeguards.
    """
    rule_res = analyze_medical_text(raw_text)
    cls_res = classify_medical_text(raw_text)
    ner_res = extract_transformer_ner(raw_text)

    # Cross-check transformer entities against Task 16 negation/resolved/family_history flags
    non_present_mentions = [
        s for s in rule_res["symptoms"]
        if s["status"] in ("absent", "uncertain", "resolved", "historical", "family_history")
    ]
    contextual_flags: List[str] = []
    review_required = False
    if non_present_mentions and ner_res["entities"]:
        review_required = True
        contextual_flags.append(
            "Transformer NER detects surface entity spans regardless of negation/family context; "
            "Task 16 contextual rules govern Present/Absent/Uncertain/Resolved/Family-History status."
        )

    return {
        "status": "success",
        "transformer_classification": cls_res,
        "transformer_ner": ner_res,
        "contextual_rule_analysis": rule_res,
        "review_required": review_required,
        "contextual_flags": contextual_flags,
        "disclaimer": NLP_DISCLAIMER,
    }
