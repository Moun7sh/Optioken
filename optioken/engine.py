"""The cost engine: plain arithmetic on published prices. No AI is involved.

Savings are measured as a sequence of price tags for the same traffic. We price the
workload as it runs today, then again after each change, and a change saves the
difference between two neighbouring price tags. A dollar can only disappear once, so
nothing is counted twice and the savings always add up to the total.

The order is easiest first: batch, caching, a different model, then routing. A reader who
stops after any step keeps exactly the savings shown up to that point.
"""

import math
from dataclasses import dataclass
from itertools import pairwise

from optioken.catalogue import MODELS, PROVIDERS, Model
from optioken.tiers import MAIN_TEST, REQUIREMENTS, Task, place
from optioken.workload import Line

LEVERS = ("Batch processing", "Prompt caching", "Model switch", "Routing")

MINUTES_PER_MONTH = 730 * 60
# Even busy workloads miss sometimes: entries expire and caches are spread over servers.
MAX_HIT_RATE = 0.95
# A change must save at least 5%. Our estimates are not precise enough to promise less.
WORTH_IT = 0.95
# Peaks are longer than averages, so a new model needs twice the average prompt length.
CONTEXT_HEADROOM = 2
# RouteLLM needed its strong model for up to 70% of requests to keep 80% of the quality
# gain (MMLU, the hardest of its three tests), which leaves 30% for a small model.
EASY_SHARE = 0.30
# RouteLLM did not test code or multi-step agents, so we claim no routing savings there.
ROUTABLE: set[Task] = {
    "Chat",
    "Extraction / classification",
    "Summary",
    "RAG / Q&A",
}
# Meterline's discount for committed capacity, as given in the brief: 20% off list price.
COMMITMENT = 0.20


def worth_it(cost: float, now: float) -> bool:
    """Whether a change saves enough to bother. In whole cents, because a reader sees those
    and because nobody should change anything to save less."""
    return round(cost, 2) < round(now, 2) * WORTH_IT


@dataclass(frozen=True)
class Setup:
    """One way to run a workload."""

    model: Model
    batch: bool  # requests that can wait are sent at the discounted rate
    caching: bool  # the repeated prefix is cached on purpose, and nothing else is


def hit_rate(requests: float, lifetime_minutes: float) -> float:
    """Chance that the previous request was recent enough to leave the prefix cached.

    Assumes requests arrive at random but evenly over the month (a Poisson process).
    """
    expected = requests / MINUTES_PER_MONTH * lifetime_minutes
    return min(MAX_HIT_RATE, 1 - math.exp(-expected))


def text_growth(line: Line, model: Model) -> float:
    """How many more tokens this text becomes on another model. We never assume fewer."""
    return max(1, model.text_tokens / MODELS[line.model].text_tokens)


def repeated_tokens(line: Line, model: Model) -> float:
    """Tokens at the start of every prompt that repeat, and that a cache could hold."""
    prompt = line.input * text_growth(line, model)
    return max(0, min(prompt * line.repeated / 100, prompt - model.cache.uncached_tail))


def cache_hits(line: Line, setup: Setup, share: float = 1) -> float:
    """How many of the requests that use the cache find the repeated text there."""
    requests = line.requests * share
    if setup.batch and not setup.model.delayed_caching:
        requests -= requests * (line.delay / 100)  # these get the batch discount
    return hit_rate(requests, setup.model.cache.lifetime_minutes)


def _prompt_cost(
    model: Model, prompt: float, repeated: float, hits: float, caching: bool
) -> float:
    """Price of one real-time prompt, in millionths of a dollar."""
    cache = model.cache
    plain = prompt * model.input
    prefix = repeated if repeated >= cache.min_tokens else 0
    shared = prefix * (hits * cache.read + (1 - hits) * cache.write)
    if caching:
        # A prefix that is reused too rarely costs more to store than it saves.
        return min(plain, shared + (prompt - prefix) * model.input)
    if not cache.automatic or prompt < cache.min_tokens:
        return plain
    # Left on its defaults, the provider also stores text that will never be reused.
    stored = max(0, prompt - prefix - cache.uncached_tail)
    rest = prompt - prefix - stored
    return shared + stored * cache.write + rest * model.input


def at_list_price(line: Line) -> float:
    """Dollars per month without any discount or surcharge, as the calculator shows it."""
    model = MODELS[line.model]
    return line.requests * (line.input * model.input + line.output * model.output) / 1e6


def monthly_cost(line: Line, setup: Setup, share: float = 1) -> float:
    """Dollars per month for a share of the workload's requests."""
    model = setup.model
    growth = text_growth(line, model)
    prompt, answer = line.input * growth, line.output * growth

    input_times = output_times = 1.0
    if model.long_prompt and prompt > model.long_prompt.above:
        input_times = model.long_prompt.input_times
        output_times = model.long_prompt.output_times

    requests = line.requests * share
    waiting = requests * (line.delay / 100) if setup.batch else 0
    live = requests - waiting
    repeated, hits = repeated_tokens(line, model), cache_hits(line, setup, share)
    written = answer * model.output * output_times
    live_prompt = _prompt_cost(model, prompt, repeated, hits, setup.caching)
    # Unless the price list combines them, a request gets one discount: batch or cache.
    waiting_prompt = live_prompt if model.delayed_caching else prompt * model.input

    live_cost = live * (live_prompt * input_times + written) * model.realtime
    waiting_cost = waiting * (waiting_prompt * input_times + written) * model.delayed
    return (live_cost + waiting_cost) / 1e6


