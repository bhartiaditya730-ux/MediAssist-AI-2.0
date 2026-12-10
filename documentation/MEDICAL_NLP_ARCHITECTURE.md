# Medical NLP & Symptom Extraction Architecture

## 1. 16-Stage Pipeline Flow

1. **User Text Input** → 2. **Strict Type & Length Validation** (`<= 4000` chars, non-empty) → 3. **Whitespace & Abbreviation Normalization** → 4. **Sentence & Clause Segmentation** (splits on `;`, `,`, `but`, `however`, `although`, `though`, `yet`, `whereas`, `while`) → 5. **Documented-Vocabulary NER** (longest-span match) → 6. **Symptom Extraction** → 7. **Symptom Normalization** → 8. **Clause-Scoped Negation Detection** → 9. **Uncertainty Detection** → 10. **Duration Extraction** → 11. **Severity Extraction** → 12. **Frequency Extraction** → 13. **Body-Location Extraction** → 14. **Structured JSON Generation** → 15. **Emergency Safety Validation** (`safety_service`) → 16. **Streamlit Table & Entity Presentation**.

---

## 2. Why Clause-Scoped Negation Matters

A naive keyword check (`"no" in sentence`) fails on clinical contrast sentences:
- `"I have fever but no cough."` → Clause 1 (`"I have fever"`) yields `fever: present`; Clause 2 (`"no cough"`) yields `cough: absent`.
- `"I have no fever or cough."` → Single clause with negation window covering up to 6 tokens after `"no"` yields both `fever: absent` and `cough: absent`.
- `"My mother has diabetes, but I do not."` → Family subject pattern (`my mother has`) prevents attributing `diabetes` to the patient.
- `"I had fever last week, but it has resolved."` → Anaphoric resolution across adjacent clauses in the same sentence marks `fever: resolved`.
