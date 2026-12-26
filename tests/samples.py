"""Small helpers shared by the tests."""

import random
from typing import Any

from optioken.catalogue import MODELS, PROVIDERS
from optioken.engine import Plan, make_plan
from optioken.report import Report, build_report
from optioken.tiers import REQUIREMENTS, TASKS
from optioken.workload import Line, Work

# 1,000 requests of 1,000 tokens in and 500 out on Claude Opus 5.6 ($4 in, $20 out):
# 1,000 x (1,000 x $4 + 500 x $20) / 1,000,000 = $14.00 a month.
SAMPLE: dict[str, Any] = {
    "model": "claude-opus-5-6",
    "requests": 1000,
    "input": 1000,
    "output": 500,
    "task": "Chat",
    "requirement": "Must stay frontier",
    "repeated": 0,
    "delay": 0,
}


def line(**changes: Any) -> Line:
    return Line(**(SAMPLE | changes))


def any_line(pick: random.Random) -> Line:
    """A random workload that its model accepts, from no traffic at all to millions."""
    model = pick.choice(list(MODELS.values()))
    return line(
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


def plan(providers: list[str] | None = None, /, **changes: Any) -> Plan:
    return make_plan(
        line(**changes), list(PROVIDERS) if providers is None else providers
    )


def report(*lines: dict[str, Any], **work: Any) -> Report:
    return build_report(Work(lines=[line(**changes) for changes in lines], **work))
