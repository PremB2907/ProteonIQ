# ProteonIQ 2.0 — Phase 14 Final Verification Report

| Check | Exact Command | Exit Code | Result |
| :--- | :--- | :--- | :--- |
| **Phase 13.1 Audit** | `.venv/bin/python -c "..."` | 0 | `60/60` `SUCCESS`, `1` empty text, `8` truncated at `256` tokens |
| **A0–A7 Isolation & A3 Eval** | `PYTHONPATH=. .venv/bin/python research/ablation_benchmark/scripts/run_ablation_isolation.py` | 0 | `isolation_verified: true`, A3 `n=20` (`0` LLM calls, `0.3713s`) |
| **Pytest Suite** | `.venv/bin/python -m pytest -v` | 0 | **59 passed, 0 failed** |
| **Dependency Check** | `.venv/bin/python -m pip check` | 0 | `No broken requirements found.` |

