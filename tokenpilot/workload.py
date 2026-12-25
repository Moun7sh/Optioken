"""What a user tells us about their LLM usage. Everything is validated here, once."""

from typing import Annotated, Self

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from tokenpilot.catalogue import MODELS, PROVIDERS
from tokenpilot.tiers import Requirement, Task

Percent = Annotated[float, Field(ge=0, le=100, allow_inf_nan=False)]
Tokens = Annotated[float, Field(ge=0, le=2_000_000, allow_inf_nan=False)]

MAX_LINES = 8


class Line(BaseModel):
    """One workload: a kind of request sent to one model."""

    model_config = ConfigDict(extra="forbid", strict=True)

    model: str
    requests: float = Field(ge=0, le=10**9, allow_inf_nan=False)
    input: Tokens
    output: Tokens
    task: Task
    requirement: Requirement
    repeated: Percent  # share of every prompt that is the same text at the start
    delay: Percent  # share of requests that can wait up to 24 hours
    caching_on: bool = False
    batch_on: bool = False
    routing_ok: bool = False  # easy requests may go to a smaller model

    @field_validator("model")
    @classmethod
    def _known_model(cls, value: str) -> str:
        if value not in MODELS:
            raise ValueError("Choose a model from the list.")
        return value

    @model_validator(mode="after")
    def _fits_the_model(self) -> Self:
        model = MODELS[self.model]
        if self.output > model.max_output:
            raise ValueError(
                f"{model.name} writes at most {model.max_output:,} tokens per answer."
            )
        if self.input + self.output > model.context:
            raise ValueError(
                f"{model.name} accepts at most {model.context:,} tokens per request."
            )
        return self


class Work(BaseModel):
    """Everything one report covers."""

    model_config = ConfigDict(extra="forbid", strict=True)

    lines: list[Line] = Field(min_length=1, max_length=MAX_LINES)
    providers: list[str] = Field(default=list(PROVIDERS), max_length=len(PROVIDERS))

    @field_validator("providers")
    @classmethod
    def _known_providers(cls, value: list[str]) -> list[str]:
        if not set(value) <= set(PROVIDERS):
            raise ValueError("Choose providers from the list.")
        return value


# The made-up company behind the example report.
EXAMPLE = Work(
    lines=[
        Line(
            model="claude-sonnet-4-6",
            requests=120_000,
            input=4000,
            output=350,
            task="Chat",
            requirement="Must stay frontier",
            repeated=70,
            delay=0,
            routing_ok=True,
        ),
        Line(
            model="gpt-4.1",
            requests=600_000,
            input=900,
            output=60,
            task="Extraction / classification",
            requirement="Good enough",
            repeated=40,
            delay=100,
        ),
        Line(
            model="claude-opus-5-6",
            requests=20_000,
            input=18_000,
            output=1500,
            task="Code",
            requirement="Must stay frontier",
            repeated=75,
            delay=0,
        ),
    ]
)
# What a new workload in the form starts with. The form marks each value as an example.
SAMPLE = EXAMPLE.lines[0].model_copy(update={"routing_ok": False})
