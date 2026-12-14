# ProteonIQ 2.0 — Phase 06 Upstream Closure Audit

- **ClinVar Variants:** 160 records in `knowledge_base/entities/variants.json`, all with unique ClinVar Variation IDs, original `clinical_significance`, `review_status`, `source_url`, and `protein_mapping_status: "UNVERIFIED"`.
- **Canonical Rules:** 3 enabled rules (`KB-R001`, `KB-R002`, `KB-R003`) executed via `backend/symbolic_reasoning/`.
- **Legacy Rules:** `backend/expert_system.py` delegates to `backend/symbolic_reasoning/`.

