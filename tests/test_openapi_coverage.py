from __future__ import annotations

import json
from pathlib import Path

from aiql import AiQL, AsyncAiQL
from aiql._generated.operations import OPERATION_METHODS, OPERATIONS

SPEC = json.loads((Path(__file__).resolve().parents[1] / "openapi" / "openapi.json").read_text())


def test_operations_match_pinned_openapi() -> None:
    expected: set[tuple[str, str]] = set()
    for path, item in SPEC["paths"].items():
        for method in ("get", "post", "put", "patch", "delete"):
            if method in item:
                expected.add((method.upper(), path))
    assert set(OPERATIONS) == expected
    assert len(OPERATIONS) == 144
    assert len(SPEC["paths"]) == 104
    assert len(SPEC["tags"]) == 22


def test_every_operation_is_wired_on_clients() -> None:
    sync = AiQL(api_key="test")
    async_client = AsyncAiQL(api_key="test")
    missing_sync: list[tuple[str, str]] = []
    missing_async: list[tuple[str, str]] = []
    for method, path in OPERATIONS:
        attr = OPERATION_METHODS[(method, path)]
        for client, missing in ((sync, missing_sync), (async_client, missing_async)):
            obj: object = client
            for part in attr.split("."):
                obj = getattr(obj, part, None)
                if obj is None:
                    missing.append((method, path))
                    break
            else:
                assert callable(obj)
    assert missing_sync == []
    assert missing_async == []
