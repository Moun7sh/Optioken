"""The documents: complete, as long as the brief asks, and in step with the code."""

import json
import re
from datetime import date, timedelta
from html import unescape
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from optioken.catalogue import CHECKED, MODELS, PROVIDERS, Model
from optioken.engine import make_plan
from optioken.intake import PROMPT, Answer
from optioken.store import database
from optioken.tiers import TASKS, place
from optioken.workload import EXAMPLE
from tests.conftest import POSTGRES
from tests.samples import SAMPLE

ROOT = Path(__file__).parent.parent


def read(name: str) -> str:
    return (ROOT / name).read_text("utf-8")


# Prices and tiers

PRICES = read("PRICING_SOURCES.md")
TIERS = read("MODEL_TIERS.md")

PRICE_LINE = re.compile(
    r"^- (?P<name>.+): input \$(?P<input>[\d.]+) / output \$(?P<output>[\d.]+) "
    r"per 1M tokens — (?P<url>https://\S+) — checked (?P<date>\S+)"
    r"(?:\n- Prompt caching: write \$(?P<write>[\d.]+) / read \$(?P<read>[\d.]+) "
    r"per 1M tokens — https://\S+ — checked (?P=date))?$",
    re.MULTILINE,
)
priced = {match["name"]: match for match in PRICE_LINE.finditer(PRICES)}


@pytest.mark.parametrize("model", MODELS.values(), ids=lambda model: model.id)
def test_the_price_in_the_engine_is_the_one_we_sourced(model: Model):
    source = priced[model.name]
    assert (float(source["input"]), float(source["output"])) == (
        model.input,
        model.output,
    )
    assert source["url"] == PROVIDERS[model.provider].pricing_url
    assert source["date"] == CHECKED
    if model.cache.read < model.input:
        assert float(source["read"]) == model.cache.read
        assert float(source["write"]) == model.cache.write
    else:
        assert source["read"] is None


def test_no_source_is_listed_for_a_model_we_do_not_use():
    assert set(priced) == {model.name for model in MODELS.values()}


@pytest.mark.parametrize("model", MODELS.values(), ids=lambda model: model.id)
def test_the_tier_table_matches_the_engine(model: Model):
    label = (
        model.name
        + {"current": "", "older": " (older)", "preview": " (preview)"}[model.status]
    )
    cells = [
        f"{placement.tier}{'' if placement.measured else '*'}"
        for placement in (place(model, task) for task in TASKS)
    ]
    assert f"| {label} | {' | '.join(cells)} |" in TIERS


@pytest.mark.parametrize("model", MODELS.values(), ids=lambda model: model.id)
def test_every_score_has_a_source(model: Model):
    row = re.search(
        rf"^\| \[{re.escape(model.name)}\]\((https://\S+)\) \| (.+) \|$",
        TIERS,
        re.MULTILINE,
    )
    assert row
    scores = model.scores
    percentages = [
        scores.instructions,
        scores.reading,
        scores.coding,
        scores.automation,
        scores.terminal,
    ]
    shown = [None if cell == "-" else cell for cell in row[2].split(" | ")]
    general, facts = shown.pop(0), shown.pop(2)
    assert float(general or 0) == scores.general
    assert (float(facts) if facts else None) == scores.facts
    assert shown == [None if score is None else f"{score:.1%}" for score in percentages]


# The other documents

LOG_FIELDS = ["Shipped today", "Learned", "Stuck on", "Tomorrow"]


@pytest.mark.parametrize(
    "name",
    [
        "ARCHITECTURE.md",
        "BUILD_LOG.md",
        "CUSTOMER_CONVERSATIONS.md",
        "DEVLOG.md",
        "ENVIRONMENT_SETUP.md",
        "GTM.md",
        "LANDING_COPY.md",
        "METRICS.md",
        "MODEL_TIERS.md",
        "PRICING_SOURCES.md",
        "PROMPTS.md",
        "README.md",
        "RETRO.md",
        "TESTS.md",
        "UNIT_ECONOMICS.md",
    ],
)
def test_every_required_document_exists_and_its_links_work(name: str):
    links = re.findall(r'(?:\]\(|src=")(?!https?:)([^)"#]+)', read(name))
    assert [link for link in links if not (ROOT / link).exists()] == []


def test_every_link_between_the_documents_works():
    def anchors(name: str) -> set[str]:
        """The names GitHub gives to the headings of a page."""
        titles = re.findall(r"^#+ (.+)$", read(name), re.MULTILINE)
        return {re.sub(r"[^\w\- ]", "", t.lower()).replace(" ", "-") for t in titles}

    broken = []
    for page in ROOT.glob("*.md"):
        for target in re.findall(r"\]\((?!https?:)([^)]+)\)", read(page.name)):
            name, _, anchor = target.partition("#")
            name = name or page.name
            if not (ROOT / name).exists() or (anchor and anchor not in anchors(name)):
                broken.append(f"{page.name}: {target}")
    assert broken == []


@pytest.mark.parametrize(
    ("name", "least", "most"),
    [("GTM.md", 300, 700), ("UNIT_ECONOMICS.md", 300, 700), ("METRICS.md", 200, 500)],
)
def test_a_document_is_as_long_as_the_brief_asks(name: str, least: int, most: int):
    assert least <= len(read(name).split()) <= most


def sections(name: str, heading: str) -> dict[int, str]:
    parts = re.split(rf"^## {heading}.*$", read(name), flags=re.MULTILINE)
    return dict(enumerate(parts[1:], start=1))


