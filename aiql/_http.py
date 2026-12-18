from __future__ import annotations

import email.utils
import os
import random
import time
import uuid
from collections.abc import Mapping
from datetime import datetime, timezone
from typing import Any

import httpx

from aiql._exceptions import APIConnectionError, error_from_response
from aiql._types import RequestOptions

DEFAULT_BASE_URL = "https://aiql-gateway.vercel.app/v2"
DEFAULT_VERSION = "2026-12-13"
DEFAULT_MAX_RETRIES = 3
MAX_RETRY_WAIT = 30.0
SAFE_METHODS = {"GET", "HEAD", "OPTIONS"}


def _env(name: str) -> str | None:
    value = os.environ.get(name)
    return value if value not in (None, "") else None


def parse_retry_after(value: str | None) -> float | None:
    if value is None or value == "":
        return None
    try:
        seconds = float(value)
        if seconds >= 0:
            return seconds
    except ValueError:
        pass
    try:
        when = email.utils.parsedate_to_datetime(value)
        if when.tzinfo is None:
            when = when.replace(tzinfo=timezone.utc)
        delay = (when - datetime.now(timezone.utc)).total_seconds()
        return max(0.0, delay)
    except (TypeError, ValueError, IndexError, OverflowError):
        return None


def compute_backoff(attempt: int) -> float:
    base = min(MAX_RETRY_WAIT, (2**attempt))
    jitter = random.uniform(0, base / 2)
    return min(MAX_RETRY_WAIT, base + jitter)


class ResponseMetadata:
    def __init__(self) -> None:
        self.aiql_version: str | None = None
        self.aiql_latest_version: str | None = None
        self.request_id: str | None = None
        self.rate_limit: str | None = None
        self.rate_limit_policy: str | None = None

    def update(self, headers: Mapping[str, str]) -> None:
        lowered = {k.lower(): v for k, v in headers.items()}
        if "aiql-version" in lowered:
            self.aiql_version = lowered["aiql-version"]
        if "aiql-latest-version" in lowered:
            self.aiql_latest_version = lowered["aiql-latest-version"]
        if "aiql-request-id" in lowered:
            self.request_id = lowered["aiql-request-id"]
        if "ratelimit" in lowered:
            self.rate_limit = lowered["ratelimit"]
        if "ratelimit-policy" in lowered:
            self.rate_limit_policy = lowered["ratelimit-policy"]


class BaseClient:
    def __init__(
        self,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        workspace: str | None = None,
        version: str | None = None,
        max_retries: int = DEFAULT_MAX_RETRIES,
        timeout: float = 60.0,
    ) -> None:
        resolved_key = api_key if api_key is not None else _env("AIQL_API_KEY")
        if not resolved_key:
            raise ValueError(
                "AIQL_API_KEY is required. Set the env var or pass api_key to the client.",
            )
        resolved_base = base_url if base_url is not None else _env("AIQL_BASE_URL")
        self.api_key = resolved_key
        self.base_url = (resolved_base or DEFAULT_BASE_URL).rstrip("/")
        self.workspace = workspace if workspace is not None else _env("AIQL_WORKSPACE")
        self.version = version if version is not None else DEFAULT_VERSION
        self.max_retries = max_retries
        self.timeout = timeout
        self._meta = ResponseMetadata()

    @property
    def aiql_version(self) -> str | None:
        return self._meta.aiql_version

    @property
    def aiql_latest_version(self) -> str | None:
        return self._meta.aiql_latest_version

    @property
    def request_id(self) -> str | None:
        return self._meta.request_id

    @property
    def rate_limit(self) -> str | None:
        return self._meta.rate_limit

    @property
    def rate_limit_policy(self) -> str | None:
        return self._meta.rate_limit_policy

    def _build_headers(
        self,
        *,
        method: str,
        options: RequestOptions | None,
    ) -> dict[str, str]:
        options = options or RequestOptions()
        headers: dict[str, str] = {
            "Accept": "application/json",
            "Authorization": f"Bearer {self.api_key}",
            "AiQL-Version": options.version or self.version,
            "User-Agent": "aiql-python/1.0.0",
        }
        workspace = options.workspace if options.workspace is not None else self.workspace
        if workspace:
            headers["AiQL-Workspace"] = workspace

        idem = options.idempotency_key
        if idem is False:
            pass
        elif isinstance(idem, str):
            headers["Idempotency-Key"] = idem
        elif method.upper() == "POST":
            headers["Idempotency-Key"] = str(uuid.uuid4())

        if options.headers:
            headers.update(dict(options.headers))
        return headers

    def _should_retry(
        self,
        *,
        method: str,
        status_code: int | None,
        headers: Mapping[str, str],
        request_headers: Mapping[str, str],
        exc: BaseException | None,
    ) -> bool:
        if exc is not None:
            return method.upper() in SAFE_METHODS or "idempotency-key" in {
                k.lower() for k in request_headers
            }

        if status_code is None:
            return False
        if status_code == 429:
            return True
        if status_code == 409:
            return parse_retry_after(headers.get("retry-after") or headers.get("Retry-After")) is not None
        if status_code >= 500:
            return method.upper() in SAFE_METHODS or "idempotency-key" in {
                k.lower() for k in request_headers
            }
        return False

    def _retry_delay(
        self,
        *,
        attempt: int,
        status_code: int | None,
        headers: Mapping[str, str],
    ) -> float:
        retry_after_header = None
        for key, value in headers.items():
            if key.lower() == "retry-after":
                retry_after_header = value
                break
        parsed = parse_retry_after(retry_after_header)
        if status_code in (429, 409) and parsed is not None:
            return min(parsed, MAX_RETRY_WAIT)
        return compute_backoff(attempt)

    def _parse_payload(self, response: httpx.Response) -> Any:
        if response.status_code == 204 or not response.content:
            return None
        content_type = response.headers.get("content-type", "")
        if "application/json" in content_type:
            try:
                return response.json()
            except ValueError:
                return response.text
        try:
            return response.json()
        except ValueError:
            return response.text

    def _raise_for_status(self, response: httpx.Response) -> None:
        headers = {k: v for k, v in response.headers.items()}
        payload = self._parse_payload(response)
        retry_after = parse_retry_after(response.headers.get("Retry-After"))
        raise error_from_response(
            status_code=response.status_code,
            payload=payload,
            headers=headers,
            retry_after=retry_after,
        )


