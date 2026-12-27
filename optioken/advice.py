"""Explains a plan in sentences a reader can check: what to change, why, and what we assume.

Every number here comes from the engine or the catalogue.
"""

from pydantic import BaseModel

from optioken.catalogue import PROVIDERS, Model
from optioken.engine import (
    EASY_SHARE,
    LEVERS,
    ROUTABLE,
    Plan,
    best_setup,
    cache_hits,
    repeated_tokens,
    text_growth,
)
from optioken.tiers import MAIN_TEST, REQUIREMENTS, TIER_NAMES, compare, place
from optioken.words import BAR_WORDS, TASK_WORDS, TEST_WORDS, less, money, price
from optioken.workload import Line


class Step(BaseModel):
    """One lever: what to do and what it saves, or why it saves nothing here."""

    lever: str
    saving: float
    title: str
    detail: str


class Option(BaseModel):
    """A model that meets the user's requirement."""

    name: str
    provider: str
    input: float
    output: float
    tier: str
    measured: bool
    cost: float
    trade_off: str
    url: str


def _prices(model: Model) -> str:
    return f"{price(model.input)} in and {price(model.output)} out"


def _scores(line: Line, old: Model, new: Model) -> tuple[str, str, str]:
    """The test used to compare two models, with both scores ready to print."""
    test, before, after = compare(line.task, old, new)
    name, style = TEST_WORDS[test]
    return name, style.format(before), style.format(after)


def _clears(model: Model, line: Line) -> bool:
    """Whether a model's published results meet the bar the user set."""
    return place(model, line.task).tier > REQUIREMENTS.index(line.requirement)


def reason(plan: Plan) -> str:
    line, old, new = plan.line, plan.current, plan.setup.model
    task, bar = TASK_WORDS[line.task], BAR_WORDS[line.requirement]
    if not plan.stages[0]:
        return "This workload costs nothing at the volume you entered."
    if plan.moved:
        saving = less(plan.stages[2], plan.stages[3])
        compared = "the same as" if saving == "0%" else f"{saving} less than"
        start = f"{new.name} costs {compared} {old.name} here"
        test, old_score, new_score = _scores(line, old, new)
        evidence = f"for {task}: {new_score} against {old_score} on {test}."
        _, before, after = compare(line.task, old, new)
        if after > before:
            return f"{start} and scores higher {evidence}"
        if _clears(old, line):
            return f"{start} and still clears your {bar} bar {evidence}"
        return (
            f"{start} and clears your {bar} bar for {task}, which {old.name} does not."
        )
    allowed = "" if plan.all_providers else " from the providers you allowed"
    if not plan.meets_requirement:
        return (
            f"{old.name} is below your {bar} bar for {task}, and no cheaper "
            f"model{allowed} clears it."
        )
    could_save = max(
        (best_setup(line, old)[0] - cost for cost, _ in plan.options), default=0
    )
    if could_save > 0:
        little = "5%" if round(could_save, 2) else "a cent a month"
        return (
            f"Another model would save less than {little}, so moving off {old.name} is "
            "not worth the work."
        )
    if not place(old, line.task).tier:
        return f"{old.name} already works for you, and no stronger model{allowed} costs less."
    return (
        f"{old.name} is already the cheapest model{allowed} that clears your {bar} bar "
        f"for {task}."
    )


def _steps_down(test: str, before: float, after: float) -> bool:
    """A drop you would notice: 20 points on an index, or a quarter of a pass rate."""
    if test in ("general", "facts"):
        return before - after > 20
    return after < 0.75 * before


