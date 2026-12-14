# ProteonIQ 2.0 — Phase 15 Statistical Summary

- **Reproducibility:** `run_statistical_analysis.py` produced identical `deterministic_hash = 655415e4a8a61673` across repeated runs with `0` external API calls.
- **Key Negative/Null Findings Preserved:**
  - Grantham (`0.7688`) outperformed ProteonIQ Heuristic (`0.6759`) on `n=34` ClinVar variants (95% grouped CI includes `0`).
  - `G2 vs G0` (`improved=4, worsened=0`) is directionally favorable but not statistically significant at `n=20` (Holm $p=0.375$).
  - Ablation pilot (`n=4..6`) is exploratory due to Groq free-tier rate-limit missingness.

