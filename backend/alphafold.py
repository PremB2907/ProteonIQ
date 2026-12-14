"""
ProteonIQ - AlphaFold 3D Structure & Confidence API Client
Retrieves genuine AlphaFold DB 3D structure PDB files and per-residue pLDDT metrics.
Never fabricates synthetic pLDDT scores or structure metadata.
"""

import math
from typing import Dict, Any, List, Optional
import requests
from backend.provenance import AvailabilityStatus, ValidationStatus, utc_now_iso


class AlphaFoldClient:
    """Client for AlphaFold DB API to retrieve 3D structure PDB files and per-residue pLDDT metrics."""

    BASE_URL = "https://alphafold.ebi.ac.uk/api/prediction"

    def __init__(self, timeout: int = 8):
        self.timeout = timeout

    def fetch_structure_metadata(self, uniprot_id: str) -> Dict[str, Any]:
        """Fetches AlphaFold DB entry metadata and structure file links for a UniProt ID."""
        acc_clean = uniprot_id.strip().upper()
        url = f"{self.BASE_URL}/{acc_clean}"
        error_msg: Optional[str] = None

        try:
            resp = requests.get(url, timeout=self.timeout)
            if resp.status_code == 200:
                data = resp.json()
                if isinstance(data, list) and len(data) > 0:
                    entry = data[0]
                    returned_acc = str(entry.get("uniprotAccession", acc_clean)).strip().upper()
                    if returned_acc != acc_clean:
                        error_msg = f"Accession mismatch: requested {acc_clean}, got {returned_acc}"
                    else:
                        pdb_url = entry.get("pdbUrl", "")
                        bcif_url = entry.get("bcifUrl", "")
                        pdb_content = ""
                        if pdb_url:
                            pdb_resp = requests.get(pdb_url, timeout=self.timeout)
                            if pdb_resp.status_code == 200:
                                pdb_content = pdb_resp.text

                        plddt_scores = self._extract_plddt_from_pdb(pdb_content)
                        metrics = self._calculate_confidence_metrics(plddt_scores)
                        return {
                            "uniprot_id": acc_clean,
                            "pdb_id": entry.get("entryId", f"AF-{acc_clean}-F1"),
                            "pdb_url": pdb_url,
                            "bcif_url": bcif_url,
                            "pdb_content": pdb_content,
                            "plddt_scores": plddt_scores,
                            "metrics": metrics,
                            "availability": AvailabilityStatus.LIVE.value,
                            "validation": ValidationStatus.VERIFIED.value if plddt_scores else ValidationStatus.UNVERIFIED.value,
                            "source": "AlphaFold DB EBI API",
                            "source_url": url,
                            "retrieved_at_utc": utc_now_iso(),
                            "is_synthetic": False,
                            "error": None if plddt_scores else "No valid pLDDT scores found in PDB",
                            "limitations": [
                                "pLDDT represents local protein structure prediction confidence (0-100), not clinical or functional certainty."
                            ],
                        }
                else:
                    error_msg = f"Empty or invalid AlphaFold response for {acc_clean}"
            else:
                error_msg = f"AlphaFold API HTTP {resp.status_code}"
        except requests.Timeout:
            error_msg = f"AlphaFold API request timed out after {self.timeout}s"
        except Exception as e:
            error_msg = f"AlphaFold API request failed: {e}"

        return {
            "uniprot_id": acc_clean,
            "pdb_id": None,
            "pdb_url": None,
            "bcif_url": None,
            "pdb_content": "",
            "plddt_scores": [],
            "metrics": self._calculate_confidence_metrics([]),
            "availability": AvailabilityStatus.UNAVAILABLE.value,
            "validation": ValidationStatus.UNVERIFIED.value,
            "source": "AlphaFold DB EBI API",
            "source_url": url,
            "retrieved_at_utc": utc_now_iso(),
            "is_synthetic": False,
            "error": error_msg or "AlphaFold structure unavailable",
            "limitations": ["AlphaFold structure and pLDDT confidence data are unavailable."],
        }

    def _extract_plddt_from_pdb(self, pdb_content: str) -> List[float]:
        """Parses ATOM records from PDB file format to extract validated per-residue B-factor (pLDDT)."""
        if not pdb_content:
            return []

        scores: List[float] = []
        last_res_num = None

        for line in pdb_content.splitlines():
            if line.startswith("ATOM  "):
                try:
                    res_num = int(line[22:26].strip())
                    b_factor = float(line[60:66].strip())
                    if not math.isfinite(b_factor) or b_factor < 0.0 or b_factor > 100.0:
                        continue
                    if res_num != last_res_num:
                        scores.append(b_factor)
                        last_res_num = res_num
                except ValueError:
                    continue

        return scores

    def _calculate_confidence_metrics(self, plddt_scores: List[float]) -> Dict[str, Any]:
        """Calculates statistical summary metrics from valid pLDDT scores only."""
        valid_scores = [
            float(s) for s in plddt_scores
            if isinstance(s, (int, float)) and math.isfinite(s) and 0.0 <= float(s) <= 100.0
        ]
        if not valid_scores:
            return {
                "mean_plddt": None,
                "very_high_pct": None,
                "confident_pct": None,
                "low_pct": None,
                "very_low_pct": None,
                "num_residues": 0,
            }

        total = len(valid_scores)
        mean_val = sum(valid_scores) / total
        v_high = sum(1 for s in valid_scores if s >= 90.0)
        conf = sum(1 for s in valid_scores if 70.0 <= s < 90.0)
        low = sum(1 for s in valid_scores if 50.0 <= s < 70.0)
        v_low = sum(1 for s in valid_scores if s < 50.0)

        return {
            "mean_plddt": round(mean_val, 2),
            "very_high_pct": round((v_high / total) * 100, 1),
            "confident_pct": round((conf / total) * 100, 1),
            "low_pct": round((low / total) * 100, 1),
            "very_low_pct": round((v_low / total) * 100, 1),
            "num_residues": total,
        }


# Singleton instance
alphafold_client = AlphaFoldClient()
