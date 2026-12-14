# Phase 18 — Results, Methodology & Statistical Interpretation

- **Tables:** `research/manuscript/scripts/build_manuscript_tables.py` generates `table_01..13.csv`, `consolidated_tables.md`, and `original_table_completion_matrix.csv` directly from frozen artifacts.
- **Statistical Interpretation:**
  - Mutation (`n=34`): Grantham (`0.7688`) > ProteonIQ (`0.6759`) > Neg BLOSUM62 (`0.5613`); grouped CI95 `[−0.1111, +0.2934]` includes zero (non-significant).
  - Grounding (`n=20`): Holm-adjusted McNemar $p \ge 0.375$ (non-significant); `1` empty response and `8` 256-token responses.
  - Ablation (`A0`–`A7`): `4/20` complete cases (`Q01`–`Q04`), `16` rate-limited; inconclusive.
  - Human Study: `NOT_EVALUATED`.

