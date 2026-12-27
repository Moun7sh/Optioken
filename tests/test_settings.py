"""Settings that people paste by hand, often with a mistake in them."""

import pytest

from optioken.settings import settings
from optioken.store import StoreError, database


def test_a_correct_setup_has_no_problems(monkeypatch: pytest.MonkeyPatch):
    values = {
        "VERCEL": "1",
        "VERCEL_PROJECT_PRODUCTION_URL": "optioken.example",
        "DATABASE_URL": "postgresql://ada:p%40ss-w0rd@db.example/main?sslmode=require",
        "OPENAI_API_KEY": "sk-proj-abc_123",
        "RESEND_KEY": "re_abc_123",
        "FROM_EMAIL": "Optioken <reports@example.com>",
        "LEADS_EMAIL": "sales@example.com",
        "CRON_SECRET": "a+b/c=0123456789",
    }
    for name, value in values.items():
        monkeypatch.setenv(name, value)
    found = settings()
    assert found.problems == ()
    assert found.origin == "https://optioken.example"
    assert found.database == values["DATABASE_URL"]
    assert (found.ai_on, found.email_on, found.alerts_on) == (True, True, True)
    assert found.proxies == 1


def test_nothing_has_to_be_set():
    found = settings()
    assert found.problems == ()
    assert (found.ai_on, found.email_on, found.alerts_on) == (False, False, False)


def test_spaces_and_line_breaks_around_a_value_are_cut_off(
    monkeypatch: pytest.MonkeyPatch,
):
    monkeypatch.setenv("OPENAI_API_KEY", " sk-abc\r\n")
    monkeypatch.setenv("ORIGIN", "https://optioken.example/\n")
    assert settings().openai_key == "sk-abc"
    assert settings().origin == "https://optioken.example"
    assert settings().problems == ()


@pytest.mark.parametrize(
    ("name", "value"),
    [
        ("OPENAI_API_KEY", "sk-abc sk-def"),
        ("OPENAI_API_KEY", '"sk-abc"'),
        ("RESEND_KEY", "re_abc–def"),  # a long dash
        ("CRON_SECRET", "two\nlines"),
        ("FROM_EMAIL", "Acme"),
        ("FROM_EMAIL", "Acme <reports@example>"),
        ("FROM_EMAIL", "Acme\nBcc: eve <reports@example.com>"),
        ("LEADS_EMAIL", "sales@example.com, eve@example.com"),
        ("ORIGIN", "optioken.example"),
        ("TRUSTED_PROXIES", "one"),
        ("TRUSTED_PROXIES", "-1"),
    ],
)
def test_a_value_that_cannot_be_right_counts_as_missing(
    name: str, value: str, monkeypatch: pytest.MonkeyPatch
):
    without = settings()
    monkeypatch.setenv(name, value)
    found = settings()
    [problem] = found.problems
    assert found._replace(problems=()) == without
    # The log names the setting, and never shows what is in it.
    assert problem.startswith(f"{name} is ignored")
    assert value not in problem


@pytest.mark.parametrize(
    "address",
    [
        "postgresql://ada:p@ss@db.example/main",
        "postgresql://ada:pa/ss@db.example/main",
        "postgresql://ada:pa%ss@db.example/main",
        "postgresql://ada:pa ss@db.example/main",
        '"postgresql://ada:pass@db.example/main"',
        "psql postgresql://ada:pass@db.example/main",
        "db.example",
    ],
)
def test_a_broken_database_address_is_not_replaced_by_a_file(
    address: str, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setenv("DATABASE_URL", address)
    [problem] = settings().problems
    assert problem.startswith("DATABASE_URL cannot be used")
    assert "ada" not in problem
    with pytest.raises(StoreError) as error:
        database()
    # Postgres would quote the piece of the password that it stumbled over.
    assert error.value.__cause__ is None


def test_a_missing_partner_is_pointed_out(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("RESEND_KEY", "re_abc")
    assert not settings().email_on
    assert settings().problems == ("Email stays off, because FROM_EMAIL is missing.",)
    monkeypatch.setenv("FROM_EMAIL", "reports@example.com")
    assert settings().email_on
    assert settings().problems == (
        "Nobody hears about new leads, because LEADS_EMAIL is missing.",
        "Price alerts stay off, because CRON_SECRET is missing.",
    )


def test_vercel_needs_a_database(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("VERCEL", "1")
    [problem] = settings().problems
    assert problem.startswith("DATABASE_URL is missing")
