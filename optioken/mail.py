"""Sends email through Resend.

Visitors only ever get text that we wrote, so nobody can use our forms to send messages in
our name. What a visitor typed goes to Meterline alone, and always as text, not as HTML.
"""

import hashlib
import json
import logging
from datetime import UTC, datetime
from typing import Any

from optioken.calls import CallError, post
from optioken.pages import render
from optioken.report import headline
from optioken.settings import settings
from optioken.store import Lead, SavedLead
from optioken.words import TASK_WORDS, long_date, money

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


def _report_link(report_id: str) -> str:
    return f"{settings().origin}/r/{report_id}"


def _delete_link(token: str) -> str:
    return f"{settings().origin}/forget/{token}"


def send_report(lead: Lead, token: str, report_id: str, report: dict[str, Any]) -> bool:
    """Thank a visitor, and send them the link to their report."""
    title, summary = headline(report)
    lines = ["Thank you for using Optioken. Here is the report you asked for.", summary]
    if lead.call:
        lines.append(
            "Meterline has your request for a call and will write to you at this address."
        )
    if lead.alerts and settings().alerts_on:
        lines.append(
            "We check prices once a day, and write when this stack could cost at least "
            "5% less."
        )
    html = render(
        "email.html",
        title=title,
        lines=lines,
        button="Open the report",
        url=_report_link(report_id),
        note="It says what to change first and why. Anyone with the link can see the "
        "models, volumes and savings, but not your email address or company.",
        forget=_delete_link(token),
    )
    subject = f"Your LLM cost report: {title[0].lower()}{title[1:]}"
    return _send(lead.email, subject, html=html)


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
        url=_report_link(report_id),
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


def _workload(row: dict[str, Any]) -> str:
    work = row["work"]
    today = (
        f"{row['name']} for {TASK_WORDS[work['task']]}, {work['requests']:,.0f} "
        f"requests a month, {money(row['start'])} today."
    )
    if row["save"] < 0.01:
        return f"{today} Nothing to save."
    return f"{today} Could be {money(row['cost'])} with {row['new_name']}."


def forward_lead(
    lead: Lead, saved: SavedLead, report_id: str, report: dict[str, Any]
) -> bool:
    """Tell Meterline who left their details, and what their report says."""
    inbox = settings().leads_email
    if not inbox:
        return False
    wishes = [
        *(["a call"] if lead.call else []),
        "the report by email",
        *(["price alerts"] if lead.alerts else []),
    ]
    sent = datetime.fromtimestamp(saved.created_at, UTC)
    facts = {
        "Email": lead.email,
        "Company": saved.company or "Not given",
        "Role": saved.role or "Not given",
        "Monthly LLM spend": saved.band or "Not given",
        "Asked for": ", ".join(wishes),
        "Savings found": f"{money(report['save'])} a month, {money(report['save'] * 12)} "
        "a year",
        **{f"Workload {n}": _workload(row) for n, row in enumerate(report["rows"], 1)},
        "Sent": f"{long_date(sent.date().isoformat())}, {sent:%H:%M} UTC",
    }
    subject = (
        "Someone wants to talk to Meterline" if lead.call else "New lead from Optioken"
    )
    html = render(
        "email.html",
        title=subject,
        lines=["Reply to this email to answer them."],
        facts=facts,
        button="Open the report",
        url=_report_link(report_id),
        note="The first four values come from the visitor, and nobody has checked them.",
    )
    return _send(inbox, subject, html=html, reply_to=lead.email)
