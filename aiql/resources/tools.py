from __future__ import annotations

from typing import Any

from aiql._http import HttpClient
from aiql._models import ExtractResponse, Schema


class ToolsResource:
    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def convert(self, *, url: str) -> str:
        data = self._http.request(
            "POST",
            "/convert",
            json={"url": url},
        )
        return data

    def split(self, *, markdown: str) -> list[str]:
        data = self._http.request(
            "POST",
            "/split",
            json={"markdown": markdown},
        )
        return list(data)

    def shape(self, *, markdown: str) -> Schema:
        data = self._http.request(
            "POST",
            "/shape",
            json={"markdown": markdown},
        )
        return Schema.model_validate(data)

    def extract(
        self,
        *,
        markdown: str,
        schema: Schema | dict[str, Any],
    ) -> ExtractResponse:
        schema_payload = schema.model_dump() if isinstance(schema, Schema) else schema
        data = self._http.request(
            "POST",
            "/extract",
            json={"markdown": markdown, "schema": schema_payload},
        )
        return ExtractResponse.model_validate(data)