def wrong_lengths(parts: dict[int, str], least: int, most: int) -> dict[int, int]:
    """The number of words in each part that is too short or too long."""
    words = {number: len(text.split()) for number, text in parts.items()}
    return {number: n for number, n in words.items() if not least <= n <= most}


def test_the_retro_answers_five_questions_in_150_to_400_words():
    answers = sections("RETRO.md", r"\d\.")
    assert len(answers) == 5
    assert wrong_lengths(answers, 150, 400) == {}


def test_a_conversation_that_is_filled_in_has_150_to_300_words():
    forms = sections("CUSTOMER_CONVERSATIONS.md", "Conversation")
    assert len(forms) == 3
    held = {
        n: form for n, form in forms.items() if re.search(r"initials:\*\* *\w", form)
    }
    assert wrong_lengths(held, 150, 300) == {}


def test_the_build_log_has_one_entry_for_each_day():
    log = read("BUILD_LOG.md").split("\n## Assumptions")[0]
    days = re.split(r"^## ", log, flags=re.MULTILINE)[1:]
    assert len(days) >= 6  # the length of the assignment
    first = date.fromisoformat(days[0].split()[3])
    for number, day in enumerate(days):
        title, hours, *_ = day.splitlines()
        assert title == f"Day {number + 1} — {first + timedelta(days=number)}"
        assert hours.startswith("**Hours worked:** "), title
        day_off = re.search(r" 0(?![.\d])", hours)
        fields = re.findall(r"^\*\*(.+?):\*\* \S", day, re.MULTILINE)[1:]
        assert day_off or fields == LOG_FIELDS, title


def test_the_landing_copy_is_the_text_on_the_home_page(client: TestClient):
    copy = read("LANDING_COPY.md")
    page = unescape(re.sub(r"<[^>]+>", "", client.get("/").text))
    found = re.search(
        r"\*\*Headline:\*\* (.+)\n\n\*\*Subheadline:\*\* (.+)\n\n"
        r"\*\*Primary button:\*\* (.+)\n\n\*\*Secondary link:\*\* (.+)",
        copy,
    )
    assert found
    headline, subheadline, *actions = found.groups()
    assert len(headline.split()) <= 10
    assert len(subheadline.split()) <= 25
    questions = re.findall(r"^### (.+)\n\n(.+)", copy, re.MULTILINE)
    assert len(questions) == 5
    texts = [headline, subheadline, *actions, *(t for pair in questions for t in pair)]
    assert [text for text in texts if text not in page] == []


def test_the_prompt_page_shows_what_we_send():
    page = read("PROMPTS.md")
    assert PROMPT.strip() in page
    schema = page.split("```json\n")[1].split("\n```")[0]
    assert json.loads(schema) == Answer.model_json_schema()


def test_the_worked_example_is_what_the_engine_calculates():
    example = read("ARCHITECTURE.md").split("### An example to check by hand")[1]
    rows = re.findall(r"\| \$([\d,.]+) \| (?:\$([\d,.]+) )?\|$", example, re.MULTILINE)
    plan = make_plan(EXAMPLE.lines[0], list(PROVIDERS))
    assert [cost for cost, _ in rows] == [f"{cost:,.2f}" for cost in plan.stages]
    assert [saved for _, saved in rows[1:]] == [f"{s:,.2f}" for s in plan.savings]


def test_the_readme_and_the_setup_guide_explain_every_setting():
    used = set(re.findall(r'env\(\s*"([A-Z_]+)"', read("optioken/settings.py")))
    # Hosts set these themselves.
    used -= {"POSTGRES_URL", "VERCEL", "VERCEL_PROJECT_PRODUCTION_URL"}
    assert used == set(re.findall(r"^([A-Z_]+)=", read(".env.example"), re.MULTILINE))
    for page in ("README.md", "ENVIRONMENT_SETUP.md"):
        assert used <= set(re.findall(r"`([A-Z_]+)`", read(page))), page


def test_every_test_is_listed():
    here = [path.read_text("utf-8") for path in (ROOT / "tests").glob("test_*.py")]
    web = [path.read_text("utf-8") for path in (ROOT / "web/test").glob("*.test.ts")]
    tests = re.findall(r"^def (test_\w+)", "\n".join(here), re.MULTILINE)
    tests += re.findall(r'^test\("(.+?)"', "\n".join(web), re.MULTILINE)
    listed = re.findall(r"^- `(.+?)`", read("TESTS.md"), re.MULTILINE)
    assert sorted(listed) == sorted(tests)
    # The tables above the list name tests as well.
    assert set(re.findall(r"`(test_\w+)`", read("TESTS.md"))) <= set(tests)


@pytest.mark.skipif(not POSTGRES, reason="The queries are written for Postgres")
def test_the_queries_in_the_metrics_page_work(client: TestClient):
    big = {"lines": [SAMPLE | {"model": "gpt-6.3-astra", "requests": 1_000_000}]}
    first = client.post("/reports", json=big).json()["id"]
    client.post("/reports", json={"lines": [SAMPLE], "parent": first})
    client.post(f"/lead/{first}", json={"email": "ada@example.com", "call": True})
    weekly, leads, _ = re.sub(r"--.*", "", read("scripts/metrics.sql")).split(";")
    [(_, reports, large, shared)] = database().run(weekly)
    assert (reports, float(large), float(shared)) == (2, 0.5, 0.5)
    [(_, people, calls)] = database().run(leads)
    assert (people, calls) == (1, 1)
