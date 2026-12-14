"""
ProteonIQ - Canonical Structural Analysis Service
"""

import statistics
from backend.alphafold import alphafold_client
from backend.structure.geometry import compute_geometry
from backend.structure.models import StructureAnalysisResult, StructureSourceType


class StructuralAnalysisService:
    """Provides genuine structure analysis from AlphaFold DB and PDB coordinates."""

    def analyze_alphafold(self, uniprot_id: str) -> StructureAnalysisResult:
        af = alphafold_client.fetch_structure_metadata(uniprot_id)
        pdb_content = af.get("pdb_content", "")
        scores = af.get("plddt_scores", [])
        geom = compute_geometry(pdb_content, structure_id=af.get("pdb_id") or uniprot_id) if pdb_content else None

        return StructureAnalysisResult(
            uniprot_id=uniprot_id.strip().upper(),
            structure_id=af.get("pdb_id"),
            source_type=StructureSourceType.PREDICTED_STRUCTURE,
            provider="AlphaFold DB EBI API",
            availability=af.get("availability", "UNAVAILABLE"),
            validation=af.get("validation", "UNVERIFIED"),
            geometry=geom,
            mean_plddt=round(statistics.mean(scores), 2) if scores else None,
            median_plddt=round(statistics.median(scores), 2) if scores else None,
            limitations=af.get("limitations", []),
        )


structural_service = StructuralAnalysisService()

