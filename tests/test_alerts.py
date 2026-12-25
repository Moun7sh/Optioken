"""The daily job that tells people when prices drop for their stack."""

import dataclasses
import json
from pathlib import Path
from typing import Any

import httpx2
import pytest
from fastapi.testclient import TestClient

from tests.conftest import FakeApi
from tests.samples import SAMPLE
from tokenpilot.alerts import send_alerts
from tokenpilot.catalogue import MODELS
from tokenpilot.store import Lead, database, load_report, save_lead, save_report

WATCHER = {"email": "ada@example.com", "alerts": True}


@pytest.fixture
def watched(client: TestClient, mail: list[dict[str, Any]]) -> str:
    """A report with someone watching its price, after their first email."""
    line = SAMPLE | {"requests": 100_000}
    report_id = client.post("/reports", json={"lines": [line]}).json()["id"]
    client.post(f"/lead/{report_id}", json=WATCHER)
    mail.clear()
    return str(report_id)


def reprice(monkeypatch: pytest.MonkeyPatch, model_id: str, times: float) -> None:
    old = MODELS[model_id]
    new = dataclasses.replace(old, input=old.input * times, output=old.output * times)
    monkeypatch.setitem(MODELS, model_id, new)


def test_a_price_drop_is_announced_once(
    watched: str, mail: list[dict[str, Any]], monkeypatch: pytest.MonkeyPatch
):
    # The cheapest model that fits is Gemini Helium: 100,000 requests cost $525.
    reprice(monkeypatch, "gemini-helium", 0.4)
    assert send_alerts() == 1
    [message] = mail
    assert "$210 a month" in message["json"]["subject"]
    assert "It was $525" in message["json"]["html"]
    assert "List-Unsubscribe" in message["json"]["headers"]
    # The link opens a new report with the new prices.
    new_id = message["json"]["html"].split("/r/")[1].split('"')[0]
    assert new_id != watched
    assert '"cost":210.0' in str(load_report(new_id))
    made = database().run("select id, parent from reports where from_alert = 1")
    assert [tuple(row) for row in made] == [(new_id, watched)]
    assert send_alerts() == 0
    assert len(mail) == 1


@pytest.mark.parametrize("times", [1, 0.96, 2])
def test_no_news_is_no_email(
    times: float,
    watched: str,
    mail: list[dict[str, Any]],
    monkeypatch: pytest.MonkeyPatch,
):
    reprice(monkeypatch, "gemini-helium", times)
    assert send_alerts() == 0
    assert mail == []


def test_an_alert_that_fails_is_sent_the_next_day(
    watched: str,
    mail: list[dict[str, Any]],
    api: FakeApi,
    monkeypatch: pytest.MonkeyPatch,
):
    reprice(monkeypatch, "gemini-helium", 0.4)
    api.resend = httpx2.Response(500)
    assert send_alerts() == 0
    api.resend = httpx2.Response(200, json={})
    assert send_alerts() == 1
    # Both tries point to the same new report.
    assert mail[0]["json"]["html"] == mail[1]["json"]["html"]
    assert len(database().run("select * from reports")) == 2


def test_a_report_we_can_no_longer_price_does_not_stop_the_others(
    watched: str, mail: list[dict[str, Any]], monkeypatch: pytest.MonkeyPatch
):
    old = save_report('{"work": {"lines": [{"model": "retired"}]}}', "old")
    save_lead(old, Lead(email="eve@example.com", alerts=True), 99)
    reprice(monkeypatch, "gemini-helium", 0.4)
    assert send_alerts() == 1
    assert mail[0]["json"]["to"] == ["ada@example.com"]


def test_only_the_scheduler_can_start_the_job(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
):
    [job] = json.loads(Path("vercel.json").read_text("utf-8"))["crons"]

    def status(header: str) -> int:
        headers = {b"Authorization": header.encode()}
        return client.get(job["path"], headers=headers).status_code

    assert status("Bearer ") == 401  # no secret is set, so nobody may
    monkeypatch.setenv("CRON_SECRET", "secret")
    assert status("Bearer wrong") == 401
    assert status("Bearer sécret") == 401
    assert status("Bearer secret") == 200
