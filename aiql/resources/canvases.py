from __future__ import annotations

from typing import Any

from aiql._http import HttpClient
from aiql._models import Canvas, Page


def _drop_none(payload: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in payload.items() if v is not None}


class CanvasesResource:
    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def list(
        self,
        *,
        workspace_id: str | None = None,
        limit: int | None = None,
        cursor: str | None = None,
    ) -> Page[Canvas]:
        workspace_id = self._http.require_workspace_id(workspace_id)
        data = self._http.request(
            "GET",
            "/canvases",
            workspace_id=workspace_id,
            params={"limit": limit, "cursor": cursor},
        )
        return Page[Canvas].model_validate(data)

    def create(
        self,
        *,
        workspace_id: str | None = None,
        title: str,
        description: str | None = None,
    ) -> Canvas:
        workspace_id = self._http.require_workspace_id(workspace_id)
        data = self._http.request(
            "POST",
            "/canvases",
            workspace_id=workspace_id,
            json=_drop_none({"title": title, "description": description}),
        )
        return Canvas.model_validate(data)

    def get(self, id: str, *, workspace_id: str | None = None) -> Canvas:
        workspace_id = self._http.require_workspace_id(workspace_id)
        data = self._http.request(
            "GET",
            f"/canvases/{id}",
            workspace_id=workspace_id,
        )
        return Canvas.model_validate(data)

    def update(
        self,
        id: str,
        *,
        workspace_id: str | None = None,
        title: str | None = None,
        description: str | None = None,
    ) -> Canvas:
        workspace_id = self._http.require_workspace_id(workspace_id)
        data = self._http.request(
            "PATCH",
            f"/canvases/{id}",
            workspace_id=workspace_id,
            json=_drop_none({"title": title, "description": description}),
        )
        return Canvas.model_validate(data)

    def delete(self, id: str, *, workspace_id: str | None = None) -> None:
        workspace_id = self._http.require_workspace_id(workspace_id)
        self._http.request(
            "DELETE",
            f"/canvases/{id}",
            workspace_id=workspace_id,
        )
