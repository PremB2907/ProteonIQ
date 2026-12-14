# Data and Code Availability

## Data Availability (`PENDING_REPOSITORY_PUBLICATION`)
- **Public Remote Status:** Verification of `origin/main` (`https://github.com/PremB2907/ProteonIQ`, commit `da335c20a58d47bdc971e4408c088706fed77648`) confirmed that the `research/` and `knowledge_base/` Phase 03–18 artifacts are currently **local uncommitted/unpushed additions** (`0` files under `research/` in `origin/main`).
- **Frozen Local Artifacts:** All `49` verified frozen research artifacts (raw Groq `openai/gpt-oss-120b` responses, ClinVar benchmark features/labels, PubMed inventory, statistical outputs, and knowledge base manifests) are preserved locally with SHA-256 verification (`deterministic_hash = 3ea58391c7a397a4`) and are **PENDING_REPOSITORY_PUBLICATION** upon author authorization to commit and push.
- **Third-Party Data:** Underlying biological records originate from public UniProtKB, ClinVar, AlphaFold DB, RCSB PDB, and PubMed APIs and remain subject to their respective source terms.

## Code Availability (`PENDING_REPOSITORY_PUBLICATION`)
- **Repository:** `https://github.com/PremB2907/ProteonIQ` (branch `main`; current remote HEAD `da335c20a58d47bdc971e4408c088706fed77648`; local Phase 03–18 additions pending author commit/push).
- **Offline Reproduction Commands:**
  - `PYTHONPATH=. .venv/bin/python scripts/verify_research_artifacts.py`
  - `PYTHONPATH=. .venv/bin/python scripts/reproduce_research.py`
  - `PYTHONPATH=. .venv/bin/python research/manuscript/scripts/build_manuscript_package.py`
- **Software License Status:** `NO_LICENSE_FILE` is currently present in the repository; no open-source license is claimed until selected by the author.

