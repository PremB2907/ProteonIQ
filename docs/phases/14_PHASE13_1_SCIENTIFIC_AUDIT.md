# ProteonIQ 2.0 — Phase 14 Phase 13.1 Scientific Audit

- **Dataset Completeness:** `60/60` records (`20/20` complete paired `G0/G1/G2` triplets), all `status: "SUCCESS"`.
- **Denominator Correction:** The reported `unsupported_pct` (`80.0%` G0, `65.0%` G1, `60.0%` G2) in `run_phase13_1.py` is a **response-level** required-token failure rate (`req_cov < 0.5` or failed abstention), NOT an atomic claim-level unsupported factual claim rate.
- **Output Completeness:** `1/60` response had empty `text`; `8/60` (`2` G0, `3` G1, `3` G2) hit `completion_tokens >= 256` (truncated at `max_tokens=256`).

