"""Which models are good enough for which task.

A model earns its tier from published test results, not from its name or price.
MODEL_TIERS.md explains every bar and lists the sources.
"""

from typing import Literal, NamedTuple, get_args

from tokenpilot.catalogue import MODELS, Model, Scores

Task = Literal[
    "Chat", "Extraction / classification", "Summary", "Code", "RAG / Q&A", "Agent"
]
Requirement = Literal["Cheapest that works", "Good enough", "Must stay frontier"]
TASKS: tuple[Task, ...] = get_args(Task)
REQUIREMENTS: tuple[Requirement, ...] = get_args(Requirement)

TIER_NAMES = ("Below our bar", "Basic", "Good enough", "Frontier")


class Placement(NamedTuple):
    tier: int  # 3 frontier, 2 good enough, 1 basic, 0 below every bar
    measured: bool  # False if the test for this task has no result and we had to judge


def _best(test: str) -> float:
    return max(getattr(model.scores, test) or 0 for model in MODELS.values())


def _share_of_best(test: str) -> list[dict[str, float]]:
    """Code and agent tests are far from solved, so their bars follow the leader."""
    best = _best(test)
    return [
        {"general": FRONTIER, test: 0.75 * best},
        {test: 0.50 * best},
        {test: 0.25 * best},
    ]


FRONTIER = _best("general") - 20

# Scores needed for tier 3, 2 and 1. A model must pass every test in a row. The lower bars
# come from models teams already rely on: Claude Sonnet 4.6 and the small GPT-4 models.
_GENERAL: list[dict[str, float]] = [
    {"general": FRONTIER},
    {"general": 292},
    {"general": 156},
]
_TERMINAL = _share_of_best("terminal")
BARS: dict[Task, list[dict[str, float]]] = {
    "Chat": _GENERAL,
    "Extraction / classification": [
        {"general": FRONTIER},
        {"instructions": 0.55},
        {"instructions": 0.31},
    ],
    "Summary": [{"general": FRONTIER}, {"reading": 0.75}, {"reading": 0.44}],
    "Code": _share_of_best("coding"),
    "RAG / Q&A": [
        {"general": FRONTIER},
        {"reading": 0.75, "facts": 0},
        {"reading": 0.44, "facts": -20},
    ],
    "Agent": _share_of_best("automation"),
}

# Where a missing result would place a model too high, we set the tier by hand.
JUDGED: dict[tuple[str, Task], tuple[int, str]] = {
    ("deepseek-flash", "RAG / Q&A"): (
        1,
        "It answers wrongly instead of admitting it does not know 60% of the time.",
    ),
    ("gpt-5.6-luna", "RAG / Q&A"): (
        1,
        "Its larger sibling, GPT-5.6 Terra, already misses the tier 2 bar for facts.",
    ),
    ("openai/gpt-oss-20b", "RAG / Q&A"): (
        0,
        "Its long-document score of 35% is below the tier 1 bar on its own.",
    ),
}


def _tier(scores: Scores, rows: list[dict[str, float]]) -> int | None:
    """The first row a model passes, or None if a test in the rows has no result."""
    if any(getattr(scores, test) is None for row in rows for test in row):
        return None
    for tier, row in zip((3, 2, 1), rows, strict=True):
        if all(getattr(scores, test) >= bar for test, bar in row.items()):
            return tier
    return 0


def place(model: Model, task: Task) -> Placement:
    measured = _tier(model.scores, BARS[task])
    if measured is not None:
        return Placement(measured, True)
    if (model.id, task) in JUDGED:
        return Placement(JUDGED[model.id, task][0], False)
    if task in ("Code", "Agent"):
        # Some older models never ran Terminal-Bench 4.1. On its predecessor they all scored
        # below GPT-5.5, which does not reach tier 1 here.
        return Placement(_tier(model.scores, _TERMINAL) or 0, False)
    general = _tier(model.scores, _GENERAL)
    assert general is not None  # every model has a general score
    return Placement(general, False)


# The test we quote when we compare two models on a task.
MAIN_TEST: dict[Task, str] = {
    "Chat": "general",
    "Extraction / classification": "instructions",
    "Summary": "reading",
    "Code": "coding",
    "RAG / Q&A": "facts",
    "Agent": "automation",
}


def compare(task: Task, a: Model, b: Model) -> tuple[str, float, float]:
    """A test that both models have a result for, with their two scores."""
    closest = "terminal" if task in ("Code", "Agent") else "general"
    for test in (MAIN_TEST[task], closest):
        first, second = getattr(a.scores, test), getattr(b.scores, test)
        if first is not None and second is not None:
            return test, first, second
    return "general", a.scores.general, b.scores.general
