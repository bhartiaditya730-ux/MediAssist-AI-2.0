# Medical NLP – Evaluation & Behavioral Verification Report

**Note on Metrics:** This module is a deterministic, rule-based offline NLP pipeline rather than a supervised classifier trained on a labeled clinical corpus. In accordance with project rules, no fabricated accuracy/F1 scores are claimed. Instead, we report verified behavioral test results from `test_medical_nlp_e2e.py`.

---

## Verified Behavioral & Edge-Case Matrix (`test_medical_nlp_e2e.py`)

| Test Case / Input | Expected Semantics | Observed Result |
| --- | --- | --- |
| `"I have fever."` | `fever: present` | `PASS` |
| `"I do not have fever."` / `"No headache."` | `fever: absent` / `headache: absent` | `PASS` |
| `"I might have a fever."` / `"I am not sure whether I have a cough."` / `"I might have chest pain."` | `uncertain` | `PASS` |
| `"I have no fever or cough."` | `fever: absent`, `cough: absent` | `PASS` |
| `"I have fever but no cough."` | `fever: present`, `cough: absent` | `PASS` |
| `"I do not think I have a cough."` | `cough: absent` | `PASS` |
| `"My fever has stopped."` / `"I do not have a headache anymore."` / `"I had fever last week, but it has resolved."` | `resolved` | `PASS` |
| `"My mother has diabetes, but I do not."` / `"My father has diabetes."` | Not attributed as `present` to patient; `family_history` (`family_member`) | `PASS` |
| `"I have a history of asthma."` | `asthma: historical` | `PASS` |
| `"I have head pain, high temperature, and I am feeling sick for three days."` | Synonyms (`headache`, `fever`, `nausea`) + duration (`for three days`) | `PASS` |
| `"I noticed borborygmus and xanthopsia today."` | `symptoms == []` (no invented symptoms) | `PASS` |
| Empty / >4000 chars / int type / missing `text` | HTTP `422` | `PASS` |
| Unauthenticated / Cross-user `user_id` | HTTP `401` / HTTP `403` | `PASS` |
