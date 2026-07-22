from __future__ import annotations

from typing import Any

from aiql._http import HttpClient
from aiql._models import (
    ChangeResponse,
    CommentResponse,
    Page,
    RequestDetail,
    RequestResponse,
    ReviewResponse,
)


def _drop_none(payload: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in payload.items() if v is not None}


class RequestCommentsResource:
    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def create(
        self,
        request_id: str,
        review_id: str,
        *,
        content: str,
        workspace_id: str | None = None,
    ) -> CommentResponse:
        workspace_id = self._http.require_workspace_id(workspace_id)
        data = self._http.request(
            "POST",
            f"/requests/{request_id}/reviews/{review_id}/comments",
            workspace_id=workspace_id,
            json={"content": content},
        )
        return CommentResponse.model_validate(data)


class RequestReviewsResource:
    def __init__(self, http: HttpClient) -> None:
        self._http = http
        self.comments = RequestCommentsResource(http)

    def list(
        self,
        request_id: str,
        *,
        workspace_id: str | None = None,
    ) -> list[ReviewResponse]:
        workspace_id = self._http.require_workspace_id(workspace_id)
        data = self._http.request(
            "GET",
            f"/requests/{request_id}/reviews",
            workspace_id=workspace_id,
        )
        return [ReviewResponse.model_validate(item) for item in data]

    def create(
        self,
        request_id: str,
        *,
        description: str | None = None,
        workspace_id: str | None = None,
    ) -> ReviewResponse:
        workspace_id = self._http.require_workspace_id(workspace_id)
        data = self._http.request(
            "POST",
            f"/requests/{request_id}/reviews",
            workspace_id=workspace_id,
            json=_drop_none({"description": description}),
        )
        return ReviewResponse.model_validate(data)

    def update(
        self,
        request_id: str,
        review_id: str,
        *,
        description: str | None = None,
        workspace_id: str | None = None,
    ) -> ReviewResponse:
        workspace_id = self._http.require_workspace_id(workspace_id)
        data = self._http.request(
            "PATCH",
            f"/requests/{request_id}/reviews/{review_id}",
            workspace_id=workspace_id,
            json=_drop_none({"description": description}),
        )
        return ReviewResponse.model_validate(data)

    def submit(
        self,
        request_id: str,
        review_id: str,
        *,
        event: str,
        workspace_id: str | None = None,
    ) -> ReviewResponse:
        workspace_id = self._http.require_workspace_id(workspace_id)
        data = self._http.request(
            "POST",
            f"/requests/{request_id}/reviews/{review_id}/submit",
            workspace_id=workspace_id,
            json={"event": event},
        )
        return ReviewResponse.model_validate(data)


class RequestChangesResource:
    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def create(
        self,
        request_id: str,
        *,
        type: str,
        source_id: str,
        description: str | None = None,
        workspace_id: str | None = None,
    ) -> ChangeResponse:
        workspace_id = self._http.require_workspace_id(workspace_id)
        data = self._http.request(
            "POST",
            f"/requests/{request_id}/changes",
            workspace_id=workspace_id,
            json=_drop_none(
                {
                    "type": type,
                    "description": description,
                    "source_id": source_id,
                },
            ),
        )
        return ChangeResponse.model_validate(data)

    def delete(
        self,
        request_id: str,
        change_id: str,
        *,
        workspace_id: str | None = None,
    ) -> None:
        workspace_id = self._http.require_workspace_id(workspace_id)
        self._http.request(
            "DELETE",
            f"/requests/{request_id}/changes/{change_id}",
            workspace_id=workspace_id,
        )


class RequestsResource:
    def __init__(self, http: HttpClient) -> None:
        self._http = http
        self.changes = RequestChangesResource(http)
        self.reviews = RequestReviewsResource(http)

    def list(
        self,
        *,
        workspace_id: str | None = None,
        limit: int | None = None,
        cursor: str | None = None,
    ) -> Page[RequestResponse]:
        workspace_id = self._http.require_workspace_id(workspace_id)
        data = self._http.request(
            "GET",
            "/requests",
            workspace_id=workspace_id,
            params={"limit": limit, "cursor": cursor},
        )
        return Page[RequestResponse].model_validate(data)

    def mine(
        self,
        *,
        workspace_id: str | None = None,
        role: str | None = None,
        limit: int | None = None,
        cursor: str | None = None,
    ) -> Page[RequestResponse]:
        workspace_id = self._http.require_workspace_id(workspace_id)
        data = self._http.request(
            "GET",
            "/requests/mine",
            workspace_id=workspace_id,
            params={"role": role, "limit": limit, "cursor": cursor},
        )
        return Page[RequestResponse].model_validate(data)

    def create(
        self,
        *,
        workspace_id: str | None = None,
        title: str,
        description: str | None = None,
        labels: list[str] | None = None,
        assignee_ids: list[str] | None = None,
    ) -> RequestResponse:
        workspace_id = self._http.require_workspace_id(workspace_id)
        data = self._http.request(
            "POST",
            "/requests",
            workspace_id=workspace_id,
            json=_drop_none(
                {
                    "title": title,
                    "description": description,
                    "labels": labels,
                    "assignee_ids": assignee_ids,
                },
            ),
        )
        return RequestResponse.model_validate(data)

    def get(self, id: str, *, workspace_id: str | None = None) -> RequestDetail:
        workspace_id = self._http.require_workspace_id(workspace_id)
        data = self._http.request(
            "GET",
            f"/requests/{id}",
            workspace_id=workspace_id,
        )
        return RequestDetail.model_validate(data)

    def update(
        self,
        id: str,
        *,
        workspace_id: str | None = None,
        title: str | None = None,
        description: str | None = None,
        labels: list[str] | None = None,
        assignee_ids: list[str] | None = None,
    ) -> RequestResponse:
        workspace_id = self._http.require_workspace_id(workspace_id)
        data = self._http.request(
            "PATCH",
            f"/requests/{id}",
            workspace_id=workspace_id,
            json=_drop_none(
                {
                    "title": title,
                    "description": description,
                    "labels": labels,
                    "assignee_ids": assignee_ids,
                },
            ),
        )
        return RequestResponse.model_validate(data)

    def transition(
        self,
        id: str,
        *,
        event: str,
        workspace_id: str | None = None,
    ) -> RequestResponse:
        workspace_id = self._http.require_workspace_id(workspace_id)
        data = self._http.request(
            "POST",
            f"/requests/{id}/transition",
            workspace_id=workspace_id,
            json={"event": event},
        )
        return RequestResponse.model_validate(data)

    def delete(self, id: str, *, workspace_id: str | None = None) -> None:
        workspace_id = self._http.require_workspace_id(workspace_id)
        self._http.request(
            "DELETE",
            f"/requests/{id}",
            workspace_id=workspace_id,
        )
