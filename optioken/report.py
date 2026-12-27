"""Adds up the plans for all workloads, and says in a line what the result means.

Every number here comes from the engine or the catalogue. A saved report is a snapshot,
so it keeps its own copy of the words and prices it was built from.
"""

from collections.abc import Mapping
from typing import Any, Literal

from pydantic import BaseModel

from optioken import advice
from optioken.catalogue import CHECKED
from optioken.engine import COMMITMENT, LEVERS, at_list_price, make_plan
from optioken.words import money
from optioken.workload import Line, Work


class Row(BaseModel):
    work: Line
    name: str
    new_name: str
    helper: str
    start: float
    cost: float
    save: float
    extra: float
    reason: str
    warnings: list[str]
    steps: list[advice.Step]
    options: list[advice.Option]
    assumptions: list[str]


class Report(BaseModel):
    work: Work
    rows: list[Row]
    start: float
    cost: float
    save: float
    percent: float
    levers: dict[str, float]
    extra: float  # routing the user did not allow, so it is not in any total
    commitment: float  # Meterline's 20% on what is left, also not in any total
    list_price: float  # what the calculator showed. Today's bill can differ from it
    checked: str


# Dollars a month. Above this we offer a call with Meterline, as the brief asks.
BIG_SAVING = 1000

Verdict = Literal["empty", "efficient", "small", "save"]


def verdict(report: Mapping[str, Any]) -> Verdict:
    """How to describe a result without making a small saving sound like a big one."""
    if not report["start"]:
        return "empty"
    if report["percent"] < 5 and report["save"] <= BIG_SAVING:
        return "efficient"
    return "small" if report["save"] < 50 else "save"


def headline(report: Mapping[str, Any]) -> tuple[str, str]:
    """A title and one line of text, used on the page and wherever its link is shared."""
    start, cost, save = (money(report[key]) for key in ("start", "cost", "save"))
    match verdict(report):
        case "empty":
            return (
                "This stack costs nothing yet",
                "At the volumes entered, there is nothing to pay and nothing to save.",
            )
        case "efficient":
            found = "nothing cheaper that meets the same quality bar"
            if report["save"]:
                found = f"only {save} a month to save"
            return (
                "This stack is already efficient",
                f"It costs {start} a month. We found {found}.",
            )
        case "small":
            return (
                "There is little to save here",
                f"This stack costs {start} a month. The changes below would take off "
                f"{save}.",
            )
        case "save":
            return (
                f"This stack could cost {save} less a month",
                f"The bill would go from {start} to {cost} a month. That saves "
                f"{money(report['save'] * 12)} a year.",
            )


def build_row(line: Line, providers: list[str]) -> Row:
    plan = make_plan(line, providers)
    return Row(
        work=line,
        name=plan.current.name,
        new_name=plan.setup.model.name,
        helper=plan.route.helper.name if plan.route else "",
        start=plan.stages[0],
        cost=plan.stages[-1],
        save=round(plan.stages[0] - plan.stages[-1], 2),
        extra=plan.extra_saving,
        reason=advice.reason(plan),
        warnings=advice.warnings(plan),
        steps=advice.steps(plan),
        options=advice.options(plan),
        assumptions=advice.assumptions(plan),
    )


def build_report(work: Work) -> Report:
    rows = [build_row(line, work.providers) for line in work.lines]
    start = round(sum(row.start for row in rows), 2)
    cost = round(sum(row.cost for row in rows), 2)
    return Report(
        work=work,
        rows=rows,
        start=start,
        cost=cost,
        save=round(start - cost, 2),
        percent=round(100 * (start - cost) / start, 1) if start else 0,
        levers={
            lever: round(sum(row.steps[i].saving for row in rows), 2)
            for i, lever in enumerate(LEVERS)
        },
        extra=round(sum(row.extra for row in rows), 2),
        commitment=round(cost * COMMITMENT, 2),
        list_price=round(sum(at_list_price(line) for line in work.lines), 2),
        checked=CHECKED,
    )
