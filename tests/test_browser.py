"""The whole journey in a real browser. Needs Google Chrome."""

import threading
import time
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import httpx2
import pytest
import uvicorn
from playwright.sync_api import Browser, Page, expect, sync_playwright

from app import app
from tests.conftest import FakeApi
from tests.samples import SAMPLE
from tests.test_intake import BRIEF, CHATS, EMPTY, TICKETS, answer


@pytest.fixture(scope="module")
def browser() -> Iterator[Browser]:
    with sync_playwright() as playwright:
        chrome = playwright.chromium.launch(channel="chrome")
        yield chrome
        chrome.close()


@pytest.fixture
def address(db: None) -> Iterator[str]:
    """The app on a free port, with this test's database and fake internet."""
    # On Windows, Python never notices that a connection which the browser reset is gone.
    # Without a time limit, the server would wait for it forever.
    config = uvicorn.Config(
        app, port=0, log_level="warning", timeout_graceful_shutdown=1
    )
    server = uvicorn.Server(config)
    thread = threading.Thread(target=server.run)
    thread.start()
    while not server.started:
        time.sleep(0.01)
    port = server.servers[0].sockets[0].getsockname()[1]
    yield f"http://127.0.0.1:{port}"
    server.should_exit = True
    thread.join()


@pytest.fixture
def page(browser: Browser, address: str) -> Iterator[Page]:
    """A new visitor. The test fails if a script does."""
    context = browser.new_context(base_url=address)
    context.set_default_timeout(5000)
    tab = context.new_page()
    failures: list[str] = []
    tab.on("pageerror", lambda error: failures.append(str(error)))
    tab.on(
        "console",
        lambda message: (
            failures.append(message.text)
            if message.type == "error" and "Failed to load" not in message.text
            else None
        ),
    )
    yield tab
    context.close()
    assert failures == []


def fill(page: Page, number: int = 1, **values: Any) -> None:
    """Fill in a workload the way a person would."""
    card = page.get_by_role("group", name=f"Workload {number}")
    for name, value in values.items():
        field = card.locator(f"[name={name}]")
        if name in ("model", "task", "requirement"):
            field.select_option(value)
        else:
            field.fill(str(value))


def test_from_the_form_to_a_report_someone_else_opens(page: Page, browser: Browser):
    page.goto("/")
    expect(page.get_by_text("example", exact=True)).to_have_count(8)
    fill(page, model="gpt-4o", requests=40_000, input=1000, output=500, repeated=0)
    fill(page, task="Chat", requirement="Good enough", delay=0)
    expect(page.get_by_text("example", exact=True)).to_have_count(0)
    expect(page.locator("#spend")).to_have_text("$300")

    page.reload()  # the draft is still there
    expect(page.locator("[name=requests]")).to_have_value("40000")
    expect(page.locator("#spend")).to_have_text("$300")

    page.get_by_role("button", name="Add a workload").click()
    fill(page, 2, model="claude-opus-5-6", requests=100, input=1000, output=500)
    page.get_by_role("button", name="Calculate savings").click()
    page.wait_for_url("**/r/*")
    expect(page.get_by_role("heading", level=1)).to_contain_text("less a month")
    expect(page.get_by_role("heading", name="Share this report")).to_be_visible()

    # Someone else, with nothing stored in their browser.
    context = browser.new_context()
    visitor = context.new_page()
    visitor.goto(page.url)
    expect(visitor.get_by_role("heading", name="GPT-4o to GPT-6 Luna")).to_be_visible()
    expect(visitor.get_by_role("heading", name="Share this report")).to_be_hidden()
    visitor.get_by_role("link", name="Check my stack").click()
    visitor.wait_for_url(f"**/?from={page.url.split('/')[-1]}")
    expect(visitor.get_by_role("button", name="Calculate savings")).to_be_visible()
    context.close()


def test_going_back_and_calculating_again_makes_the_same_report(page: Page):
    page.goto("/")
    page.get_by_role("button", name="Calculate savings").click()
    page.wait_for_url("**/r/*")
    first = page.url
    page.goto("/")
    page.get_by_role("button", name="Calculate savings").click()
    page.wait_for_url("**/r/*")
    assert page.url == first


