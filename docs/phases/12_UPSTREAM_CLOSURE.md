# ProteonIQ 2.0 — Phase 12 Upstream Closure

- **Canonical Reasoning Engine:** `backend/symbolic_reasoning/` (`ExpertSystemEngine`, `FactStore`, `RuleStore`) active via `backend/expert_system.py` facade.
- **Canonical Rules:** 3 enabled rules (`KB-R001`, `KB-R002`, `KB-R003`) in `knowledge_base/rules/biomedical_rules.json` (all 3 `FORMAL_VALIDATION` / `SOURCE_ASSERTION_INTERPRETATION`).
- **Evidence & Abstention:** `backend/evidence/` (`evaluate_claim`) active in `frontend/views/ai_reasoning.py`.