def best_setup(line: Line, model: Model, share: float = 1) -> tuple[float, Setup]:
    """The cheapest way to run this workload on a model, with its cost."""
    setups = [Setup(model, batch, caching=True) for batch in (False, True)]
    return min(
        ((monthly_cost(line, setup, share), setup) for setup in setups),
        key=lambda priced: priced[0],
    )


def _fits(line: Line, model: Model) -> bool:
    growth = text_growth(line, model)
    longest = (line.input + line.output) * growth * CONTEXT_HEADROOM
    return longest <= model.context and line.output * growth <= model.max_output


def _candidates(
    line: Line, tier: int, providers: list[str]
) -> list[tuple[float, Setup]]:
    """Models we can recommend, cheapest first."""
    return sorted(
        (
            best_setup(line, model)
            for model in MODELS.values()
            if model.status == "current"
            and model.provider in providers
            and place(model, line.task).tier >= tier
            and _fits(line, model)
        ),
        key=lambda priced: priced[0],
    )


def _pick(line: Line, options: list[tuple[float, Setup]]) -> tuple[float, Setup]:
    """The cheapest model. Near ties go to the user's provider, then the better score."""
    near_ties = [o for o in options if o[0] * WORTH_IT <= options[0][0]]

    def rank(priced: tuple[float, Setup]) -> tuple[bool, float, float]:
        model = priced[1].model
        return (
            model.provider == MODELS[line.model].provider,
            getattr(model.scores, MAIN_TEST[line.task]) or 0,
            model.scores.general,
        )

    return max(near_ties, key=rank)


@dataclass(frozen=True)
class Route:
    """Easy requests go to a small model, the rest stay on the main one."""

    helper: Model
    cost: float


def _route(line: Line, main: Setup, providers: list[str]) -> Route | None:
    if line.task not in ROUTABLE:
        return None
    helpers = [
        setup.model
        for _, setup in _candidates(line, 1, providers)
        if setup.model != main.model
    ]
    if not helpers:
        return None
    main_cost = best_setup(line, main.model, 1 - EASY_SHARE)[0]
    helper = min(helpers, key=lambda model: best_setup(line, model, EASY_SHARE)[0])
    return Route(helper, main_cost + best_setup(line, helper, EASY_SHARE)[0])


@dataclass(frozen=True)
class Plan:
    """What we recommend for one workload."""

    line: Line
    setup: Setup
    stages: list[float]  # monthly cost today, then after each lever in LEVERS
    route: Route | None  # counted in the last stage
    extra_route: Route | None  # possible, but the user did not allow it, so not counted
    options: list[tuple[float, Setup]]  # up to three models that meet the requirement
    meets_requirement: bool  # False if we keep a model that is below the user's bar
    all_providers: bool  # False if the user ruled some providers out

    @property
    def current(self) -> Model:
        return MODELS[self.line.model]

    @property
    def moved(self) -> bool:
        return self.setup.model != self.current

    @property
    def savings(self) -> list[float]:
        """Dollars saved per month by each lever in LEVERS."""
        return [round(a - b, 2) for a, b in pairwise(self.stages)]

    @property
    def extra_saving(self) -> float:
        """Dollars a month that routing could save, if the user allowed it."""
        if not self.extra_route:
            return 0
        return round(self.stages[-1] - self.extra_route.cost, 2)

    @property
    def longer_answers(self) -> float:
        """How many times more output the new model may write before a move costs money."""
        stay_cost = best_setup(self.line, self.current)[0]
        silent = monthly_cost(self.line.model_copy(update={"output": 0}), self.setup)
        writing = monthly_cost(self.line, self.setup) - silent
        return (stay_cost - silent) / writing if writing else math.inf


def make_plan(line: Line, providers: list[str]) -> Plan:
    current = MODELS[line.model]
    tier = REQUIREMENTS.index(line.requirement) + 1
    # Whoever asks for "cheapest that works" has shown that their current model works.
    good_enough = tier == 1 or place(current, line.task).tier >= tier

    today = monthly_cost(line, Setup(current, line.batch_on, line.caching_on))
    stay_cost, stay = best_setup(line, current)
    options = _candidates(line, tier, providers)

    setup = stay
    # The near tie we prefer may save too little where the cheapest model saves enough.
    for cost, other in [_pick(line, options), options[0]] if options else []:
        # Better answers for less money are worth a move of any size.
        if worth_it(cost, stay_cost) or (cost < stay_cost and not good_enough):
            setup = other
            break
    moved = setup.model != current
    meets_requirement = good_enough or moved

    # Price every stage, letting only the changes we recommend lower the bill.
    stages = [today]
    for stage in (
        monthly_cost(line, Setup(current, setup.batch, line.caching_on)),
        monthly_cost(line, Setup(current, setup.batch, caching=True)),
        monthly_cost(line, setup),
    ):
        stages.append(min(stages[-1], stage))

    # A line that is already below the user's bar should not be routed even lower.
    route = _route(line, setup, providers) if meets_requirement else None
    if route and not worth_it(route.cost, stages[-1]):
        route = None
    stages.append(route.cost if route and line.routing_ok else stages[-1])

    # List the recommendation first, then the next cheapest models that meet the bar. A
    # model the user keeps is left out if we could not recommend it to anyone else.
    options.sort(key=lambda option: option[1].model != setup.model)
    return Plan(
        line=line,
        setup=setup,
        stages=[round(stage, 2) for stage in stages],
        route=route if line.routing_ok else None,
        extra_route=None if line.routing_ok else route,
        options=options[:3],
        meets_requirement=meets_requirement,
        all_providers=set(providers) == set(PROVIDERS),
    )
