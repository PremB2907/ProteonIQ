# ProteonIQ 2.0 — Phase 03 Phase 02 Closure Gate

| # | Requirement | Status | Notes / Remediation Plan |
| :--- | :--- | :--- | :--- |
| 1 | AlphaFold & PubMed use `SafeHTTPClient` | **PARTIALLY_IMPLEMENTED** | UniProt & RCSB use `SafeHTTPClient`; AlphaFold/PubMed still use `requests.get` directly. |
| 2 | RCSB accession-based discovery | **PARTIALLY_IMPLEMENTED** | `RCSBClient.fetch_entry` supports PDB ID lookup; accession search deferred. |
| 3 | Provider-specific cache records | **PARTIALLY_IMPLEMENTED** | `protein_cache` has `validation_status` quarantine; full provider-keyed TTL table deferred. |
| 4 | Cache TTL & stale fallback | **NOT_IMPLEMENTED** | Config TTLs defined in `backend/config.py`; enforcement deferred. |
| 5 | Cache checksum validation | **NOT_IMPLEMENTED** | Deferred. |
| 6 | Offline mode prevents all external requests | **PARTIALLY_IMPLEMENTED** | Enforced in `SafeHTTPClient.get_json`. |
| 7 | Offline mode retrieves eligible cached data | **PARTIALLY_IMPLEMENTED** | `DatabaseManager.get_cached_protein` returns `VERIFIED` cached records. |
| 8 | AlphaFold PAE retrieval & validation | **NOT_IMPLEMENTED** | Deferred to Phase 09. |
| 9 | Multiple AlphaFold model fragments | **PARTIALLY_IMPLEMENTED** | Uses primary entry. |
| 10 | Ambiguous UniProt selection in UI | **PARTIALLY_IMPLEMENTED** | `candidate_matches` returned in backend. |
| 11 | `provenance_badge.py` integrated across pages | **PARTIALLY_IMPLEMENTED** | Component created; full-page wiring ongoing. |
| 12 | Reports preserve provenance metadata | **PARTIALLY_IMPLEMENTED** | PDF generator preserves source fields. |
| 13 | README claims match functionality | **PARTIALLY_IMPLEMENTED** | Needs final README sync. |
| 14 | Affected frontend pages functionally tested | **PARTIALLY_IMPLEMENTED** | AppTest coverage to be expanded in Phase 03. |
| 15 | 15 MB limit enforced during streaming | **PARTIALLY_IMPLEMENTED** | Checked on `len(resp.content)`. |
| 16 | Redirects validated against trusted hosts | **PARTIALLY_IMPLEMENTED** | Initial URL validated against `allowed_hosts`. |
| 17 | `Retry-After` delays bounded | **VERIFIED** | Capped at `min(delay, 5.0)` in `SafeHTTPClient`. |
| 18 | Runtime DB hygiene | **VERIFIED** | `data/proteoniq.db` not staged/committed. |

