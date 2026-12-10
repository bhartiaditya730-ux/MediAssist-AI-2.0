# Task 18 – Transformer Healthcare NLP Viva & Technical Q&A

1. **What is the difference between BERT, BioBERT, and PubMedBERT?**  
   BERT is pretrained on general English text; BioBERT continues pretraining from BERT on PubMed/PMC using BERT's general vocabulary; PubMedBERT is trained *from scratch* on PubMed/PMC with a biomedical WordPiece vocabulary.

2. **What is self-attention and what is an attention mask?**  
   Self-attention computes pairwise relevance weights between every token in a sequence to capture long-range context. The attention mask (`1`/`0`) ensures `[PAD]` tokens do not receive attention weight.

3. **How do you handle subword tokenization in NER?**  
   During training, `word_ids()` assigns the word's BIO tag to the first subword and `-100` (ignored in `CrossEntropyLoss`) to special tokens and continuation subwords. During inference, `offset_mapping` reconstructs exact character spans from `B-` and `I-` predictions.

4. **Why do we evaluate NER with entity-level `seqeval` F1 instead of token-level accuracy?**  
   Most tokens in clinical text are `O` (non-entity), so token accuracy can look misleadingly high even if entity boundaries are wrong. `seqeval` requires exact `(entity_type, start, end)` span matches.

5. **Why did you keep Task 16's negation and temporal rules alongside PubMedBERT?**  
   A standard BC5CDR NER model tags `"diabetes"` in `"My father has diabetes"` or `"fever"` in `"I do not have fever"` as entity spans without patient assertion status. Combining Task 16's scoped rules prevents false positive patient symptom attribution.
