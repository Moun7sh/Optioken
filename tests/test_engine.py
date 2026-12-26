"""The cost engine, checked against sums worked out by hand."""

import math
import random

import pytest

from optioken.catalogue import MODELS, PROVIDERS
from optioken.engine import (
    ROUTABLE,
    WORTH_IT,
    Setup,
    best_setup,
    hit_rate,
    make_plan,
    monthly_cost,
)
from optioken.tiers import REQUIREMENTS, TASKS, place
from tests.samples import line, plan

OPUS = MODELS["claude-opus-5-6"]
BUSY = 1_000_000  # enough requests for the highest cache hit rate, 95%


def saved(lever: str, **changes) -> float:
    levers = ("Batch processing", "Prompt caching", "Model switch", "Routing")
    return plan(**changes).savings[levers.index(lever)]


# Current cost


def test_current_cost_is_volume_times_list_price():
    assert plan().stages[0] == 14.00


def test_openai_bills_new_text_as_cache_writes_by_default():
    # 10,000 tokens at the $10 write price, although nothing repeats, plus 1,000 at $40.
    today = plan(model="gpt-6.3-astra", requests=100_000, input=10_000, output=1000)
    assert today.stages[0] == 14_000
    # Switching those writes off bills the prompt at the normal $8.
    assert today.stages[2] == 12_000


def test_long_prompts_move_the_whole_request_to_the_higher_price():
    short = plan(model="claude-haiku-5-5", input=100_000, output=0).stages[0]
    long = plan(model="claude-haiku-5-5", input=100_001, output=0).stages[0]
    assert short == 10.00  # 1,000 x 100,000 x $0.10
    assert long == 50.00  # the same tokens at $0.50


def test_deepseek_averages_peak_and_off_peak_hours():
    # 35 of 168 hours at $1.32, the rest at half of that.
    average = (35 * 1.32 + 133 * 0.66) / 168
    cost = plan(model="deepseek-v4-pro", requests=BUSY, output=0).stages[0]
    assert cost == pytest.approx(1000 * average, abs=0.01)


# Batch


def test_batch_halves_only_the_requests_that_can_wait():
    assert saved("Batch processing", delay=40) == pytest.approx(14 * 0.40 * 0.5)


def test_batch_already_in_use_is_part_of_the_current_cost():
    before = plan(delay=100, batch_on=True)
    assert before.stages[0] == 7.00
    assert before.savings[0] == 0


def test_batch_needs_a_batch_price():
    # Groq does not sell batch processing for its Qwen preview.
    assert saved("Batch processing", model="qwen/qwen3.8-27b", delay=100) == 0


# Caching


def test_caching_pays_the_read_price_on_hits_and_the_write_price_on_misses():
    cached = plan(requests=BUSY, input=10_000, output=0, repeated=80).stages[2]
    shared = 8000 * (0.95 * 0.20 + 0.05 * 5)
    assert cached == pytest.approx(shared + 2000 * 4)


def test_caching_needs_the_minimum_prefix():
    # Claude Opus 5.6 caches from 512 tokens.
    assert saved("Prompt caching", requests=BUSY, input=1022, repeated=50) == 0
    assert saved("Prompt caching", requests=BUSY, input=1024, repeated=50) > 0


def test_caching_needs_a_lower_price_for_cached_text():
    # Groq bills its Qwen preview at the full price, cached or not.
    assert saved("Prompt caching", model="qwen/qwen3.8-27b", repeated=100) == 0


def test_caching_saves_nothing_when_requests_are_too_far_apart():
    # The first version claimed a $1.95 saving on a $1.21 bill here.
    assert saved("Prompt caching", requests=12, input=20_000, repeated=100) == 0


def test_hit_rate_follows_the_gap_between_requests():
    one_every_five_minutes = 730 * 60 / 5
    assert hit_rate(0, 5) == 0
    assert hit_rate(one_every_five_minutes, 5) == pytest.approx(1 - math.exp(-1))
    assert hit_rate(10**9, 5) == 0.95


def test_automatic_caching_is_not_sold_as_a_saving():
    # Groq caches by itself and stores for free, so today's bill already includes it.
    groq = {"model": "openai/gpt-oss-120b", "requests": BUSY, "input": 4000}
    assert plan(**groq, repeated=80).stages[0] < plan(**groq).stages[0]
    assert saved("Prompt caching", **groq, repeated=80) == 0


