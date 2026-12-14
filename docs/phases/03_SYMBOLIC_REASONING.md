# ProteonIQ 2.0 — Phase 03 Symbolic Reasoning Architecture

- **Package:** `backend/symbolic_reasoning/` (`models.py`, `operators.py`, `fact_store.py`, `rule_store.py`, `forward_chaining.py`, `backward_chaining.py`, `engine.py`)
- **Fact Representation:** Multi-valued `FactStore` preserving `Polarity` (`POSITIVE`/`NEGATIVE`), `OriginType` (`ASSERTED`/`CURATED`/`RETRIEVED`/`DERIVED`), and merged `evidence_refs`.
- **Operators:** Three-valued (`TRUE`, `FALSE`, `UNKNOWN`) evaluation for `eq`, `neq`, `gt`, `gte`, `lt`, `lte`, `in`, `not_in`, `contains`, `exists`, `not_exists`.
- **Evidence Semantics:** Four-state hypothesis evaluation (`SUPPORTED`, `CONTRADICTED`, `CONFLICTING_EVIDENCE`, `INSUFFICIENT_EVIDENCE`).
- **Safety Limits:** Bounded `max_steps`, `max_derived_facts`, `max_proof_depth`, and `max_explored_goals` returning `INCOMPLETE_REASONING`.

