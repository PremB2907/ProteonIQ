# ProteonIQ 2.0 — Baseline Verification Results

| Check | Exact Command | Exit Code | Status | Summary |
| :--- | :--- | :--- | :--- | :--- |
| **Python AST Syntax Check** | `PYTHONDONTWRITEBYTECODE=1 python3 -c "import ast, glob; ..."` | 0 | **PASS** | All 32 `.py` files parsed with 0 syntax errors. |
| **Knowledge Base JSON Validation** | `PYTHONDONTWRITEBYTECODE=1 python3 -c "import json, glob; ..."` | 0 | **PASS** | All 3 JSON files (`facts.json`, `rules.json`, `graph_schema.json`) valid. |
| **SQLite Read-Only Integrity** | `PYTHONDONTWRITEBYTECODE=1 python3 -c "import sqlite3; ... PRAGMA integrity_check;"` | 0 | **PASS** | `data/proteoniq.db` integrity check returned `ok`. |
| **Streamlit Version & Smoke Test** | `python3 -c "import streamlit; ..."` | 1 | **BLOCKED** | `ModuleNotFoundError: No module named 'streamlit'`. Dependencies in `requirements.txt` are not installed in `/usr/bin/python3`. |
| **Automated Test Suite** | N/A | N/A | **SKIPPED** | No test files or `tests/` directory exist in the repository. |
| **Git Baseline Check** | `git rev-parse --show-toplevel && git status --short` | 128 | **NOT VERIFIED** | Directory is not a Git repository (`.git` absent). |

