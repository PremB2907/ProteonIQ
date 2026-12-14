"""
ProteonIQ - Scientific Data Availability & Provenance Contract
"""

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class AvailabilityStatus(str, Enum):
    LIVE = "LIVE"
    CACHED = "CACHED"
    STALE = "STALE"
    UNAVAILABLE = "UNAVAILABLE"
    DEMO = "DEMO"


class ValidationStatus(str, Enum):
    VERIFIED = "VERIFIED"
    UNVERIFIED = "UNVERIFIED"
    INVALID = "INVALID"


class ResponseStatus(str, Enum):
    SUCCESS = "SUCCESS"
    NO_RESULTS = "NO_RESULTS"
    NOT_FOUND = "NOT_FOUND"
    AMBIGUOUS_QUERY = "AMBIGUOUS_QUERY"
    PROVIDER_UNAVAILABLE = "PROVIDER_UNAVAILABLE"
    RATE_LIMITED = "RATE_LIMITED"
    TIMEOUT = "TIMEOUT"
    INVALID_RESPONSE = "INVALID_RESPONSE"
    VALIDATION_FAILED = "VALIDATION_FAILED"
    CONFIGURATION_ERROR = "CONFIGURATION_ERROR"


def utc_now_iso() -> str:
    """Returns current UTC timestamp in ISO-8601 format."""
    return datetime.now(timezone.utc).isoformat()


class ScientificResult(BaseModel):
    """Typed envelope for all scientific data returned by ProteonIQ backend modules."""

    data: Optional[Any] = None
    availability: AvailabilityStatus
    validation: ValidationStatus
    response_status: ResponseStatus = ResponseStatus.SUCCESS
    provider: str
    request_id: Optional[str] = None
    query: Optional[str] = None
    source_id: Optional[str] = None
    source_url: Optional[str] = None
    retrieved_at_utc: str = Field(default_factory=utc_now_iso)
    source_version: Optional[str] = None
    error: Optional[str] = None
    limitations: List[str] = Field(default_factory=list)
    cache_metadata: Optional[Dict[str, Any]] = None
    is_synthetic: bool = False
