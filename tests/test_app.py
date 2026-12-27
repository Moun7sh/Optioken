"""The web server: pages, link previews, privacy, bad input and failures."""

import io
import json
import re
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient
from PIL import Image

import app as web
from optioken.catalogue import MODELS, PROVIDERS
from optioken.limits import PER_VISITOR
from optioken.store import database
from tests.conftest import FakeApi
from tests.samples import SAMPLE
from tests.test_intake import EMPTY
from tests.test_intake import answer as ai_answer

BROWSER = {"Accept": "text/html,application/xhtml+xml"}
GOOD = "Good enough"


def make(client: TestClient, *lines: dict[str, Any], **more: Any) -> str:
    body = {"lines": [SAMPLE | line for line in lines]} | more
    answer = client.post("/reports", json=body)
    assert answer.status_code == 200, answer.text
    return str(answer.json()["url"])


def meta(page: str) -> dict[str, str]:
    """The link-preview tags of a page."""
    tags = re.findall(r'<meta (?:name|property)="([^"]+)" content="([^"]*)">', page)
    return dict(tags)


def test_the_calculator_offers_every_model(client: TestClient):
    page = client.get("/").text
    for provider in PROVIDERS:
        assert f'label="{provider}"' in page
    for model in MODELS.values():
        assert f'value="{model.id}"' in page


def test_a_report_shows_models_volumes_and_savings(client: TestClient):
    # 40,000 x (1,000 x $2.50 + 500 x $10) / 1,000,000 is $300, and Luna costs $14.
    page = client.get(
        make(client, {"model": "gpt-4o", "requests": 40_000, "requirement": GOOD})
    ).text
    assert "GPT-4o" in page
    assert "GPT-6 Luna" in page
    assert "40,000 requests a month" in page
    assert "$300" in page
    assert "$286" in page  # saved each month
    assert "$3,432" in page  # saved each year
    assert "Saves $286 a month, $3,432 a year" in page  # for this workload


def test_a_bill_that_differs_from_the_list_price_is_explained(client: TestClient):
    # 400,000 x (3,000 x $2 + 400 x $8) / 1,000,000 is $3,680, as the calculator shows.
    # OpenAI caches what repeats by default, so today's bill is lower.
    line = {"model": "gpt-4.1", "requests": 400_000, "input": 3000, "output": 400}
    repeats = client.get(make(client, line | {"repeated": 60})).text
    assert "At plain list price, as in the calculator" in repeats
    assert "this stack costs $3,680 a month" in repeats
    assert "At plain list price" not in client.get(make(client, line)).text


def test_a_move_is_a_step_to_take_even_when_it_saves_nothing(client: TestClient):
    tiny = {"model": "gpt-4o", "requests": 10, "input": 200, "output": 20}
    page = client.get(make(client, tiny | {"delay": 100, "requirement": GOOD})).text
    steps = page.split("What to do")[1].split("</ol>")[0]
    assert "Move from GPT-4o to" in steps


def test_a_public_report_never_shows_who_made_it(
    client: TestClient, mail: list[dict[str, Any]]
):
    lead = {
        "email": "ada@example.com",
        "company": "Analytical Engines",
        "role": "Chief Countess",
        "band": "Over $50,000",
        "call": True,
        "alerts": True,
    }
    url = make(client, {"requests": 40_000})
    public = [url.replace("/r/", place) for place in ("/r/", "/embed/", "/image/")]
    before = [client.get(place).content for place in public]
    client.post(url.replace("/r/", "/lead/"), json=lead)
    after = [client.get(place).content for place in public]
    assert before == after
    for private in (b"ada@example.com", b"Analytical", b"Countess"):
        assert private not in after[0] + after[1]


