# Cover Letter Template (Pending Author Confirmation)

Date: `[YYYY-MM-DD]`  
To: Editor-in-Chief, `[TARGET_JOURNAL_NAME]`  

Dear `[EDITOR_NAME / Editorial Board]`,

Please find enclosed our manuscript titled **"[FINAL_APPROVED_TITLE]"** for consideration as a `[Research Article / Software & Methodology Article]` in `[TARGET_JOURNAL_NAME]`.

In this work, we present **ProteonIQ 2.0**, an evidence-aware neuro-symbolic biomedical research framework that integrates curated UniProtKB, ClinVar, and PubMed records with deterministic forward/backward symbolic reasoning, open-world scientific abstention, a provenance-tracked NetworkX knowledge graph, lexical retrieval, and offline frozen-data reproducibility.

We transparently report both verified deterministic capabilities and exploratory pilot outcomes:
- Within the evaluated formal and development knowledge-base cases, deterministic symbolic reasoning achieved 1.0000 accuracy (`n=200` formal; `n=64` KB-derived) and 1.0000 perturbation consistency (`n=40`).
- On `n=34` ClinVar missense variants across `8` proteins, classical Grantham distance (`0.7688` AUROC) outperformed the ProteonIQ heuristic (`0.6759` AUROC), with a non-significant grouped bootstrap difference (`95% CI [−0.1111, +0.2934]`).
- Exploratory LLM grounding (`n=20`, `openai/gpt-oss-120b`, `max_tokens=256`) showed a directional reduction in response-level required-token failure rate (`80% → 60%`) without statistical significance after Holm correction (`p >= 0.375`), and an exploratory A0–A7 ablation completed `4/20` matched cases due to provider rate limits.
- Human participant evaluation was not conducted (`NOT_EVALUATED`), and ProteonIQ 2.0 is positioned strictly as a research framework rather than a clinically validated diagnostic system.

All authors (`[PENDING_AUTHOR_CONFIRMATION]`) have approved this submission. This work has not been published elsewhere and is not under consideration by another journal.

Sincerely,  
`[CORRESPONDING_AUTHOR_NAME]`  
`[AFFILIATION / EMAIL / ORCID]`

