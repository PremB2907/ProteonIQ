# ProteonIQ 2.0 — Final Project Summary

ProteonIQ 2.0 is an evidence-aware neuro-symbolic biomedical research platform integrating curated UniProtKB (`16` proteins), HGNC (`16` genes), ClinVar (`160` variants), and PubMed (`49` publications) records with a formal open-world forward/backward symbolic reasoning engine (`3` canonical rules), a NetworkX `MultiDiGraph` (`211` nodes, `176` edges), lexical retrieval (`176` documents), and a 14-view Streamlit workspace.

- **Verified Deterministic Results:** Symbolic reasoning achieved `1.0000` accuracy on Track A (`n=200`) and Track B (`n=64`, KB-overlapping) post-fix cases and `1.0000` consistency on Track C (`n=40`). Offline reproduction verified `129` artifacts (`0` errors, hash `36b9326a3e4ee462`).
- **Preliminary & Unfavorable Findings:** On `n=34` ClinVar missense variants, Grantham distance (`0.7688` AUROC) outperformed the ProteonIQ heuristic (`0.6759`), with a non-significant grouped bootstrap difference (`95% CI [−0.1111, +0.2934]`). Exploratory grounding (`n=20`, `openai/gpt-oss-120b`, `max_tokens=256`) showed non-significant Holm-adjusted McNemar comparisons (`p >= 0.375`), and the A0–A7 ablation completed `4/20` cases due to API rate limits. Human evaluation was not conducted (`NOT_EVALUATED`).
- **Outstanding Author Decisions:** Title confirmation, author declarations, verified database DOIs, software `LICENSE` selection, and authorization to commit/push Phase 03–19 files to `origin/main`.

