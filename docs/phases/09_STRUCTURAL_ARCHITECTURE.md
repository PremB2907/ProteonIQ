# ProteonIQ 2.0 — Phase 09 Structural Bioinformatics Architecture

- **Package:** `backend/structure/` (`models.py`, `geometry.py`, `service.py`, `__init__.py`)
- **Composition Root:** Registered `get_structural_service()` in [backend/app_services.py](file:///home/prem/Prem%20Projects/ProteonIQ/backend/app_services.py).
- **Capabilities:** Chain/insertion-code-aware `ResidueIdentity`, unweighted radius of gyration ($R_g$), C-alpha contact map, Kabsch rigid-body superposition + RMSD, and asymmetric PAE matrix validation.

