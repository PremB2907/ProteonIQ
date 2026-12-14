# ProteonIQ 2.0 — Phase 11 Final Verification Report

| Check | Exact Command | Exit Code | Result |
| :--- | :--- | :--- | :--- |
| **PubMed Acquisition & Retrieval** | `PYTHONPATH=. .venv/bin/python research/literature_benchmark/scripts/run_lit_benchmark.py` | 0 | `49` unique pubs, `P@5=0.8`, `R@10=0.8178`, `MRR=1.0` |
| **Pytest Suite** | `.venv/bin/python -m pytest -v` | 0 | **53 passed, 0 failed** |
| **Dependency Check** | `.venv/bin/python -m pip check` | 0 | `No broken requirements found.` |

