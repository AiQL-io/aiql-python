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

The [AiQL Python SDK](https://docs.aiql.io/sdks/python) (`aiql`) is a typed client for the AiQL API. Use it to manage workspaces, ingest documents, run queries, and call convert/split/shape/extract tools.

To learn more, check out the [Documentation](https://docs.aiql.io/sdks/python).

## Installation

You will need Python 3.10+ installed on your local development machine.

```shell
pip install aiql
```

## Quickstart

```python
import os
from aiql import AiQL

client = AiQL(api_key=os.environ["AIQL_API_KEY"])

workspaces = client.workspaces.list()

ingestion = client.ingestions.create(
    workspace_id="ws_3a1b",
    url="https://example.com/report.pdf",
    metadata={"customerId": "abc"},
)

query = client.queries.create(
    workspace_id="ws_3a1b",
    content="count events grouped by day",
)
```

`api_key` defaults to `AIQL_API_KEY`. `base_url` defaults to `https://api.aiql.io`. Pass `workspace_id` on the client or per call; workspace-scoped routes send it as the `AiQL-Workspace` header.

## Resources

| Resource | Methods |
|----------|---------|
| `workspaces` | `list`, `create`, `get`, `update`, `delete` |
| `ingestions` | `list`, `create`, `get`, `delete`, `cancel`, `retry` |
| `queries` | `list`, `create`, `get`, `delete`, `sources` |
| `sources` | `list`, `get`, `chunks`, `pages`, `graph`, `chunk_elements` |
| `canvases` | `list`, `create`, `get`, `update`, `delete` |
| `dashboards` | `list`, `create`, `get`, `update`, `delete` |
| `requests` | `list`, `mine`, `create`, `get`, `update`, `transition`, `delete` |
| `requests.changes` | `create`, `delete` |
| `requests.reviews` | `list`, `create`, `update`, `submit` |
| `requests.reviews.comments` | `create` |
| `tools` | `convert`, `split`, `shape`, `extract` |
| `health` | `check` |

List methods return a `Page` model with `data`, `next_cursor`, and `has_more`, and accept `limit=` / `cursor=`.

## File uploads

`ingestions.create` accepts either a `url` or a `file` (path, bytes, or binary file object):

```python
with open("report.pdf", "rb") as f:
    uploaded = client.ingestions.create(
        workspace_id="ws_3a1b",
        file=f,
        metadata={"customerId": "abc"},
    )
```

## Errors

Failed responses raise `AiqlError` with `status_code` and `detail` from the API body.

```python
from aiql import AiQL, AiqlError

try:
    client.workspaces.get("missing")
except AiqlError as error:
    print(error.status_code, error.detail)
```

## Authors

This library is created by [AiQL](https://aiql.io), with contributions from the [open source community](https://github.com/AiQL-io/aiql-python/graphs/contributors).
