# ProteonIQ 2.0 — Phase 12 Formal & Biomedical Reasoning Results

| Track | N | Accuracy | Macro-F1 | System-Reference Kappa | Notes |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Track A (Formal Logic)** | 200 | 1.0000 | 1.0000 | 1.0000 | Independent finite-domain oracle; trace validity `1.0000`; median latency `0.0858 ms` |
| **Track B (Biomedical, 16 Proteins)** | 64 | 1.0000 | 1.0000 | 1.0000 | Source-derived across 4 states (`SUPPORTED`, `CONTRADICTED`, `CONFLICTING_EVIDENCE`, `INSUFFICIENT_EVIDENCE`); rule P/R/F1 = `1.0000` |
| **Track C (Robustness)** | 40 | 1.0000 | — | — | Irrelevant facts + randomized fact order invariance |

### Computational Scaling (Forward Chaining)
- `10` rules: `0.957 ms` | `25` rules: `7.743 ms` | `50` rules: `49.512 ms` | `100` rules: `356.156 ms` | `250` rules: `5149.23 ms`.

