"""Quality tiers come from published scores."""

from tokenpilot.catalogue import MODELS, PROVIDERS
from tokenpilot.tiers import BARS, JUDGED, TASKS, compare, place


def test_every_provider_offers_a_large_and_a_small_model():
    for provider in PROVIDERS:
        sizes = {model.size for model in MODELS.values() if model.provider == provider}
        # DeepSeek sells only two models, so it has no middle one.
        missing = {"mid"} if provider == "DeepSeek" else set()
        assert sizes == {"flagship", "mid", "small"} - missing


def test_every_task_has_a_frontier_a_middle_and_a_basic_model_to_recommend():
    current = [model for model in MODELS.values() if model.status == "current"]
    for task in TASKS:
        assert {1, 2, 3} <= {place(model, task).tier for model in current}


def test_known_placements():
    assert [place(MODELS["claude-opus-5-6"], task).tier for task in TASKS] == [3] * 6
    assert [place(MODELS["gpt-6-luna"], task).tier for task in TASKS] == [
        2,
        2,
        2,
        1,
        1,
        1,
    ]
    assert [place(MODELS["ministral-3b-2512"], task).tier for task in TASKS] == [0] * 6


def test_frontier_means_close_to_the_best_model():
    best = max(model.scores.general for model in MODELS.values())
    for model in MODELS.values():
        assert (place(model, "Chat").tier == 3) == (model.scores.general >= best - 20)


def test_code_bars_follow_the_best_score():
    best = max(model.scores.coding or 0 for model in MODELS.values())
    assert [row["coding"] / best for row in BARS["Code"]] == [0.75, 0.50, 0.25]


def test_a_placement_without_a_score_is_marked_as_judgement():
    assert place(MODELS["claude-haiku-5-5"], "Summary").measured
    assert not place(MODELS["mistral-large-4"], "Summary").measured
    for (model_id, task), (tier, reason) in JUDGED.items():
        assert place(MODELS[model_id], task) == (tier, False)
        assert reason.endswith(".")


def test_a_successor_never_ranks_below_the_model_it_replaces():
    replaced_by = {
        "gpt-5.6-sol": "gpt-6.2-sol",
        "gpt-5.6-terra": "gpt-6.1-terra",
        "gpt-5.6-luna": "gpt-6-luna",
        "gpt-4o": "gpt-6-luna",
        "gpt-4.1": "gpt-6-luna",
        "claude-opus-4-8": "claude-opus-5-6",
        "claude-sonnet-4-6": "claude-sonnet-5-6",
        "claude-haiku-4-5": "claude-haiku-5-5",
    }
    for old, new in replaced_by.items():
        for task in TASKS:
            assert place(MODELS[new], task).tier >= place(MODELS[old], task).tier


def test_models_are_compared_on_a_test_both_have_taken():
    luna, haiku, gpt_4o = (
        MODELS[model] for model in ("gpt-6-luna", "claude-haiku-5-5", "gpt-4o")
    )
    assert compare("Code", luna, haiku) == ("coding", 0.186, 0.232)
    assert compare("Code", luna, gpt_4o) == ("general", 306, 170)
