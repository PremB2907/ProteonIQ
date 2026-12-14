# Phase 17 — Deterministic Hash Reconciliation (`655415e4a8a61673` → `3ea58391c7a397a4`)

## 1. Observation
- **Phase 15 reported deterministic hash:** `655415e4a8a61673`
- **Phase 16 / Current `scripts/reproduce_research.py` deterministic hash:** `3ea58391c7a397a4`

## 2. Root Cause
The deterministic hash computed by `run_statistical_analysis.py` includes `artifact_count` in its summary payload:
1. During Phase 15, `artifact_count` was `39`.
2. When `consolidated_manuscript_results.md` and `artifact_inventory.csv` were included in the inventoried outputs, `artifact_count` increased from `39` to `41` (and total inventoried research artifacts tracked by `scripts/reproduce_research.py` reached `49`).
3. Changing `artifact_count` (`39 -> 41`) deterministically altered the summary SHA-256 prefix from `655415e4a8a61673` to `3ea58391c7a397a4`.

## 3. Scientific Impact Assessment
- **Zero change to underlying experimental inputs or statistical outputs.**
- Mutation benchmark (`n=34`), literature retrieval (`n=5`), formal reasoning (`n=200/64/40`), grounding pilot (`n=20`), and ablation pilot (`n=128` attempts, `4` complete 8-condition cases) values are byte-identical.
- `3ea58391c7a397a4` is the canonical verified baseline hash for Phase 17.

