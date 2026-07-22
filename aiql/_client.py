from __future__ import annotations

import os

import httpx

from aiql._http import HttpClient
from aiql.resources.canvases import CanvasesResource
from aiql.resources.dashboards import DashboardsResource
from aiql.resources.health import HealthResource
from aiql.resources.ingestions import IngestionsResource
from aiql.resources.queries import QueriesResource
from aiql.resources.requests import RequestsResource
from aiql.resources.sources import SourcesResource
from aiql.resources.tools import ToolsResource
from aiql.resources.workspaces import WorkspacesResource

DEFAULT_BASE_URL = "https://api.aiql.io"


class AiQL:
    def __init__(
        self,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        workspace_id: str | None = None,
        http_client: httpx.Client | None = None,
    ) -> None:
        resolved_key = api_key if api_key is not None else os.environ.get("AIQL_API_KEY")
        if not resolved_key:
            raise ValueError(
                "AIQL_API_KEY is required. Set the env var or pass api_key to AiQL().",
            )

        self._http = HttpClient(
            api_key=resolved_key,
            base_url=base_url or DEFAULT_BASE_URL,
            workspace_id=workspace_id,
            http_client=http_client,
        )

        self.workspaces = WorkspacesResource(self._http)
        self.ingestions = IngestionsResource(self._http)
        self.queries = QueriesResource(self._http)
        self.sources = SourcesResource(self._http)
        self.canvases = CanvasesResource(self._http)
        self.dashboards = DashboardsResource(self._http)
        self.requests = RequestsResource(self._http)
        self.tools = ToolsResource(self._http)
        self.health = HealthResource(self._http)

    def close(self) -> None:
        self._http.close()

    def __enter__(self) -> AiQL:
        return self

    def __exit__(self, *args: object) -> None:
        self.close()
