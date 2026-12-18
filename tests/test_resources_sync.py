from __future__ import annotations

import httpx


def test_service_accounts_crud(client_factory, router) -> None:
    @router.route("GET", "/service_accounts")
    def list_accounts(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "object": "list",
                "data": [{"id": "svc_1", "object": "service_account", "name": "crm-sync", "role": "editor"}],
                "has_more": False,
            },
        )

    @router.route("POST", "/service_accounts")
    def create_account(request: httpx.Request) -> httpx.Response:
        body = request.read()
        assert b"crm-sync" in body
        return httpx.Response(
            201,
            json={"id": "svc_1", "object": "service_account", "name": "crm-sync", "role": "editor"},
        )

    @router.route("DELETE", "/service_accounts/{id}")
    def delete_account(request: httpx.Request) -> httpx.Response:
        assert request.url.path.endswith("/service_accounts/svc_1")
        return httpx.Response(200, json={"id": "svc_1", "object": "service_account", "deleted": True})

    client = client_factory()
    page = client.service_accounts.list()
    assert page.data[0].id == "svc_1"
    created = client.service_accounts.create(body={"name": "crm-sync", "role": "editor"})
    assert created.name == "crm-sync"
    deleted = client.service_accounts.delete("svc_1")
    assert deleted.deleted is True


def test_slices_skills_automations_webhooks(client_factory, router) -> None:
    @router.route("POST", "/slices")
    def create_slice(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            201,
            json={
                "id": "slc_1",
                "object": "slice",
                "name": "finance",
                "people": [],
                "service_accounts": [],
            },
        )

    @router.route("GET", "/slices/{id}")
    def get_slice(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "id": "slc_1",
                "object": "slice",
                "name": "finance",
                "people": [],
                "service_accounts": [],
            },
        )

    @router.route("POST", "/skills")
    def create_skill(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            201,
            json={
                "id": "skl_1",
                "object": "skill",
                "name": "summarize",
                "instructions": "Summarize",
                "enabled": True,
                "files": [],
            },
        )

    @router.route("POST", "/skills/import")
    def import_skill(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "id": "skl_2",
                "object": "skill",
                "name": "imported",
                "instructions": "Go",
                "enabled": True,
                "files": [],
            },
        )

    @router.route("POST", "/automations")
    def create_automation(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            201,
            json={
                "id": "aut_1",
                "object": "automation",
                "name": "nightly",
                "instructions": "Run",
                "revision": 1,
            },
        )

    @router.route("POST", "/automations/{id}/runs")
    def start_run(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            201,
            json={"id": "run_1", "object": "automation_run", "status": "queued"},
        )

    @router.route("POST", "/automations/{id}/runs/{run}/answer")
    def answer_run(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={"id": "run_1", "object": "automation_run", "status": "running"},
        )

    @router.route("POST", "/webhook_endpoints")
    def create_webhook(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            201,
            json={
                "id": "whe_1",
                "object": "webhook_endpoint",
                "url": "https://example.com/hook",
                "events": ["*"],
                "status": "enabled",
                "secret": "whsec_abc",
                "created_at": "2026-01-01T00:00:00Z",
            },
        )

    @router.route("POST", "/webhook_endpoints/{id}/roll_secret")
    def roll_secret(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "id": "whe_1",
                "object": "webhook_endpoint",
                "url": "https://example.com/hook",
                "events": ["*"],
                "status": "enabled",
                "secret": "whsec_new",
                "created_at": "2026-01-01T00:00:00Z",
            },
        )

    @router.route("POST", "/webhook_endpoints/{id}/test")
    def test_endpoint(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            202,
            json={"id": "whd_1", "object": "webhook_delivery", "status": "pending"},
        )

    @router.route("GET", "/webhook_endpoints/{id}/deliveries")
    def list_deliveries(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"object": "list", "data": [], "has_more": False})

    client = client_factory(workspace="ws_1")
    assert client.slices.create(body={"name": "finance"}).id == "slc_1"
    assert client.slices.get("slc_1").name == "finance"
    assert client.skills.create(body={"name": "summarize", "instructions": "Summarize"}).id == "skl_1"
    assert client.skills.import_skill(content=b"# Skill\n", content_type="text/markdown").id == "skl_2"
    assert client.automations.create(body={"name": "nightly", "instructions": "Run"}).id == "aut_1"
    assert client.automations.start_run("aut_1", body={}).id == "run_1"
    assert client.automations.answer_run("aut_1", "run_1", body={"answers": []}).status == "running"
    hook = client.webhooks.create(body={"url": "https://example.com/hook", "events": ["*"]})
    assert hook.secret == "whsec_abc"
    assert client.webhooks.roll_secret("whe_1", body={"expires_in": 3600}).secret == "whsec_new"
    assert client.webhooks.test("whe_1").id == "whd_1"
    assert client.webhooks.list_deliveries("whe_1").data == []
