# Phase 19 — Final Scientific Audit

- **Grounding Metric:** Corrected everywhere to `response_required_token_failure_rate` (`80%` G0, `65%` G1, `60%` G2; `n=20`; Holm $p \ge 0.375$, non-significant).
- **Ablation Metric & Rule F1:** `atomic_unsupported_pct` displayed as `sentence_level_proxy_unsupported_pct`; inherited Phase 12 `Rule F1 = 1.0000` excluded from `table_09_ablation_results.csv` and `frontend/views/research_benchmarks.py` (marked `NOT_EVALUATED` / `NOT_APPLICABLE`).
- **Missingness:** `61` raw records (`45` `SUCCESS`, `16` `RATE_LIMITED`, `128` attempts), `4/20` complete matched cases (`Q01`–`Q04`).
- **Mutation Benchmark:** `n=34`, `8` proteins; Grantham (`0.7688`) > ProteonIQ (`0.6759`) > Neg BLOSUM62 (`0.5613`); grouped CI95 `[−0.1111, +0.2934]` non-significant.
- **Human Evaluation:** `NOT_EVALUATED`.
- **Structural Case Study:** `P04637` (`AF-P04637-F1`) descriptive only; Figure 9 `UNAVAILABLE_RAW_COORDINATES`.

