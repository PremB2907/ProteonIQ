"""
ProteonIQ - Canonical Model Provider Gateway
Distinguishes GENUINE_MODEL_RESPONSE, DETERMINISTIC_TEMPLATE, MOCK_RESPONSE, and failure states.
"""

from enum import Enum
from typing import Optional
from pydantic import BaseModel


class ModelResponseStatus(str, Enum):
    GENUINE_MODEL_RESPONSE = "GENUINE_MODEL_RESPONSE"
    DETERMINISTIC_TEMPLATE = "DETERMINISTIC_TEMPLATE"
    MOCK_RESPONSE = "MOCK_RESPONSE"
    MODEL_UNAVAILABLE = "MODEL_UNAVAILABLE"
    MODEL_TIMEOUT = "MODEL_TIMEOUT"
    RATE_LIMITED = "RATE_LIMITED"
    INVALID_MODEL_RESPONSE = "INVALID_MODEL_RESPONSE"


class GatewayResponse(BaseModel):
    provider: str
    model_id: str
    status: ModelResponseStatus
    raw_text: str = ""
    duration_ms: float = 0.0
    error: Optional[str] = None
    prompt_version: str = "1.0.0"

