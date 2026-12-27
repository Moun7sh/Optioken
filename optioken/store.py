"""Saves reports and leads, in Postgres online and in a SQLite file on a laptop.

Both understand every query below. Each query is one statement, so it either happens
completely or not at all.
"""

import hashlib
import re
import secrets
import sqlite3
import time
from contextlib import closing
from functools import cache
from typing import Annotated, Any, Literal, LiteralString, NamedTuple

import psycopg
from pydantic import AfterValidator, BaseModel, ConfigDict, Field

from optioken.settings import EMAIL, settings

TABLES = """
create table if not exists reports (
    id text primary key,
    request_key text not null unique,
    parent text references reports (id),
    from_alert integer not null,
    data text not null,
    created_at bigint not null
);
create table if not exists leads (
    report_id text not null references reports (id),
    email text not null,
    company text not null,
    role text not null,
    band text not null,
    wants_call integer not null,
    wants_alerts integer not null,
    alert_cost double precision not null,
    token text not null unique,
    emailed_at bigint,
    created_at bigint not null,
    primary key (report_id, email)
);
create table if not exists counters (
    key text primary key,
    value bigint not null,
    expires_at bigint not null
);
"""
# Supabase publishes every table through a web API unless row level security is on.
# This app connects as the owner of the tables, so it is not affected. Switching it on
# waits for everyone who is reading the table, such as a backup, so we only do it once.
PRIVATE = """
do $$
declare
    open_table regclass;
begin
    for open_table in
        select oid from pg_class where not relrowsecurity
        and oid in ('reports'::regclass, 'leads'::regclass, 'counters'::regclass)
    loop
        execute 'alter table ' || open_table || ' enable row level security';
    end loop;
end $$;
"""

SpendBand = Literal[
    "", "Under $1,000", "$1,000 to $10,000", "$10,000 to $50,000", "Over $50,000"
]


class StoreError(Exception):
    """The database did not answer, or refused a query."""


class Database:
    def __init__(self, address: str) -> None:
        if not address:
            raise StoreError("The database address cannot be used.")
        self.address = address
        self.postgres = address.startswith(("postgres://", "postgresql://"))
        try:
            if self.postgres:
                with self._connect() as connection:
                    connection.execute(TABLES + PRIVATE)
            else:
                with closing(sqlite3.connect(address)) as file:
                    file.executescript(TABLES)
        except (psycopg.Error, sqlite3.Error) as error:
            raise StoreError("The database could not be opened.") from error

    def _connect(self) -> psycopg.Connection[tuple[Any, ...]]:
        # Hosted poolers share connections between clients, which rules out prepared
        # statements. They also keep connections warm, so we open one per query.
        return psycopg.connect(self.address, prepare_threshold=None, connect_timeout=5)

    def run(self, query: LiteralString, *values: str | float | None) -> list[Any]:
        """Run one statement and return its rows."""
        # Postgres refuses this character in a text, and nothing we save needs it.
        values = tuple(v.replace("\0", "") if isinstance(v, str) else v for v in values)
        try:
            if self.postgres:
                with self._connect() as connection:
                    cursor = connection.execute(query.replace("?", "%s"), values)
                    return cursor.fetchall() if cursor.description else []
            with closing(sqlite3.connect(self.address)) as file, file:
                file.execute("pragma foreign_keys = on")
                return file.execute(query, values).fetchall()
        except (psycopg.Error, sqlite3.Error) as error:
            raise StoreError("The database refused a query.") from error


@cache
def _open(address: str) -> Database:
    return Database(address)


def database() -> Database:
    return _open(settings().database)


def _now() -> int:
    return int(time.time())


def save_report(
    data: str, request: str, parent: str = "", from_alert: bool = False
) -> str:
    """Save a report and return its id. Sending the same request twice saves it once.

    METRICS.md counts reports. Those that our price alerts made are marked, because no
    visitor asked for them.
    """
    rows = database().run(
        """
        insert into reports (id, request_key, parent, from_alert, data, created_at)
        values (?, ?, (select id from reports where id = ?), ?, ?, ?)
        on conflict (request_key) do update set request_key = excluded.request_key
        returning id
        """,
        secrets.token_urlsafe(16),
        hashlib.sha256((request + data).encode()).hexdigest(),
        parent,
        int(from_alert),
        data,
        _now(),
    )
    return str(rows[0][0])


def load_report(report_id: str) -> str | None:
    rows = database().run("select data from reports where id = ?", report_id)
    return str(rows[0][0]) if rows else None


def _check_email(value: str) -> str:
    if not re.fullmatch(EMAIL, value):
        raise ValueError("Enter a complete email address, such as ada@example.com.")
    return value


def _one_line(value: str) -> str:
    return " ".join(re.sub(r"[\0-\x1f\x7f]", " ", value).split())


# Without line breaks, nobody can add lines of their own to the email Meterline gets.
OneLine = Annotated[str, AfterValidator(_one_line)]


class Lead(BaseModel):
    """Contact details. They are kept apart from the report and never shown on it."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    email: Annotated[str, AfterValidator(_check_email)] = Field(max_length=254)
    company: OneLine = Field(default="", max_length=80)
    role: OneLine = Field(default="", max_length=80)
    band: SpendBand = ""
    call: bool = False
    alerts: bool = False
    website: str = Field(default="", max_length=200)  # hidden, so only bots fill it in


class SavedLead(NamedTuple):
    """A lead as we have it now, with everything that earlier forms said."""

    token: str  # private, for the link that deletes it
    emailed: bool  # whether the report is already on its way
    company: str
    role: str
    band: str
    created_at: int


def save_lead(report_id: str, lead: Lead, cost: float) -> SavedLead:
    """Save a lead once per report. Sending the form again only adds what is new."""
    rows = database().run(
        """
        insert into leads (
            report_id, email, company, role, band, wants_call, wants_alerts,
            alert_cost, token, created_at
        )
        values (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        on conflict (report_id, email) do update set
            company = case when excluded.company = '' then leads.company
                else excluded.company end,
            role = case when excluded.role = '' then leads.role else excluded.role end,
            band = case when excluded.band = '' then leads.band else excluded.band end,
            wants_call = case when excluded.wants_call = 1 then 1
                else leads.wants_call end,
            wants_alerts = case when excluded.wants_alerts = 1 then 1
                else leads.wants_alerts end
        returning token, emailed_at is not null, company, role, band, created_at
        """,
        report_id,
        lead.email.lower(),
        lead.company,
        lead.role,
        lead.band,
        int(lead.call),
        int(lead.alerts),
        cost,
        secrets.token_urlsafe(16),
        _now(),
    )
    token, emailed, *details = rows[0]
    return SavedLead(token, bool(emailed), *details)


def mark_emailed(token: str) -> None:
    database().run("update leads set emailed_at = ? where token = ?", _now(), token)


def delete_lead(token: str) -> None:
    database().run("delete from leads where token = ?", token)


class Watcher(NamedTuple):
    """Someone who wants to hear when prices drop, with the report they saved."""

    email: str
    token: str
    cost: float  # the monthly cost we last told them about
    report_id: str
    data: str


def watchers() -> list[Watcher]:
    rows = database().run(
        """
        select leads.email, leads.token, leads.alert_cost, reports.id, reports.data
        from leads join reports on reports.id = leads.report_id
        where leads.wants_alerts = 1
        """
    )
    return [Watcher(*row) for row in rows]


def set_alert_cost(token: str, cost: float) -> None:
    database().run("update leads set alert_cost = ? where token = ?", cost, token)
