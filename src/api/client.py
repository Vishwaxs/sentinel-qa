"""Typed HTTP client for the REST API under test.

A thin, reusable wrapper over ``httpx`` that:
* binds the base URL and a sane timeout from :class:`Settings`,
* retries idempotent reads on transient network/5xx errors (tenacity, exp. backoff),
* raises a single, descriptive :class:`ApiError` so tests assert on one exception type,
* logs every request/response at DEBUG for fast triage.
"""

from __future__ import annotations

from typing import Any

import httpx
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

from src.config import Settings
from src.core.logger import get_logger

log = get_logger("api.client")

_RETRYABLE = (httpx.TransportError, httpx.RemoteProtocolError)


class ApiError(RuntimeError):
    """Raised when the API returns an unexpected status or is unreachable."""

    def __init__(self, message: str, *, status_code: int | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code


class ApiClient:
    """Reusable HTTP client bound to the API under test."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._client = httpx.Client(
            base_url=settings.api_base_url,
            timeout=settings.api_timeout_s,
            headers={"Accept": "application/json"},
        )

    # --- lifecycle ----------------------------------------------------------
    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> ApiClient:
        return self

    def __exit__(self, *_exc: object) -> None:
        self.close()

    # --- verbs --------------------------------------------------------------
    def get(self, path: str, **kwargs: Any) -> httpx.Response:
        return self._request_with_retry("GET", path, **kwargs)

    def post(self, path: str, **kwargs: Any) -> httpx.Response:
        # POST is not retried by default (may not be idempotent).
        return self._request("POST", path, **kwargs)

    # --- internals ----------------------------------------------------------
    def _request(self, method: str, path: str, **kwargs: Any) -> httpx.Response:
        log.debug("%s %s", method, path)
        try:
            response = self._client.request(method, path, **kwargs)
        except _RETRYABLE as exc:  # pragma: no cover - network dependent
            raise ApiError(f"{method} {path} failed: {exc}") from exc
        log.debug("-> %s (%d bytes)", response.status_code, len(response.content))
        return response

    def _request_with_retry(self, method: str, path: str, **kwargs: Any) -> httpx.Response:
        retrier = retry(
            reraise=True,
            stop=stop_after_attempt(self._settings.api_max_retries + 1),
            wait=wait_exponential(multiplier=0.5, max=4),
            retry=retry_if_exception_type(_RETRYABLE),
        )
        return retrier(self._request)(method, path, **kwargs)

    # --- assertions ---------------------------------------------------------
    @staticmethod
    def expect_status(response: httpx.Response, expected: int) -> httpx.Response:
        if response.status_code != expected:
            raise ApiError(
                f"{response.request.method} {response.request.url} "
                f"expected {expected}, got {response.status_code}: {response.text[:200]}",
                status_code=response.status_code,
            )
        return response
