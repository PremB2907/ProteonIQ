# ProteonIQ 2.0 — Phase 02 API Integration & Data Provenance

- **Shared HTTP Client:** [backend/http_client.py](file:///home/prem/Prem%20Projects/ProteonIQ/backend/http_client.py) (`SafeHTTPClient`) with session reuse, connect/read timeouts (`5s`/`20s`), bounded retries (`3`) with exponential backoff + jitter, `Retry-After` support, SSRF host allowlist, and 15 MB response limit.
- **Configuration:** [backend/config.py](file:///home/prem/Prem%20Projects/ProteonIQ/backend/config.py) and [.env.example](file:///home/prem/Prem%20Projects/ProteonIQ/.env.example).
- **Entity Normalization:** [backend/identifiers.py](file:///home/prem/Prem%20Projects/ProteonIQ/backend/identifiers.py) for UniProt accessions, PDB IDs, PMIDs, DOIs, and gene symbols.
- **Provenance Contract:** [backend/provenance.py](file:///home/prem/Prem%20Projects/ProteonIQ/backend/provenance.py) (`ResponseStatus`, `AvailabilityStatus`, `ValidationStatus`, `ScientificResult`).
- **RCSB PDB Provider:** [backend/rcsb.py](file:///home/prem/Prem%20Projects/ProteonIQ/backend/rcsb.py).
- **Provenance Badge:** [frontend/components/provenance_badge.py](file:///home/prem/Prem%20Projects/ProteonIQ/frontend/components/provenance_badge.py).

