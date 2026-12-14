"""
ProteonIQ - Scientific Entity Identifier Normalization
"""

import re
from typing import Optional

UNIPROT_ACCESSION_RE = re.compile(
    r"^([OPQ][0-9][A-Z0-9]{3}[0-9]|[A-NR-Z][0-9]([A-Z][A-Z0-9]{2}[0-9]){1,2})(-[0-9]+)?$"
)
PDB_ID_RE = re.compile(r"^[0-9][A-Z0-9]{3}$")
PMID_RE = re.compile(r"^[1-9][0-9]{0,9}$")
DOI_RE = re.compile(r"^10\.\d{4,9}/[-._;()/:A-Za-z0-9]+$")


def normalize_uniprot_accession(raw: str) -> Optional[str]:
    cleaned = raw.strip().upper()
    return cleaned if UNIPROT_ACCESSION_RE.match(cleaned) else None


def normalize_pdb_id(raw: str) -> Optional[str]:
    cleaned = raw.strip().upper()
    return cleaned if PDB_ID_RE.match(cleaned) else None


def normalize_pmid(raw: str) -> Optional[str]:
    cleaned = raw.strip().upper().replace("PMID:", "").strip()
    return cleaned if PMID_RE.match(cleaned) else None


def normalize_doi(raw: str) -> Optional[str]:
    cleaned = raw.strip()
    for prefix in ("https://doi.org/", "http://doi.org/", "doi:"):
        if cleaned.lower().startswith(prefix):
            cleaned = cleaned[len(prefix):]
    return cleaned if DOI_RE.match(cleaned) else None


def normalize_gene_symbol(raw: str) -> str:
    return raw.strip().upper()

