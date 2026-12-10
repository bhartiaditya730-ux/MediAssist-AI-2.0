# Biomedical Model Comparison: BERT vs. BioBERT vs. PubMedBERT

| Model | Pretraining Corpus | Tokenizer Vocabulary | License | Selection Decision |
| --- | --- | --- | --- | --- |
| BERT-base (`bert-base-uncased`) | Wikipedia + BookCorpus (general English) | General WordPiece | Apache-2.0 | Baseline only; lacks biomedical domain vocabulary |
| BioBERT (`dmis-lab/biobert-base-cased-v1.2`) | Initialized from BERT, continual pretraining on PubMed + PMC | General BERT WordPiece | Apache-2.0 | Strong alternative; cased general vocabulary splits many medical terms |
| **PubMedBERT** (`microsoft/BiomedNLP-BiomedBERT-base-uncased-abstract-fulltext`) | **Trained from scratch on PubMed abstracts + PMC full text** | **Domain-specific biomedical WordPiece** | **MIT** | **Selected** for native biomedical vocabulary and MIT license |

*(Note: No pretrained model is claimed to be clinically validated.)*
