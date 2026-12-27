"""Rate limits and the daily AI budget."""

import time
from concurrent.futures import ThreadPoolExecutor

import pytest
from fastapi import HTTPException, Request

from optioken.limits import (
    HOUR,
    PER_VISITOR,
    address,
    give_back,
    may_email,
    take,
    visit,
)
from optioken.store import database

pytestmark = pytest.mark.usefixtures("db")


def request(client: str = "203.0.113.9", forwarded: str = "") -> Request:
    headers = [(b"x-forwarded-for", forwarded.encode())] if forwarded else []
    return Request({"type": "http", "client": (client, 1234), "headers": headers})


def test_a_counter_stops_at_its_limit():
    assert all(take("one", 3, HOUR) for _ in range(3))
    assert not take("one", 3, HOUR)
    assert take("another", 3, HOUR)


def test_an_amount_that_does_not_fit_is_refused_and_not_counted():
    assert take("money", 100, HOUR, 90)
    assert not take("money", 100, HOUR, 11)
    assert take("money", 100, HOUR, 10)
    assert not take("other", 100, HOUR, 101)


def test_giving_back_makes_room():
    key = take("money", 100, HOUR, 100)
    give_back(key, 30)
    assert take("money", 100, HOUR, 30)
    assert not take("money", 100, HOUR, 1)


def test_a_new_hour_starts_from_zero_and_clears_old_counters(
    monkeypatch: pytest.MonkeyPatch,
):
    now = time.time()
    take("one", 1, HOUR)
    monkeypatch.setattr(time, "time", lambda: now + HOUR)
    assert take("one", 1, HOUR)
    assert len(database().run("select * from counters")) == 1


def test_simultaneous_requests_cannot_pass_the_limit():
    database()
    with ThreadPoolExecutor(12) as pool:
        granted = pool.map(lambda _: take("rush", 5, HOUR), range(24))
        assert sum(map(bool, granted)) == 5


@pytest.mark.parametrize(
    ("proxies", "forwarded", "expected"),
    [
        ("0", "198.51.100.7", "203.0.113.9"),  # no proxy, so the header is a claim
        ("1", "198.51.100.7", "198.51.100.7"),
        ("1", "6.6.6.6, 198.51.100.7", "198.51.100.7"),  # the first part is made up
        ("2", "6.6.6.6, 198.51.100.7, 10.0.0.1", "198.51.100.7"),
        ("1", "", "203.0.113.9"),
        ("1", "::ffff:198.51.100.7", "198.51.100.7"),
        ("1", "2001:db8:1:2:aaaa::1", "2001:db8:1:2::/64"),
        ("1", "2001:db8:1:2:bbbb::2", "2001:db8:1:2::/64"),  # same household
    ],
)
def test_a_visitor_cannot_pretend_to_be_someone_else(
    proxies: str, forwarded: str, expected: str, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setenv("TRUSTED_PROXIES", proxies)
    assert address(request(forwarded=forwarded)) == expected


def test_vercel_counts_as_one_proxy(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("VERCEL", "1")
    assert address(request(forwarded="198.51.100.7")) == "198.51.100.7"


def test_each_visitor_has_an_hourly_limit():
    for _ in range(PER_VISITOR["lead"]):
        visit(request(), "lead")
    with pytest.raises(HTTPException) as refused:
        visit(request(), "lead")
    assert refused.value.status_code == 429
    assert 0 < int((refused.value.headers or {})["Retry-After"]) <= HOUR
    visit(request("203.0.113.10"), "lead")


def test_every_spelling_of_an_address_is_one_inbox():
    for spelling in ("ada@example.com", "Ada@Example.com", "ada+1@example.com"):
        assert may_email(spelling)
    assert not may_email("ada+2@example.com")
    assert may_email("eve@example.com")


def test_counters_do_not_contain_the_address():
    visit(request(), "lead")
    may_email("ada@example.com")
    keys = str(database().run("select key from counters"))
    assert "203.0.113.9" not in keys
    assert "example" not in keys  # not "ada", which a hash can contain by chance
