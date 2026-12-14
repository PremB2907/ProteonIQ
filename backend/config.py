"""
ProteonIQ - Centralized Provider Configuration
"""

import os
from dataclasses import dataclass, field
from typing import Dict, Set


@dataclass
class ProviderConfig:
    uniprot_base_url: str = "https://rest.uniprot.org/uniprotkb"
    alphafold_base_url: str = "https://alphafold.ebi.ac.uk/api/prediction"
    rcsb_data_url: str = "https://data.rcsb.org/rest/v1/core/entry"
    rcsb_search_url: str = "https://search.rcsb.org/rcsbsearch/v2/query"
    pubmed_esearch_url: str = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
    pubmed_esummary_url: str = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"
    pubmed_efetch_url: str = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"

    connect_timeout_s: float = 5.0
    read_timeout_s: float = 20.0
    max_retries: int = 3
    max_response_bytes: int = 15 * 1024 * 1024  # 15 MB

    offline_mode: bool = field(default_factory=lambda: os.getenv("PROTEONIQ_OFFLINE", "0") == "1")
    contact_email: str = field(default_factory=lambda: os.getenv("PROTEONIQ_CONTACT_EMAIL", ""))
    user_agent: str = "ProteonIQ/2.0 (Educational-Research-Platform)"

    cache_ttl_seconds: Dict[str, int] = field(
        default_factory=lambda: {
            "uniprot": 7 * 86400,
            "alphafold": 7 * 86400,
            "structure_file": 30 * 86400,
            "rcsb": 7 * 86400,
            "pubmed": 86400,
        }
    )

    allowed_hosts: Set[str] = field(
        default_factory=lambda: {
            "rest.uniprot.org",
            "alphafold.ebi.ac.uk",
            "data.rcsb.org",
            "search.rcsb.org",
            "files.rcsb.org",
            "eutils.ncbi.nlm.nih.gov",
            "api.groq.com",
        }
    )


config = ProviderConfig()

