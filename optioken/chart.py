"""The savings chart: from today's bill, down one lever at a time, to the new one."""

from collections.abc import Mapping
from typing import Any, Literal, NamedTuple

Kind = Literal["total", "saving", "extra"]


class Bar(NamedTuple):
    """One row of the chart. Positions are percentages of today's bill."""

    label: str
    amount: float  # below zero when it lowers the bill
    left: float
    width: float
    kind: Kind


def bars(report: Mapping[str, Any]) -> list[Bar]:
    start, cost = report["start"], report["cost"]
    if not start:
        return []

    def bar(label: str, top: float, saving: float, kind: Kind) -> Bar:
        """A piece taken off the bill, hanging from where the previous one ended."""
        bottom = max(0, top - saving)
        return Bar(
            label, -saving, 100 * bottom / start, 100 * (top - bottom) / start, kind
        )

    rows = [Bar("Today", start, 0, 100, "total")]
    level = start
    for lever, saving in report["levers"].items():
        rows.append(bar(lever, level, saving, "saving"))
        level -= saving
    rows.append(Bar("Optimised", cost, 0, 100 * cost / start, "total"))
    # These two are not part of any total, so each starts from the optimised bill.
    if report["extra"]:
        rows.append(bar("Routing, if you allow it", cost, report["extra"], "extra"))
    rows.append(bar("Meterline, 20% off", cost, report["commitment"], "extra"))
    return rows
