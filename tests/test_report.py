"""Totals and explanations shown on the report page."""

import pytest

from tests.samples import report
from tokenpilot.engine import LEVERS
from tokenpilot.report import Report


def test_totals_cover_every_workload():
    one, two = {"requests": 40_000}, {"requests": 200_000, "delay": 100}
    both = report(one, two)
    assert both.start == pytest.approx(report(one).start + report(two).start)
    assert both.save == pytest.approx(report(one).save + report(two).save)
    assert both.percent == round(100 * both.save / both.start, 1)


def test_the_chart_adds_up_to_the_headline():
    result = report(
        {"requests": 40_000, "input": 6000, "repeated": 70, "routing_ok": True},
        {"requests": 200_000, "delay": 100, "requirement": "Good enough"},
        {"requests": 9000, "model": "gpt-6.3-astra", "task": "Code", "delay": 30},
    )
    assert list(result.levers) == list(LEVERS)
    assert sum(result.levers.values()) == pytest.approx(result.save, abs=0.01)
    assert result.start - result.save == pytest.approx(result.cost)


def test_a_commitment_takes_20_percent_off_what_is_left_and_stays_out_of_the_total():
    result = report({"requests": 40_000})
    assert result.commitment == pytest.approx(result.cost * 0.20, abs=0.01)
    assert result.save == pytest.approx(result.start - result.cost)


def test_an_empty_bill_has_no_percentage():
    result = report({"requests": 0})
    assert (result.start, result.save, result.percent) == (0, 0, 0)
    assert result.rows[0].reason == (
        "This workload costs nothing at the volume you entered."
    )


def test_the_reason_is_one_sentence_with_evidence():
    # Per request: 1,000 x $2.50 + 500 x $10 is $0.0075, and Luna costs $0.00035.
    row = report({"model": "gpt-4o", "requests": 40_000, "requirement": "Good enough"})
    assert row.rows[0].reason == (
        "GPT-6 Luna costs 95% less than GPT-4o here and scores higher for chat: "
        "306 against 170 on the Progress Index."
    )


def test_top_options_carry_price_tier_and_trade_off():
    allowed = ["OpenAI", "Anthropic"]
    options = report({"requests": 40_000}, providers=allowed).rows[0].options
    assert len(options) == 3
    assert options[0].name == "Claude Sonnet 5.6"
    assert (options[0].input, options[0].output) == (2, 10)
    assert {option.tier for option in options} == {"Frontier"}
    assert "Same provider" in options[0].trade_off
    assert "New provider" in options[1].trade_off


def test_every_lever_says_what_to_do_or_why_it_saves_nothing():
    steps = report({"requests": 40_000}).rows[0].steps
    assert [step.lever for step in steps] == list(LEVERS)
    assert steps[0].detail == "None of these requests can wait."
    assert steps[1].detail == "These prompts share no repeated text."
    assert steps[2].title == "Move from Claude Opus 5.6 to Gemini Helium"
    assert "Not counted" in steps[3].detail


def test_a_model_that_is_being_shut_down_gets_a_warning():
    row = report({"model": "gpt-4.1", "requests": 40_000}).rows[0]
    assert "shuts GPT-4.1 down on 14 January 2027" in row.warnings[0]


def test_a_real_drop_in_quality_gets_a_warning():
    drop = {"model": "claude-sonnet-5-6", "task": "Code", "requirement": "Good enough"}
    row = report(drop | {"requests": 40_000}).rows[0]
    assert "clear step down for code" in row.warnings[0]


def test_a_model_below_the_bar_shows_what_the_upgrade_costs():
    # Gemini Helium costs $210 for this traffic and GPT-6 Luna costs $14.
    row = report({"model": "gpt-6-luna", "requests": 40_000}).rows[0]
    assert row.save == 0
    assert row.warnings == [
        "To reach frontier quality, move to Gemini Helium. "
        "That costs about $196 more a month."
    ]
    # GPT-6.2 Sol has the same prices as GPT-6.1 Sol.
    line = {"model": "gpt-6.1-sol", "task": "Code", "requests": 40_000}
    row = report(line, providers=["OpenAI"]).rows[0]
    assert row.warnings == [
        "To reach frontier quality, move to GPT-6.2 Sol. That costs the same."
    ]


def test_a_saved_report_reads_back_the_same():
    result = report({"requests": 40_000}, providers=["OpenAI", "Anthropic"])
    assert Report.model_validate_json(result.model_dump_json()) == result
