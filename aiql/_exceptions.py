from __future__ import annotations

from typing import Any


class AiQLError(Exception):
    def __init__(
        self,
        message: str,
        *,
        status_code: int | None = None,
        code: str | None = None,
        type: str | None = None,
        param: str | None = None,
        request_id: str | None = None,
        body: Any = None,
        headers: dict[str, str] | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.code = code
        self.type = type
        self.param = param
        self.request_id = request_id
        self.body = body
        self.headers = headers or {}


class AuthenticationError(AiQLError):
    pass


class PermissionError(AiQLError):
    pass


class NotFoundError(AiQLError):
    pass


class ValidationError(AiQLError):
    pass


class ConflictError(AiQLError):
    pass


class RateLimitError(AiQLError):
    def __init__(
        self,
        message: str,
        *,
        retry_after: float | None = None,
        code: str | None = None,
        **kwargs: Any,
    ) -> None:
        super().__init__(message, code=code, **kwargs)
        self.retry_after = retry_after


class ServerError(AiQLError):
    pass


class WebhookSignatureError(AiQLError):
    def __init__(self, message: str) -> None:
        super().__init__(message)


class APIConnectionError(AiQLError):
    pass


def error_from_response(
    *,
    status_code: int,
    payload: Any,
    headers: dict[str, str],
    retry_after: float | None = None,
) -> AiQLError:
    error = None
    if isinstance(payload, dict):
        error = payload.get("error") if isinstance(payload.get("error"), dict) else payload

    message = "AiQL API request failed"
    code = None
    err_type = None
    param = None
    request_id = headers.get("aiql-request-id") or headers.get("AiQL-Request-Id")

    if isinstance(error, dict):
        message = str(error.get("message") or message)
        code = error.get("code")
        err_type = error.get("type")
        param = error.get("param")
        request_id = error.get("request_id") or request_id
    elif isinstance(payload, str) and payload:
        message = payload

    common = dict(
        status_code=status_code,
        code=code,
        type=err_type,
        param=param,
        request_id=request_id,
        body=payload,
        headers=headers,
    )

    if status_code == 401 or err_type == "authentication":
        return AuthenticationError(message, **common)
    if status_code == 403 or err_type == "permission" or code == "service_account_unsupported":
        return PermissionError(message, **common)
    if status_code == 404 or err_type == "not_found":
        return NotFoundError(message, **common)
    if status_code in (400, 422) or err_type == "invalid_request":
        return ValidationError(message, **common)
    if status_code == 409 or err_type == "conflict":
        return ConflictError(message, **common)
    if status_code == 429 or err_type == "rate_limit":
        return RateLimitError(message, retry_after=retry_after, **common)
    if status_code >= 500 or err_type == "api_error":
        return ServerError(message, **common)
    return AiQLError(message, **common)
