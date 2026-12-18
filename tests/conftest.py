from __future__ import annotations

import re
from collections.abc import Callable
from typing import Any

import httpx
import pytest

from aiql import AiQL, AsyncAiQL


def _template_to_regex(path: str) -> re.Pattern[str]:
    parts: list[str] = []
    i = 0
    while i < len(path):
        if path[i] == "{":
            j = path.index("}", i)
            parts.append(r"[^/]+")
            i = j + 1
        else:
            parts.append(re.escape(path[i]))
            i += 1
    return re.compile("^" + "".join(parts) + "$")


class MockRouter:
    def __init__(self) -> None:
        self.handlers: list[tuple[str, re.Pattern[str], Callable[[httpx.Request], httpx.Response]]] = []
        self.calls: list[httpx.Request] = []

    def route(self, method: str, path: str):
        pattern = _template_to_regex(path)

        def decorator(fn: Callable[[httpx.Request], httpx.Response]):
            self.handlers.append((method.upper(), pattern, fn))
            return fn

        return decorator

    def handler(self, request: httpx.Request) -> httpx.Response:
        self.calls.append(request)
        path = request.url.path
        if path.startswith("/v2"):
            path = path[len("/v2") :] or "/"
        for method, pattern, fn in self.handlers:
            if method == request.method.upper() and pattern.match(path):
                return fn(request)
        return httpx.Response(
            404,
            json={"error": {"type": "not_found", "code": "missing", "message": path}},
        )


@pytest.fixture
def router() -> MockRouter:
    return MockRouter()


@pytest.fixture
def client_factory(router: MockRouter):
    def factory(**kwargs: Any) -> AiQL:
        transport = httpx.MockTransport(router.handler)
        http_client = httpx.Client(transport=transport)
        return AiQL(api_key=kwargs.pop("api_key", "test-key"), http_client=http_client, **kwargs)

    return factory


@pytest.fixture
def async_client_factory(router: MockRouter):
    def factory(**kwargs: Any) -> AsyncAiQL:
        transport = httpx.MockTransport(router.handler)
        http_client = httpx.AsyncClient(transport=transport)
        return AsyncAiQL(api_key=kwargs.pop("api_key", "test-key"), http_client=http_client, **kwargs)

    return factory
