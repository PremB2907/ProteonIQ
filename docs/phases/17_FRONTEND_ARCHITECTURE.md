# Phase 17 — Frontend Architecture & Scientific UX Specification

## 1. Design System & Accessibility
- **Theme Tokens (`frontend/theme.py`):** Added `SCIENTIFIC_TOKENS` defining high-contrast dark research canvas (`#0B1120`), surface (`#0F172A`), elevated card (`#162033`), crisp text (`#F8FAFC`), muted text (`#94A3B8`), cyan accent (`#22D3EE`), and non-color-only status indicators (`[VERIFIED]`, `[EXPLORATORY]`, `[NOT EVALUATED]`, `[BLOCKED]`, `[LIVE]`, `[CACHED]`, `[UNAVAILABLE]`, `[DEMO]`).
- **Workspace Status Bar (`frontend/components/scientific_status.py`):** Displays live knowledge base version, deterministic reproduction hash, and offline/online mode status.

## 2. Frozen Artifact & Live Service Integration
- **Artifact Loader (`frontend/components/research_artifacts.py`):** Cached read-only JSON/CSV loader for `knowledge_base/manifest.json` and `research/*/results/*`. Missing files return `None` or `[]` without fabricating metrics.
- **Dashboard (`frontend/views/home.py`):**
  - Displays live counts from `knowledge_base/manifest.json`, `get_graph_service().get_snapshot()`, and `len(get_rag_pipeline().docs)`.
  - Renders the Scientific Evaluation & Readiness Matrix distinguishing `VERIFIED`, `EXPLORATORY`, `NOT_EVALUATED`, and `BLOCKED` capabilities.
- **Research Benchmarks Explorer (`frontend/views/research_benchmarks.py`):**
  - Routed via `"📊 Research Benchmarks"` in `frontend/components/sidebar.py` and `app.py`.
  - Read-only tabs for Mutation Benchmark (`n=34`), Literature Retrieval (`n=5`), Formal Reasoning (`Track A/B/C`), Grounding Pilot (`G0–G2`, with `unsupported_pct` explicitly labeled `response_required_token_failure_rate` and McNemar/Holm p-values), Ablation Missingness (`A0–A7`), Scientific Claim Register (`scientific_claim_register.csv`), and Reproducibility (`3ea58391c7a397a4`).

## 3. Export & Report Integrity
- **Sanitizer (`backend/export_sanitizer.py`):** Neutralizes CSV formula injection (`=`, `+`, `-`, `@`, `\t`, `\r`) and structures provenance-preserving JSON exports (`schema_version: proteoniq-export-2.0`).
- **Reports View (`frontend/views/reports.py`):** Fixed missing `col1, col2 = st.columns(2)` layout bug and added sanitized CSV + provenance-preserving JSON downloads alongside PDF reports.