def warnings(plan: Plan) -> list[str]:
    old, bar = plan.current, BAR_WORDS[plan.line.requirement]
    notes = []
    if plan.moved and _steps_down(*compare(plan.line.task, old, plan.setup.model)):
        notes.append(
            f"{plan.setup.model.name} is a clear step down for "
            f"{TASK_WORDS[plan.line.task]}."
        )
    if old.shutdown:
        notes.append(
            f"{old.provider} shuts {old.name} down on {old.shutdown}. "
            "You have to move by then, whatever it saves."
        )
    if not plan.meets_requirement:
        if plan.options:
            cost, setup = plan.options[0]
            more = cost - plan.stages[3]
            extra = f"about {money(more)} more a month" if more >= 0.01 else "the same"
            notes.append(
                f"To reach {bar} quality, move to {setup.model.name}. That costs {extra}."
            )
        else:
            notes.append(
                f"No model from the providers you allowed reaches {bar} quality at this "
                "prompt length."
            )
    return notes


def _batch_step(plan: Plan) -> tuple[str, str]:
    line, model = plan.line, plan.current
    offer = PROVIDERS[model.provider].delayed_name
    if plan.savings[0]:
        if not plan.setup.batch:
            return (
                "Send every request in real time",
                "With caching on, they cost less than the batch price.",
            )
        verb = "Run" if model.delayed_caching else "Send"
        way = f"in {offer}" if model.delayed_caching else f"through {offer}"
        return (
            f"{verb} the {line.delay:g}% that can wait {way}",
            f"{model.provider} charges half the list price for it.",
        )
    if not line.delay:
        return "Batch processing", "None of these requests can wait."
    if line.batch_on and plan.setup.batch:
        return "Batch processing", "You already use it. Your cost today includes it."
    if model.delayed >= model.realtime:
        return (
            "Batch processing",
            f"{model.provider} has no batch price for this model.",
        )
    if not plan.setup.batch:
        return (
            "Batch processing",
            "Caching in real time costs less here, and we never count both on one request.",
        )
    return "Batch processing", "Only pays off on the new model, so it is counted there."


def _caching_step(plan: Plan) -> tuple[str, str]:
    line, model = plan.line, plan.current
    shared, cache = repeated_tokens(line, model), model.cache
    if plan.savings[1]:
        if cache.automatic:
            return (
                "Cache only the text that repeats",
                f"{model.provider} stores whole prompts by default and charges 1.25x "
                "for it. Mark where the shared part ends, or switch cache writes off, "
                "and the rest is billed at the normal price.",
            )
        return (
            f"Turn on prompt caching for the {shared:,.0f} tokens that repeat",
            f"A cached token costs {price(cache.read)} per million instead of "
            f"{price(model.input)}.",
        )
    if not line.repeated:
        reason = "These prompts share no repeated text."
    elif line.caching_on:
        reason = "You already use it. Your cost today includes it."
    elif cache.read >= model.input:
        reason = f"{model.provider} does not cache prompts for this model."
    elif shared < cache.min_tokens:
        reason = (
            f"The repeated part is {shared:,.0f} tokens. "
            f"{model.name} caches from {cache.min_tokens:,}."
        )
    elif cache.automatic:
        reason = f"{model.provider} already does this. Your cost today includes it."
    else:
        reason = "Requests are so far apart that a cached prompt expires before reuse."
    return "Prompt caching", reason


def _switch_step(plan: Plan) -> tuple[str, str]:
    old, new = plan.current, plan.setup.model
    if not plan.moved:
        return "Model switch", reason(plan)
    detail = (
        f"{_prices(new)} per million tokens, instead of {_prices(old)}. Try it on your own "
        "examples first, because a published test has never seen them."
    )
    if not new.cache.automatic and repeated_tokens(plan.line, new) >= (
        new.cache.min_tokens
    ):
        detail += " Turn on prompt caching there too."
    return f"Move from {old.name} to {new.name}", detail


