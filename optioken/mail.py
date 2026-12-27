"""Sends email through Resend.

Nothing a visitor types is ever put in an email to someone else, so our forms cannot be
used to send messages in our name.
"""

import hashlib
import json
import logging
from typing import Any

from optioken.calls import CallError, post
from optioken.pages import render
from optioken.report import headline, money
from optioken.settings import settings
from optioken.store import Lead

log = logging.getLogger(__name__)


def _send(to: str, subject: str, **email: Any) -> bool:
    """Hand one email to Resend. True means accepted, not that it has arrived."""
    config = settings()
    if not config.email_on:
        return False
    message = {"from": config.from_email, "to": [to], "subject": subject} | email
    # Resend sends an email with the same key only once in 24 hours. The key comes from
    # the content, so asking again after a failure can never deliver the same email twice.
    key = hashlib.sha256(json.dumps(message).encode()).hexdigest()
    try:
        post(
            "Resend",
            "https://api.resend.com/emails",
            config.resend_key,
            message,
            seconds=8,
            headers={"Idempotency-Key": key},
        )
    except CallError as error:
        log.warning("An email was not sent: %s", error)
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
    return _send(to, subject, html=html)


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
        inbox,
        "Someone wants to talk to Meterline",
        text="\n".join(lines),
        reply_to=lead.email,
    )
