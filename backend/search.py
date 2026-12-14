"""
ProteonIQ - Unified Search Coordinator Across Data Sources
"""

from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
from backend.uniprot import uniprot_client
from backend.alphafold import alphafold_client
from backend.pubmed import pubmed_client
from backend.database import db


@dataclass
class ProteinProfile:
    """Strongly-typed data container representing a complete protein entity."""

    uniprot_id: str
    symbol: str
    name: str
    gene: str
    organism: str
    sequence: str
    sequence_length: int
    subcellular_location: str
    biological_function: str
    disease_associations: List[Dict[str, Any]]
    pdb_id: str
    pdb_url: str
    plddt_scores: List[float]
    af_metrics: Dict[str, Any]
    literature: List[Dict[str, Any]]
    source: str = "ProteonIQ Aggregated Core"

    def to_dict(self) -> Dict[str, Any]:
        """Converts profile instance to serializable dictionary."""
        return {
            "uniprot_id": self.uniprot_id,
            "symbol": self.symbol,
            "name": self.name,
            "gene": self.gene,
            "organism": self.organism,
            "sequence": self.sequence,
            "sequence_length": self.sequence_length,
            "subcellular_location": self.subcellular_location,
            "biological_function": self.biological_function,
            "disease_associations": self.disease_associations,
            "pdb_id": self.pdb_id,
            "pdb_url": self.pdb_url,
            "plddt_scores": self.plddt_scores,
            "af_metrics": self.af_metrics,
            "literature": self.literature,
            "source": self.source,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ProteinProfile":
        """Instantiates profile from dictionary."""
        return cls(
            uniprot_id=data.get("uniprot_id", "P00000"),
            symbol=data.get("symbol", "UNKNOWN"),
            name=data.get("name", "Unknown Protein"),
            gene=data.get("gene", "UNKNOWN"),
            organism=data.get("organism", "Homo sapiens"),
            sequence=data.get("sequence", ""),
            sequence_length=data.get("sequence_length", 0),
            subcellular_location=data.get("subcellular_location", "Unknown"),
            biological_function=data.get("biological_function", ""),
            disease_associations=data.get("disease_associations", []),
            pdb_id=data.get("pdb_id", ""),
            pdb_url=data.get("pdb_url", ""),
            plddt_scores=data.get("plddt_scores", []),
            af_metrics=data.get("af_metrics", {}),
            literature=data.get("literature", []),
            source=data.get("source", "Cache"),
        )


class SearchCoordinator:
    """Coordinates search queries across local SQLite database, UniProt, AlphaFold, and PubMed APIs."""

    def search(self, query: str, use_cache: bool = True) -> ProteinProfile:
        clean_query = query.strip().upper()

        # Log search query
        db.log_search(query=clean_query)

        # 1. Check local SQLite Cache
        if use_cache:
            cached_data = db.get_cached_protein(clean_query)
            if cached_data:
                return ProteinProfile.from_dict(cached_data)

        # 2. Fetch metadata from UniProt
        if clean_query.startswith("P") or clean_query.startswith("Q") or clean_query.startswith("O"):
            uniprot_data = uniprot_client.fetch_by_accession(clean_query)
        else:
            uniprot_data = uniprot_client.search_by_query(clean_query)

        if not uniprot_data:
            uniprot_data = uniprot_client.search_by_query(clean_query)

        if not uniprot_data:
            return ProteinProfile(
                uniprot_id="UNAVAILABLE",
                symbol=clean_query,
                name="Protein data unavailable",
                gene=clean_query,
                organism="Unknown",
                sequence="",
                sequence_length=0,
                subcellular_location="Unavailable",
                biological_function="UniProt provider unavailable or no matching protein found.",
                disease_associations=[],
                pdb_id="",
                pdb_url="",
                plddt_scores=[],
                af_metrics={"mean_plddt": None, "very_high_pct": None, "confident_pct": None, "low_pct": None, "very_low_pct": None, "num_residues": 0},
                literature=[],
                source="UNAVAILABLE",
            )

        uniprot_id = uniprot_data["uniprot_id"]
        symbol = uniprot_data["symbol"]

        # 3. Fetch AlphaFold 3D structure & pLDDT confidence
        af_data = alphafold_client.fetch_structure_metadata(uniprot_id)

        # 4. Fetch PubMed research literature
        literature = pubmed_client.search_literature(f"{symbol} {uniprot_id}")

        # Assemble unified profile
        profile = ProteinProfile(
            uniprot_id=uniprot_id,
            symbol=symbol,
            name=uniprot_data["name"],
            gene=uniprot_data["gene"],
            organism=uniprot_data["organism"],
            sequence=uniprot_data["sequence"],
            sequence_length=uniprot_data["sequence_length"],
            subcellular_location=uniprot_data["subcellular_location"],
            biological_function=uniprot_data["biological_function"],
            disease_associations=uniprot_data.get("disease_associations", []),
            pdb_id=af_data.get("pdb_id") or "",
            pdb_url=af_data.get("pdb_url") or "",
            plddt_scores=af_data.get("plddt_scores", []),
            af_metrics=af_data.get("metrics", {}),
            literature=literature,
            source="UniProt + AlphaFold + PubMed Integrated Engine",
        )

        # Save to SQLite Cache
        db.cache_protein(uniprot_id=uniprot_id, symbol=symbol, data=profile.to_dict())

        return profile


search_coordinator = SearchCoordinator()
