"""Calls to OpenAI and Resend: a time limit, one retry, and errors that are safe to log.

An HTTP library quotes the key in some of its errors, and OpenAI quotes a part of a wrong
key in its answer. So nothing here repeats what a library or a service said. An error only
names the service, the status and the short code of the problem.
"""

import logging
import random
import re
from time import monotonic, sleep
from typing import Any

import httpx2

log = logging.getLogger(__name__)

ATTEMPTS = 2
# Problems that often pass within a second. Both services also answer 429 when an account
# has no money or quota left, and asking again does not change that.
PASSING_STATUS = {500, 502, 503}
PASSING_CODES = {
    "rate_limit_exceeded",
    "slow_down",
    "concurrent_idempotent_requests",  # Resend is still busy with the same email
}


class CallError(Exception):
    """A service did not do what we asked. The text holds no secrets."""

    def __init__(self, text: str, wait: float | None = None) -> None:
        super().__init__(text)
        self.wait = wait  # seconds until it makes sense to ask again, or None if never
        self.attempts = 1


class CallTimeout(CallError):
    """No answer in time, so nobody knows whether the service did the work."""


def _short_wait() -> float:
    # Not the same for everyone, or all who failed together would return together.
    return random.uniform(0.5, 1.5)


def _code(response: httpx2.Response) -> str:
    """The name a service gives to a problem, such as "credit_balance_exhausted"."""
    try:
        answer = response.json()
        problem = answer.get("error") or answer
        code = problem.get("code") or problem.get("name") or problem.get("type")
    except (ValueError, AttributeError):
        return ""
    return code if isinstance(code, str) and re.fullmatch(r"\w{1,60}", code) else ""


def _wait(response: httpx2.Response, code: str) -> float | None:
    """How long to wait before asking again, or None if that would not help."""
    if response.headers.get("x-should-retry") == "false":
        return None
    if response.status_code not in PASSING_STATUS and code not in PASSING_CODES:
        return None
    for name, seconds in (("retry-after-ms", 0.001), ("retry-after", 1)):
        value = response.headers.get(name, "")
        if value:
            # It can also be a date, and we do not wait for dates.
            return int(value) * seconds if value.isdecimal() else None
    return _short_wait()


def _ask(service: str, url: str, seconds: float, request: dict[str, Any]) -> Any:
    try:
        response = httpx2.post(url, timeout=seconds, **request)
    except httpx2.TimeoutException:
        raise CallTimeout(f"{service} did not answer in time") from None
    except httpx2.ConnectError:
        # Nothing was sent, so asking again cannot do the work twice.
        raise CallError(f"{service} could not be reached", _short_wait()) from None
    except (httpx2.HTTPError, ValueError) as error:
        name = type(error).__name__
        raise CallError(f"The call to {service} failed ({name})") from None
    if not response.is_success:
        code = _code(response)
        text = f"{service} answered {response.status_code} ({code or 'no code'})"
        raise CallError(text, _wait(response, code))
    try:
        return response.json()
    except ValueError:
        raise CallError(f"{service} did not answer in JSON") from None


def post(
    service: str,
    url: str,
    key: str,
    body: dict[str, Any],
    *,
    seconds: float,
    headers: dict[str, str] | None = None,
) -> tuple[Any, int]:
    """Send JSON to a service. Returns its answer, and how many attempts that took.

    One attempt may take the given number of seconds, and all of them together a quarter
    more. A second attempt only starts if at least half of its time is left.
    """
    request = {
        "headers": {"Authorization": f"Bearer {key}"} | (headers or {}),
        "json": body,
    }
    end = monotonic() + 1.25 * seconds
    attempt = 1
    while True:
        try:
            limit = min(seconds, end - monotonic())
            return _ask(service, url, limit, request), attempt
        except CallError as error:
            error.attempts = attempt
            left = end - monotonic() - (error.wait or 0)
            if error.wait is None or attempt == ATTEMPTS or left < seconds / 2:
                raise
            log.warning("%s. Trying again in %.1f seconds", error, error.wait)
            sleep(error.wait)
        attempt += 1
