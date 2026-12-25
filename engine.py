from typing import NamedTuple

from pydantic import BaseModel, ConfigDict, Field, field_validator


class Rate(NamedTuple):
    provider: str
    inp: float
    out: float
    hit: float
    write: float
    batch: float
    tiers: str


tasks = ["Chat", "Extraction / classification", "Summary", "Code", "RAG / Q&A", "Agent"]
quality = ["Cheapest that works", "Good enough", "Must stay frontier"]
rates = {
    "GPT-6.3 Astra": Rate("OpenAI", 8, 40, 0.4, 10, 0.4, "333333"),
    "GPT-6.2 Sol": Rate("OpenAI", 2, 10, 0.1, 2.5, 0.4, "233222"),
    "GPT-6 Luna": Rate("OpenAI", 0.1, 0.5, 0.01, 0.125, 0.4, "121010"),
    "Claude Fable 5.2": Rate("Anthropic", 8, 40, 0.2, 10, 0.5, "333333"),
    "Claude Sonnet 5.6": Rate("Anthropic", 2, 10, 0.1, 2.5, 0.5, "233232"),
    "Claude Haiku 5.5": Rate("Anthropic", 0.1, 0.5, 0.01, 0.125, 0.5, "121010"),
    "Gemini Carbon": Rate("Google", 4, 20, 0.2, 4, 0, "333333"),
    "Gemini 3.8 Flash": Rate("Google", 0.75, 3.75, 0.075, 0.75, 0, "232222"),
    "Gemini 3.5 Flash-Lite": Rate("Google", 0.3, 2.5, 0.03, 0.3, 0, "121011"),
    "Mistral Large 4": Rate("Mistral", 0.5, 1.5, 0.5, 0.5, 0.5, "232222"),
    "Mistral Small 4": Rate("Mistral", 0.15, 0.6, 0.15, 0.15, 0.5, "122111"),
    "Ministral 3B": Rate("Mistral", 0.1, 0.1, 0.1, 0.1, 0.5, "111000"),
    "DeepSeek Pro": Rate("DeepSeek", 1.32, 3.96, 0.044, 1.32, 0, "232222"),
    "DeepSeek Flash": Rate("DeepSeek", 0.3, 1.2, 0.006, 0.3, 0, "122111"),
    "Qwen 3.8 27B": Rate("Groq", 0.8, 4, 0.8, 0.8, 0, "122111"),
    "GPT OSS 120B": Rate("Groq", 0.33, 0.71, 0.33, 0.33, 0, "222222"),
    "GPT OSS 20B": Rate("Groq", 0.17, 0.36, 0.17, 0.17, 0, "121111"),
}


class Line(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    model: str
    requests: int = Field(gt=0, le=10**9)
    input: int = Field(gt=0, le=64000)
    output: int = Field(gt=0, le=8000)
    task: str
    requirement: str
    repeated: int = Field(ge=0, le=100)
    delay: int = Field(ge=0, le=100)

    @field_validator("task", "model", "requirement")
    @classmethod
    def known(cls, v, info):
        if (
            v
            not in {"model": rates, "task": tasks, "requirement": quality}[
                info.field_name
            ]
        ):
            raise ValueError("Unknown selection")
        return v


class Work(BaseModel):
    model_config = ConfigDict(extra="forbid")
    lines: list[Line] = Field(min_length=1, max_length=8)


def optimize(w: Line) -> dict:
    def base(r: Rate) -> float:
        return w.requests * (w.input * r.inp + w.output * r.out) / 1e6

    def tier(r):
        return int(r.tiers[tasks.index(w.task)])

    def price(r: Rate):
        # Allocate delayed traffic separately so no token receives both rebates.
        gross = base(r)
        share = w.delay / 100 if r.batch else 0
        cached = w.input * w.repeated / 100
        saving = (
            max(0, r.inp - 0.9 * r.hit - 0.1 * r.write)
            if cached >= 4096 and w.requests >= 10
            else 0
        )
        cache = saving * cached * w.requests * (1 - share) / 1e6
        batch = gross * share * r.batch
        return gross - cache - batch, cache, batch

    current = rates[w.model]
    start = base(current)
    floor = quality.index(w.requirement) + 1
    options = sorted(
        (price(r)[0], name, tier(r)) for name, r in rates.items() if tier(r) >= floor
    )
    _, name, _ = options[0]
    if tier(current) >= floor and price(current)[0] <= options[0][0]:
        name = w.model
    chosen = rates[name]
    cost, cache, batch = price(chosen)
    change = start - base(chosen)
    route = 0.0
    # Evaluate a conservative route as a mutually exclusive alternative.
    easy = min(
        (base(r), n)
        for n, r in rates.items()
        if tier(r) >= (1 if floor == 2 else floor)
    )
    possible = 0.25 * max(0, start - easy[0])
    if tier(current) >= floor and start - possible < cost:
        name = f"75% {w.model} + 25% {easy[1]}"
        cost = start - possible
        change = cache = batch = 0.0
        route = possible
    return dict(
        work=w.model_dump(),
        start=start,
        name=name,
        cost=cost,
        options=options[:3],
        possible=possible,
        easy=easy[1],
        changes=[change, cache, batch, route],
        under=tier(current) < floor,
    )


def report(work: Work) -> dict:
    rows = [optimize(w) for w in work.lines]
    start = sum(r["start"] for r in rows)
    cost = sum(r["cost"] for r in rows)
    return dict(
        rows=rows,
        start=start,
        cost=cost,
        save=start - cost,
        bars=dict(
            zip(
                ["Model switch", "Caching", "Batch / background", "Routing"],
                map(sum, zip(*(r["changes"] for r in rows))),
            )
        ),
    )
