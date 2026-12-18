from __future__ import annotations

import hashlib
import hmac
import json
import time

import pytest

from aiql import WebhookSignatureError, construct_event, verify_webhook_signature


def _sign(secret: str, timestamp: int, payload: bytes) -> str:
    digest = hmac.new(
        secret.encode("utf-8"),
        f"{timestamp}.".encode() + payload,
        hashlib.sha256,
    ).hexdigest()
    return f"t={timestamp},v1={digest}"


def test_valid_single_v1() -> None:
    payload = b'{"id":"evt_1","type":"source.ready"}'
    secret = "whsec_test"
    now = int(time.time())
    header = _sign(secret, now, payload)
    assert verify_webhook_signature(payload, header, secret, now=now) is True
    event = construct_event(payload, header, secret, now=now)
    assert event["id"] == "evt_1"


def test_multiple_v1_during_secret_roll() -> None:
    payload = b'{"id":"evt_2"}'
    old = "whsec_old"
    new = "whsec_new"
    now = int(time.time())
    old_sig = hmac.new(old.encode(), f"{now}.".encode() + payload, hashlib.sha256).hexdigest()
    new_sig = hmac.new(new.encode(), f"{now}.".encode() + payload, hashlib.sha256).hexdigest()
    header = f"t={now},v1={old_sig},v1={new_sig}"
    assert verify_webhook_signature(payload, header, old, now=now) is True
    assert verify_webhook_signature(payload, header, new, now=now) is True


def test_expired_timestamp() -> None:
    payload = b"{}"
    secret = "whsec_test"
    now = int(time.time())
    header = _sign(secret, now - 301, payload)
    assert verify_webhook_signature(payload, header, secret, now=now) is False
    with pytest.raises(WebhookSignatureError):
        construct_event(payload, header, secret, now=now)


def test_bad_signature() -> None:
    payload = b"{}"
    now = int(time.time())
    header = f"t={now},v1={'0' * 64}"
    assert verify_webhook_signature(payload, header, "whsec_test", now=now) is False
    with pytest.raises(WebhookSignatureError):
        construct_event(payload, header, "whsec_test", now=now)


def test_tampered_payload() -> None:
    payload = b'{"ok":true}'
    secret = "whsec_test"
    now = int(time.time())
    header = _sign(secret, now, payload)
    tampered = b'{"ok":false}'
    assert verify_webhook_signature(tampered, header, secret, now=now) is False


def test_malformed_header() -> None:
    payload = b"{}"
    assert verify_webhook_signature(payload, "not-a-header", "secret") is False
    with pytest.raises(WebhookSignatureError):
        construct_event(payload, "t=abc,v1=xyz", "secret")


def test_string_payload_supported() -> None:
    body = {"hello": "world"}
    payload = json.dumps(body)
    secret = "whsec_test"
    now = int(time.time())
    header = _sign(secret, now, payload.encode("utf-8"))
    assert verify_webhook_signature(payload, header, secret, now=now) is True
