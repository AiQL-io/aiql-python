from __future__ import annotations

from typing import Any

from aiql._http import HttpClient
from aiql._models import Dashboard, Page


def _drop_none(payload: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in payload.items() if v is not None}


class DashboardsResource:
    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def list(
        self,
        *,
        workspace_id: str | None = None,
        limit: int | None = None,
        cursor: str | None = None,
    ) -> Page[Dashboard]:
        workspace_id = self._http.require_workspace_id(workspace_id)
        data = self._http.request(
            "GET",
            "/dashboards",
            workspace_id=workspace_id,
            params={"limit": limit, "cursor": cursor},
        )
        return Page[Dashboard].model_validate(data)

    def create(
        self,
        *,
        workspace_id: str | None = None,
        title: str,
        description: str | None = None,
    ) -> Dashboard:
        workspace_id = self._http.require_workspace_id(workspace_id)
        data = self._http.request(
            "POST",
            "/dashboards",
            workspace_id=workspace_id,
            json=_drop_none({"title": title, "description": description}),
        )
        return Dashboard.model_validate(data)

    def get(self, id: str, *, workspace_id: str | None = None) -> Dashboard:
        workspace_id = self._http.require_workspace_id(workspace_id)
        data = self._http.request(
            "GET",
            f"/dashboards/{id}",
            workspace_id=workspace_id,
        )
        return Dashboard.model_validate(data)

    def update(
        self,
        id: str,
        *,
        workspace_id: str | None = None,
        title: str | None = None,
        description: str | None = None,
    ) -> Dashboard:
        workspace_id = self._http.require_workspace_id(workspace_id)
        data = self._http.request(
            "PATCH",
            f"/dashboards/{id}",
            workspace_id=workspace_id,
            json=_drop_none({"title": title, "description": description}),
        )
        return Dashboard.model_validate(data)

    def delete(self, id: str, *, workspace_id: str | None = None) -> None:
        workspace_id = self._http.require_workspace_id(workspace_id)
        self._http.request(
            "DELETE",
            f"/dashboards/{id}",
            workspace_id=workspace_id,
        )
