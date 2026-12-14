# 7. Limitations

1. **Small Knowledge Base & Rule Set:** Only `16` proteins, `16` genes, `160` ClinVar variants, and `3` canonical biomedical rules (`KB-R001`..`KB-R003`) are curated.
2. **Reasoning Evaluation Overlap & Post-Fix Scope:** Track B (`n=64`) overlaps the 16-protein development KB and reflects post-fix verification after correcting a backward-chaining operator defect.
3. **Small Mutation Dataset & Simplified BLOSUM62:** Only `34` missense variants across `8` protein clusters were benchmarked; `backend/variants/physicochemical.py` implements only a subset of BLOSUM62 off-diagonal pairs (defaulting unlisted pairs to `-1`). ClinVar label agreement is not clinical diagnostic validation.
4. **Variant Mapping Scope:** Sequence-consistency checking (`58/160` overall, `58/60` missense) is not authoritative transcript/isoform mapping.
5. **Exploratory Literature Pilot:** Evaluated on only `5` developer-annotated queries (`49` PubMed records) with lexical retrieval only (no semantic or hybrid embeddings).
6. **Single LLM & Grounding Proxy Limitations:** Only Groq `openai/gpt-oss-120b` was tested; `n=20` is underpowered; `max_tokens=256` caused `8` token-limit responses and `1` empty response; required-token matching is not semantic entailment; automated accuracy proxies are mathematically coupled to token matching.
7. **Incomplete Ablation & Metric Provenance:** Only `4/20` matched eight-condition cases completed due to rate limits; `Rule F1 = 1.0000` in prior summaries was inherited from Phase 12 rather than independently measured per ablation condition.
8. **Absent Human & Clinical Studies:** Zero independent expert ratings, zero participant usability/learning studies (`NOT_EVALUATED`), and zero clinical validations.
9. **Production-Benchmark Differences & Unresolved Phase 17 Items:** Benchmark runners wrap canonical services with custom prompts; accessibility, full PDF clinical layout, and live end-to-end UI workflows beyond AppTest remain unverified; no open-source software license file (`LICENSE`) is present in the repository.

