"""The words and number formats that the report, the emails and the image share."""

from datetime import date

from optioken.tiers import Requirement, Task

TASK_WORDS: dict[Task, str] = {
    "Chat": "chat",
    "Extraction / classification": "extraction and classification",
    "Summary": "summaries",
    "Code": "code",
    "RAG / Q&A": "document Q&A",
    "Agent": "agents",
}
BAR_WORDS: dict[Requirement, str] = {
    "Cheapest that works": "basic",
    "Good enough": "good-enough",
    "Must stay frontier": "frontier",
}
# How we name each test, and how we write its scores.
TEST_WORDS = {
    "general": ("the Progress Index", "{:.0f}"),
    "instructions": ("IFBench", "{:.0%}"),
    "reading": ("AA-LCR", "{:.0%}"),
    "facts": ("AA-Omniscience", "{:.0f}"),
    "coding": ("FrontierCode", "{:.0%}"),
    "automation": ("AutomationBench", "{:.0%}"),
    "terminal": ("Terminal-Bench", "{:.0%}"),
}


def money(dollars: float) -> str:
    return f"${dollars:,.0f}" if dollars >= 100 else f"${dollars:,.2f}"


def price(dollars: float) -> str:
    """A list price per million tokens, with as many decimals as it needs."""
    return f"${dollars:.2f}" if round(dollars, 2) == dollars else f"${dollars:g}"


def less(before: float, after: float) -> str:
    """How much less, in percent. A bill that is not zero is never "100% less"."""
    share = 1 - after / before if before else 0
    if after:
        share = min(share, 0.99)
    return f"{share:.0%}"


def long_date(iso_date: str) -> str:
    day = date.fromisoformat(iso_date)
    return f"{day.day} {day:%B %Y}"
