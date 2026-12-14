# ProteonIQ 2.0 — Phase 05 ClinVar Acquisition Investigation

- **Root Cause:** `TP53[gene] AND single_nucleotide_variant[prop]` returned `count=0` in NCBI ClinVar ESearch because `single_nucleotide_variant[prop]` is not a supported ClinVar Entrez `[prop]` filter.
- **Verification:** Unfiltered `TP53[gene]` returned `4,071` records; `TP53[gene] AND "clinsig pathogenic"[Properties]` returned `1,031` records.
- **Fix:** Updated [clinvar.py](file:///home/prem/Prem%20Projects/ProteonIQ/backend/providers/clinvar.py) to query `f"{gene_symbol.strip()}[gene]"` directly.

