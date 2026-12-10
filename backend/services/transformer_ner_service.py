"""
Transformer Biomedical Named Entity Recognition (NER) Service (PubMedBERT).
Uses offset_mapping for exact subword-to-character span reconstruction (BIO tagging).
"""

import os
import time
from typing import Any, Dict, List, Optional
import torch
from transformers import AutoModelForTokenClassification, AutoTokenizer

from backend.services.medical_text_preprocessing import validate_medical_text

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NER_CKPT_DIR = os.path.join(
    PROJECT_ROOT, "experiments", "user_projects", "transformer_healthcare_nlp", "checkpoints", "ner"
)
MAX_TOKEN_LENGTH = 96

_NER_CACHE: Dict[str, Any] = {}


def _load_ner_bundle() -> Dict[str, Any]:
    if "model" in _NER_CACHE and "tokenizer" in _NER_CACHE:
        return _NER_CACHE
    if not os.path.isdir(NER_CKPT_DIR) or not os.path.exists(os.path.join(NER_CKPT_DIR, "config.json")):
        raise FileNotFoundError("Transformer NER checkpoint is not available.")
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    tokenizer = AutoTokenizer.from_pretrained(NER_CKPT_DIR)
    model = AutoModelForTokenClassification.from_pretrained(NER_CKPT_DIR).to(device)
    model.eval()
    _NER_CACHE["tokenizer"] = tokenizer
    _NER_CACHE["model"] = model
    _NER_CACHE["device"] = device
    return _NER_CACHE


def extract_transformer_ner(raw_text: Any, max_length: int = MAX_TOKEN_LENGTH) -> Dict[str, Any]:
    """Run BIO token classification and reconstruct exact character spans via offset_mapping."""
    cleaned = validate_medical_text(raw_text)
    bundle = _load_ner_bundle()
    tokenizer = bundle["tokenizer"]
    model = bundle["model"]
    device = bundle["device"]

    full_ids = tokenizer.encode(cleaned, add_special_tokens=True)
    truncated = len(full_ids) > max_length

    t0 = time.perf_counter()
    enc = tokenizer(
        cleaned,
        truncation=True,
        max_length=max_length,
        return_offsets_mapping=True,
        return_tensors="pt",
    )
    offsets = enc.pop("offset_mapping").squeeze(0).tolist()

    with torch.inference_mode():
        logits = model(
            input_ids=enc["input_ids"].to(device),
            attention_mask=enc["attention_mask"].to(device),
        ).logits.squeeze(0)
        probs = torch.softmax(logits, dim=-1).cpu()
        pred_ids = torch.argmax(probs, dim=-1).tolist()
    inf_ms = round((time.perf_counter() - t0) * 1000.0, 2)

    id2label = model.config.id2label
    tokens_str = tokenizer.convert_ids_to_tokens(enc["input_ids"].squeeze(0).tolist())

    token_alignments: List[Dict[str, Any]] = []
    entities: List[Dict[str, Any]] = []
    cur_ent: Optional[Dict[str, Any]] = None

    def _flush_entity() -> None:
        nonlocal cur_ent
        if cur_ent is not None:
            s_idx = cur_ent["start_char"]
            e_idx = cur_ent["end_char"]
            scores = cur_ent.pop("scores")
            cur_ent["text"] = cleaned[s_idx:e_idx]
            cur_ent["confidence"] = round(float(sum(scores) / max(len(scores), 1)), 4)
            entities.append(cur_ent)
            cur_ent = None

    for idx, (tok, pred_id, (s_char, e_char)) in enumerate(zip(tokens_str, pred_ids, offsets)):
        if s_char == 0 and e_char == 0:
            # Special token ([CLS], [SEP], [PAD])
            continue
        tag = str(id2label[int(pred_id)])
        score = float(probs[idx, int(pred_id)].item())
        token_alignments.append({
            "token": tok,
            "tag": tag,
            "start_char": int(s_char),
            "end_char": int(e_char),
            "confidence": round(score, 4),
        })

        # Handle WordPiece continuation subwords cleanly (merge into active entity span)
        is_subword = tok.startswith("##")
        if is_subword and cur_ent is not None:
            cur_ent["end_char"] = int(e_char)
            cur_ent["scores"].append(score)
            continue

        if tag.startswith("B-"):
            _flush_entity()
            ent_type = tag[2:]
            cur_ent = {
                "entity_type": ent_type,
                "start_char": int(s_char),
                "end_char": int(e_char),
                "bio_tag": tag,
                "scores": [score],
            }
        elif tag.startswith("I-"):
            ent_type = tag[2:]
            if cur_ent is not None and cur_ent["entity_type"] == ent_type:
                cur_ent["end_char"] = int(e_char)
                cur_ent["scores"].append(score)
            else:
                # Start new span if I- appears without preceding B- of same type
                _flush_entity()
                cur_ent = {
                    "entity_type": ent_type,
                    "start_char": int(s_char),
                    "end_char": int(e_char),
                    "bio_tag": tag,
                    "scores": [score],
                }
        else:
            _flush_entity()

    _flush_entity()

    return {
        "model_name": "PubMedBERT (TokenClassification BIO)",
        "supported_entity_types": ["Disease", "Chemical"],
        "entities": entities,
        "token_alignments": token_alignments,
        "max_length": max_length,
        "truncated": truncated,
        "device": str(device),
        "inference_time_ms": inf_ms,
        "candidate_status": "candidate_isolated",
    }
