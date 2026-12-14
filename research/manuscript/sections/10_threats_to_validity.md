# 8. Threats to Validity

- **Internal Validity:** A backward-chaining operator defect was corrected during Phase 12 reasoning evaluation; ablation missingness (`16` rate-limited requests) is non-random across conditions; deterministic templates (`A3`) and LLM generations (`A0`–`A2`, `A4`–`A7`) differ structurally in output formatting.
- **Construct Validity:** Response-level required-token failure rate (`unsupported_pct` in raw manifests) and the 1–5 automated accuracy proxy rely on lexical substring matching and abstention-cue heuristics rather than independent biomedical semantic entailment. ClinVar binary labels do not equate to clinical diagnostic truth.
- **External Validity:** Findings are bounded by `16` curated proteins, `34` benchmark variants across `8` proteins, `5` developer-annotated literature queries, and a single LLM (`openai/gpt-oss-120b`).
- **Conclusion Validity:** Small sample sizes (`n=20` grounding, `n=34` variants, `n=4` complete ablation cases), wide confidence intervals (`[−0.1111, +0.2934]`), multiple comparisons (`Holm p >= 0.375`), and rate-limit missingness preclude claims of statistically significant superiority.

