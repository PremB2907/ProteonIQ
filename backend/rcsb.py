"""
ProteonIQ - RCSB PDB Experimental Structure Provider
"""

from typing import Any, Dict, List
from backend.config import config
from backend.http_client import http_client
from backend.identifiers import normalize_pdb_id
from backend.provenance import AvailabilityStatus, ResponseStatus, ScientificResult, ValidationStatus


class RCSBClient:
    """Client for RCSB PDB Data API."""

    def fetch_entry(self, pdb_id: str) -> ScientificResult:
        norm_id = normalize_pdb_id(pdb_id)
        if not norm_id:
            return ScientificResult(
                availability=AvailabilityStatus.UNAVAILABLE,
                validation=ValidationStatus.INVALID,
                response_status=ResponseStatus.VALIDATION_FAILED,
                provider="RCSB PDB",
                query=pdb_id,
                error=f"Invalid PDB identifier: '{pdb_id}'",
            )

        url = f"{config.rcsb_data_url}/{norm_id}"
        status, data, err, req_id = http_client.get_json("RCSB PDB", url)
        if status != ResponseStatus.SUCCESS or not isinstance(data, dict):
            return ScientificResult(
                availability=AvailabilityStatus.UNAVAILABLE,
                validation=ValidationStatus.UNVERIFIED,
                response_status=status,
                provider="RCSB PDB",
                request_id=req_id,
                query=pdb_id,
                source_id=norm_id,
                source_url=url,
                error=err,
            )

        exptl = data.get("exptl", [{}])
        method = exptl[0].get("method", "Unknown") if exptl else "Unknown"
        rcsb_info = data.get("rcsb_entry_info", {})
        res_list = rcsb_info.get("resolution_combined") or []
        resolution = res_list[0] if res_list else None
        title = data.get("struct", {}).get("title", "Unavailable")
        release_date = data.get("rcsb_accession_info", {}).get("initial_release_date")

        parsed = {
            "pdb_id": norm_id,
            "title": title,
            "experimental_method": method,
            "resolution_angstrom": resolution,
            "release_date": release_date,
            "polymer_entity_count": rcsb_info.get("polymer_entity_count"),
            "download_pdb_url": f"https://files.rcsb.org/download/{norm_id}.pdb",
        }
        return ScientificResult(
            data=parsed,
            availability=AvailabilityStatus.LIVE,
            validation=ValidationStatus.VERIFIED,
            response_status=ResponseStatus.SUCCESS,
            provider="RCSB PDB",
            request_id=req_id,
            query=pdb_id,
            source_id=norm_id,
            source_url=url,
            limitations=["Experimental PDB structures may represent partial fragments, complexes, or mutated constructs."],
        )


rcsb_client = RCSBClient()

