"""Prices random workloads a second way, and compares every amount with the cost engine.

The engine mixes prices: a prompt costs so much if the cache has it, and so much if not.
This script counts the tokens of each kind first and multiplies them by their price at
the end. It shares the price list with the engine, but none of its arithmetic. If the two
ever disagree, at least one of them is wrong.

    python -m scripts.second_opinion
    python -m scripts.second_opinion 12000 7

The first line tries 2,000 workloads. The second tries 12,000, and the 7 picks different
random ones.
"""

import math
import random
import sys
from typing import NamedTuple

from pydantic import ValidationError

from optioken.catalogue import MODELS, PROVIDERS, Model
from optioken.engine import Setup, make_plan, monthly_cost
from optioken.tiers import REQUIREMENTS, TASKS
from optioken.workload import Line

# Written out again on purpose: a typing mistake in the engine should show up here.
MINUTES_IN_A_MONTH = 43_800
BEST_HIT_RATE = 0.95
EASY_REQUESTS = 0.30


class Tokens(NamedTuple):
    """One prompt, split by the price its tokens are billed at."""

    fresh: float
    read: float  # found in the cache
    written: float  # stored in the cache

    def price(self, model: Model) -> float:
        stored = self.read * model.cache.read + self.written * model.cache.write
        return self.fresh * model.input + stored


def count(line: Line, setup: Setup, prompt: float, hits: float) -> Tokens:
    cache = setup.model.cache
    prefix = min(prompt * line.repeated / 100, prompt - cache.uncached_tail)
    if prefix < cache.min_tokens:
        prefix = 0
    uncached = Tokens(prompt, 0, 0)
    if setup.caching:
        cached = Tokens(prompt - prefix, prefix * hits, prefix * (1 - hits))
        return min(uncached, cached, key=lambda tokens: tokens.price(setup.model))
    if not cache.automatic or prompt < cache.min_tokens:
        return uncached
    # Nobody chose what to cache, so the provider also stores the text after the prefix.
    rest = max(0, prompt - prefix - cache.uncached_tail)
    return Tokens(prompt - prefix - rest, prefix * hits, prefix * (1 - hits) + rest)


def second_opinion(line: Line, setup: Setup, share: float = 1) -> float:
    """Dollars per month for a share of the workload's requests."""
    model = setup.model
    growth = max(1, model.text_tokens / MODELS[line.model].text_tokens)
    prompt, answer = line.input * growth, line.output * growth

    requests = line.requests * share
    waiting = requests * line.delay / 100 if setup.batch else 0
    live = requests - waiting
    in_cache = requests if model.delayed_caching else live
    kept = in_cache / MINUTES_IN_A_MONTH * model.cache.lifetime_minutes
    hits = min(BEST_HIT_RATE, 1 - math.exp(-kept))

    now = count(line, setup, prompt, hits).price(model)
    later = now if model.delayed_caching else prompt * model.input
    writing = answer * model.output
    long = model.long_prompt
    if long and prompt > long.above:
        now, later = now * long.input_times, later * long.input_times
        writing *= long.output_times

    live_cost = live * (now + writing) * model.realtime
    return (live_cost + waiting * (later + writing) * model.delayed) / 1e6


def cheapest(line: Line, model: Model, share: float) -> float:
    setups = [Setup(model, batch, caching=True) for batch in (False, True)]
    return min(second_opinion(line, setup, share) for setup in setups)


def random_line() -> Line:
    """Anything the form accepts, from an empty workload to a huge one."""
    while True:
        try:
            return Line(
                model=random.choice(list(MODELS)),
                requests=random.choice([0, 1, 40, 900, 5_000, 30_000, 250_000, 4e7]),
                input=random.choice([0, 1, 30, 700, 1_500, 4_096, 12_000, 150_000]),
                output=random.choice([0, 1, 20, 300, 1_200, 9_000]),
                task=random.choice(TASKS),
                requirement=random.choice(REQUIREMENTS),
                repeated=random.choice([0, 10, 60, 95, 100]),
                delay=random.choice([0, 0, 30, 100]),
                routing_ok=True,
            )
        except ValidationError:
            continue  # longer than this model accepts


def amounts(line: Line) -> list[tuple[str, float, float]]:
    """Each amount with a name: first the engine's, then the second opinion."""
    found = []
    for model in (MODELS[line.model], random.choice(list(MODELS.values()))):
        for batch in (False, True):
            for caching in (False, True):
                setup = Setup(model, batch, caching)
                name = f"{model.name}, batch {batch}, caching {caching}"
                again = second_opinion(line, setup)
                found.append((name, monthly_cost(line, setup), again))
    plan = make_plan(line, list(PROVIDERS))
    if plan.route:
        hard = cheapest(line, plan.setup.model, 1 - EASY_REQUESTS)
        easy = cheapest(line, plan.route.helper, EASY_REQUESTS)
        found.append(("Routing", plan.route.cost, hard + easy))
    return found


def main(workloads: int, seed: int) -> int:
    random.seed(seed)
    compared = different = 0
    for _ in range(workloads):
        line = random_line()
        for name, engine, again in amounts(line):
            compared += 1
            if not math.isclose(engine, again, rel_tol=1e-9, abs_tol=1e-9):
                different += 1
                print(f"DIFFERENT  {name}: engine {engine}, second opinion {again}")
                print("          ", line)
    print(f"{workloads:,} workloads, {compared:,} amounts, {different:,} different")
    return 1 if different else 0


if __name__ == "__main__":
    how_many = int(sys.argv[1]) if len(sys.argv) > 1 else 2_000
    first = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    sys.exit(main(how_many, first))
