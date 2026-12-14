"""
ProteonIQ - Structural Bioinformatics Data Models
"""

from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class StructureSourceType(str, Enum):
    EXPERIMENTAL_STRUCTURE = "EXPERIMENTAL_STRUCTURE"
    PREDICTED_STRUCTURE = "PREDICTED_STRUCTURE"
    EDUCATIONAL_DEMONSTRATION = "EDUCATIONAL_DEMONSTRATION"


class ResidueIdentity(BaseModel):
    structure_id: str
    chain_id: str
    author_resnum: int
    insertion_code: str = ""
    resname: str


class StructureGeometry(BaseModel):
    atom_count: int
    residue_count: int
    chain_count: int
    centroid: Optional[List[float]] = None
    unweighted_rg_angstrom: Optional[float] = None
    ca_contact_count: int = 0
    contact_threshold_angstrom: float = 8.0


class StructureComparisonResult(BaseModel):
    reference_id: str
    mobile_id: str
    aligned_residue_count: int
    rmsd_angstrom: Optional[float] = None
    limitations: List[str] = Field(default_factory=list)


class StructureAnalysisResult(BaseModel):
    uniprot_id: str
    structure_id: Optional[str] = None
    source_type: StructureSourceType
    provider: str
    availability: str
    validation: str
    geometry: Optional[StructureGeometry] = None
    mean_plddt: Optional[float] = None
    median_plddt: Optional[float] = None
    limitations: List[str] = Field(default_factory=list)

