from __future__ import annotations

import json
from pathlib import Path
from typing import Any, BinaryIO

from aiql._http import HttpClient
from aiql._models import Ingestion, Page


class IngestionsResource:
    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def list(
        self,
        *,
        workspace_id: str | None = None,
        limit: int | None = None,
        cursor: str | None = None,
    ) -> Page[Ingestion]:
        workspace_id = self._http.require_workspace_id(workspace_id)
        data = self._http.request(
            "GET",
            "/ingestions",
            workspace_id=workspace_id,
            params={"limit": limit, "cursor": cursor},
        )
        return Page[Ingestion].model_validate(data)

    def create(
        self,
        *,
        workspace_id: str | None = None,
        url: str | None = None,
        file: BinaryIO | bytes | Path | str | None = None,
        filename: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> Ingestion:
        workspace_id = self._http.require_workspace_id(workspace_id)

        if file is not None:
            if isinstance(file, (str, Path)):
                path = Path(file)
                file_obj: Any = path.open("rb")
                name = filename or path.name
                close_after = True
            else:
                file_obj = file
                name = filename or getattr(file, "name", None) or "upload"
                if isinstance(name, str) and "/" in name:
                    name = Path(name).name
                close_after = False

            data_fields = None
            if metadata is not None:
                data_fields = {"metadata": json.dumps(metadata)}

            try:
                payload = self._http.request(
                    "POST",
                    "/ingestions",
                    workspace_id=workspace_id,
                    data=data_fields,
                    files={"file": (name, file_obj)},
                )
            finally:
                if close_after:
                    file_obj.close()
            return Ingestion.model_validate(payload)

        if not url:
            raise ValueError("Either url or file is required to create an ingestion.")

        body: dict[str, Any] = {"url": url}
        if metadata is not None:
            body["metadata"] = metadata

        payload = self._http.request(
            "POST",
            "/ingestions",
            workspace_id=workspace_id,
            json=body,
        )
        return Ingestion.model_validate(payload)

    def get(self, id: str, *, workspace_id: str | None = None) -> Ingestion:
        workspace_id = self._http.require_workspace_id(workspace_id)
        data = self._http.request(
            "GET",
            f"/ingestions/{id}",
            workspace_id=workspace_id,
        )
        return Ingestion.model_validate(data)

    def delete(
        self,
        id: str,
        *,
        workspace_id: str | None = None,
        force: bool = False,
    ) -> None:
        workspace_id = self._http.require_workspace_id(workspace_id)
        self._http.request(
            "DELETE",
            f"/ingestions/{id}",
            workspace_id=workspace_id,
            params={"force": True} if force else None,
        )

    def cancel(self, id: str, *, workspace_id: str | None = None) -> Ingestion:
        workspace_id = self._http.require_workspace_id(workspace_id)
        data = self._http.request(
            "POST",
            f"/ingestions/{id}/cancel",
            workspace_id=workspace_id,
        )
        return Ingestion.model_validate(data)

    def retry(self, id: str, *, workspace_id: str | None = None) -> Ingestion:
        workspace_id = self._http.require_workspace_id(workspace_id)
        data = self._http.request(
            "POST",
            f"/ingestions/{id}/retry",
            workspace_id=workspace_id,
        )
        return Ingestion.model_validate(data)
