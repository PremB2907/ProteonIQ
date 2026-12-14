# Anticipated Peer Review Questions & Evidence-Grounded Responses

1. **Why only 3 canonical rules and 16 proteins?** ProteonIQ 2.0 prioritized provenance-verified curation (`UniProtKB` + `HGNC` + `ClinVar`) over unverified rule volume; expanding rule coverage is listed in Future Work.
2. **Why only 34 mutation evaluation variants?** Strict protein-disjointness and sequence-consistency filtering retained 34 variants across 8 proteins; we explicitly report small sample size and non-significant grouped CI (`[−0.1111, +0.2934]`).
3. **Why does Grantham (`0.7688`) outperform the ProteonIQ heuristic (`0.6759`)?** We report this unfavorable observation transparently and state that neither heuristic is a calibrated clinical pathogenicity predictor.
4. **Why only 5 literature queries?** The retrieval benchmark is explicitly classified `EXPLORATORY` with developer-annotated relevance over 49 PubMed records; semantic/hybrid retrieval was not evaluated.
5. **Why is the grounding metric lexical?** `response_required_token_failure_rate` measures missing ground-truth tokens under `max_tokens=256`; we corrected the earlier label and acknowledge it is not semantic entailment.
6. **Why only 4 complete A0–A7 ablation cases and why does A3 score higher?** Provider rate limits (`16 RATE_LIMITED`) truncated the run; `A3` uses deterministic templates that emit exact expected tokens without truncation, making the incomplete pilot inconclusive.
7. **Why are human metrics unavailable?** No IRB/participant study was conducted; all human metrics are marked `NOT_EVALUATED`.
8. **How reproducible are external LLM generations?** Exact external LLM outputs are frozen (`raw_responses.jsonl`), while offline reproduction (`36b9326a3e4ee462`) deterministically verifies metrics, tables, and figures with `0` API calls.