def test_a_report_can_be_shown_in_a_blog_post(
    page: Page, address: str, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setenv("ORIGIN", address)
    page.goto("/")
    page.get_by_role("button", name="Calculate savings").click()
    page.wait_for_url("**/r/*")
    report = page.url
    title = page.get_by_role("heading", level=1).inner_text()
    page.get_by_text("Show it in a blog post").click()
    code = page.get_by_label("Code for a blog post").input_value()

    # A blog on another website, with nothing from us but this code. Chrome asks before
    # such a page may load anything from this computer, where the app runs in this test.
    page.context.grant_permissions(["local-network-access"])
    blog = f"{address.replace('127.0.0.1', 'localhost')}/post"
    post = f"<p>What we found in our AI bill:</p>{code}"
    page.route(blog, lambda route: route.fulfill(body=post, content_type="text/html"))
    page.goto(blog)
    widget = page.frame_locator("iframe")
    expect(widget.get_by_role("heading")).to_have_text(title)
    with page.expect_popup() as opened:
        widget.get_by_role("link", name="See every step").click()
    expect(opened.value).to_have_url(report)


def test_leaving_an_email_address(page: Page, mail: list[dict[str, Any]]):
    page.goto("/")
    page.get_by_role("button", name="Calculate savings").click()
    page.wait_for_url("**/r/*")
    page.get_by_label("Email").fill("ada@example.com")
    page.locator("#lead button").click()
    expect(page.locator("#lead-result")).to_contain_text("on its way to your inbox")
    assert page.url.split("/r/")[1] in mail[-1]["json"]["html"]


def test_an_ai_draft_waits_for_the_user(
    page: Page, api: FakeApi, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    unnamed = EMPTY | {"task": {"quote": "a support bot", "value": "Chat"}}
    api.openai = answer(CHATS, TICKETS, unnamed)
    page.goto("/")
    page.get_by_role("button", name="Use an example").click()
    expect(page.locator("#words")).to_have_value(BRIEF)
    page.get_by_role("button", name="Fill in the form").click()

    expect(page.get_by_text("Check what we filled in")).to_be_visible()
    expect(page.locator("#findings")).to_contain_text("AI read this from your text")
    chats = page.get_by_role("group", name="Workload 1")
    expect(chats.locator("[name=requests]")).to_have_value("40000")
    expect(chats.locator(".mark", has_text="our guess")).to_have_count(6)
    expect(chats.get_by_text("From “about 40k chats a month”")).to_be_visible()
    # No costs, and no report, until someone has checked the values.
    expect(page.locator("#spend")).to_have_text("–")
    expect(page.get_by_role("button", name="Calculate savings")).to_be_disabled()
    page.reload()
    expect(page.locator("#spend")).to_have_text("–")

    # The third workload has no model or volume, so it cannot be confirmed yet.
    confirm = page.get_by_role("button", name="These values are right")
    confirm.click()
    expect(confirm).to_be_visible()
    fill(page, 3, model="gpt-4o", requests=100)
    confirm.click()
    expect(page.locator(".mark", has_text="our guess")).to_have_count(0)
    expect(page.locator("#spend")).not_to_have_text("–")
    page.get_by_role("button", name="Calculate savings").click()
    page.wait_for_url("**/r/*")


def test_without_ai_the_page_says_so_and_the_form_still_works(page: Page):
    page.goto("/")
    expect(page.get_by_text("The AI helper is switched off")).to_be_visible()
    expect(page.locator("#words")).to_be_disabled()
    expect(page.get_by_role("button", name="Fill in the form")).to_be_disabled()
    fill(page, requests=777)
    page.get_by_role("button", name="Calculate savings").click()
    page.wait_for_url("**/r/*")


def test_when_ai_fails_nothing_is_lost_and_people_can_try_again(
    page: Page, api: FakeApi, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    api.openai = httpx2.Response(500)
    page.goto("/")
    fill(page, requests=777)
    page.locator("#words").fill(BRIEF)
    page.get_by_role("button", name="Fill in the form").click()
    page.get_by_role("button", name="Replace").click()
    expect(page.locator("#read-problem")).to_contain_text(
        "Please try again, or fill in the form below"
    )
    expect(page.locator("#words")).to_have_value(BRIEF)
    expect(page.locator("[name=requests]")).to_have_value("777")

    api.openai = answer(CHATS)
    page.get_by_role("button", name="Fill in the form").click()
    page.get_by_role("button", name="Replace").click()
    expect(page.locator("[name=requests]")).to_have_value("40000")
    expect(page.locator("#read-problem")).to_be_hidden()


def choose_file(page: Page, text: str) -> None:
    with page.expect_file_chooser() as chooser:
        page.get_by_role("button", name="Choose a CSV file").click()
    chooser.value.set_files(
        {"name": "usage.csv", "mimeType": "text/csv", "buffer": text.encode()}
    )


def test_a_usage_export_fills_in_the_form_and_stays_in_the_browser(page: Page):
    page.goto("/")
    sent: list[str] = []
    page.on("request", lambda request: sent.append(request.url))
    choose_file(page, "Date,Amount\n1 May,12\n")
    expect(page.locator("#usage-problem")).to_contain_text("We do not know this file")

    row = "gpt-4o-2024-08-06,20000000,1000000,10000000,20000"
    choose_file(
        page,
        "start_time_iso,model,input_tokens,input_cached_tokens,output_tokens,"
        f"num_model_requests\n2026-11-01T00:00:00Z,{row}\n2026-11-30T00:00:00Z,{row}\n",
    )
    expect(page.locator("#usage-problem")).to_be_hidden()
    expect(page.locator("#findings")).to_contain_text("30 November 2026")
    expect(page.locator("[name=requests]")).to_have_value("40000")
    expect(page.locator("[name=input]")).to_have_value("1000")
    expect(page.locator(".mark", has_text="at least")).to_be_visible()
    expect(page.locator("#spend")).to_have_text("–")
    page.get_by_role("button", name="These values are right").click()
    expect(page.locator("#spend")).to_have_text("$300")
    # The page may still load its icon, but the file goes nowhere.
    assert [url for url in sent if not url.endswith("/static/icon.svg")] == []


def test_a_claude_export_waits_for_the_number_of_requests(page: Page):
    page.goto("/")
    choose_file(
        page,
        "usage_date_utc,model_version,usage_type,usage_input_tokens_no_cache,"
        "usage_input_tokens_cache_read,usage_output_tokens\n"
        "2026-11-01 00:00,claude-haiku-4-5-20251001,batch,1000000,3000000,200000\n"
        "2026-11-30 00:00,claude-haiku-4-5-20251001,batch,1000000,3000000,200000\n",
    )
    confirm = page.get_by_role("button", name="These values are right")
    confirm.click()
    expect(confirm).to_be_visible()  # the file does not say how many requests
    fill(page, requests=2000)
    expect(page.locator("[name=input]")).to_have_value("4000")
    expect(page.locator("[name=output]")).to_have_value("200")
    confirm.click()
    page.get_by_role("button", name="Calculate savings").click()
    page.wait_for_url("**/r/*")
    expect(page.locator("main")).to_contain_text("You already use it")


def test_impossible_values_never_reach_the_server(page: Page):
    page.goto("/")
    fill(page, requests=-5)
    page.get_by_role("button", name="Calculate savings").click()
    expect(page.locator("[name=requests]")).to_be_focused()
    expect(page.locator("#spend")).to_have_text("–")
    # One that only the server can know about: this model writes 64,000 at most.
    fill(page, requests=5, output=1_000_000)
    page.get_by_role("button", name="Calculate savings").click()
    expect(page.locator("#form-problem")).to_contain_text("Workload 1: Claude Sonnet")


def test_scenarios_can_be_saved_compared_and_restored(page: Page):
    page.goto("/")
    fill(page, model="gpt-4o", requests=40_000, input=1000, output=500)
    page.get_by_role("button", name="Scenarios").click()
    page.get_by_label("Name").fill("Before")
    page.get_by_role("button", name="Save", exact=True).click()
    page.get_by_role("button", name="Close").click()
    fill(page, requests=80_000)
    page.get_by_role("button", name="Scenarios").click()
    expect(page.locator("#scenarios")).to_contain_text("$300 less than now")
    page.get_by_role("button", name="Restore Before").click()
    page.get_by_role("button", name="Replace").click()
    expect(page.locator("[name=requests]")).to_have_value("40000")
    page.get_by_role("button", name="Scenarios").click()
    page.get_by_role("button", name="Delete Before").click()
    page.get_by_role("button", name="Delete", exact=True).click()
    expect(page.locator("#scenarios li")).to_have_count(0)


def test_a_model_can_be_picked_from_the_catalogue(page: Page):
    page.goto("/")
    page.get_by_role("button", name="Browse models").click()
    page.get_by_label("Search").fill("nonsense")
    expect(page.locator("#count")).to_contain_text("No model matches")
    page.get_by_label("Search").fill("haiku")
    expect(page.locator("#count")).to_have_text("2 models")
    page.get_by_role("button", name="Use Claude Haiku 5.5").click()
    expect(page.locator("[name=model]")).to_have_value("claude-haiku-5-5")


def test_a_visitor_can_start_from_someone_elses_stack(page: Page):
    page.goto("/r/example")
    page.get_by_role("button", name="Start from this one").click()
    page.wait_for_url("**/?from=example#form")
    expect(page.locator(".workload")).to_have_count(3)
    expect(page.locator("#spend")).to_have_text("$5,478")


def test_a_report_can_be_downloaded(page: Page, tmp_path: Path):
    page.goto("/r/example")
    with page.expect_download() as download:
        page.get_by_role("button", name="Download CSV").click()
    download.value.save_as(tmp_path / "report.csv")
    lines = (tmp_path / "report.csv").read_text("utf-8").splitlines()
    assert len(lines) == 4
    assert '"Claude Sonnet 4.6"' in lines[1]


def test_a_printed_report_leaves_out_the_forms(page: Page):
    page.goto("/")
    page.get_by_role("button", name="Calculate savings").click()
    page.wait_for_url("**/r/*")
    page.get_by_label("Email").fill("ada@example.com")
    page.emulate_media(media="print")
    expect(page.locator("#lead")).to_be_hidden()
    expect(page.get_by_role("button", name="Copy link")).to_have_count(0)
    expect(page.get_by_text("Where the savings come from")).to_be_visible()


def test_dark_mode_is_remembered(page: Page):
    page.goto("/")
    page.get_by_role("button", name="Dark mode").click()
    page.goto("/r/example")
    expect(page.locator("html")).to_have_class("dark")
    expect(page.get_by_role("button", name="Dark mode")).to_have_attribute(
        "aria-pressed", "true"
    )


# Text can be wider than on our screens: fonts differ between devices, and some people
# space their letters out. WCAG 1.4.12 says pages must cope with this much.
WIDE_TEXT = """* {
    font-family: Verdana, "DejaVu Sans" !important;
    letter-spacing: 0.12em !important;
    word-spacing: 0.16em !important;
}"""


@pytest.mark.parametrize("width", [320, 768, 1280])
def test_no_page_scrolls_sideways(width: int, page: Page):
    page.set_viewport_size({"width": width, "height": 800})
    huge = SAMPLE | {"requests": 10**9, "input": 500_000, "delay": 50}
    body = {"lines": [huge | {"requirement": "Good enough"}] * 8}
    url = page.request.post("/reports", data=body).json()["url"]
    for path in ("/", "/r/example", url):
        page.goto(path)
        wide = page.evaluate("document.documentElement.scrollWidth")
        assert wide <= width, path
        page.evaluate("rule => { document.styleSheets[0].insertRule(rule) }", WIDE_TEXT)
        wide = page.evaluate("document.documentElement.scrollWidth")
        assert wide <= width, f"{path} with wide text"