class SyncHTTPClient(BaseClient):
    def __init__(
        self,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        workspace: str | None = None,
        version: str | None = None,
        max_retries: int = DEFAULT_MAX_RETRIES,
        timeout: float = 60.0,
        http_client: httpx.Client | None = None,
    ) -> None:
        super().__init__(
            api_key=api_key,
            base_url=base_url,
            workspace=workspace,
            version=version,
            max_retries=max_retries,
            timeout=timeout,
        )
        self._owns_client = http_client is None
        self._client = http_client or httpx.Client(timeout=timeout)

    def close(self) -> None:
        if self._owns_client:
            self._client.close()

    def request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json: Any = None,
        data: Any = None,
        files: Any = None,
        content: Any = None,
        options: RequestOptions | None = None,
    ) -> Any:
        options = options or RequestOptions()
        max_retries = self.max_retries if options.max_retries is None else options.max_retries
        headers = self._build_headers(method=method, options=options)
        query = {k: v for k, v in (params or {}).items() if v is not None} or None
        url = path if path.startswith("http://") or path.startswith("https://") else f"{self.base_url}{path}"
        timeout = options.timeout if options.timeout is not None else self.timeout

        attempt = 0
        while True:
            try:
                response = self._client.request(
                    method,
                    url,
                    params=query,
                    json=json,
                    data=data,
                    files=files,
                    content=content,
                    headers=headers,
                    timeout=timeout,
                )
            except httpx.RequestError as exc:
                if attempt >= max_retries or not self._should_retry(
                    method=method,
                    status_code=None,
                    headers={},
                    request_headers=headers,
                    exc=exc,
                ):
                    raise APIConnectionError(str(exc)) from exc
                delay = self._retry_delay(attempt=attempt, status_code=None, headers={})
                time.sleep(delay)
                attempt += 1
                continue

            self._meta.update(response.headers)
            if response.is_success or response.status_code == 204:
                return self._parse_payload(response)

            if attempt >= max_retries or not self._should_retry(
                method=method,
                status_code=response.status_code,
                headers=response.headers,
                request_headers=headers,
                exc=None,
            ):
                self._raise_for_status(response)

            delay = self._retry_delay(
                attempt=attempt,
                status_code=response.status_code,
                headers=response.headers,
            )
            time.sleep(delay)
            attempt += 1


class AsyncHTTPClient(BaseClient):
    def __init__(
        self,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        workspace: str | None = None,
        version: str | None = None,
        max_retries: int = DEFAULT_MAX_RETRIES,
        timeout: float = 60.0,
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        super().__init__(
            api_key=api_key,
            base_url=base_url,
            workspace=workspace,
            version=version,
            max_retries=max_retries,
            timeout=timeout,
        )
        self._owns_client = http_client is None
        self._client = http_client or httpx.AsyncClient(timeout=timeout)

    async def aclose(self) -> None:
        if self._owns_client:
            await self._client.aclose()

    async def request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json: Any = None,
        data: Any = None,
        files: Any = None,
        content: Any = None,
        options: RequestOptions | None = None,
    ) -> Any:
        import asyncio

        options = options or RequestOptions()
        max_retries = self.max_retries if options.max_retries is None else options.max_retries
        headers = self._build_headers(method=method, options=options)
        query = {k: v for k, v in (params or {}).items() if v is not None} or None
        url = path if path.startswith("http://") or path.startswith("https://") else f"{self.base_url}{path}"
        timeout = options.timeout if options.timeout is not None else self.timeout

        attempt = 0
        while True:
            try:
                response = await self._client.request(
                    method,
                    url,
                    params=query,
                    json=json,
                    data=data,
                    files=files,
                    content=content,
                    headers=headers,
                    timeout=timeout,
                )
            except httpx.RequestError as exc:
                if attempt >= max_retries or not self._should_retry(
                    method=method,
                    status_code=None,
                    headers={},
                    request_headers=headers,
                    exc=exc,
                ):
                    raise APIConnectionError(str(exc)) from exc
                delay = self._retry_delay(attempt=attempt, status_code=None, headers={})
                await asyncio.sleep(delay)
                attempt += 1
                continue

            self._meta.update(response.headers)
            if response.is_success or response.status_code == 204:
                return self._parse_payload(response)

            if attempt >= max_retries or not self._should_retry(
                method=method,
                status_code=response.status_code,
                headers=response.headers,
                request_headers=headers,
                exc=None,
            ):
                self._raise_for_status(response)

            delay = self._retry_delay(
                attempt=attempt,
                status_code=response.status_code,
                headers=response.headers,
            )
            await asyncio.sleep(delay)
            attempt += 1
