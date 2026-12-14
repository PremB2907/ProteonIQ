"""
ProteonIQ - NCBI PubMed eUtils Literature Citation Engine
Retrieves genuine peer-reviewed literature from NCBI PubMed. Never fabricates citations.
"""

from typing import List, Dict, Any
import requests
from backend.provenance import AvailabilityStatus, ScientificResult, ValidationStatus, utc_now_iso


class PubMedClient:
    """Client for NCBI Entrez PubMed eUtils API to retrieve real peer-reviewed scientific literature."""

    ESEARCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
    ESUMMARY_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"

    def __init__(self, timeout: int = 8):
        self.timeout = timeout

    def search_literature_with_status(self, query: str, max_results: int = 5) -> ScientificResult:
        """Queries PubMed and returns a typed ScientificResult distinguishing NO_RESULTS vs UNAVAILABLE."""
        clean_query = f"{query}[Title/Abstract] AND Homo sapiens[Organism]"
        params = {
            "db": "pubmed",
            "term": clean_query,
            "retmode": "json",
            "retmax": max_results,
            "sort": "pub_date",
        }
        try:
            resp = requests.get(self.ESEARCH_URL, params=params, timeout=self.timeout)
            if resp.status_code != 200:
                return ScientificResult(
                    data=[],
                    availability=AvailabilityStatus.UNAVAILABLE,
                    validation=ValidationStatus.UNVERIFIED,
                    provider="NCBI PubMed eUtils",
                    source_url=self.ESEARCH_URL,
                    error=f"PROVIDER_UNAVAILABLE: HTTP {resp.status_code}",
                    limitations=["PubMed service returned non-200 status."],
                )
            payload = resp.json()
            if "esearchresult" not in payload:
                return ScientificResult(
                    data=[],
                    availability=AvailabilityStatus.UNAVAILABLE,
                    validation=ValidationStatus.INVALID,
                    provider="NCBI PubMed eUtils",
                    source_url=self.ESEARCH_URL,
                    error="INVALID_RESPONSE: Missing esearchresult",
                )
            id_list = payload.get("esearchresult", {}).get("idlist", [])
            if not id_list:
                return ScientificResult(
                    data=[],
                    availability=AvailabilityStatus.LIVE,
                    validation=ValidationStatus.VERIFIED,
                    provider="NCBI PubMed eUtils",
                    source_url=self.ESEARCH_URL,
                    error="NO_RESULTS",
                )
            articles = self._fetch_summaries(id_list)
            return ScientificResult(
                data=articles,
                availability=AvailabilityStatus.LIVE,
                validation=ValidationStatus.VERIFIED if articles else ValidationStatus.UNVERIFIED,
                provider="NCBI PubMed eUtils",
                source_url=self.ESUMMARY_URL,
                retrieved_at_utc=utc_now_iso(),
            )
        except Exception as e:
            return ScientificResult(
                data=[],
                availability=AvailabilityStatus.UNAVAILABLE,
                validation=ValidationStatus.UNVERIFIED,
                provider="NCBI PubMed eUtils",
                source_url=self.ESEARCH_URL,
                error=f"PROVIDER_UNAVAILABLE: {e}",
                limitations=["PubMed API request failed."],
            )

    def search_literature(self, query: str, max_results: int = 5) -> List[Dict[str, Any]]:
        """Queries PubMed for recent literature. Returns empty list if unavailable or no results."""
        result = self.search_literature_with_status(query=query, max_results=max_results)
        return result.data or []

    def _fetch_summaries(self, pmid_list: List[str]) -> List[Dict[str, Any]]:
        """Fetches article metadata for a list of PubMed IDs."""
        try:
            params = {
                "db": "pubmed",
                "id": ",".join(pmid_list),
                "retmode": "json",
            }
            resp = requests.get(self.ESUMMARY_URL, params=params, timeout=self.timeout)
            if resp.status_code == 200:
                result = resp.json().get("result", {})
                articles = []
                for pmid in pmid_list:
                    if pmid in result and isinstance(result[pmid], dict):
                        doc = result[pmid]
                        title = doc.get("title")
                        if not title:
                            continue
                        authors = [a.get("name", "") for a in doc.get("authors", [])[:3] if a.get("name")]
                        author_str = ", ".join(authors) + (" et al." if len(doc.get("authors", [])) > 3 else "")
                        articles.append(
                            {
                                "pmid": pmid,
                                "title": title,
                                "authors": author_str or "Unknown",
                                "journal": doc.get("source", "Unknown"),
                                "pub_date": doc.get("pubdate", "Unknown"),
                                "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
                            }
                        )
                return articles
        except Exception as e:
            print(f"[PubMedClient] Fetch summaries failed: {e}")

        return []


# Singleton instance
pubmed_client = PubMedClient()
