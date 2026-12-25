"""Small helpers shared by the tests."""

from typing import Any

from tokenpilot.catalogue import PROVIDERS
from tokenpilot.engine import Plan, make_plan
from tokenpilot.report import Report, build_report
from tokenpilot.workload import Line, Work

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


def plan(providers: list[str] | None = None, /, **changes: Any) -> Plan:
    return make_plan(
        line(**changes), list(PROVIDERS) if providers is None else providers
    )


def report(*lines: dict[str, Any], **work: Any) -> Report:
    return build_report(Work(lines=[line(**changes) for changes in lines], **work))
