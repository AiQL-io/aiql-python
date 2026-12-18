from __future__ import annotations

import email.utils
from datetime import datetime, timedelta, timezone

import httpx
import pytest

from aiql import RateLimitError, ServerError


def test_retry_429_with_retry_after(client_factory, router, monkeypatch) -> None:
    sleeps: list[float] = []
    monkeypatch.setattr("aiql._http.time.sleep", lambda s: sleeps.append(s))
    calls = {"n": 0}

    @router.route("GET", "/me")
    def me(request: httpx.Request) -> httpx.Response:
        calls["n"] += 1
        if calls["n"] < 3:
            return httpx.Response(
                429,
                json={
                    "error": {
                        "type": "rate_limit",
                        "code": "rate_limited",
                        "message": "slow down",
                    }
                },
                headers={"Retry-After": "2"},
            )
        return httpx.Response(200, json={"id": "usr_1", "object": "user"})

    client = client_factory()
    client.account.me()
    assert calls["n"] == 3
    assert sleeps == [2.0, 2.0]


def test_retry_429_without_retry_after_uses_backoff(client_factory, router, monkeypatch) -> None:
    sleeps: list[float] = []
    monkeypatch.setattr("aiql._http.time.sleep", lambda s: sleeps.append(s))
    monkeypatch.setattr("aiql._http.random.uniform", lambda a, b: 0.0)
    calls = {"n": 0}

    @router.route("GET", "/me")
    def me(request: httpx.Request) -> httpx.Response:
        calls["n"] += 1
        if calls["n"] == 1:
            return httpx.Response(
                429,
                json={
                    "error": {
                        "type": "rate_limit",
                        "code": "too_many_requests",
                        "message": "downstream",
                    }
                },
            )
        return httpx.Response(200, json={"id": "usr_1", "object": "user"})

    client = client_factory()
    client.account.me()
    assert calls["n"] == 2
    assert sleeps == [1.0]


def test_retry_after_http_date_capped(client_factory, router, monkeypatch) -> None:
    sleeps: list[float] = []
    monkeypatch.setattr("aiql._http.time.sleep", lambda s: sleeps.append(s))
    when = datetime.now(timezone.utc) + timedelta(seconds=120)
    header = email.utils.format_datetime(when)
    calls = {"n": 0}

    @router.route("GET", "/me")
    def me(request: httpx.Request) -> httpx.Response:
        calls["n"] += 1
        if calls["n"] == 1:
            return httpx.Response(
                429,
                json={"error": {"type": "rate_limit", "code": "rate_limited", "message": "wait"}},
                headers={"Retry-After": header},
            )
        return httpx.Response(200, json={"id": "usr_1", "object": "user"})

    client = client_factory()
    client.account.me()
    assert sleeps
    assert sleeps[0] == 30.0


def test_retry_409_with_retry_after(client_factory, router, monkeypatch) -> None:
    sleeps: list[float] = []
    monkeypatch.setattr("aiql._http.time.sleep", lambda s: sleeps.append(s))
    calls = {"n": 0}

    @router.route("POST", "/slices")
    def create(request: httpx.Request) -> httpx.Response:
        calls["n"] += 1
        if calls["n"] == 1:
            return httpx.Response(
                409,
                json={"error": {"type": "conflict", "code": "conflict", "message": "busy"}},
                headers={"Retry-After": "1"},
            )
        return httpx.Response(
            201,
            json={"id": "slc_1", "object": "slice", "name": "finance", "people": [], "service_accounts": []},
        )

    client = client_factory()
    client.slices.create(body={"name": "finance"})
    assert calls["n"] == 2
    assert sleeps == [1.0]


def test_retry_5xx_on_get(client_factory, router, monkeypatch) -> None:
    sleeps: list[float] = []
    monkeypatch.setattr("aiql._http.time.sleep", lambda s: sleeps.append(s))
    monkeypatch.setattr("aiql._http.random.uniform", lambda a, b: 0.0)
    calls = {"n": 0}

    @router.route("GET", "/me")
    def me(request: httpx.Request) -> httpx.Response:
        calls["n"] += 1
        if calls["n"] < 2:
            return httpx.Response(
                503,
                json={"error": {"type": "api_error", "code": "upstream", "message": "down"}},
            )
        return httpx.Response(200, json={"id": "usr_1", "object": "user"})

    client = client_factory()
    client.account.me()
    assert calls["n"] == 2


def test_retry_5xx_on_post_with_idempotency(client_factory, router, monkeypatch) -> None:
    sleeps: list[float] = []
    monkeypatch.setattr("aiql._http.time.sleep", lambda s: sleeps.append(s))
    monkeypatch.setattr("aiql._http.random.uniform", lambda a, b: 0.0)
    keys: list[str] = []
    calls = {"n": 0}

    @router.route("POST", "/slices")
    def create(request: httpx.Request) -> httpx.Response:
        calls["n"] += 1
        keys.append(request.headers["Idempotency-Key"])
        if calls["n"] < 2:
            return httpx.Response(
                500,
                json={"error": {"type": "api_error", "code": "boom", "message": "fail"}},
            )
        return httpx.Response(
            201,
            json={"id": "slc_1", "object": "slice", "name": "finance", "people": [], "service_accounts": []},
        )

    client = client_factory()
    client.slices.create(body={"name": "finance"})
    assert calls["n"] == 2
    assert keys[0] == keys[1]


def test_idempotency_key_auto_and_opt_out(client_factory, router) -> None:
    seen: list[str | None] = []

    @router.route("POST", "/slices")
    def create(request: httpx.Request) -> httpx.Response:
        seen.append(request.headers.get("Idempotency-Key"))
        return httpx.Response(
            201,
            json={"id": "slc_1", "object": "slice", "name": "finance", "people": [], "service_accounts": []},
        )

    client = client_factory()
    client.slices.create(body={"name": "a"})
    client.slices.create(body={"name": "b"}, idempotency_key="fixed-key")
    client.slices.create(body={"name": "c"}, idempotency_key=False)
    assert seen[0] and seen[0] != "fixed-key"
    assert seen[1] == "fixed-key"
    assert seen[2] is None


def test_rate_limit_error_includes_retry_after(client_factory, router, monkeypatch) -> None:
    monkeypatch.setattr("aiql._http.time.sleep", lambda s: None)

    @router.route("GET", "/me")
    def me(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            429,
            json={"error": {"type": "rate_limit", "code": "rate_limited", "message": "slow"}},
            headers={"Retry-After": "5"},
        )

    client = client_factory(max_retries=0)
    with pytest.raises(RateLimitError) as exc:
        client.account.me()
    assert exc.value.retry_after == 5.0
    assert exc.value.code == "rate_limited"


def test_server_error_after_retries(client_factory, router, monkeypatch) -> None:
    monkeypatch.setattr("aiql._http.time.sleep", lambda s: None)
    monkeypatch.setattr("aiql._http.random.uniform", lambda a, b: 0.0)

    @router.route("GET", "/me")
    def me(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            502,
            json={"error": {"type": "api_error", "code": "bad_gateway", "message": "nope"}},
        )

    client = client_factory(max_retries=1)
    with pytest.raises(ServerError):
        client.account.me()
