# ProteonIQ 2.0 — Phase 03 Inference Trace Specification

- **Forward Chaining:** `InferenceStep` records `step_number`, `rule_id`, `rule_name`, `rule_version`, `bindings`, `supporting_fact_ids`, `derived_fact_ids`, `evidence_refs`, and `duration_ms`.
- **Backward Chaining:** `ProofNode` records `goal`, `status`, `rule_id`, `supporting_fact_ids`, `children`, and `cycle_detected`.

