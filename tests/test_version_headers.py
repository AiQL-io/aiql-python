from __future__ import annotations

import httpx

from aiql import AiQL


def test_default_version_header(client_factory, router) -> None:
    @router.route("GET", "/me")
    def me(request: httpx.Request) -> httpx.Response:
        assert request.headers["AiQL-Version"] == "2026-12-13"
        return httpx.Response(
            200,
            json={"id": "usr_1", "object": "user"},
            headers={
                "AiQL-Version": "2026-12-13",
                "AiQL-Latest-Version": "2026-12-20",
                "AiQL-Request-Id": "req_123",
                "RateLimit": "100",
                "RateLimit-Policy": "100;w=60",
            },
        )

    client = client_factory()
    client.account.me()
    assert client.aiql_version == "2026-12-13"
    assert client.aiql_latest_version == "2026-12-20"
    assert client.request_id == "req_123"
    assert client.rate_limit == "100"
    assert client.rate_limit_policy == "100;w=60"


def test_client_version_override(client_factory, router) -> None:
    @router.route("GET", "/me")
    def me(request: httpx.Request) -> httpx.Response:
        assert request.headers["AiQL-Version"] == "2026-01-01"
        return httpx.Response(200, json={"id": "usr_1", "object": "user"})

    client = client_factory(version="2026-01-01")
    client.account.me()


def test_per_request_version_override(client_factory, router) -> None:
    @router.route("GET", "/me")
    def me(request: httpx.Request) -> httpx.Response:
        assert request.headers["AiQL-Version"] == "2026-02-02"
        return httpx.Response(200, json={"id": "usr_1", "object": "user"})

    client = client_factory(version="2026-01-01")
    client.account.me(version="2026-02-02")


def test_workspace_header_from_env_and_override(monkeypatch, router) -> None:
    monkeypatch.setenv("AIQL_API_KEY", "env-key")
    monkeypatch.setenv("AIQL_WORKSPACE", "ws_env")
    monkeypatch.setenv("AIQL_BASE_URL", "https://aiql-gateway.vercel.app/v2")

    @router.route("GET", "/slices")
    def slices(request: httpx.Request) -> httpx.Response:
        assert request.headers["Authorization"] == "Bearer env-key"
        assert request.headers["AiQL-Workspace"] == "ws_override"
        return httpx.Response(200, json={"object": "list", "data": [], "has_more": False})

    transport = httpx.MockTransport(router.handler)
    client = AiQL(http_client=httpx.Client(transport=transport))
    assert client._http.base_url == "https://aiql-gateway.vercel.app/v2"
    client.slices.list(workspace="ws_override")