def test_link_previews_carry_the_savings(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setenv("ORIGIN", "https://optioken.test/")
    url = make(client, {"model": "gpt-4o", "requests": 40_000, "requirement": GOOD})
    tags = meta(client.get(url).text)
    assert tags["og:title"] == "This stack could cost $286 less a month"
    assert tags["twitter:title"] == tags["og:title"]
    assert "$300 to $14.00" in tags["og:description"]
    assert tags["og:url"] == f"https://optioken.test{url}"
    assert tags["twitter:card"] == "summary_large_image"
    image = tags["og:image"]
    assert image == tags["twitter:image"]
    assert image == f"https://optioken.test{url.replace('/r/', '/image/')}"
    assert tags["robots"] == "noindex"  # shared by link, not found by search

    card = client.get(image.removeprefix("https://optioken.test"))
    assert card.headers["content-type"] == "image/png"
    size = (int(tags["og:image:width"]), int(tags["og:image:height"]))
    assert Image.open(io.BytesIO(card.content)).size == size == (1200, 630)


def test_only_the_short_version_may_appear_on_other_websites(
    client: TestClient, report_id: str
):
    short = client.get(f"/embed/{report_id}")
    policy = short.headers["Content-Security-Policy"]
    assert "frame-ancestors *" in policy
    assert "default-src 'none'" in policy  # so it runs no scripts at all
    assert not re.search(r"<script|<form|\sstyle=|\son\w+=", short.text)
    assert 'content="noindex"' in short.text
    for path in ("/", f"/r/{report_id}"):
        policy = client.get(path).headers["Content-Security-Policy"]
        assert "frame-ancestors 'none'" in policy
    assert client.get("/embed/unknown", headers=BROWSER).status_code == 404


def test_link_checkers_may_ask_without_a_body(client: TestClient, report_id: str):
    for path in ("/", "/image", f"/r/{report_id}", f"/image/{report_id}"):
        answer = client.head(path)
        assert (answer.status_code, answer.content) == (200, b"")


def test_the_example_needs_no_database(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setenv("DATABASE_URL", "postgresql://127.0.0.1:1/none")
    page = client.get("/r/example").text
    assert "Example report" in page
    assert 'id="lead"' not in page
    assert "noindex" not in page  # our own example may be found by search
    assert client.get("/image/example").status_code == 200


@pytest.mark.parametrize(
    ("line", "offer", "never"),
    [
        ({"requests": 200_000}, "Talk to Meterline", "already efficient"),
        (  # only 2% of the bill, but $3,750 a month
            {"model": "gpt-6-luna", "requirement": GOOD, "requests": 10**8}
            | {"input": 1500, "output": 3000},
            "Talk to Meterline",
            "already efficient",
        ),
        ({"requests": 40_000}, "Send this report", "Talk to Meterline"),
        ({"requests": 1000}, "Tell me when prices drop", "Talk to Meterline"),
        (
            {"model": "gpt-6-luna", "requirement": GOOD, "requests": 10**6},
            "already efficient",
            "Talk to Meterline",
        ),
    ],
)
def test_the_offer_fits_the_savings(
    line: dict[str, Any], offer: str, never: str, client: TestClient
):
    """Over $1,000 a month we offer Meterline. Under $50 we say so and offer alerts."""
    page = client.get(make(client, line)).text
    assert offer in page
    assert never not in page


def test_the_same_form_sent_twice_makes_one_report(client: TestClient):
    first = make(client, {}, draft="a1")
    assert make(client, {}, draft="a1") == first
    assert make(client, {}, draft="a2") != first


def test_a_report_knows_which_report_led_to_it(client: TestClient):
    first = make(client, {})
    second = make(client, {}, draft="b", parent=first.removeprefix("/r/"))
    rows = database().run("select id from reports where parent is not null")
    assert [f"/r/{row[0]}" for row in rows] == [second]


@pytest.mark.parametrize(
    ("change", "message"),
    [
        ({"model": "gpt-9"}, "Workload 2: Choose a model from the list."),
        (
            {"requests": -1},
            "Workload 2: requests should be greater than or equal to 0",
        ),
        ({"requests": "many"}, "Workload 2: requests should be a valid number"),
        (
            {"delay": 101},
            "Workload 2: delay should be less than or equal to 100",
        ),
        (
            {"output": 200_000},
            "Workload 2: Claude Opus 5.6 writes at most 128,000 tokens per answer.",
        ),
        ({"task": "Poetry"}, "Workload 2: task should be"),
        ({"price": 0}, "Workload 2: Extra inputs are not permitted"),
    ],
)
def test_bad_input_gets_a_helpful_sentence(
    change: dict[str, Any], message: str, client: TestClient
):
    body = {"lines": [SAMPLE, SAMPLE | change]}
    answer = client.post("/reports", json=body)
    assert answer.status_code == 422
    assert answer.json()["detail"].startswith(message)
    assert database().run("select * from reports") == []


@pytest.mark.parametrize(
    "body",
    [
        "{",
        "[]",
        '{"lines": []}',
        json.dumps({"lines": [SAMPLE] * 9}),
        json.dumps({"lines": [SAMPLE | {"requests": float("nan")}]}),
        json.dumps({"lines": [SAMPLE | {"input": float("inf")}]}),
        json.dumps({"lines": [SAMPLE], "providers": ["Acme"]}),
    ],
)
def test_broken_requests_are_refused(body: str, client: TestClient):
    headers = {"Content-Type": "application/json"}
    answer = client.post("/reports", content=body, headers=headers)
    assert answer.status_code == 422
    assert answer.json()["detail"]


def test_another_website_cannot_submit_our_forms(client: TestClient):
    """Browsers let any site send plain text across, but not JSON."""
    headers = {"Content-Type": "text/plain"}
    body = json.dumps({"lines": [SAMPLE]})
    answer = client.post("/reports", content=body, headers=headers)
    assert answer.status_code == 422
    assert database().run("select * from reports") == []


def test_long_requests_are_cut_off(client: TestClient):
    def pieces() -> Iterator[bytes]:
        """Sent bit by bit, so the server is not told the length beforehand."""
        yield from [b" " * 1000] * 20

    headers = {"Content-Type": "application/json"}
    for body in (b" " * 20_000, pieces()):
        answer = client.post("/parse", content=body, headers=headers)
        assert answer.status_code == 413


def test_too_many_reports_from_one_address_are_refused(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setitem(PER_VISITOR, "report", 2)
    make(client, {}, draft="1")
    make(client, {}, draft="2")
    answer = client.post("/reports", json={"lines": [SAMPLE]})
    assert answer.status_code == 429
    assert "Try again in" in answer.json()["detail"]
    assert int(answer.headers["Retry-After"]) > 0


def test_the_calculator_works_while_ai_is_off(client: TestClient, api: FakeApi):
    answer = client.post("/parse", json={"text": "40k chats a month on GPT-4o"})
    assert answer.status_code == 503
    assert "fill in the form" in answer.json()["detail"]
    assert client.get("/health").json() == {
        "status": "ok",
        "ai": False,
        "email": False,
    }
    make(client, {})


def test_the_home_page_says_when_ai_is_off(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
):
    page = client.get("/").text
    assert "The AI helper is switched off at the moment" in page
    assert '<button type="button" id="read" disabled>' in page
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    page = client.get("/").text
    assert "switched off" not in page
    assert '<button type="button" id="read">' in page


@pytest.mark.parametrize(
    "text", ["x" * 1801, "x", "", " " * 50, "\n\n\n\n\n\n", None, 5]
)
def test_a_useless_description_is_never_sent(
    text: Any, client: TestClient, api: FakeApi, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    assert client.post("/parse", json={"text": text}).status_code == 422
    assert api.prompts == []


def test_a_description_becomes_a_report_once_a_person_has_checked_it(
    client: TestClient, api: FakeApi, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    text = (
        "I run a customer support chatbot with around 10,000 requests every month. "
        "Most requests are short, and I need reasonably accurate answers."
    )
    api.openai = ai_answer(
        EMPTY
        | {
            "requests": {
                "quote": "around 10,000 requests every month",
                "value": 10000,
                "per": "month",
            },
            "input": {"quote": "Most requests are short", "value": 300},
            "task": {"quote": "a customer support chatbot", "value": "Chat"},
            "requirement": {
                "quote": "reasonably accurate answers",
                "value": "Good enough",
            },
        }
    )
    [draft] = client.post("/parse", json={"text": text}).json()["lines"]
    assert draft["values"] == {
        "model": None,  # the text does not name one, so we do not invent one
        "requests": 10_000,
        "input": 300,
        "output": 300,
        "task": "Chat",
        "requirement": "Good enough",
        "repeated": 0,
        "delay": 0,
    }
    assert draft["guesses"] == ["input", "output", "repeated", "delay"]
    # An unfinished draft cannot be calculated.
    assert client.post("/reports", json={"lines": [draft["values"]]}).status_code == 422
    checked = draft["values"] | {"model": "gpt-4o"}
    made = client.post("/reports", json={"lines": [checked]})
    assert made.status_code == 200
    # 10,000 requests x (300 tokens in x $2.50 + 300 out x $10) per million.
    assert "$37.50" in client.get(made.json()["url"]).text


def test_people_get_a_page_and_scripts_get_json(client: TestClient):
    # Postgres refuses a NUL character. That is no reason to call the database broken.
    for path in ("/nothing", "/r/unknown", "/image/unknown", "/r/%00", "/r/%FF"):
        page = client.get(path, headers=BROWSER)
        assert page.status_code == 404
        assert "We cannot find that page" in page.text
        assert client.get(path).json()["detail"]


def test_a_database_failure_is_explained(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setenv("DATABASE_URL", "postgresql://127.0.0.1:1/none")
    answer = client.post("/reports", json={"lines": [SAMPLE]})
    assert answer.status_code == 503
    assert "try again" in answer.json()["detail"]
    page = client.get("/r/abc", headers=BROWSER)
    assert page.status_code == 503
    assert "Our database is not answering" in page.text
    assert client.get("/health").status_code == 503
    assert client.get("/").status_code == 200


def test_an_unexpected_error_does_not_show_its_details(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
):
    def broken(*_: Any) -> None:
        raise RuntimeError("secret detail")

    monkeypatch.setattr(web, "build_report", broken)
    answer = client.post("/reports", json={"lines": [SAMPLE]})
    assert answer.status_code == 500
    assert "secret" not in answer.text
    assert "Content-Security-Policy" in answer.headers


def test_vercel_is_told_how_to_run_the_app():
    # With no framework named, Vercel can publish the repository as plain files
    # instead of running it, and still report success.
    config = json.loads(Path("vercel.json").read_text("utf-8"))
    assert config["framework"] == "fastapi"


def test_every_answer_has_security_headers(client: TestClient, report_id: str):
    for path in ("/", f"/r/{report_id}", "/nothing", "/health", "/static/app.css"):
        headers = client.get(path, headers=BROWSER).headers
        assert headers["X-Content-Type-Options"] == "nosniff"
        policy = headers["Content-Security-Policy"]
        assert "default-src 'none'" in policy
        assert "unsafe" not in policy


def test_pages_need_nothing_the_policy_forbids(client: TestClient, report_id: str):
    """Only the hashed theme script may be inline, and no style may be."""
    for path in ("/", f"/r/{report_id}", "/r/example"):
        page = client.get(path).text
        inline = re.findall(r"<script>", page)
        assert len(inline) == 1
        assert not re.search(r"\sstyle=|\son\w+=|<style", page)
        assert not re.search(r'(?:src|href)="(?:https?:)?//[^"]+\.(?:js|css)', page)
