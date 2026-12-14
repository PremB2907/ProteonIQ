"""
ProteonIQ - Bounded NCBI ClinVar Variant Acquisition Provider
"""

from typing import Any, Dict, List
from backend.config import config
from backend.http_client import http_client
from backend.provenance import AvailabilityStatus, ResponseStatus, ScientificResult, ValidationStatus, utc_now_iso


class ClinVarClient:
    """Retrieves ClinVar variant summaries via NCBI Entrez E-utilities."""

    def search_variants(self, gene_symbol: str, max_results: int = 5) -> ScientificResult:
        term = f"{gene_symbol.strip()}[gene]"
        params = {"db": "clinvar", "term": term, "retmode": "json", "retmax": max_results}
        status, data, err, req_id = http_client.get_json("ClinVar", config.pubmed_esearch_url, params=params)
        if status != ResponseStatus.SUCCESS or not isinstance(data, dict):
            return ScientificResult(
                data=[],
                availability=AvailabilityStatus.UNAVAILABLE,
                validation=ValidationStatus.UNVERIFIED,
                response_status=status,
                provider="NCBI ClinVar",
                request_id=req_id,
                query=gene_symbol,
                error=err,
            )
        id_list = data.get("esearchresult", {}).get("idlist", [])
        if not id_list:
            return ScientificResult(
                data=[],
                availability=AvailabilityStatus.LIVE,
                validation=ValidationStatus.VERIFIED,
                response_status=ResponseStatus.NO_RESULTS,
                provider="NCBI ClinVar",
                request_id=req_id,
                query=gene_symbol,
            )

        sum_params = {"db": "clinvar", "id": ",".join(id_list), "retmode": "json"}
        s_status, s_data, s_err, s_req = http_client.get_json("ClinVar", config.pubmed_esummary_url, params=sum_params)
        if s_status != ResponseStatus.SUCCESS or not isinstance(s_data, dict):
            return ScientificResult(
                data=[],
                availability=AvailabilityStatus.UNAVAILABLE,
                validation=ValidationStatus.UNVERIFIED,
                response_status=s_status,
                provider="NCBI ClinVar",
                request_id=s_req,
                query=gene_symbol,
                error=s_err,
            )

        result_map = s_data.get("result", {})
        variants: List[Dict[str, Any]] = []
        for vid in id_list:
            doc = result_map.get(vid)
            if not isinstance(doc, dict):
                continue
            germline = doc.get("germline_classification", {})
            variants.append(
                {
                    "clinvar_id": str(vid),
                    "accession": doc.get("accession"),
                    "gene_symbol": gene_symbol.strip().upper(),
                    "title": doc.get("title", ""),
                    "clinical_significance": germline.get("description") or "Not provided",
                    "review_status": germline.get("review_status") or "Unknown",
                    "source_url": f"https://www.ncbi.nlm.nih.gov/clinvar/variation/{vid}/",
                    "retrieved_at_utc": utc_now_iso(),
                    "protein_mapping_status": "UNVERIFIED",
                }
            )

        return ScientificResult(
            data=variants,
            availability=AvailabilityStatus.LIVE,
            validation=ValidationStatus.VERIFIED if variants else ValidationStatus.UNVERIFIED,
            response_status=ResponseStatus.SUCCESS,
            provider="NCBI ClinVar",
            request_id=s_req,
            query=gene_symbol,
            limitations=["ClinVar submissions vary in review status; protein-level coordinate mapping requires sequence verification."],
        )


clinvar_client = ClinVarClient()

