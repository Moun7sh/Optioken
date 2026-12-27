"""The contact form on a report: what is saved, what is emailed, and what stays private."""

import re
from typing import Any

import httpx2
import pytest
from fastapi.testclient import TestClient

from optioken.limits import PER_RECIPIENT, PER_VISITOR
from optioken.store import database, save_report, watchers
from tests.conftest import FakeApi
from tests.samples import SAMPLE

LEAD: dict[str, Any] = {
    "email": "ada@example.com",
    "company": "Analytical Engines",
    "role": "CTO",
    "band": "$10,000 to $50,000",
}


SALES = "sales@meterline.test"


def saved() -> list[tuple[Any, ...]]:
    query = "select email, company, role, band, wants_call, wants_alerts from leads"
    return [tuple(row) for row in database().run(query)]


def sent_to(address: str, mail: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [request["json"] for request in mail if request["json"]["to"] == [address]]


def test_a_lead_is_saved_and_gets_the_report_link(
    client: TestClient, report_id: str, mail: list[dict[str, Any]]
):
    answer = client.post(f"/lead/{report_id}", json=LEAD)
    assert answer.json() == {"message": "The report is on its way to your inbox."}
    assert saved() == [(*LEAD.values(), 0, 0)]
    [message] = mail
    assert message["json"]["to"] == ["ada@example.com"]
    assert "Thank you for using Optioken" in message["json"]["html"]
    assert f"http://localhost:8000/r/{report_id}" in message["json"]["html"]
    assert "http://localhost:8000/forget/" in message["json"]["html"]


def test_the_email_says_what_happens_next(
    client: TestClient, mail: list[dict[str, Any]], monkeypatch: pytest.MonkeyPatch
):
    call = "Meterline has your request for a call"
    alerts = "We check prices once a day"

    def email(**wishes: bool) -> str:
        line = SAMPLE | {"requests": 100 + len(mail)}  # a new report each time
        made = client.post("/reports", json={"lines": [line]}).json()["id"]
        address = {"email": f"visitor{len(mail)}@example.com"}
        client.post(f"/lead/{made}", json=address | wishes)
        return str(mail[-1]["json"]["html"])

    assert call not in email()
    assert call in email(call=True)
    assert alerts not in email(alerts=True)  # they are switched off
    monkeypatch.setenv("CRON_SECRET", "secret")
    assert alerts in email(alerts=True)


@pytest.mark.parametrize(
    "failure",
    [
        httpx2.Response(500),
        httpx2.ConnectTimeout("too slow"),
        httpx2.Response(403, json={"name": "validation_error"}),  # unverified domain
        httpx2.Response(429, json={"name": "daily_quota_exceeded"}),
    ],
)
def test_a_failing_email_loses_neither_the_lead_nor_the_report(
    failure: Any,
    client: TestClient,
    report_id: str,
    mail: list[dict[str, Any]],
    api: FakeApi,
):
    api.resend = failure
    answer = client.post(f"/lead/{report_id}", json=LEAD)
    assert answer.status_code == 200
    assert "copy its link" in answer.json()["message"]
    assert len(saved()) == 1
    assert client.get(f"/r/{report_id}").status_code == 200
    # Trying again sends the email that is still missing.
    attempts = len(mail)
    api.resend = httpx2.Response(200, json={})
    answer = client.post(f"/lead/{report_id}", json=LEAD)
    assert "on its way to your inbox" in answer.json()["message"]
    assert len(mail) == attempts + 1
    assert len(saved()) == 1
    # Every attempt has the same key, so Resend delivers one email even if it had
    # already accepted an earlier attempt.
    assert len({request["headers"]["Idempotency-Key"] for request in mail}) == 1


def test_without_an_email_service_the_lead_is_still_saved(
    client: TestClient, report_id: str, api: FakeApi
):
    # The page says so before anyone leaves an address.
    assert "Email is switched off at the moment" in client.get(f"/r/{report_id}").text
    answer = client.post(f"/lead/{report_id}", json=LEAD)
    assert "copy its link" in answer.json()["message"]
    assert len(saved()) == 1
    assert api.emails == []


def test_sending_the_form_twice_makes_no_second_lead_or_email(
    client: TestClient, report_id: str, mail: list[dict[str, Any]]
):
    first = client.post(f"/lead/{report_id}", json=LEAD)
    second = client.post(f"/lead/{report_id}", json=LEAD)
    # The same words, so the form does not reveal which addresses we know.
    assert first.json() == second.json()
    assert len(saved()) == 1
    assert len(mail) == 1


def test_price_alerts_are_only_promised_while_they_run(
    client: TestClient,
    report_id: str,
    mail: list[dict[str, Any]],
    monkeypatch: pytest.MonkeyPatch,
):
    wanted = LEAD | {"alerts": True}
    page = client.get(f"/r/{report_id}").text
    assert "Price alerts are switched off at the moment" in page
    message = client.post(f"/lead/{report_id}", json=wanted).json()["message"]
    assert "alerts are switched off" in message
    assert saved()[0][-1] == 1  # kept for when they are back
    monkeypatch.setenv("CRON_SECRET", "secret")
    assert "switched off" not in client.get(f"/r/{report_id}").text
    message = client.post(f"/lead/{report_id}", json=wanted).json()["message"]
    assert "We will write when prices drop" in message


@pytest.mark.parametrize(
    ("call", "subject"),
    [(True, "Someone wants to talk to Meterline"), (False, "New lead from Optioken")],
)
def test_meterline_hears_about_every_lead(
    call: bool,
    subject: str,
    client: TestClient,
    report_id: str,
    mail: list[dict[str, Any]],
    monkeypatch: pytest.MonkeyPatch,
):
    monkeypatch.setenv("LEADS_EMAIL", SALES)
    answer = client.post(f"/lead/{report_id}", json=LEAD | {"call": call})
    assert ("Meterline has your request." in answer.json()["message"]) == call
    [message] = sent_to(SALES, mail)
    assert message["subject"] == subject
    assert message["reply_to"] == "ada@example.com"
    for fact in (
        *LEAD.values(),
        f"http://localhost:8000/r/{report_id}",
        # What the report says about the workload.
        "Claude Opus 5.6 for chat, 1,000 requests a month, $14.00 today.",
        "Could be $5.25 with Gemini Helium.",
    ):
        assert fact in message["html"]
    assert re.search(r"\d{1,2} \w+ 20\d\d, \d\d:\d\d UTC", message["html"])
    # The link that deletes a lead belongs to the visitor alone.
    assert "/forget/" not in message["html"]


def test_a_failing_notification_changes_nothing_for_the_visitor(
    client: TestClient,
    report_id: str,
    mail: list[dict[str, Any]],
    api: FakeApi,
    monkeypatch: pytest.MonkeyPatch,
):
    monkeypatch.setenv("LEADS_EMAIL", SALES)
    broken = httpx2.Response(422, json={"name": "validation_error"})
    api.resend = [httpx2.Response(200, json={}), broken]
    answer = client.post(f"/lead/{report_id}", json=LEAD)
    assert answer.json() == {"message": "The report is on its way to your inbox."}
    assert len(saved()) == 1


def test_a_second_form_repeats_or_completes_what_meterline_knows(
    client: TestClient,
    report_id: str,
    mail: list[dict[str, Any]],
    monkeypatch: pytest.MonkeyPatch,
):
    monkeypatch.setenv("LEADS_EMAIL", SALES)
    for details in ({}, {}, {"company": "Acme"}, {"role": "CTO"}):
        client.post(f"/lead/{report_id}", json={"email": "ada@example.com"} | details)
    keys = [
        request["headers"]["Idempotency-Key"]
        for request in mail
        if request["json"]["to"] == [SALES]
    ]
    # Resend drops the second one, because it has the same key as the first.
    assert keys[0] == keys[1]
    assert len(set(keys)) == 3
    latest = sent_to(SALES, mail)[-1]["html"]
    assert "Acme" in latest
    assert "CTO" in latest


def test_what_a_visitor_types_stays_text(
    client: TestClient,
    report_id: str,
    mail: list[dict[str, Any]],
    monkeypatch: pytest.MonkeyPatch,
):
    monkeypatch.setenv("LEADS_EMAIL", SALES)
    tricks = {
        "company": '<img src=x onerror="alert(1)">',
        "role": "CTO\r\nSavings found: $1\0",
    }
    client.post(f"/lead/{report_id}", json=LEAD | tricks)
    [message] = sent_to(SALES, mail)
    assert "<img" not in message["html"]
    assert "&lt;img src=x" in message["html"]
    # On one line, so it cannot look like a line of ours.
    assert "CTO Savings found: $1" in message["html"]
    assert saved()[0][2] == "CTO Savings found: $1"


def test_too_many_forms_from_one_address_are_refused(
    client: TestClient,
    report_id: str,
    mail: list[dict[str, Any]],
    monkeypatch: pytest.MonkeyPatch,
):
    monkeypatch.setitem(PER_VISITOR, "lead", 1)
    client.post(f"/lead/{report_id}", json=LEAD)
    answer = client.post(f"/lead/{report_id}", json=LEAD | {"email": "eve@example.com"})
    assert answer.status_code == 429
    assert "Try again in" in answer.json()["detail"]
    assert len(saved()) == 1
    assert len(mail) == 1


def test_a_bot_that_fills_in_the_hidden_field_is_ignored(
    client: TestClient, report_id: str, mail: list[dict[str, Any]]
):
    bot = LEAD | {"website": "https://spam.example"}
    assert client.post(f"/lead/{report_id}", json=bot).status_code == 200
    assert saved() == []
    assert mail == []


@pytest.mark.parametrize(
    "bad",
    [
        {"email": None},
        {"email": ""},
        {"email": "ada"},
        {"email": "ada@example"},
        {"email": "ada@example..com"},
        {"email": "ada@example.com, eve@example.com"},
        {"email": "ada@example.com\nBcc: eve@example.com"},
        # Resend would show these words to Ada as the name of the recipient.
        {"email": "Win a prize <ada@example.com>"},
        {"email": "Prize<ada@example.com>"},
        {"email": "a" * 250 + "@example.com"},
        {"company": "x" * 81},
        {"band": "Lots"},
        {"admin": True},
    ],
)
def test_bad_details_are_refused(bad: Any, client: TestClient, report_id: str):
    answer = client.post(f"/lead/{report_id}", json=LEAD | bad)
    assert answer.status_code == 422
    assert saved() == []


def test_an_email_address_is_required(client: TestClient, report_id: str):
    details = {name: value for name, value in LEAD.items() if name != "email"}
    answer = client.post(f"/lead/{report_id}", json=details)
    assert answer.status_code == 422
    assert "Field required" in answer.json()["detail"]
    assert saved() == []


def test_nobody_can_be_flooded_with_email(
    client: TestClient, mail: list[dict[str, Any]]
):
    for number in range(PER_RECIPIENT + 2):
        report = '{"cost": 1, "start": 1, "save": 0, "percent": 0}'
        report_id = save_report(report, str(number))
        client.post(f"/lead/{report_id}", json=LEAD)
    assert len(mail) == PER_RECIPIENT
    assert len(saved()) == PER_RECIPIENT + 2


def test_what_a_visitor_types_is_never_emailed_to_someone_else(
    client: TestClient, report_id: str, mail: list[dict[str, Any]]
):
    spam = LEAD | {"company": "Win a prize", "role": "at spam.example"}
    client.post(f"/lead/{report_id}", json=spam)
    assert "prize" not in str(mail)
    assert "spam" not in str(mail)


@pytest.mark.parametrize("report", ["unknown", "example"])
def test_a_lead_needs_a_real_report(report: str, client: TestClient):
    assert client.post(f"/lead/{report}", json=LEAD).status_code == 404
    assert saved() == []


def test_people_can_delete_their_details(
    client: TestClient, report_id: str, mail: list[dict[str, Any]]
):
    client.post(f"/lead/{report_id}", json=LEAD | {"alerts": True})
    link = mail[0]["json"]["html"].split("http://localhost:8000/forget/")[1]
    path = "/forget/" + link.split('"')[0]
    # Mail scanners open links, so looking at the page must not delete anything.
    assert "Delete my details" in client.get(path).text
    assert len(watchers()) == 1
    # Mail apps send this when someone presses their unsubscribe button.
    assert client.post(path, data={"List-Unsubscribe": "One-Click"}).status_code == 200
    assert saved() == []
    assert client.get(f"/r/{report_id}").status_code == 200
