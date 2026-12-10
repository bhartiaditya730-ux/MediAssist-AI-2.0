"""
Comparison Service: Task 16 (Rule-Based Medical NLP) vs Task 18 (PubMedBERT Transformer NLP).
Reports actual evaluation metrics and side-by-side latency/capability differences.
"""

import json
import os
import time
from typing import Any, Dict, List

from backend.services.medical_nlp_service import analyze_medical_text
from backend.services.transformer_medical_nlp_service import analyze_with_transformer_context

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
EVAL_DIR = os.path.join(PROJECT_ROOT, "experiments", "user_projects", "transformer_healthcare_nlp", "evaluation")
CFG_DIR = os.path.join(PROJECT_ROOT, "experiments", "user_projects", "transformer_healthcare_nlp", "configs")


def get_transformer_evaluation_summary() -> Dict[str, Any]:
    """Load saved PubMedBERT BC5CDR evaluation metrics and training configuration."""
    cls_path = os.path.join(EVAL_DIR, "classification_eval.json")
    ner_path = os.path.join(EVAL_DIR, "ner_eval.json")
    cfg_path = os.path.join(CFG_DIR, "training_config.json")

    if not (os.path.exists(cls_path) and os.path.exists(ner_path)):
        raise FileNotFoundError("Transformer evaluation reports have not been generated yet.")

    with open(cls_path, "r", encoding="utf-8") as f:
        cls_eval = json.load(f)
    with open(ner_path, "r", encoding="utf-8") as f:
        ner_eval = json.load(f)
    cfg = {}
    if os.path.exists(cfg_path):
        with open(cfg_path, "r", encoding="utf-8") as f:
            cfg = json.load(f)

    return {
        "training_config": cfg,
        "classification_evaluation": cls_eval,
        "ner_evaluation": ner_eval,
    }


def compare_task16_vs_task18(raw_text: str) -> Dict[str, Any]:
    """Run Task 16 and Task 18 side-by-side on the same input text and report differences."""
    t0 = time.perf_counter()
    t16 = analyze_medical_text(raw_text)
    t16_ms = round((time.perf_counter() - t0) * 1000.0, 2)

    t1 = time.perf_counter()
    t18 = analyze_with_transformer_context(raw_text)
    t18_ms = round((time.perf_counter() - t1) * 1000.0, 2)

    return {
        "task_16_rule_based": {
            "latency_ms": t16_ms,
            "symptoms_extracted": t16["symptoms"],
            "durations": t16["duration"],
            "severities": t16["severity"],
            "frequencies": t16["frequency"],
            "body_locations": t16["body_locations"],
            "label_scope": "19 documented symptoms + assertion status (present/absent/uncertain/resolved/historical/family_history)",
        },
        "task_18_transformer": {
            "latency_ms": t18_ms,
            "classification": t18["transformer_classification"],
            "ner_entities": t18["transformer_ner"]["entities"],
            "review_required": t18["review_required"],
            "contextual_flags": t18["contextual_flags"],
            "label_scope": "PubMedBERT BC5CDR (Disease, Chemical BIO spans + 3-class biomedical sentence classification)",
        },
        "comparison_notes": [
            "Task 16 and Task 18 cover complementary label sets: Task 16 excels at scoped negation, temporal resolution, duration, severity, and family-history attribution.",
            "Task 18 PubMedBERT generalizes to unseen biomedical disease/chemical terminology beyond the 19-symptom dictionary.",
            "Hybrid execution preserves Task 16 safety/negation rules while enriching entity coverage with PubMedBERT.",
        ],
    }
