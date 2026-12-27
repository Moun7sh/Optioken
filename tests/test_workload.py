"""What the app accepts as a workload, and what it refuses."""

import pytest
from pydantic import ValidationError

from optioken.catalogue import PROVIDERS
from optioken.workload import MAX_LINES, Work
from tests.samples import SAMPLE, line


@pytest.mark.parametrize(
    "wrong",
    [
        {"model": "gpt-9"},
        {"task": "Poetry"},
        {"requirement": "The best"},
        {"requests": -1},
        {"requests": 10**9 + 1},
        {"requests": float("nan")},
        {"input": float("inf")},
        {"output": "400"},
        {"repeated": 101},
        {"delay": -0.1},
        {"routing_ok": "yes"},
        {"email": "someone@example.com"},
    ],
    ids=lambda wrong: "-".join(f"{key}={value}" for key, value in wrong.items()),
)
def test_a_wrong_value_is_refused(wrong):
    with pytest.raises(ValidationError):
        line(**wrong)


def test_a_missing_field_is_refused():
    with pytest.raises(ValidationError):
        Work.model_validate({"lines": [{"model": "gpt-6-luna"}]})


@pytest.mark.parametrize("count", [0, MAX_LINES + 1])
def test_a_report_covers_one_to_eight_workloads(count):
    with pytest.raises(ValidationError):
        Work.model_validate({"lines": [SAMPLE] * count})


def test_a_request_must_fit_the_model():
    with pytest.raises(ValidationError, match="GPT-4o accepts at most 128,000 tokens"):
        line(model="gpt-4o", input=127_900)
    with pytest.raises(ValidationError, match="GPT-4o writes at most 16,384 tokens"):
        line(model="gpt-4o", output=20_000)


def test_every_provider_is_allowed_unless_the_user_says_otherwise():
    assert Work.model_validate({"lines": [SAMPLE]}).providers == list(PROVIDERS)
    with pytest.raises(ValidationError):
        Work.model_validate({"lines": [SAMPLE], "providers": ["Acme"]})
