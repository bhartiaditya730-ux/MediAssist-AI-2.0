# Task 16 (Rule-Based) vs. Task 18 (PubMedBERT Transformer) Comparison

| Dimension | Task 16 (Rule-Based Medical NLP) | Task 18 (PubMedBERT Transformer) |
| --- | --- | --- |
| Core Mechanism | Documented 19-symptom vocabulary + regex + clause-scoped rules | Fine-tuned PubMedBERT (`110M` params) + `offset_mapping` BIO NER |
| Label Scope | 19 symptoms + negation, uncertainty, resolved, historical, family history, duration, severity, frequency | `Disease` & `Chemical` BIO spans + 3-class biomedical sentence topic |
| Generalization to Unseen Terms | Limited to documented synonyms | Generalizes to unseen biomedical disease/chemical terminology |
| Negation & Family Attribution | High precision via clause-scoped triggers | Not modeled by BC5CDR BIO tags alone; preserved via hybrid wrapper |
| Typical Latency (CPU) | `< 5 ms` | `~50–150 ms` |
| Recommended Role | Safety-critical negation/temporal gating & structured intake | Broad biomedical entity recognition & topic classification |

**Chatbot Integration Evaluation:** Kept separate from Task 1 RAG chatbot because the chatbot's FAISS + SentenceTransformer retrieval already handles educational Q&A cleanly, and BC5CDR (`Disease`/`Chemical`) does not cover patient symptom assertion status without Task 16 rules.
