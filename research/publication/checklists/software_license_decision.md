# Software License Decision Guide (`NO_LICENSE_FILE`)

ProteonIQ currently has **`NO_LICENSE_FILE`**. Without an explicit license, default copyright applies and third parties cannot legally reuse or redistribute the code even in a public GitHub repository.

| Option | Type | Key Implications |
| --- | --- | --- |
| **MIT** | Permissive | Minimal restrictions; allows commercial/proprietary reuse with attribution. |
| **Apache-2.0** | Permissive + Patent Grant | Explicit patent license and notice preservation; common for research software. |
| **BSD-3-Clause** | Permissive + Non-Endorsement | Prevents using author/institution names to endorse derived products. |
| **GPL-3.0** | Strong Copyleft | Requires derivative works distributed to users to remain GPL-3.0. |
| **No License** | All Rights Reserved | Blocks open-source reuse; incompatible with many open-science journals. |

**Important Distinction:** A software license applies only to ProteonIQ source code (`app.py`, `backend/`, `frontend/`, `scripts/`), **not** to third-party datasets (UniProtKB, ClinVar, AlphaFold DB, RCSB PDB, PubMed abstracts) or journal manuscript copyright.