def test_gemini_4_always_reprocesses_the_end_of_the_prompt():
    everything = line(
        model="gemini-4-carbon", requests=BUSY, input=10_000, output=0, repeated=100
    )
    cached = 7950 * (0.95 * 0.20 + 0.05 * 5) + 2050 * 4
    setup = Setup(MODELS["gemini-4-carbon"], batch=False, caching=True)
    assert monthly_cost(everything, setup) == pytest.approx(cached)


# No double counting


def test_one_request_never_gets_the_batch_and_the_cache_discount():
    half = line(requests=BUSY, input=10_000, repeated=80, delay=50)
    everything_live = line(requests=BUSY / 2, input=10_000, repeated=80)
    everything_batched = line(requests=BUSY / 2, input=10_000, delay=100)
    combined = monthly_cost(half, Setup(OPUS, batch=True, caching=True))
    assert combined == pytest.approx(
        monthly_cost(everything_live, Setup(OPUS, batch=False, caching=True))
        + monthly_cost(everything_batched, Setup(OPUS, batch=True, caching=False))
    )


def test_levers_overlap_instead_of_adding_up():
    # Each lever on its own would save this much on the same traffic.
    traffic = line(requests=BUSY, input=10_000, repeated=80, delay=100)
    today = monthly_cost(traffic, Setup(OPUS, batch=False, caching=False))
    batch = today - monthly_cost(traffic, Setup(OPUS, batch=True, caching=False))
    cache = today - monthly_cost(traffic, Setup(OPUS, batch=False, caching=True))
    both = today - best_setup(traffic, OPUS)[0]
    assert both == pytest.approx(max(batch, cache))
    assert both < batch + cache


def test_savings_add_up_for_any_workload():
    pick = random.Random(2026)
    for _ in range(1500):
        model = pick.choice(list(MODELS.values()))
        workload = line(
            model=model.id,
            requests=pick.choice([0, 3, 900, 40_000, 5_000_000]) * pick.random(),
            input=pick.random() ** 3 * (model.context - model.max_output),
            output=pick.random() ** 3 * model.max_output,
            task=pick.choice(TASKS),
            requirement=pick.choice(REQUIREMENTS),
            repeated=pick.choice([0, 50, 100, pick.random() * 100]),
            delay=pick.choice([0, 50, 100, pick.random() * 100]),
            caching_on=pick.random() < 0.3,
            batch_on=pick.random() < 0.3,
            routing_ok=pick.random() < 0.5,
        )
        result = make_plan(workload, list(PROVIDERS))
        assert all(saving >= 0 for saving in result.savings), workload
        total = result.stages[0] - result.stages[-1]
        assert sum(result.savings) == pytest.approx(total, abs=0.001), workload
        assert result.stages[-1] >= 0, workload


# Model switch


def test_recommendation_is_the_cheapest_model_that_meets_the_requirement():
    for task in TASKS:
        for requirement in REQUIREMENTS:
            result = plan(
                model="gpt-6.3-astra",
                requests=40_000,
                input=4000,
                task=task,
                requirement=requirement,
            )
            tier = REQUIREMENTS.index(requirement) + 1
            assert place(result.setup.model, task).tier >= tier
            cheapest = min(
                best_setup(result.line, model)[0]
                for model in MODELS.values()
                if model.status == "current" and place(model, task).tier >= tier
            )
            assert result.stages[3] <= cheapest / WORTH_IT + 0.01


def test_a_small_model_is_never_upgraded_and_called_a_saving():
    # The first version reported a saving of minus $819 for this kind of workload.
    result = plan(model="gpt-6-luna", requests=40_000)
    assert result.setup.model.id == "gpt-6-luna"
    assert not result.meets_requirement
    assert result.stages[-1] <= result.stages[0]
    assert all(place(setup.model, "Chat").tier == 3 for _, setup in result.options)


def test_older_and_preview_models_are_never_recommended():
    for model in MODELS.values():
        for requirement in REQUIREMENTS:
            result = plan(model=model.id, requests=40_000, requirement=requirement)
            assert not result.moved or result.setup.model.status == "current"


def test_a_near_tie_stays_with_the_current_provider():
    # GPT-6 Luna is a few cents cheaper, which does not justify a new provider.
    opus = {"model": "claude-opus-4-8", "requests": 40_000, "input": 2500}
    result = plan(**opus, requirement="Good enough", repeated=60, delay=40)
    assert result.setup.model.name == "Claude Haiku 5.5"


