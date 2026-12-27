"""Totals and explanations shown on the report page."""

import random
import re

import pytest

from optioken.catalogue import MODELS
from optioken.engine import LEVERS
from optioken.report import Report, build_report
from optioken.tiers import REQUIREMENTS, TIER_NAMES, place
from optioken.words import less
from optioken.workload import Work
from tests.samples import any_line, report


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


@pytest.mark.parametrize(
    ("requirement", "reason"),
    [
        (
            "Cheapest that works",
            "Another model would save less than a cent a month, so moving off GPT-4o "
            "is not worth the work.",
        ),
        (
            "Good enough",
            "Claude Haiku 5.5 costs the same as GPT-4o here and scores higher for "
            "document Q&A: 316 against 170 on the Progress Index.",
        ),
    ],
)
def test_a_workload_worth_less_than_a_cent_still_gets_a_report(requirement, reason):
    # The report page once divided by this cost after it was rounded to $0.00.
    tiny = {"model": "gpt-4o", "requests": 10, "input": 200, "output": 20, "delay": 100}
    [row] = report(tiny | {"task": "RAG / Q&A", "requirement": requirement}).rows
    assert (row.start, row.cost) == (0.01, 0)
    assert row.reason == reason


def test_moving_off_a_model_that_misses_the_bar_says_so():
    # GPT-5.4 mini has the higher index, but is wrong too often for document Q&A.
    long = {"model": "gpt-5.4-mini", "requests": 30_000, "input": 300_000}
    [row] = report(long | {"task": "RAG / Q&A", "requirement": "Good enough"}).rows
    assert row.reason.endswith(
        "clears your good-enough bar for document Q&A, which GPT-5.4 mini does not."
    )


def test_a_bill_that_is_not_zero_is_never_100_percent_less():
    assert less(100, 25) == "75%"
    assert less(1000, 1) == "99%"
    assert less(100, 0) == "100%"
    assert less(0, 0) == "0%"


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


def test_routing_says_when_the_helper_misses_the_bar_on_its_own():
    routed = {"requests": 100_000, "routing_ok": True}
    [row] = report(routed, providers=["Anthropic"]).rows
    assert "Claude Haiku 5.5 misses your frontier bar" in row.steps[3].detail


def test_a_price_that_is_about_to_change_is_explained():
    # Google's price doubles on 1 January 2027, and we already use the higher one.
    flash = {"model": "gemini-3.8-flash", "requests": 40_000}
    [row] = report(flash | {"requirement": "Good enough"}).rows
    assert row.name != row.new_name
    assert any("half price until 31 December 2026" in note for note in row.assumptions)


def test_a_model_that_is_being_shut_down_gets_a_warning():
    row = report({"model": "gpt-4.1", "requests": 40_000}).rows[0]
    assert "shuts GPT-4.1 down on 14 January 2027" in row.warnings[0]


def test_a_real_drop_in_quality_gets_a_warning():
    drop = {"model": "claude-sonnet-5-6", "task": "Code", "requirement": "Good enough"}
    row = report(drop | {"requests": 40_000}).rows[0]
    assert "clear step down for code" in row.warnings[0]


def test_every_new_model_comes_with_the_advice_to_try_it_first():
    # Luna beats GPT-4.1 on published tests, yet people report worse answers from it.
    line = {"model": "gpt-4.1", "requirement": "Good enough", "requests": 40_000}
    row = report(line).rows[0]
    assert row.new_name == "GPT-6 Luna"
    assert "Try it on your own examples first" in row.steps[2].detail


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


def test_any_workload_gets_an_honest_report():
    pick = random.Random(2027)
    for _ in range(500):
        work = any_line(pick)
        [row] = build_report(Work(lines=[work])).rows
        bar = REQUIREMENTS.index(work.requirement) + 1
        assert all(TIER_NAMES.index(option.tier) >= bar for option in row.options), work
        if row.name != row.new_name:
            # A move saves money, or leaves a model that misses the bar.
            old = place(MODELS[work.model], work.task).tier
            assert row.steps[2].saving > 0 or (bar > 1 and old < bar), work
        steps = [f"{step.title} {step.detail}" for step in row.steps]
        words = " ".join([row.reason, *row.warnings, *row.assumptions, *steps])
        assert not re.search(r"\bnan\b|\binf\b|\$-|\b0% less", words), work


def test_a_saved_report_reads_back_the_same():
    result = report({"requests": 40_000}, providers=["OpenAI", "Anthropic"])
    assert Report.model_validate_json(result.model_dump_json()) == result
