import asyncio
import json
from unittest.mock import MagicMock

import pytest
from starlette.requests import Request

from app import db
from app.main import unhandled_exception_handler


def test_pool_closes_after_lifespan_body_fails(monkeypatch):
    fake_pool = MagicMock()
    monkeypatch.setattr(db, "pool", fake_pool)
    monkeypatch.setattr(db, "ensure_database_exists", lambda: None)

    async def exercise():
        with pytest.raises(RuntimeError, match="test failure"):
            async with db.lifespan_pool():
                raise RuntimeError("test failure")

    asyncio.run(exercise())
    fake_pool.open.assert_called_once()
    fake_pool.close.assert_called_once()


def test_pool_closes_when_open_wait_fails(monkeypatch):
    fake_pool = MagicMock()
    fake_pool.open.side_effect = RuntimeError("connection timeout")
    monkeypatch.setattr(db, "pool", fake_pool)
    monkeypatch.setattr(db, "ensure_database_exists", lambda: None)

    async def exercise():
        with pytest.raises(RuntimeError, match="connection timeout"):
            async with db.lifespan_pool():
                pass

    asyncio.run(exercise())
    fake_pool.open.assert_called_once()
    fake_pool.close.assert_called_once()


def test_unhandled_error_response_does_not_leak_exception_text():
    request = Request(
        {
            "type": "http",
            "http_version": "1.1",
            "method": "GET",
            "scheme": "http",
            "path": "/api/v1/test",
            "raw_path": b"/api/v1/test",
            "query_string": b"",
            "headers": [],
            "server": ("test", 80),
            "client": ("127.0.0.1", 1234),
        }
    )
    response = asyncio.run(
        unhandled_exception_handler(
            request,
            RuntimeError("sensitive SQL value and private email must not appear"),
        )
    )

    payload = json.loads(response.body)
    assert response.status_code == 500
    assert payload["error"]["code"] == "INTERNAL_ERROR"
    assert "sensitive SQL value" not in response.body.decode()
    assert "private email" not in response.body.decode()
