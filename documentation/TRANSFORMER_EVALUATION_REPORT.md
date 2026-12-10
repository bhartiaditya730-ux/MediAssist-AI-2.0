# Task 18 – PubMedBERT Evaluation Report (Untouched BC5CDR Test Set)

**Base Model:** `microsoft/BiomedNLP-BiomedBERT-base-uncased-abstract-fulltext` (MIT License)  
**Dataset:** `tner/bc5cdr` (`train=600`, `val=200`, `test=300` untouched sentences; `max_length=96`, `epochs=2`, CPU `torch 2.15.0+cpu`)

---

## 1. Biomedical Text Classification Results (300 Test Sentences)

| Metric | Observed Value |
| --- | ---: |
| Accuracy | `0.8300` |
| Macro Precision | `0.8134` |
| Macro Recall | `0.7872` |
| Macro F1 | `0.7966` |
| Weighted F1 | `0.8274` |

**Per-Class Test Performance:**
- `general_biomedical` (`support=97`): Precision `0.9000`, Recall `0.7423`, F1 `0.8136`
- `disease_context` (`support=53`): Precision `0.7059`, Recall `0.6792`, F1 `0.6923`
- `chemical_or_combined` (`support=150`): Precision `0.8343`, Recall `0.9400`, F1 `0.8840`

**Confusion Matrix:** `[[72, 12, 13], [2, 36, 15], [6, 3, 141]]`

---

## 2. Biomedical Named Entity Recognition Results (`seqeval`, 300 Test Sentences, 466 Entities)

| Entity / Average | Precision | Recall | Entity F1 | Support |
| --- | ---: | ---: | ---: | ---: |
| `Chemical` | `0.8884` | `0.7549` | `0.8162` | `253` |
| `Disease` | `0.6811` | `0.8122` | `0.7409` | `213` |
| **Micro Avg (Overall)** | **`0.7761`** | **`0.7811`** | **`0.7786`** | **`466`** |
| Macro Avg | `0.7847` | `0.7836` | `0.7786` | `466` |

*(Note: Bounded CPU subset `600/200/300` and `max_length=96`; GPU training/inference was not tested.)*
