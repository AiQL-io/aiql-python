from __future__ import annotations

from aiql._http import HttpClient
from aiql._models import Page, Query, QuerySource


class QueriesResource:
    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def list(
        self,
        *,
        workspace_id: str | None = None,
        limit: int | None = None,
        cursor: str | None = None,
    ) -> Page[Query]:
        workspace_id = self._http.require_workspace_id(workspace_id)
        data = self._http.request(
            "GET",
            "/queries",
            workspace_id=workspace_id,
            params={"limit": limit, "cursor": cursor},
        )
        return Page[Query].model_validate(data)

    def create(
        self,
        *,
        workspace_id: str | None = None,
        content: str,
    ) -> Query:
        workspace_id = self._http.require_workspace_id(workspace_id)
        data = self._http.request(
            "POST",
            "/queries",
            workspace_id=workspace_id,
            json={"content": content},
        )
        return Query.model_validate(data)

    def get(self, id: str, *, workspace_id: str | None = None) -> Query:
        workspace_id = self._http.require_workspace_id(workspace_id)
        data = self._http.request(
            "GET",
            f"/queries/{id}",
            workspace_id=workspace_id,
        )
        return Query.model_validate(data)

    def delete(self, id: str, *, workspace_id: str | None = None) -> None:
        workspace_id = self._http.require_workspace_id(workspace_id)
        self._http.request(
            "DELETE",
            f"/queries/{id}",
            workspace_id=workspace_id,
        )

    def sources(
        self,
        id: str,
        *,
        workspace_id: str | None = None,
    ) -> list[QuerySource]:
        workspace_id = self._http.require_workspace_id(workspace_id)
        data = self._http.request(
            "GET",
            f"/queries/{id}/sources",
            workspace_id=workspace_id,
        )
        return [QuerySource.model_validate(item) for item in data]
