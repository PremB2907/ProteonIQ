# ProteonIQ 2.0 — Phase 05 Verification Report

| Check | Exact Command | Exit Code | Result |
| :--- | :--- | :--- | :--- |
| **Pytest Suite** | `.venv/bin/python -m pytest -v` | 0 | **30 passed, 0 failed** |
| **Dependency Check** | `.venv/bin/python -m pip check` | 0 | `No broken requirements found.` |
| **KB Acquisition** | `.venv/bin/python -m scripts.knowledge_base.build --max-proteins 16 --max-variants 10` | 0 | 16 proteins, 16 genes, 160 ClinVar variants |

