"""PRICING_SOURCES.md and MODEL_TIERS.md must say what the engine does."""

import re
from pathlib import Path

import pytest

from tokenpilot.catalogue import CHECKED, MODELS, PROVIDERS, Model
from tokenpilot.tiers import TASKS, place

ROOT = Path(__file__).parent.parent
PRICES = (ROOT / "PRICING_SOURCES.md").read_text("utf-8")
TIERS = (ROOT / "MODEL_TIERS.md").read_text("utf-8")

PRICE_LINE = re.compile(
    r"^- (?P<name>.+): input \$(?P<input>[\d.]+) / output \$(?P<output>[\d.]+) "
    r"per 1M tokens -- (?P<url>https://\S+) -- checked (?P<date>\S+)"
    r"(?:\n- Prompt caching: write \$(?P<write>[\d.]+) / read \$(?P<read>[\d.]+) "
    r"per 1M tokens -- https://\S+ -- checked (?P=date))?$",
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
