# Phase 17 — Upstream Closure & Baseline Verification

## 1. Repository & Environment Baseline
- **Repository:** `https://github.com/PremB2907/ProteonIQ`
- **Local Directory:** `/home/prem/Prem Projects/ProteonIQ`
- **Branch:** `main` (tracking `origin/main`)
- **Python Environment:** `.venv/bin/python` (Python 3.11.18, `streamlit==1.68.0`, `pytest==9.2.0`)
- **Upstream Baseline:** 63 passing automated tests (`tests/test_security_and_repro.py` and full suite), `pip check` clean, deterministic reproduction hash `3ea58391c7a397a4` across 49 inventoried research artifacts.

## 2. Upstream Phase Closure Status
| Phase | Scope | Status | Notes |
| --- | --- | --- | --- |
| 00–00.1 | Audit & Git/venv Reconnection | CLOSED | Baseline manifest & `.venv` established |
| 01–02 | Scientific Integrity & API Provenance | CLOSED | `LIVE/CACHED/UNAVAILABLE/DEMO`, `SafeHTTPClient`, cache quarantine |
| 03–05 | Symbolic Reasoning & Knowledge Base | CLOSED | 16 proteins, 16 genes, 160 ClinVar variants, 3 rules (`KB-R001`..`KB-R003`) |
| 06–08.1 | Evidence Evaluation, KG, RAG & Production Wiring | CLOSED | 211 KG nodes, 176 KG edges, 176 RAG docs, `backend/app_services.py` |
| 09–12 | Structural, Variant, Literature & Reasoning Benchmarks | CLOSED | TP53 `AF-P04637-F1`; `n=34` ClinVar benchmark; `49` PubMed; Track A/B/C |
| 13.1–14.1 | Grounding Pilot & Exploratory A0–A7 Ablation | CLOSED (EXPLORATORY) | Groq `openai/gpt-oss-120b`; `max_tokens=256` (G0/G1/G2) & `max_tokens=1024` (A0–A7) |
| 15–16 | Statistical Consolidation & Reproducibility | CLOSED | `scripts/reproduce_research.py` (`3ea58391c7a397a4`), CI workflow, `Makefile` |

## 3. Phase 17 Zero-LLM-Request & Integrity Policy
- Zero new Groq, Gemini, or external LLM requests (`0` API calls).
- Zero modifications to the journal manuscript.
- All frontend research views read directly from frozen `knowledge_base/` and `research/` artifacts without hardcoded counts or fabricated visuals.

