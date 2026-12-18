from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any


@dataclass
class RequestOptions:
    workspace: str | None = None
    version: str | None = None
    idempotency_key: str | bool | None = None
    headers: Mapping[str, str] | None = None
    timeout: float | None = None
    max_retries: int | None = None

    @classmethod
    def from_kwargs(cls, kwargs: dict[str, Any]) -> RequestOptions:
        known = {
            "workspace",
            "version",
            "idempotency_key",
            "headers",
            "timeout",
            "max_retries",
        }
        extra = set(kwargs) - known
        if extra:
            raise TypeError(f"Unexpected request options: {sorted(extra)}")
        return cls(
            workspace=kwargs.get("workspace"),
            version=kwargs.get("version"),
            idempotency_key=kwargs.get("idempotency_key"),
            headers=kwargs.get("headers"),
            timeout=kwargs.get("timeout"),
            max_retries=kwargs.get("max_retries"),
        )
