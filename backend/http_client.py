"""
ProteonIQ - Shared Resilient HTTP Client
Provides session reuse, bounded retries with exponential backoff + jitter,
host allowlisting (SSRF protection), response size limits, and observability.
"""

import random
import time
import uuid
from typing import Any, Dict, Optional, Tuple
from urllib.parse import urlparse
import requests
from backend.config import config
from backend.provenance import ResponseStatus, utc_now_iso


RETRYABLE_STATUS_CODES = {429, 502, 503, 504}


class SafeHTTPClient:
    """Shared HTTP client with retry, rate-limit, and SSRF protections."""

    def __init__(self) -> None:
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": config.user_agent})
        self.metrics: Dict[str, Dict[str, Any]] = {}

    def _record_metric(
        self, provider: str, status: ResponseStatus, duration_ms: float, retries: int, error: Optional[str] = None
    ) -> None:
        m = self.metrics.setdefault(
            provider,
            {
                "last_request_utc": None,
                "last_success_utc": None,
                "last_failure_category": None,
                "last_duration_ms": 0.0,
                "total_requests": 0,
                "total_retries": 0,
            },
        )
        now = utc_now_iso()
        m["last_request_utc"] = now
        m["last_duration_ms"] = round(duration_ms, 2)
        m["total_requests"] += 1
        m["total_retries"] += retries
        if status in (ResponseStatus.SUCCESS, ResponseStatus.NO_RESULTS):
            m["last_success_utc"] = now
        else:
            m["last_failure_category"] = error or status.value

    def is_allowed_url(self, url: str) -> bool:
        parsed = urlparse(url)
        return parsed.scheme == "https" and (parsed.hostname or "").lower() in config.allowed_hosts

    def get_json(
        self,
        provider: str,
        url: str,
        params: Optional[Dict[str, Any]] = None,
        timeout: Optional[Tuple[float, float]] = None,
        max_retries: Optional[int] = None,
    ) -> Tuple[ResponseStatus, Optional[Any], Optional[str], str]:
        """Executes a GET request expecting JSON. Returns (ResponseStatus, data, error_msg, request_id)."""
        req_id = str(uuid.uuid4())[:8]
        if config.offline_mode:
            return ResponseStatus.PROVIDER_UNAVAILABLE, None, "Offline mode is enabled.", req_id
        if not self.is_allowed_url(url):
            return ResponseStatus.CONFIGURATION_ERROR, None, f"Disallowed external URL host: {urlparse(url).hostname}", req_id

        t_out = timeout or (config.connect_timeout_s, config.read_timeout_s)
        retries_left = config.max_retries if max_retries is None else max_retries
        attempt = 0
        start = time.monotonic()

        while True:
            try:
                resp = self.session.get(url, params=params, timeout=t_out, allow_redirects=True)
                if resp.status_code == 200:
                    if len(resp.content) > config.max_response_bytes:
                        dur = (time.monotonic() - start) * 1000
                        self._record_metric(provider, ResponseStatus.INVALID_RESPONSE, dur, attempt, "Response exceeds size limit")
                        return ResponseStatus.INVALID_RESPONSE, None, "Response exceeds maximum allowed size.", req_id
                    ctype = resp.headers.get("Content-Type", "").lower()
                    if ctype and "json" not in ctype and "text/plain" not in ctype:
                        dur = (time.monotonic() - start) * 1000
                        self._record_metric(provider, ResponseStatus.INVALID_RESPONSE, dur, attempt, f"Unexpected Content-Type: {ctype}")
                        return ResponseStatus.INVALID_RESPONSE, None, f"Unexpected Content-Type: {ctype}", req_id
                    try:
                        data = resp.json()
                    except ValueError as e:
                        dur = (time.monotonic() - start) * 1000
                        self._record_metric(provider, ResponseStatus.INVALID_RESPONSE, dur, attempt, "Invalid JSON")
                        return ResponseStatus.INVALID_RESPONSE, None, f"Invalid JSON response: {e}", req_id
                    dur = (time.monotonic() - start) * 1000
                    self._record_metric(provider, ResponseStatus.SUCCESS, dur, attempt)
                    return ResponseStatus.SUCCESS, data, None, req_id

                if resp.status_code == 404:
                    dur = (time.monotonic() - start) * 1000
                    self._record_metric(provider, ResponseStatus.NOT_FOUND, dur, attempt, "HTTP 404")
                    return ResponseStatus.NOT_FOUND, None, "HTTP 404 Not Found", req_id

                if resp.status_code in RETRYABLE_STATUS_CODES and attempt < retries_left:
                    retry_after = resp.headers.get("Retry-After")
                    delay = float(retry_after) if retry_after and retry_after.isdigit() else (0.5 * (2**attempt) + random.uniform(0, 0.25))
                    time.sleep(min(delay, 5.0))
                    attempt += 1
                    continue

                status = ResponseStatus.RATE_LIMITED if resp.status_code == 429 else ResponseStatus.PROVIDER_UNAVAILABLE
                dur = (time.monotonic() - start) * 1000
                self._record_metric(provider, status, dur, attempt, f"HTTP {resp.status_code}")
                return status, None, f"HTTP {resp.status_code}", req_id

            except requests.Timeout as e:
                if attempt < retries_left:
                    time.sleep(0.5 * (2**attempt) + random.uniform(0, 0.25))
                    attempt += 1
                    continue
                dur = (time.monotonic() - start) * 1000
                self._record_metric(provider, ResponseStatus.TIMEOUT, dur, attempt, "Timeout")
                return ResponseStatus.TIMEOUT, None, f"Request timed out: {e}", req_id
            except requests.RequestException as e:
                if attempt < retries_left:
                    time.sleep(0.5 * (2**attempt) + random.uniform(0, 0.25))
                    attempt += 1
                    continue
                dur = (time.monotonic() - start) * 1000
                self._record_metric(provider, ResponseStatus.PROVIDER_UNAVAILABLE, dur, attempt, str(e))
                return ResponseStatus.PROVIDER_UNAVAILABLE, None, f"Network error: {e}", req_id


http_client = SafeHTTPClient()

