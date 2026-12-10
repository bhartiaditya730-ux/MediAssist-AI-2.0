# Transformer-Based Healthcare NLP Architecture

## 1. Core Concepts (Beginner-Friendly)

- **Transformer & Self-Attention:** Unlike sequential RNNs, a Transformer encoder processes all tokens in parallel using multi-head self-attention, allowing each word to weigh context from every other word in the sentence.
- **Attention Mask:** A binary mask (`1` for real tokens, `0` for `[PAD]` tokens) preventing attention from attending to padding.
- **Subword Tokenization (WordPiece):** Rare medical words (e.g., `hepatotoxicity`) are split into subword pieces (`hep`, `##ato`, `##toxic`, `##ity`). `offset_mapping` aligns subword predictions back to exact character spans.
- **BIO Tagging:** `B-Type` marks the beginning of an entity, `I-Type` marks continuation tokens, and `O` marks non-entity tokens.

## 2. Hybrid Architecture Diagram

```
User Text (<= 4000 chars)
   ↓
FastAPI (/api/transformer-nlp/analyze or /compare) + JWT Auth
   ├── PubMedBERT Sequence Classifier (max_length=96) -> Topic Class + Softmax Probabilities
   ├── PubMedBERT BIO Token Classifier + offset_mapping -> Disease / Chemical Spans
   └── Task 16 Rule Engine -> Scoped Negation, Uncertainty, Resolved, Family History, Duration, Severity
   ↓
Conflict / Review Flagging (Task 16 rules govern patient assertion status)
```
