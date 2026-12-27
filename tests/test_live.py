"""Tests with the real OpenAI and Resend. They only run when someone asks for them.

Set RUN_LIVE_TESTS to 1, with your keys in the environment, and run this file. That costs
about a cent, and sends one email to an address that Resend keeps for tests. CI has no
keys and skips all of this.
"""

import os
from time import sleep

import httpx2
import pytest

from optioken import calls
from optioken.mail import send_report
from optioken.report import build_report
from optioken.store import Lead
from optioken.workload import EXAMPLE
from scripts.try_intake import CASES, Facts, problems
from tests.conftest import FakeApi

# Remembered here, because the fixtures in conftest.py take them away from every test.
KEYS = {
    name: os.getenv(name, "") for name in ("OPENAI_API_KEY", "RESEND_KEY", "FROM_EMAIL")
}
REAL_POST = httpx2.post


def needs(*names: str) -> pytest.MarkDecorator:
    ready = os.getenv("RUN_LIVE_TESTS") == "1" and all(KEYS[name] for name in names)
    reason = f"needs RUN_LIVE_TESTS=1, {' and '.join(names)}"
    return pytest.mark.skipif(not ready, reason=reason)


@pytest.fixture(autouse=True)
def real_services(api: FakeApi, monkeypatch: pytest.MonkeyPatch) -> None:
    for name, value in KEYS.items():
        monkeypatch.setenv(name, value)
    monkeypatch.setattr(httpx2, "post", REAL_POST)
    monkeypatch.setattr(calls, "sleep", sleep)


@needs("OPENAI_API_KEY")
@pytest.mark.parametrize(("text", "expected"), CASES)
def test_the_real_model_fills_in_the_form(text: str, expected: list[Facts]):
    assert problems(text, expected) == []


@needs("RESEND_KEY", "FROM_EMAIL")
def test_resend_accepts_a_real_report():
    """Accepted means that the key, the sender and our request are right. Whether email
    arrives is something only a person with an inbox can see."""
    lead = Lead(email="delivered@resend.dev", call=True)
    report = build_report(EXAMPLE).model_dump()
    assert send_report(lead, "live-test", "example", report)
