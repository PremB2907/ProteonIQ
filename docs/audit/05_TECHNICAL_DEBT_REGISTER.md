# ProteonIQ 2.0 — Technical Debt Register

| ID | Severity | Area | Description | Remediation | Target Phase |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **DB-001** | **P2** | `backend/database.py` | `protein_cache` has no TTL / cache expiration or schema migration mechanism. | Add `expires_at` / `schema_version` and cache invalidation. | Phase 01 |
| **TEST-001** | **P1** | Repository-wide | Zero automated unit or integration tests. | Add `pytest` suite covering API clients, expert system, and data provenance. | Phase 01 |
| **ARCH-001** | **P2** | Environment / Packaging | No virtual environment or lockfile; `requirements.txt` not installed in active Python 3.14.4. | Create `.venv`, pin/verify dependencies for Python 3.14 compatibility. | Phase 01 |
| **ARCH-002** | **P2** | Version Control | Local directory is not initialized as a Git repository. | Initialize Git or connect to `https://github.com/PremB2907/ProteonIQ` (with user approval). | Phase 01 |

