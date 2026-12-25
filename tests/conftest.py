"""Fixtures for tests that need a database, the web app, OpenAI or Resend.

No test talks to the internet. Set TEST_DATABASE_URL to a Postgres address to run them all
on Postgres instead of SQLite.
"""

import os
import secrets
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import httpx2
import psycopg
import pytest
from fastapi.testclient import TestClient

from app import app
from tests.samples import SAMPLE

POSTGRES = os.getenv("TEST_DATABASE_URL", "")


class FakeApi:
    """Stands in for OpenAI and Resend, and remembers what we sent them."""

    def __init__(self) -> None:
        self.openai: httpx2.Response | Exception = httpx2.Response(500)
        self.resend: httpx2.Response | Exception = httpx2.Response(200, json={})
        self.prompts: list[dict[str, Any]] = []
        self.emails: list[dict[str, Any]] = []

    def post(self, url: str, **request: Any) -> httpx2.Response:
        if "openai" in url:
            self.prompts.append(request)
            answer = self.openai
        else:
            self.emails.append(request)
            answer = self.resend
        if isinstance(answer, Exception):
            raise answer
        answer.request = httpx2.Request("POST", url)
        return answer


@pytest.fixture(autouse=True)
def api(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> FakeApi:
    """Every test starts with no settings, an empty database and a fake internet."""
    for name in (
        "CRON_SECRET",
        "DATABASE_URL",
        "FROM_EMAIL",
        "LEADS_EMAIL",
        "OPENAI_API_KEY",
        "ORIGIN",
        "POSTGRES_URL",
        "RESEND_KEY",
        "TRUSTED_PROXIES",
        "VERCEL",
        "VERCEL_PROJECT_PRODUCTION_URL",
    ):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("DATABASE", str(tmp_path / "test.db"))
    fake = FakeApi()
    monkeypatch.setattr(httpx2, "post", fake.post)
    return fake


@pytest.fixture
def db(api: FakeApi, monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """An empty database: Postgres if there is one, and SQLite if not."""
    if not POSTGRES:
        yield
        return
    schema = f"test_{secrets.token_hex(8)}"
    with psycopg.connect(POSTGRES) as connection:
        connection.execute(psycopg.sql.SQL("create schema {}").format(_name(schema)))
    monkeypatch.setenv("DATABASE_URL", f"{POSTGRES}?options=-csearch_path%3D{schema}")
    yield
    with psycopg.connect(POSTGRES) as connection:
        connection.execute(
            psycopg.sql.SQL("drop schema {} cascade").format(_name(schema))
        )


def _name(schema: str) -> psycopg.sql.Identifier:
    return psycopg.sql.Identifier(schema)


@pytest.fixture
def client(db: None) -> TestClient:
    return TestClient(app)


@pytest.fixture
def mail(api: FakeApi, monkeypatch: pytest.MonkeyPatch) -> list[dict[str, Any]]:
    """Turns email on, and returns the messages we send."""
    monkeypatch.setenv("RESEND_KEY", "test-key")
    monkeypatch.setenv("FROM_EMAIL", "TokenPilot <hello@tokenpilot.test>")
    return api.emails


@pytest.fixture
def report_id(client: TestClient) -> str:
    """A saved report with one $14 workload."""
    answer = client.post("/reports", json={"lines": [SAMPLE]})
    return str(answer.json()["id"])
