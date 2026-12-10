# Contributing to MediAssist AI 2.0

Thank you for your interest in contributing to **MediAssist AI 2.0**!

## Guidelines
1. **Fork & Branch:** Fork the repository and create a feature branch from `main` (`git checkout -b feat/your-feature`).
2. **Preserve Security & Privacy:**
   - Never commit `.env`, API keys, passwords, database dumps, or real patient data.
   - Never bypass JWT authentication, RBAC, or patient-consent checks.
3. **Preserve Production Models:**
   - Place experimental ML/DL work under `models/experimental/` or `experiments/` without overwriting validated production baselines.
4. **Testing:**
   - Run `python -m compileall -q backend frontend scripts` before opening a pull request.
   - Run relevant `test_*.py` E2E suites and verify no regressions.
5. **Medical Ethics:**
   - All prediction and NLP/chatbot outputs must retain educational disclaimers and must never be presented as clinical diagnoses.

## Pull Request Process
- Keep changes focused and well-documented.
- Update relevant documentation under `documentation/` if adding endpoints, pages, or models.
- All contributions are licensed under the project's [MIT License](LICENSE).
