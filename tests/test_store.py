"""Saving reports and leads. Runs on SQLite, and on Postgres in CI."""

from pathlib import Path

import psycopg
import pytest

from optioken.settings import settings
from optioken.store import (
    Database,
    Lead,
    StoreError,
    database,
    delete_lead,
    load_report,
    save_lead,
    save_report,
    watchers,
)
from tests.conftest import POSTGRES

pytestmark = pytest.mark.usefixtures("db")


def test_a_report_is_saved_and_found_again():
    report_id = save_report('{"save": 1}', "request")
    assert load_report(report_id) == '{"save": 1}'
    assert load_report("unknown") is None


def test_sending_the_same_request_twice_saves_one_report():
    first = save_report("data", "draft-1")
    assert save_report("data", "draft-1") == first
    assert save_report("data", "draft-2") != first
    assert save_report("other data", "draft-1") != first


def test_a_report_remembers_the_report_that_led_to_it():
    first = save_report("data", "one")
    save_report("data", "two", first)
    save_report("data", "three", "no such report")
    rows = database().run("select parent from reports order by parent")
    assert sorted(str(row[0]) for row in rows) == sorted([first, "None", "None"])


def test_a_lead_is_saved_once_per_report_and_only_gains_details():
    report_id = save_report("data", "request")
    first = Lead(email="ada@example.com", company="Acme", alerts=True)
    again = Lead(email="Ada@Example.com", role="CTO", call=True)
    saved = save_lead(report_id, first, 10)
    # What Meterline hears about includes what the first form said.
    assert save_lead(report_id, again, 10) == saved._replace(role="CTO")
    assert (saved.company, saved.emailed) == ("Acme", False)
    rows = database().run(
        "select email, company, role, wants_call, wants_alerts from leads"
    )
    assert [tuple(row) for row in rows] == [("ada@example.com", "Acme", "CTO", 1, 1)]


def test_a_deleted_lead_is_gone():
    report_id = save_report("data", "request")
    lead = Lead(email="ada@example.com", alerts=True)
    saved = save_lead(report_id, lead, 10)
    delete_lead("someone else's token")
    assert len(watchers()) == 1
    delete_lead(saved.token)
    assert database().run("select * from leads") == []


def test_a_lead_needs_a_saved_report():
    with pytest.raises(StoreError):
        save_lead("unknown", Lead(email="ada@example.com"), 10)


def test_a_refused_query_is_a_store_error():
    with pytest.raises(StoreError):
        database().run("select nothing from nowhere")


def test_an_unreachable_database_is_a_store_error(tmp_path: Path):
    for address in (str(tmp_path), "postgresql://127.0.0.1:1/none"):
        with pytest.raises(StoreError):
            Database(address)


@pytest.mark.skipif(not POSTGRES, reason="only Postgres has these locks")
def test_a_server_can_start_while_a_backup_reads_the_tables():
    address = f"{settings().database}%20-clock_timeout%3D1000"
    Database(address)
    with psycopg.connect(address) as backup:
        backup.execute("select count(*) from reports, leads, counters")
        Database(address)
        # Supabase would publish these tables if row level security were off.
        private = backup.execute(
            "select bool_and(relrowsecurity) from pg_class where oid in "
            "('reports'::regclass, 'leads'::regclass, 'counters'::regclass)"
        )
        assert private.fetchone() == (True,)
