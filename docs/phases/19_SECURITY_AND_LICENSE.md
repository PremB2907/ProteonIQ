# Phase 19 — Security & License Audit

- **Secret Scan:** `SECRET_HITS = 0` across tracked and untracked publication candidate files.
- **`.gitignore`:** Excludes `.env`, `.env.*` (except `.env.example`), `.venv/`, `__pycache__/`, `.pytest_cache/`, `.streamlit/secrets.toml`, `reports/*.pdf`.
- **Software License:** `NO_LICENSE_FILE` (false MIT claim removed from `README.md`; decision guide in `research/publication/checklists/software_license_decision.md`).
- **Third-Party Data:** Audited in `research/publication/verification/data_license_audit.csv`.

