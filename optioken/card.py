"""Draws the image people see when a report link is shared."""

import io
from typing import Any

from PIL import Image, ImageDraw, ImageFont

from optioken.catalogue import MODELS, PROVIDERS
from optioken.report import headline, verdict
from optioken.words import less, money

SIZE = (1200, 630)
SCALE = 2  # drawn at twice the size and shrunk, which gives smooth edges
NAVY, BLUE, WHITE = "#102557", "#2f62f0", "#ffffff"
PALE, CYAN = "#cbdcff", "#66d9ef"
LEFT, RIGHT = 80, 1120


def _width(words: str, size: float) -> float:
    return ImageFont.load_default(size).getlength(words)


class _Canvas:
    def __init__(self) -> None:
        self.image = Image.new("RGB", (SIZE[0] * SCALE, SIZE[1] * SCALE), NAVY)
        self.draw = ImageDraw.Draw(self.image)
        plane = [(0, 34), (100, 0), (66, 67), (45, 54), (30, 75), (26, 43)]
        fold = [(26, 43), (100, 0), (39, 49), (30, 75)]
        for shape, color in ((plane, WHITE), (fold, "#8fb0ff")):
            self.draw.polygon(
                [((LEFT + x * 0.6) * SCALE, (66 + y * 0.6) * SCALE) for x, y in shape],
                color,
            )
        self.text(LEFT + 78, 103, "Optioken", 36)

    def text(
        self,
        x: float,
        baseline: float,
        words: str,
        size: float,
        color: str = WHITE,
        end: float = RIGHT,
    ) -> float:
        """Write a line, smaller if it would pass `end`, and return where it stops."""
        width = _width(words, size)
        fit = min(1, (end - x) / width)
        font = ImageFont.load_default(size * fit * SCALE)
        position = (x * SCALE, baseline * SCALE)
        self.draw.text(position, words, color, font, anchor="ls")
        return x + width * fit

    def bar(self, y: int, label: str, value: float, most: float, color: str) -> None:
        self.text(LEFT, y + 28, label, 30, PALE)
        start = LEFT + 190
        longest = RIGHT - 18 - _width(money(most), 30) - start
        end = start + max(6, longest * value / most)
        box = [start * SCALE, y * SCALE, end * SCALE, (y + 34) * SCALE]
        self.draw.rounded_rectangle(box, 5 * SCALE, color)
        self.text(end + 18, y + 28, money(value), 30)

    def png(self) -> bytes:
        file = io.BytesIO()
        self.image.resize(SIZE, Image.Resampling.LANCZOS).save(file, "PNG")
        return file.getvalue()


def report_card(report: dict[str, Any]) -> bytes:
    canvas = _Canvas()
    start, cost, save = report["start"], report["cost"], report["save"]
    if verdict(report) == "save":
        end = canvas.text(LEFT, 296, money(save), 132, CYAN, end=770)
        canvas.text(end + 24, 296, "less a month", 56)
        canvas.bar(362, "Today", start, start, BLUE)
        canvas.bar(418, "Optimised", cost, start, CYAN)
        share = f"{less(report['start'], report['cost'])} off this LLM bill"
        canvas.text(LEFT, 512, f"{share}, {money(save * 12)} a year", 32, PALE)
    else:
        canvas.text(LEFT, 280, headline(report)[0], 68)
        canvas.text(LEFT, 350, f"{money(start)} a month for these workloads", 38, PALE)
    canvas.text(LEFT, 576, "What would yours save?", 32)
    return canvas.png()


def home_card() -> bytes:
    canvas = _Canvas()
    canvas.text(LEFT, 290, "What could your", 92)
    canvas.text(LEFT, 395, "AI stack save?", 92)
    offer = f"{len(MODELS)} models from {len(PROVIDERS)} providers"
    canvas.text(LEFT, 500, f"{offer}, priced for your workload", 36, PALE)
    return canvas.png()