def _routing_step(plan: Plan) -> tuple[str, str]:
    task, share = TASK_WORDS[plan.line.task], f"{EASY_SHARE:.0%}"
    if plan.route:
        helper = plan.route.helper
        detail = (
            "RouteLLM kept 80% of the stronger model's advantage with about this share, "
            "even on its hardest test."
        )
        if not _clears(helper, plan.line):
            bar = BAR_WORDS[plan.line.requirement]
            detail += (
                f" On its own, {helper.name} misses your {bar} bar, so test which "
                "requests it can take."
            )
        return f"Send the easiest {share} to {helper.name}", detail
    if plan.extra_route:
        return (
            "Routing",
            f"Sending the easiest {share} to {plan.extra_route.helper.name} could save "
            f"another {money(plan.extra_saving)} a month. Not counted, because you did not "
            "allow a smaller model.",
        )
    if not plan.meets_requirement:
        return "Routing", "This workload is already below the quality you asked for."
    if plan.line.task not in ROUTABLE:
        return (
            "Routing",
            f"We found no published test of routing for {task}, so we claim nothing.",
        )
    return "Routing", "The recommended model is about as cheap as the small ones."


def steps(plan: Plan) -> list[Step]:
    """What to do about each lever, in the order the engine applies them."""
    words = (_batch_step, _caching_step, _switch_step, _routing_step)
    return [
        Step(lever=lever, saving=saving, title=title, detail=detail)
        for lever, saving, (title, detail) in zip(
            LEVERS, plan.savings, (step(plan) for step in words), strict=True
        )
    ]


def assumptions(plan: Plan) -> list[str]:
    line, new = plan.line, plan.setup.model
    if not plan.stages[0]:
        return []
    notes = []
    if repeated_tokens(line, new) >= new.cache.min_tokens:
        notes.append(
            "Requests arrive evenly through the month, so about "
            f"{cache_hits(line, plan.setup):.0%} find the repeated text still in the cache."
        )
    if plan.moved:
        note = (
            "Answers stay the same length on the new model, thinking tokens included."
        )
        longer = plan.longer_answers
        if 1.05 <= longer < 1000:
            times = f"{longer:.0f}" if longer >= 10 else f"{longer:.1f}"
            note += (
                f" The move still saves money if they get up to {times} times longer."
            )
        notes.append(note)
        if text_growth(line, new) > 1:
            notes.append(
                "Current Claude models count about 30% more tokens for the same text. "
                "The new cost includes that."
            )
        if not place(new, line.task).measured:
            notes.append(
                f"{new.name} has no published {TEST_WORDS[MAIN_TEST[line.task]][0]} "
                "score. Its tier for this task is our judgement."
            )
    if new.provider == "DeepSeek":
        notes.append(
            "DeepSeek is half price outside 35 peak hours a week. Traffic spread evenly "
            f"pays {new.realtime:.0%} of the peak price."
        )
    # A special price on either model changes the result, so both have to be explained.
    notes += dict.fromkeys(m.note for m in (plan.current, new) if m.note)
    return notes


def _trade_off(plan: Plan, model: Model) -> str:
    line, old = plan.line, plan.current
    if model == old:
        return "What you use today, so there is nothing to migrate."
    test, old_score, new_score = _scores(line, old, model)
    parts = [f"Scores {new_score} on {test}. {old.name} scores {old_score}."]
    if model.provider == old.provider:
        parts.append("Same provider, so you keep your account and SDK.")
    else:
        parts.append("New provider, so check its data terms and retest your prompts.")
    if model.context < old.context / 2:
        parts.append(f"Its context window is smaller: {model.context:,} tokens.")
    return " ".join(parts)


def options(plan: Plan) -> list[Option]:
    """Up to three models that meet the user's requirement, our choice first."""
    found = []
    for cost, setup in plan.options:
        model = setup.model
        placement = place(model, plan.line.task)
        option = Option(
            name=model.name,
            provider=model.provider,
            input=model.input,
            output=model.output,
            tier=TIER_NAMES[placement.tier],
            measured=placement.measured,
            cost=round(cost, 2),
            trade_off=_trade_off(plan, model),
            url=PROVIDERS[model.provider].pricing_url,
        )
        found.append(option)
    return found
