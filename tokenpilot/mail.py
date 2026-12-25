"""Sends email through Resend.

Nothing a visitor types is ever put in an email to someone else, so our forms cannot be
used to send messages in our name.
"""

import logging
from typing import Any

import httpx2

from tokenpilot.pages import render
from tokenpilot.report import headline, money
from tokenpilot.settings import settings
from tokenpilot.store import Lead

log = logging.getLogger(__name__)


def _send(key: str, to: str, subject: str, **email: Any) -> bool:
    """Send one email. Resend ignores a second email with the same key for 24 hours."""
    config = settings()
    if not (config.resend_key and config.from_email):
        return False
    try:
        httpx2.post(
            "https://api.resend.com/emails",
            headers={
                "Authorization": f"Bearer {config.resend_key}",
                "Idempotency-Key": key,
            },
            json={"from": config.from_email, "to": [to], "subject": subject} | email,
            timeout=8,
        ).raise_for_status()
    except httpx2.HTTPError as error:
        log.warning("Email was not sent: %s", error)
        return False
    return True


def _delete_link(token: str) -> str:
    return f"{settings().origin}/forget/{token}"


def send_report(to: str, token: str, report_id: str, report: dict[str, Any]) -> bool:
    title, summary = headline(report)
    subject = f"Your LLM cost report: {title[0].lower()}{title[1:]}"
    html = render(
        "email.html",
        title=title,
        lines=[summary],
        button="Open the report",
        url=f"{settings().origin}/r/{report_id}",
        note="Anyone with the link can see the models, volumes and savings. "
        "Your email address and company are not on it.",
        forget=_delete_link(token),
    )
    return _send(f"report-{token}", to, subject, html=html)


def send_alert(
    to: str, token: str, report_id: str, before: float, after: float
) -> bool:
    subject = f"Prices dropped: your LLM stack could cost {money(after)} a month"
    html = render(
        "email.html",
        title="Prices dropped for your stack",
        lines=[
            f"The cheapest setup that meets your quality bar now costs {money(after)} "
            f"a month. It was {money(before)} when we last wrote to you."
        ],
        button="See what changed",
        url=f"{settings().origin}/r/{report_id}",
        note="You asked us to tell you when prices drop for this stack.",
        forget=_delete_link(token),
    )
    return _send(
        f"alert-{report_id}",
        to,
        subject,
        html=html,
        headers={
            "List-Unsubscribe": f"<{_delete_link(token)}>",
            "List-Unsubscribe-Post": "List-Unsubscribe=One-Click",
        },
    )


def forward_call(lead: Lead, token: str, report_id: str, save: float) -> None:
    """Tell Meterline that someone wants to talk."""
    inbox = settings().leads_email
    if not inbox:
        return
    lines = [
        f"Email: {lead.email}",
        f"Company: {lead.company or 'not given'}",
        f"Role: {lead.role or 'not given'}",
        f"Monthly LLM spend: {lead.band or 'not given'}",
        f"Savings found: {money(save)} a month",
        f"Report: {settings().origin}/r/{report_id}",
    ]
    _send(
        f"call-{token}",
        inbox,
        "Someone wants to talk to Meterline",
        text="\n".join(lines),
        reply_to=lead.email,
    )
