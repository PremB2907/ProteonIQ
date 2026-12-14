# ProteonIQ 2.0 — Phase 08 Upstream Closure

- **Phase 06 & 07:** `backend/evidence/` and `backend/graph/` (`211` nodes, `176` edges) are operational and verified.
- **LLM Gateway:** `backend/llm.py` (`UnifiedLLMClient`) isolates `GROQ_API_KEY` and returns `UNAVAILABLE` or `DETERMINISTIC_SUMMARY` when offline.

