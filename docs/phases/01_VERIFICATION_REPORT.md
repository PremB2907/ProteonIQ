# ProteonIQ 2.0 — Phase 01 Verification Report

| Check | Exact Command | Exit Code | Result |
| :--- | :--- | :--- | :--- |
| **Pytest Regression Suite** | `.venv/bin/python -m pytest -v` | 0 | **14 passed, 0 failed, 0 skipped** (0.28s) |
| **Dependency Check** | `.venv/bin/python -m pip check` | 0 | `No broken requirements found.` |
| **Streamlit Smoke Test** | `.venv/bin/streamlit run app.py --server.port 8510 --server.address 127.0.0.1 --server.headless true` | 0 | `/_stcore/health` returned HTTP `200` |
| **Git Branch & Origin** | `git branch --show-current && git remote -v` | 0 | `main`, `origin -> https://github.com/PremB2907/ProteonIQ.git` |

