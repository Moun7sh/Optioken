"""Calls to OpenAI and Resend: when the app asks again, and what it may write in the log."""

import logging
from typing import Any

import httpx2
import pytest

from optioken.calls import ATTEMPTS, CallError, CallTimeout, post
from tests.conftest import FakeApi

GOOD = httpx2.Response(200, json={"works": True})


def ask() -> tuple[Any, int]:
    url = "https://api.openai.com/v1/responses"
    return post("OpenAI", url, "sk-secret", {"a": 1}, seconds=20)


def failure(status: int, code: str = "", **headers: str) -> httpx2.Response:
    """An error as OpenAI words it. Its text quotes a part of the key."""
    error = {"code": code, "message": "Incorrect API key provided: sk-se*ret."}
    named = {name.replace("_", "-"): value for name, value in headers.items()}
    return httpx2.Response(status, json={"error": error}, headers=named)


@pytest.mark.parametrize(
    "first",
    [
        failure(500),
        httpx2.Response(502, text="<html>Bad gateway</html>"),
        failure(503, "server_is_overloaded"),
        failure(429, "rate_limit_exceeded"),
        failure(429, "slow_down"),
        # Resend puts the name of a problem at the top of its answer.
        httpx2.Response(429, json={"name": "rate_limit_exceeded"}),
        httpx2.ConnectError("no network"),
    ],
)
def test_a_problem_that_may_pass_gets_a_second_attempt(first: Any, api: FakeApi):
    api.openai = [first, GOOD]
    assert ask() == ({"works": True}, 2)
    [wait] = api.waits
    assert 0.5 <= wait <= 1.5


@pytest.mark.parametrize(
    "answer",
    [
        failure(400, "invalid_request"),
        failure(401, "invalid_api_key"),
        failure(403, "unsupported_country_region_territory"),
        # These say 429 too, but only money or a new day helps.
        failure(429, "credit_balance_exhausted"),
        failure(429, "project_spend_limit_exceeded"),
        httpx2.Response(429, json={"name": "daily_quota_exceeded"}),
        httpx2.Response(429, text="no reason given"),
        failure(503, x_should_retry="false"),
        # The service may have done the work already, and may charge for it twice.
        httpx2.ReadTimeout("too slow"),
        httpx2.ReadError("connection lost"),
        httpx2.Response(200, text="<html>"),
    ],
)
def test_any_other_problem_is_final(answer: Any, api: FakeApi):
    api.openai = answer
    with pytest.raises(CallError) as error:
        ask()
    assert len(api.prompts) == error.value.attempts == 1
    assert api.waits == []


def test_we_give_up_after_the_second_attempt(api: FakeApi):
    api.openai = failure(503)
    with pytest.raises(CallError, match="OpenAI answered 503") as error:
        ask()
    assert len(api.prompts) == error.value.attempts == ATTEMPTS == 2


@pytest.mark.parametrize(
    ("headers", "waits"),
    [
        ({"retry_after": "3"}, [3]),
        ({"retry_after_ms": "1200", "retry_after": "9"}, [1.2]),
        # Nobody waits this long in front of a form.
        ({"retry_after": "60"}, []),
        ({"retry_after": "Sun, 27 Dec 2026 12:00:00 GMT"}, []),
    ],
)
def test_the_service_decides_how_long_we_wait(
    headers: dict[str, str], waits: list[float], api: FakeApi
):
    api.openai = failure(429, "rate_limit_exceeded", **headers)
    with pytest.raises(CallError):
        ask()
    assert api.waits == waits
    assert len(api.prompts) == 1 + len(waits)


def test_a_slow_failure_leaves_no_time_for_a_second_attempt(
    api: FakeApi, monkeypatch: pytest.MonkeyPatch
):
    clock = iter([0, 0, 18, 18])  # the first attempt fails after 18 of 25 seconds
    monkeypatch.setattr("optioken.calls.monotonic", lambda: next(clock))
    api.openai = failure(500)
    with pytest.raises(CallError):
        ask()
    assert len(api.prompts) == 1


def test_a_timeout_can_be_told_apart(api: FakeApi):
    api.openai = httpx2.ConnectTimeout("too slow")
    with pytest.raises(CallTimeout):
        ask()


@pytest.mark.parametrize(
    "answer",
    [
        # What httpx2 says about a key with a line break at its end.
        httpx2.LocalProtocolError("Illegal header value b'Bearer sk-secret\\n'"),
        UnicodeEncodeError("ascii", "Bearer sk-secret–", 16, 17, "not in range"),
        failure(401, "invalid_api_key"),
        failure(500, "Your key sk-secret is wrong"),
        httpx2.Response(401, json={"error": "sk-secret"}),
        httpx2.Response(401, json=["sk-secret"]),
    ],
)
def test_no_error_repeats_the_key(
    answer: Any, api: FakeApi, caplog: pytest.LogCaptureFixture
):
    api.openai = answer
    with pytest.raises(CallError) as error:
        ask()
    logging.getLogger("test").warning("Seen: %s", error.value)
    assert "OpenAI" in caplog.text
    assert "sk-" not in caplog.text
