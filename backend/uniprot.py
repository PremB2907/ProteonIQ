"""
ProteonIQ - UniProt REST API Client & Metadata Fetcher
"""

from typing import Dict, Any, Optional, List
from backend.config import config
from backend.http_client import http_client
from backend.identifiers import normalize_uniprot_accession
from backend.provenance import AvailabilityStatus, ResponseStatus, ScientificResult, ValidationStatus, utc_now_iso


class UniProtClient:
    """Client for interacting with UniProt REST API without synthetic sequence fallbacks."""

    BASE_URL = config.uniprot_base_url

    def fetch_by_accession_result(self, accession: str) -> ScientificResult:
        acc_clean = normalize_uniprot_accession(accession)
        if not acc_clean:
            return ScientificResult(
                availability=AvailabilityStatus.UNAVAILABLE,
                validation=ValidationStatus.INVALID,
                response_status=ResponseStatus.VALIDATION_FAILED,
                provider="UniProtKB",
                query=accession,
                error=f"Invalid UniProt accession format: '{accession}'",
            )
        url = f"{self.BASE_URL}/{acc_clean}.json"
        status, data, err, req_id = http_client.get_json("UniProtKB", url)
        if status != ResponseStatus.SUCCESS or not isinstance(data, dict):
            return ScientificResult(
                availability=AvailabilityStatus.UNAVAILABLE,
                validation=ValidationStatus.UNVERIFIED,
                response_status=status,
                provider="UniProtKB",
                request_id=req_id,
                query=accession,
                source_id=acc_clean,
                source_url=url,
                error=err,
            )
        parsed = self._parse_uniprot_payload(data, source_url=url)
        return ScientificResult(
            data=parsed,
            availability=AvailabilityStatus.LIVE,
            validation=ValidationStatus(parsed["validation"]),
            response_status=ResponseStatus.SUCCESS,
            provider="UniProtKB",
            request_id=req_id,
            query=accession,
            source_id=parsed.get("uniprot_id"),
            source_url=url,
            limitations=parsed.get("limitations", []),
        )

    def fetch_by_accession(self, accession: str) -> Optional[Dict[str, Any]]:
        res = self.fetch_by_accession_result(accession)
        return res.data if res.response_status == ResponseStatus.SUCCESS else None

    def search_by_query(self, query: str, organism_id: Optional[int] = 9606, size: int = 5) -> Optional[Dict[str, Any]]:
        query_clean = query.strip()
        if not query_clean:
            return None
        org_filter = f"+AND+organism_id:{organism_id}" if organism_id else ""
        url = f"{self.BASE_URL}/search?query=gene_exact:{query_clean}{org_filter}&format=json&size={size}"
        status, data, err, _ = http_client.get_json("UniProtKB", url)
        if status != ResponseStatus.SUCCESS or not isinstance(data, dict):
            return None
        results = data.get("results", [])
        if not results:
            return None
        parsed = self._parse_uniprot_payload(results[0], source_url=url)
        if len(results) > 1:
            parsed["candidate_matches"] = [r.get("primaryAccession") for r in results if r.get("primaryAccession")]
            parsed["limitations"].append(f"Multiple UniProt matches found ({len(results)}); showing top result.")
        return parsed

    def _parse_uniprot_payload(self, payload: Dict[str, Any], source_url: str = "") -> Dict[str, Any]:
        uniprot_id = payload.get("primaryAccession", "")
        if not uniprot_id:
            return {}
        genes = payload.get("genes", [])
        gene_name = genes[0].get("geneName", {}).get("value", "") if genes else ""
        symbol = gene_name or uniprot_id
        protein_desc = payload.get("proteinDescription", {})
        rec_name = protein_desc.get("recommendedName", {}).get("fullName", {}).get("value", "")
        if not rec_name and "submissionNames" in protein_desc:
            rec_name = protein_desc["submissionNames"][0].get("fullName", {}).get("value", "")
        organism = payload.get("organism", {}).get("scientificName", "")
        tax_id = payload.get("organism", {}).get("taxonId")
        sequence_data = payload.get("sequence", {})
        sequence = sequence_data.get("value", "")
        declared_length = sequence_data.get("length")
        actual_length = len(sequence) if sequence else 0

        limitations: List[str] = []
        validation = ValidationStatus.VERIFIED.value
        if not sequence:
            validation = ValidationStatus.UNVERIFIED.value
            limitations.append("Protein sequence missing from UniProt response.")
        elif declared_length is not None and declared_length != actual_length:
            validation = ValidationStatus.INVALID.value
            limitations.append(f"Sequence length mismatch: declared {declared_length}, actual {actual_length}.")

        comments = payload.get("comments", [])
        function_desc, subcellular_locs, disease_notes = "", [], []
        for comment in comments:
            ctype = comment.get("commentType", "")
            if ctype == "FUNCTION" and not function_desc:
                texts = comment.get("texts", [])
                if texts:
                    function_desc = texts[0].get("value", "")
            elif ctype == "SUBCELLULAR LOCATION":
                for loc in comment.get("subcellularLocations", []):
                    val = loc.get("location", {}).get("value", "")
                    if val:
                        subcellular_locs.append(val)
            elif ctype == "DISEASE":
                disease = comment.get("disease", {})
                dname = disease.get("diseaseId", "")
                ddesc = comment.get("note", {}).get("texts", [{}])[0].get("value", "")
                if dname or ddesc:
                    disease_notes.append({"disease_id": dname, "description": ddesc})

        return {
            "uniprot_id": uniprot_id,
            "symbol": symbol,
            "name": rec_name or symbol,
            "gene": gene_name or symbol,
            "organism": organism or "Unknown",
            "taxon_id": tax_id,
            "reviewed": payload.get("entryType", "") == "UniProtKB reviewed (Swiss-Prot)",
            "sequence": sequence,
            "sequence_length": actual_length,
            "subcellular_location": ", ".join(subcellular_locs) if subcellular_locs else "Unavailable",
            "biological_function": function_desc or "Unavailable from UniProt.",
            "disease_associations": disease_notes,
            "source": "UniProt REST API",
            "source_url": source_url,
            "availability": AvailabilityStatus.LIVE.value,
            "validation": validation,
            "retrieved_at_utc": utc_now_iso(),
            "is_synthetic": False,
            "limitations": limitations,
        }


uniprot_client = UniProtClient()
