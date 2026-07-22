from __future__ import annotations

from typing import Any

from aiql._http import HttpClient
from aiql._models import Page, Workspace


def _drop_none(payload: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in payload.items() if v is not None}


class WorkspacesResource:
    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def list(
        self,
        *,
        limit: int | None = None,
        cursor: str | None = None,
    ) -> Page[Workspace]:
        data = self._http.request(
            "GET",
            "/workspaces",
            params={"limit": limit, "cursor": cursor},
        )
        return Page[Workspace].model_validate(data)

    def create(
        self,
        *,
        name: str,
        description: str | None = None,
    ) -> Workspace:
        data = self._http.request(
            "POST",
            "/workspaces",
            json=_drop_none({"name": name, "description": description}),
        )
        return Workspace.model_validate(data)

    def get(self, id: str) -> Workspace:
        data = self._http.request("GET", f"/workspaces/{id}")
        return Workspace.model_validate(data)

    def update(
        self,
        id: str,
        *,
        name: str | None = None,
        description: str | None = None,
    ) -> Workspace:
        data = self._http.request(
            "PATCH",
            f"/workspaces/{id}",
            json=_drop_none({"name": name, "description": description}),
        )
        return Workspace.model_validate(data)

    def delete(self, id: str) -> None:
        self._http.request("DELETE", f"/workspaces/{id}")
