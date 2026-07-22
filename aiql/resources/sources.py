from __future__ import annotations

from aiql._http import HttpClient
from aiql._models import (
    Page,
    Source,
    SourceChunk,
    SourceDetail,
    SourceElement,
    SourceGraph,
    SourcePage,
)


class SourcesResource:
    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def list(
        self,
        *,
        workspace_id: str | None = None,
        limit: int | None = None,
        cursor: str | None = None,
    ) -> Page[Source]:
        workspace_id = self._http.require_workspace_id(workspace_id)
        data = self._http.request(
            "GET",
            "/sources",
            workspace_id=workspace_id,
            params={"limit": limit, "cursor": cursor},
        )
        return Page[Source].model_validate(data)

    def get(self, id: str, *, workspace_id: str | None = None) -> SourceDetail:
        workspace_id = self._http.require_workspace_id(workspace_id)
        data = self._http.request(
            "GET",
            f"/sources/{id}",
            workspace_id=workspace_id,
        )
        return SourceDetail.model_validate(data)

    def chunks(
        self,
        id: str,
        *,
        workspace_id: str | None = None,
        limit: int | None = None,
        cursor: str | None = None,
    ) -> Page[SourceChunk]:
        workspace_id = self._http.require_workspace_id(workspace_id)
        data = self._http.request(
            "GET",
            f"/sources/{id}/chunks",
            workspace_id=workspace_id,
            params={"limit": limit, "cursor": cursor},
        )
        return Page[SourceChunk].model_validate(data)

    def pages(
        self,
        id: str,
        *,
        workspace_id: str | None = None,
        limit: int | None = None,
        cursor: str | None = None,
    ) -> Page[SourcePage]:
        workspace_id = self._http.require_workspace_id(workspace_id)
        data = self._http.request(
            "GET",
            f"/sources/{id}/pages",
            workspace_id=workspace_id,
            params={"limit": limit, "cursor": cursor},
        )
        return Page[SourcePage].model_validate(data)

    def graph(self, id: str, *, workspace_id: str | None = None) -> SourceGraph:
        workspace_id = self._http.require_workspace_id(workspace_id)
        data = self._http.request(
            "GET",
            f"/sources/{id}/graph",
            workspace_id=workspace_id,
        )
        return SourceGraph.model_validate(data)

    def chunk_elements(
        self,
        id: str,
        chunk_id: str,
        *,
        workspace_id: str | None = None,
    ) -> list[SourceElement]:
        workspace_id = self._http.require_workspace_id(workspace_id)
        data = self._http.request(
            "GET",
            f"/sources/{id}/chunks/{chunk_id}/elements",
            workspace_id=workspace_id,
        )
        return [SourceElement.model_validate(item) for item in data]