def test_a_near_tie_that_saves_too_little_gives_way_to_the_cheapest():
    small = {"model": "mistral-small-2603", "requests": 100_000, "input": 1500}
    result = plan(
        **small,
        output=200,
        repeated=40,
        task="RAG / Q&A",
        requirement="Cheapest that works",
    )
    # Claude Haiku 5.5 has the better score, but takes only 3% off. GPT-6 Luna costs
    # 100,000 x (1,500 x $0.10 + 200 x $0.50) / 1,000,000 and takes off 7%.
    assert result.setup.model.name == "GPT-6 Luna"
    assert result.stages[2:4] == [26.80, 25.00]


def test_a_move_must_save_at_least_a_cent():
    tiny = {"model": "gpt-4o", "requests": 10, "input": 200, "output": 20, "delay": 100}
    kept = plan(**tiny, requirement="Cheapest that works")
    assert not kept.moved
    # GPT-4o misses this bar, so better answers for the same money are worth a move.
    assert plan(**tiny, requirement="Good enough").moved


def test_moving_to_a_current_claude_model_counts_its_extra_tokens():
    haiku = MODELS["claude-haiku-5-5"]
    older = line(model="claude-sonnet-4-6", output=0)
    same = line(model="claude-opus-5-6", output=0)
    setup = Setup(haiku, batch=False, caching=False)
    assert monthly_cost(older, setup) == pytest.approx(1.3 * monthly_cost(same, setup))


def test_a_new_model_needs_room_for_long_prompts():
    # 80,000 tokens on average would leave GPT-OSS on Groq (131,072) no headroom.
    result = plan(
        model="openai/gpt-oss-120b",
        input=80_000,
        task="Extraction / classification",
        requirement="Good enough",
    )
    others = [
        setup.model for _, setup in result.options if setup.model != result.current
    ]
    assert all(model.context > 160_000 for model in others)


def test_only_allowed_providers_are_recommended():
    result = plan(["Mistral"], requests=40_000, requirement="Good enough")
    assert result.setup.model.provider == "Mistral"
    assert {setup.model.provider for _, setup in result.options} == {"Mistral"}


def test_options_leave_out_a_kept_model_that_we_could_not_recommend():
    luna = {"model": "gpt-6-luna", "requirement": "Good enough"}
    result = plan(["Anthropic"], **luna)
    assert not result.moved
    assert {setup.model.provider for _, setup in result.options} == {"Anthropic"}
    assert plan([], **luna).options == []
    # An older model, even though it is the cheapest one here.
    older = plan(["OpenAI"], model="gpt-5.6-luna", requests=10, task="Summary")
    assert all(setup.model.status == "current" for _, setup in older.options)


# Routing


def test_routing_sends_30_percent_to_the_small_model():
    traffic = {"requests": 100_000, "routing_ok": True}
    result = plan(["Anthropic"], **traffic)
    assert result.setup.model.name == "Claude Sonnet 5.6"
    assert result.route and result.route.helper.name == "Claude Haiku 5.5"
    sonnet = 70_000 * (1000 * 2 + 500 * 10) / 1e6
    haiku = 30_000 * (1000 * 0.10 + 500 * 0.50) / 1e6
    assert result.stages[-1] == pytest.approx(sonnet + haiku)


def test_routing_is_offered_but_not_counted_without_permission():
    result = plan(["Anthropic"], requests=100_000)
    assert result.savings[3] == 0
    assert result.route is None
    assert result.extra_route and result.extra_route.cost < result.stages[-1]


@pytest.mark.parametrize("task", TASKS)
def test_routing_is_only_claimed_where_it_was_tested(task):
    result = plan(requests=100_000, task=task, routing_ok=True)
    assert (result.route is not None) == (task in ROUTABLE)


# Edge cases


def test_nothing_to_pay_means_nothing_to_save():
    for empty in ({"requests": 0}, {"input": 0, "output": 0}):
        result = plan(**empty, routing_ok=True)
        assert result.stages == [0, 0, 0, 0, 0]
        assert not result.moved and result.route is None


def test_very_large_and_fractional_numbers():
    big = plan(requests=10**9, input=100_000, output=1000)
    assert big.stages[0] == 420_000_000  # 10^9 x (100,000 x $4 + 1,000 x $20)
    assert plan(requests=0.5, input=1000.5, output=0.25).stages[0] == 0
    assert plan(requests=1500.5).stages[0] == pytest.approx(21.01)
