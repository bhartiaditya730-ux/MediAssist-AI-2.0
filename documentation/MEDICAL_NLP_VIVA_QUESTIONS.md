# Task 16 – Medical NLP Viva & Technical Q&A

1. **What is NLP (Natural Language Processing) and why is Medical NLP different from ordinary text processing?**  
   NLP enables software to parse and structure human language. Medical NLP differs from general text processing because negation (`"no cough"`), uncertainty (`"might have"`), temporal resolution (`"fever has stopped"`), and subject attribution (`"my mother has diabetes"`) completely reverse clinical meaning—so removing stopwords like `"no"` or `"not"` would corrupt the extraction.

2. **What is Named Entity Recognition (NER) and Tokenization?**  
   Tokenization splits text into words/sentences/clauses, while NER locates and classifies domain entities such as symptoms, body locations, durations, severities, frequencies, and medication mentions.

3. **How does symptom normalization work?**  
   Variant user expressions (`"head pain"`, `"high temperature"`, `"feeling sick"`) are mapped via a documented vocabulary (`SYMPTOM_VOCABULARY`) to canonical terms (`headache`, `fever`, `nausea`) while preserving the original phrase.

4. **How does your negation detection avoid marking all symptoms in a sentence as absent?**  
   Sentences are first segmented into contrast-bounded clauses (`but`, `however`, `,`, `;`), and negation triggers inspect only a bounded preceding window (`<= 6` tokens) within the same clause—handling `"I have fever but no cough"` accurately while still supporting `"I have no fever or cough"`.

5. **How does duration extraction work?**  
   Regex patterns capture expressions like `"for three days"`, `"since yesterday"`, and `"for two weeks"`, preserving `original_phrase` and normalizing numeric/word counts where unambiguous.

6. **What are the main limitations of this module?**  
   It is an academic rule-based extraction prototype limited to its documented vocabulary and explicit patterns; it does not diagnose diseases, prescribe treatments, or claim clinical validation.
