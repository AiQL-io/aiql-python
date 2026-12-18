from __future__ import annotations

import httpx
import pytest


@pytest.mark.asyncio
async def test_async_service_accounts_and_key_resources(async_client_factory, router) -> None:
    @router.route("GET", "/service_accounts")
    def list_accounts(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "object": "list",
                "data": [{"id": "svc_1", "object": "service_account", "name": "bot", "role": "viewer"}],
                "has_more": False,
            },
        )

    @router.route("GET", "/slices")
    def list_slices(request: httpx.Request) -> httpx.Response:
        assert request.headers["AiQL-Workspace"] == "ws_async"
        return httpx.Response(200, json={"object": "list", "data": [], "has_more": False})

    @router.route("GET", "/skills")
    def list_skills(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"object": "list", "data": [], "has_more": False})

    @router.route("GET", "/automations/{id}/runs")
    def list_runs(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"object": "list", "data": [], "has_more": False})

    @router.route("GET", "/webhook_endpoints")
    def list_hooks(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"object": "list", "data": [], "has_more": False})

    async with async_client_factory(workspace="ws_async") as client:
        accounts = await client.service_accounts.list()
        assert accounts.data[0].name == "bot"
        assert (await client.slices.list()).data == []
        assert (await client.skills.list()).data == []
        assert (await client.automations.list_runs("aut_1")).data == []
        assert (await client.webhooks.list()).data == []
