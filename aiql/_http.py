from __future__ import annotations

from typing import Any

import httpx

from aiql._exceptions import AiqlError


class HttpClient:
    def __init__(
        self,
        *,
        api_key: str,
        base_url: str,
        workspace_id: str | None = None,
        http_client: httpx.Client | None = None,
    ) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.workspace_id = workspace_id
        self._owns_client = http_client is None
        self._client = http_client or httpx.Client(timeout=60.0)

    def close(self) -> None:
        if self._owns_client:
            self._client.close()

    def resolve_workspace_id(self, workspace_id: str | None = None) -> str | None:
        return workspace_id if workspace_id is not None else self.workspace_id

    def require_workspace_id(self, workspace_id: str | None = None) -> str:
        resolved = self.resolve_workspace_id(workspace_id)
        if not resolved:
            raise ValueError(
                "workspace_id is required. Pass it to the method or set it on the AiQL client.",
            )
        return resolved

    def request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json: Any = None,
        data: dict[str, Any] | None = None,
        files: Any = None,
        workspace_id: str | None = None,
        auth: bool = True,
    ) -> Any:
        headers: dict[str, str] = {"Accept": "application/json"}
        if auth:
            headers["Authorization"] = f"Bearer {self.api_key}"

        resolved_workspace = self.resolve_workspace_id(workspace_id)
        if resolved_workspace:
            headers["AiQL-Workspace"] = resolved_workspace

        query = None
        if params:
            query = {k: v for k, v in params.items() if v is not None}

        url = path if path.startswith("http://") or path.startswith("https://") else f"{self.base_url}{path}"
        response = self._client.request(
            method,
            url,
            params=query,
            json=json,
            data=data,
            files=files,
            headers=headers,
        )

        if response.status_code == 204:
            return None

        detail: Any
        try:
            payload = response.json()
        except Exception:
            payload = response.text
            detail = payload or response.reason_phrase
        else:
            if isinstance(payload, dict) and "detail" in payload:
                detail = payload["detail"]
            else:
                detail = payload

        if response.is_error:
            raise AiqlError(response.status_code, detail)

        return payload
