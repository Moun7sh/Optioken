"""The picture people see when a link is shared, and the chart on the report."""

import io

import pytest
from PIL import Image

from tests.samples import report
from tokenpilot.card import LEFT, RIGHT, home_card, report_card
from tokenpilot.chart import bars

BIG = {"requests": 200_000, "requirement": "Good enough", "input": 6000, "delay": 40}
LARGEST = {"model": "claude-fable-5-2", "requests": 10**9, "input": 500_000}


def picture(card: bytes) -> Image.Image:
    return Image.open(io.BytesIO(card)).convert("RGB")


@pytest.mark.parametrize(
    "lines",
    [
        [BIG],
        [{"requests": 0}],
        [{"requests": 10}],
        [{"model": "gpt-6-luna", "requirement": "Good enough"}],
        [LARGEST | {"requirement": "Cheapest that works"}] * 8,
    ],
)
def test_every_result_fits_on_its_card(lines: list[dict[str, object]]):
    card = picture(report_card(report(*lines).model_dump()))
    assert card.size == (1200, 630)
    background = card.getpixel((0, 0))
    for x in (*range(LEFT - 20), *range(RIGHT + 20, 1200)):
        assert all(card.getpixel((x, y)) == background for y in range(630)), x


def test_the_card_shows_the_savings():
    one, two = report(BIG).model_dump(), report(BIG | {"requests": 100_000})
    assert report_card(one) != report_card(two.model_dump())
    assert report_card(one) != home_card()


def test_the_bars_lead_from_the_old_bill_to_the_new_one():
    result = report(BIG | {"repeated": 70, "routing_ok": True}, BIG).model_dump()
    first, *rows = bars(result)
    assert (first.amount, first.left, first.width) == (result["start"], 0, 100)
    end = first.width
    for row in rows[:4]:
        assert row.left + row.width == pytest.approx(end, abs=0.01)
        end = row.left
    assert rows[4].width == pytest.approx(end, abs=0.01)
    assert first.amount + sum(row.amount for row in rows[:4]) == pytest.approx(
        rows[4].amount
    )


def test_an_empty_bill_has_no_chart():
    assert bars(report({"requests": 0}).model_dump()) == []
