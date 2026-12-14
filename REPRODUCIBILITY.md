# ProteonIQ 2.0 — Reviewer Reproducibility Guide

## 1. Environment Setup
```bash
python3.11 -m venv .venv
.venv/bin/pip install -r requirements.txt -r requirements-dev.txt
```
*Note: Tested in the existing `.venv` (Python 3.11.18). Fresh clean-machine installation from scratch is `CLEAN_INSTALLATION_NOT_VERIFIED`.*

## 2. Offline Automated Test Suite
```bash
.venv/bin/python -m pytest -v
```

## 3. Frozen-Data Research Reproduction (Zero External API Calls)
```bash
PYTHONPATH=. .venv/bin/python scripts/verify_research_artifacts.py
PYTHONPATH=. .venv/bin/python scripts/reproduce_research.py
PYTHONPATH=. .venv/bin/python research/manuscript/scripts/build_manuscript_package.py
```
- **What Is Reproduced:** Artifact SHA-256 verification, deterministic statistical recalculation (`mutation_comparison`, `grounding_paired`, `ablation_missingness`), and manuscript tables/figures.
- **What Is Not Regenerated:** Historical Groq `openai/gpt-oss-120b` LLM responses (preserved frozen in `raw_responses.jsonl`; external LLM generation is non-deterministic and rate-limited).
- **Historical Deterministic Hash Scope:** Phase 15 (`39` statistical artifacts: `655415e4a8a61673`) → Phase 16/17 (`49` total files: `3ea58391c7a397a4`) → Phase 18/19 (expanded `research/manuscript/` and `research/publication/` artifact counts). Underlying statistical values remain unchanged.

## 4. Known Limitations
- External LLM experiments (`openai/gpt-oss-120b` via Groq) are rate-limited (`n=20` grounding pilot, `4/20` complete A0–A7 ablation cases).
- Human participant metrics (`Clarity 1–5`, `Learning gain`, `SUS`) are `NOT_EVALUATED`.
- Software license file (`LICENSE`) is not yet selected by the author (`NO_LICENSE_FILE`).
