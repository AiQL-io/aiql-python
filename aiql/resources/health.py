from __future__ import annotations

from aiql._http import HttpClient
from aiql._models import HealthResponse


class HealthResource:
    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def check(self) -> HealthResponse:
        data = self._http.request("GET", "/health", auth=False)
        return HealthResponse.model_validate(data)
