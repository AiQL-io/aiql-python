<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/logo-dark.svg" />
    <img src="./assets/logo.svg" alt="AiQL" width="180" />
  </picture>
</p>

<p align="center">
  <b>Python</b>
  &nbsp;·&nbsp;
  <a href="https://github.com/AiQL-io/aiql-typescript">TypeScript</a>
  &nbsp;·&nbsp;
  <a href="https://github.com/AiQL-io/aiql-react">React</a>
</p>

# AiQL Python SDK

Typed Python client for **AiQL API v2** (`aiql` `1.0.0`). Sync (`AiQL`) and async (`AsyncAiQL`) clients cover all 104 paths across 22 tags, with retries, workspace/version headers, and webhook signature verification.

## Installation

Python 3.10+ required.

```shell
pip install aiql
```

## Quickstart

```python
import os
from aiql import AiQL

client = AiQL(api_key=os.environ["AIQL_API_KEY"], workspace="ws_3a1b")

me = client.account.me()
slices = client.slices.list()
```

Defaults:

| Setting | Source |
|---------|--------|
| `api_key` | argument or `AIQL_API_KEY` |
| `base_url` | argument, `AIQL_BASE_URL`, or `https://aiql-gateway.vercel.app/v2` |
| `workspace` | argument or `AIQL_WORKSPACE` → `AiQL-Workspace` header |
| `version` | argument (default `2026-12-13`) → `AiQL-Version` header |

```python
client = AiQL(
    api_key="...",
    base_url="https://aiql-gateway.vercel.app/v2",
    workspace="ws_3a1b",
    version="2026-12-13",
)

client.slices.list(workspace="ws_other", version="2026-12-20")
print(client.request_id, client.aiql_version, client.rate_limit)
```

## Retries

Requests retry on `429`, `409` (when `Retry-After` is present), transient `5xx`, and connection errors (for safe methods or requests with an `Idempotency-Key`).

- `max_retries` defaults to `3`; wait is capped at `30` seconds
- `429` with `Retry-After` (seconds or HTTP-date) sleeps `min(retry_after, 30)`
- `429` without `Retry-After` uses exponential backoff with jitter
- `POST` requests auto-send an `Idempotency-Key` UUID unless you pass `idempotency_key=...` or `idempotency_key=False`

## Webhook verification

```python
from aiql import construct_event, verify_webhook_signature

ok = verify_webhook_signature(payload, signature_header, secret)
event = construct_event(payload, signature_header, secret)
```

Header format: `AiQL-Signature: t=<unix>,v1=<hex>[,v1=<hex>...]`. Multiple `v1` values are accepted during secret rotation (`roll_secret`). Timestamps outside `tolerance_seconds` (default 300) are rejected.

## Examples

### Service accounts

```python
account = client.service_accounts.create(body={"name": "crm-sync", "role": "editor"})
client.service_accounts.list()
client.service_accounts.delete(account.id)
```

### Slices

```python
slice_ = client.slices.create(body={"name": "finance", "people": [], "service_accounts": []})
client.slices.get(slice_.id)
client.slices.update(slice_.id, body={"description": "Finance only"})
```

### Skills

```python
skill = client.skills.create(body={"name": "summarize", "instructions": "Summarize sources."})
imported = client.skills.import_skill(content=open("skill.zip", "rb").read(), content_type="application/zip")
```

### Automations

```python
automation = client.automations.create(body={"name": "nightly", "instructions": "Review drift."})
run = client.automations.start_run(automation.id, body={})
client.automations.answer_run(automation.id, run.id, body={"answers": []})
```

### Async

```python
import asyncio
from aiql import AsyncAiQL

async def main():
    async with AsyncAiQL(api_key="...") as client:
        await client.account.me()

asyncio.run(main())
```

## Resources

Account, API keys, workspaces, members, service accounts, sources, documents, knowledge, tools, OpenAI-compatible (`chat/completions`, `responses`, `models`, `audio/transcriptions`), sessions, artifacts (boards, decks, sheets, analyses, pages, embed tokens), operations, events, webhooks, connections, connectors, sculpt (runs, ontology, checks, proposals), releases, issues, slices, skills, automations, and usage.

## Errors

```python
from aiql import AiQL, RateLimitError, NotFoundError

try:
    client.slices.get("missing")
except NotFoundError as err:
    print(err.status_code, err.code, err.request_id)
except RateLimitError as err:
    print(err.retry_after, err.code)
```

Hierarchy: `AiQLError`, `AuthenticationError` (401), `PermissionError` (403), `NotFoundError` (404), `ValidationError` (400/422), `ConflictError` (409), `RateLimitError` (429), `ServerError` (5xx), `WebhookSignatureError`.

## Regenerating from OpenAPI

The pinned spec lives at `openapi/openapi.json`. Regenerate models and operation wiring with:

```shell
python scripts/generate.py
```

## Authors

This library is created by [AiQL](https://aiql.io), with contributions from the [open source community](https://github.com/AiQL-io/aiql-python/graphs/contributors).
