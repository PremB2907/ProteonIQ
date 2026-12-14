# ProteonIQ 2.0 — Security Register

| ID | Severity | File & Lines | Finding | Remediation | Target Phase |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **SEC-001** | **P1** | `frontend/views/drug_docking.py:114`, `frontend/views/live_literature.py:87`, `frontend/views/*` | Extensive use of `st.markdown(..., unsafe_allow_html=True)` including direct interpolation of LLM responses (`{explanation}`, `{summary_text}`) without HTML sanitization, creating XSS risk. | Sanitize or use native `st.markdown()` without `unsafe_allow_html=True` for dynamic/LLM content. | Phase 01 |
| **SEC-002** | **P2** | `backend/llm.py:45-46` (and module singleton) | Shared mutable `UnifiedLLMClient` singleton across Streamlit sessions; mutating `api_key` in one session could leak across sessions. | Instantiate per-session or pass `api_key` per request via `st.session_state`. | Phase 01 |
| **SEC-003** | **P3** | `backend/llm.py:39, 46` | No hardcoded API keys found in source (reads `GROQ_API_KEY` from `.env` or environment). `.env` should remain excluded from version control. | Ensure `.env` is in `.gitignore` and use `st.secrets` or env vars. | Phase 01 |

