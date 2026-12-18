from __future__ import annotations

import hashlib
import hmac
import time
from typing import Any

from aiql._exceptions import WebhookSignatureError

Payload = bytes | str


def _payload_bytes(payload: Payload) -> bytes:
    if isinstance(payload, bytes):
        return payload
    return payload.encode("utf-8")


def _parse_signature_header(signature_header: str) -> tuple[int, list[str]]:
    timestamp: int | None = None
    signatures: list[str] = []
    for part in signature_header.split(","):
        piece = part.strip()
        if not piece or "=" not in piece:
            raise WebhookSignatureError("Malformed AiQL-Signature header")
        key, value = piece.split("=", 1)
        if key == "t":
            try:
                timestamp = int(value)
            except ValueError as exc:
                raise WebhookSignatureError("Malformed AiQL-Signature timestamp") from exc
        elif key == "v1":
            signatures.append(value)
    if timestamp is None or not signatures:
        raise WebhookSignatureError("Malformed AiQL-Signature header")
    return timestamp, signatures


def verify_webhook_signature(
    payload: Payload,
    signature_header: str,
    secret: str,
    *,
    tolerance_seconds: int = 300,
    now: int | None = None,
) -> bool:
    try:
        timestamp, signatures = _parse_signature_header(signature_header)
    except WebhookSignatureError:
        return False

    current = int(time.time()) if now is None else now
    if abs(current - timestamp) > tolerance_seconds:
        return False

    body = _payload_bytes(payload)
    expected = hmac.new(
        secret.encode("utf-8"),
        f"{timestamp}.".encode() + body,
        hashlib.sha256,
    ).hexdigest()
    return any(hmac.compare_digest(expected, candidate) for candidate in signatures)


def construct_event(
    payload: Payload,
    signature_header: str,
    secret: str,
    *,
    tolerance_seconds: int = 300,
    now: int | None = None,
) -> Any:
    if not verify_webhook_signature(
        payload,
        signature_header,
        secret,
        tolerance_seconds=tolerance_seconds,
        now=now,
    ):
        timestamp: int | None = None
        try:
            timestamp, _ = _parse_signature_header(signature_header)
        except WebhookSignatureError as exc:
            raise exc
        current = int(time.time()) if now is None else now
        if timestamp is not None and abs(current - timestamp) > tolerance_seconds:
            raise WebhookSignatureError("Webhook timestamp outside tolerance")
        raise WebhookSignatureError("Webhook signature verification failed")

    body = _payload_bytes(payload)
    import json

    return json.loads(body.decode("utf-8"))
