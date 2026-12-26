"""List prices, discount rules and benchmark scores for every model we know.

Prices are USD per one million tokens, checked on CHECKED against the official page
recorded in PRICING_SOURCES.md. Scores come from Artificial Analysis and are explained
in MODEL_TIERS.md. tests/test_docs.py fails when those files and this one disagree.
"""

from dataclasses import dataclass
from functools import partial
from typing import Literal

CHECKED = "2026-12-26"

Size = Literal["flagship", "mid", "small"]
# Only "current" models are ever recommended. The others can be the model in use today.
Status = Literal["current", "preview", "older"]


@dataclass(frozen=True)
class Cache:
    """How a provider bills a prompt prefix that repeats between requests."""

    read: float  # price of tokens found in the cache
    write: float  # price of tokens stored in it, equal to the input price if storing is free
    min_tokens: int  # shortest prefix that can be cached
    lifetime_minutes: float  # how long an unused entry survives
    automatic: bool  # on by default, or only after a code change
    uncached_tail: int = 0  # last tokens of every prompt that are always reprocessed


@dataclass(frozen=True)
class LongPrompt:
    """Above this prompt length the whole request is billed at higher rates."""

    above: int
    input_times: float
    output_times: float


@dataclass(frozen=True)
class Scores:
    """Published results, at "high" effort where the lab offers effort levels."""

    general: float  # Progress Index
    instructions: float | None = None  # IFBench
    reading: float | None = None  # AA-LCR, reasoning over long documents
    facts: float | None = None  # AA-Omniscience, above 0 means more right than wrong
    coding: float | None = None  # FrontierCode-AA 2.0
    automation: float | None = None  # AutomationBench-AA 1.5
    terminal: float | None = None  # Terminal-Bench 4.1


@dataclass(frozen=True)
class Model:
    id: str
    name: str
    size: Size
    input: float
    output: float
    cache: Cache
    scores: Scores
    provider: str
    context: int
    max_output: int
    delayed: float = 0.5  # share of the list price paid for work that can wait a day
    delayed_caching: bool = False  # whether cached prices still apply to that work
    realtime: float = 1.0  # share of the list price paid for work that cannot
    long_prompt: LongPrompt | None = None
    text_tokens: float = (
        1.0  # tokens needed for the same text, compared with other models
    )
    status: Status = "current"
    note: str = ""
    shutdown: str = ""  # the date the provider switches the model off


@dataclass(frozen=True)
class Provider:
    pricing_url: str
    delayed_name: str = "the Batch API"


PROVIDERS = {
    "OpenAI": Provider("https://developers.openai.com/api/docs/pricing"),
    "Anthropic": Provider("https://platform.claude.com/docs/en/about-claude/pricing"),
    "Google": Provider("https://ai.google.dev/gemini-api/docs/pricing"),
    "Mistral": Provider("https://docs.mistral.ai/inference/pricing"),
    "DeepSeek": Provider(
        "https://api-docs.deepseek.com/quick_start/pricing", "off-peak hours"
    ),
    "Groq": Provider("https://console.groq.com/docs/models"),
}

# Caching rules. The official pages and our assumptions are listed in PRICING_SOURCES.md.
_openai_cache = partial(Cache, min_tokens=1024, lifetime_minutes=30, automatic=True)
# These older models only keep prompts in memory, for a shorter time.
_openai_memory = partial(_openai_cache, lifetime_minutes=5)
_claude_cache = partial(Cache, lifetime_minutes=5, automatic=False)
_gemini_4_cache = partial(
    Cache, min_tokens=4096, lifetime_minutes=5, automatic=True, uncached_tail=2050
)
_gemini_3_cache = partial(Cache, min_tokens=4096, lifetime_minutes=5, automatic=True)
_mistral_cache = partial(Cache, min_tokens=64, lifetime_minutes=5, automatic=False)
_deepseek_cache = partial(Cache, min_tokens=1024, lifetime_minutes=120, automatic=True)
_groq_cache = partial(Cache, min_tokens=1024, lifetime_minutes=120, automatic=True)

# DeepSeek halves its price outside 35 weekday peak hours, out of 168 hours in a week.
# Traffic spread evenly over the week therefore pays this share of the peak list price.
_DEEPSEEK_AVERAGE = 35 / 168 + (1 - 35 / 168) * 0.5

_openai = partial(
    Model,
    provider="OpenAI",
    context=1_050_000,
    max_output=128_000,
    long_prompt=LongPrompt(above=272_000, input_times=2, output_times=1.5),
)
_older_openai = partial(_openai, status="older")
_gpt_5 = partial(_older_openai, context=400_000, long_prompt=None)
_gpt_4 = partial(
    _older_openai, max_output=32_768, long_prompt=None, shutdown="14 January 2027"
)
# Anthropic: Claude 4.7 and later produce about 30% more tokens for the same text.
_claude = partial(
    Model,
    provider="Anthropic",
    context=1_000_000,
    max_output=128_000,
    text_tokens=1.3,
)
_older_claude = partial(_claude, status="older")
_google = partial(Model, provider="Google", context=1_048_576, max_output=65_536)
# Savings are projected over a year, so we already use the rule Google has announced.
_gemini_4 = partial(
    _google,
    note="From 12 January 2027 Google charges 1.25x for Gemini 4 cache writes. We already "
    "include that.",
)
_mistral = partial(Model, provider="Mistral")
_deepseek = partial(
    Model,
    provider="DeepSeek",
    context=1_000_000,
    max_output=384_000,
    realtime=_DEEPSEEK_AVERAGE,
    delayed_caching=True,
)
_groq = partial(Model, provider="Groq", context=131_072, max_output=65_536)

# fmt: off
# Columns: id, name, size, input price, output price, cache(read, write), scores.
_ALL = [
    _openai("gpt-6.3-astra", "GPT-6.3 Astra", "flagship", 8, 40, _openai_cache(0.40, 10),
            Scores(363, facts=43.1, coding=0.450, automation=0.777, terminal=0.641)),
    _openai("gpt-6.2-sol", "GPT-6.2 Sol", "mid", 2, 10, _openai_cache(0.10, 2.50),
            Scores(352, facts=38.3, coding=0.402, automation=0.674, terminal=0.581)),
    _openai("gpt-6.1-terra", "GPT-6.1 Terra", "mid", 1, 5, _openai_cache(0.05, 1.25),
            Scores(335, reading=0.823, facts=27.8, coding=0.375, automation=0.603, terminal=0.429)),
    _openai("gpt-6-luna", "GPT-6 Luna", "small", 0.10, 0.50, _openai_cache(0.01, 0.125),
            Scores(306, reading=0.793, facts=-12.8, coding=0.186, automation=0.386, terminal=0.051)),
    _older_openai("gpt-6.2-astra", "GPT-6.2 Astra", "flagship", 8, 40, _openai_cache(0.40, 10),
                  Scores(360, facts=46.8, coding=0.471, automation=0.769, terminal=0.621)),
    _older_openai("gpt-6.1-sol", "GPT-6.1 Sol", "mid", 2, 10, _openai_cache(0.10, 2.50),
                  Scores(344, reading=0.823, facts=41.0, coding=0.367, terminal=0.510)),
    _older_openai("gpt-6-astra", "GPT-6 Astra", "flagship", 10, 50, _openai_cache(1, 12.50),
                  Scores(348, reading=0.800, facts=44.6, coding=0.401, terminal=0.545)),
    _older_openai("gpt-6-sol", "GPT-6 Sol", "mid", 2, 10, _openai_cache(0.20, 2.50),
                  Scores(324, reading=0.837, terminal=0.258)),
    _older_openai("gpt-5.6-sol", "GPT-5.6 Sol", "flagship", 5, 30, _openai_cache(0.50, 6.25),
                  Scores(320, instructions=0.692, reading=0.817, terminal=0.212)),
    _older_openai("gpt-5.6-terra", "GPT-5.6 Terra", "mid", 2, 12, _openai_cache(0.20, 2.50),
                  Scores(302, instructions=0.644, reading=0.777, facts=-12.3, terminal=0.015)),
    _older_openai("gpt-5.6-luna", "GPT-5.6 Luna", "small", 0.20, 1.20, _openai_cache(0.02, 0.25),
                  Scores(296, reading=0.803, terminal=0.025)),
    _older_openai("gpt-5.5", "GPT-5.5", "flagship", 5, 30, _openai_cache(0.50, 5),
                  Scores(312, instructions=0.716, reading=0.843, terminal=0.091)),
    _older_openai("gpt-5.4", "GPT-5.4", "flagship", 2.50, 15, _openai_cache(0.25, 2.50),
                  Scores(309, instructions=0.739, reading=0.820)),
    _gpt_5("gpt-5.4-mini", "GPT-5.4 mini", "mid", 0.75, 4.50, _openai_memory(0.075, 0.75),
           Scores(287, instructions=0.733, reading=0.770, terminal=0.020)),
    _gpt_5("gpt-5.4-nano", "GPT-5.4 nano", "small", 0.20, 1.25, _openai_memory(0.02, 0.20),
           Scores(269, instructions=0.759, reading=0.767, terminal=0.005), shutdown="1 April 2027"),
    _gpt_5("gpt-5.2", "GPT-5.2", "flagship", 1.75, 14, _openai_cache(0.175, 1.75),
           Scores(294, instructions=0.754, reading=0.827)),
    _gpt_5("gpt-5.1", "GPT-5.1", "flagship", 1.25, 10, _openai_cache(0.125, 1.25),
           Scores(275, instructions=0.729, reading=0.800), shutdown="1 April 2027"),
    _gpt_4("gpt-4.1", "GPT-4.1", "flagship", 2, 8, _openai_cache(0.50, 2),
           Scores(199, instructions=0.430, reading=0.683), context=1_047_576),
    _gpt_4("gpt-4.1-mini", "GPT-4.1 mini", "small", 0.40, 1.60, _openai_memory(0.10, 0.40),
           Scores(196, instructions=0.383, reading=0.440), context=1_047_576),
    _gpt_4("gpt-4o", "GPT-4o", "flagship", 2.50, 10, _openai_memory(1.25, 2.50),
           Scores(170, instructions=0.343, reading=0.493), context=128_000, max_output=16_384),
    _gpt_4("gpt-4o-mini", "GPT-4o mini", "small", 0.15, 0.60, _openai_memory(0.075, 0.15),
           Scores(156, instructions=0.310), context=128_000, max_output=16_384),

    _claude("claude-fable-5-2", "Claude Fable 5.2", "flagship", 8, 40, _claude_cache(0.20, 10, 512),
            Scores(361, reading=0.833, facts=64.0, coding=0.491, automation=0.686, terminal=0.601)),
    _claude("claude-opus-5-6", "Claude Opus 5.6", "flagship", 4, 20, _claude_cache(0.20, 5, 512),
            Scores(362, facts=66.2, coding=0.532, automation=0.837, terminal=0.677)),
    _claude("claude-sonnet-5-6", "Claude Sonnet 5.6", "mid", 2, 10, _claude_cache(0.10, 2.50, 512),
            Scores(353, facts=59.0, coding=0.524, automation=0.790, terminal=0.571)),
    _claude("claude-haiku-5-5", "Claude Haiku 5.5", "small", 0.10, 0.50, _claude_cache(0.01, 0.125, 512),
            Scores(316, reading=0.773, facts=5.3, coding=0.232, automation=0.337, terminal=0.227),
            long_prompt=LongPrompt(above=100_000, input_times=5, output_times=5)),
    _older_claude("claude-fable-5-1", "Claude Fable 5.1", "flagship", 10, 50, _claude_cache(0.25, 12.50, 512),
                  Scores(339, reading=0.837, facts=39.9, coding=0.303, terminal=0.520)),
    _older_claude("claude-fable-5", "Claude Fable 5", "flagship", 10, 50, _claude_cache(1, 12.50, 512),
                  Scores(330, instructions=0.635, reading=0.823, terminal=0.419)),
    _older_claude("claude-opus-5-5", "Claude Opus 5.5", "flagship", 4, 20, _claude_cache(0.20, 5, 512),
                  Scores(346, reading=0.827, facts=42.4, coding=0.359, automation=0.547, terminal=0.561)),
    _older_claude("claude-sonnet-5-5", "Claude Sonnet 5.5", "mid", 2, 10, _claude_cache(0.10, 2.50, 512),
                  Scores(335, reading=0.780, facts=18.7, coding=0.255, automation=0.496, terminal=0.439)),
    _older_claude("claude-opus-5", "Claude Opus 5", "flagship", 5, 25, _claude_cache(0.50, 6.25, 512),
                  Scores(330, reading=0.790, terminal=0.455)),
    _older_claude("claude-sonnet-5", "Claude Sonnet 5", "mid", 2, 10, _claude_cache(0.20, 2.50, 1024),
                  Scores(294, reading=0.767, terminal=0.051)),
    _older_claude("claude-opus-4-8", "Claude Opus 4.8", "flagship", 5, 25, _claude_cache(0.50, 6.25, 1024),
                  Scores(317, instructions=0.622, reading=0.777, terminal=0.217)),
    _older_claude("claude-opus-4-7", "Claude Opus 4.7", "flagship", 5, 25, _claude_cache(0.50, 6.25, 2048),
                  Scores(311, instructions=0.586, reading=0.787)),
    _older_claude("claude-opus-4-6", "Claude Opus 4.6", "flagship", 5, 25, _claude_cache(0.50, 6.25, 4096),
                  Scores(295, instructions=0.531, reading=0.780), text_tokens=1.0),
    _older_claude("claude-sonnet-4-6", "Claude Sonnet 4.6", "mid", 3, 15, _claude_cache(0.30, 3.75, 1024),
                  Scores(292, instructions=0.566, reading=0.800, terminal=0.025), text_tokens=1.0),
    _older_claude("claude-opus-4-5", "Claude Opus 4.5", "flagship", 5, 25, _claude_cache(0.50, 6.25, 4096),
                  Scores(284, instructions=0.580, reading=0.773), context=200_000, max_output=64_000,
                  text_tokens=1.0, shutdown="22 January 2027"),
    _older_claude("claude-haiku-4-5", "Claude Haiku 4.5", "small", 1, 5, _claude_cache(0.10, 1.25, 4096),
                  Scores(246, instructions=0.543, reading=0.743, facts=-1.8, coding=0.004, terminal=0.0),
                  context=200_000, max_output=64_000, text_tokens=1.0),

    _gemini_4("gemini-4-carbon", "Gemini 4 Carbon", "flagship", 4, 20, _gemini_4_cache(0.20, 5),
            Scores(353, facts=53.5, coding=0.406, automation=0.775, terminal=0.667)),
    _gemini_4("gemini-4-neon", "Gemini 4 Neon", "flagship", 3, 15, _gemini_4_cache(0.15, 3.75),
            Scores(357, facts=53.8, coding=0.433, automation=0.873, terminal=0.636)),
    _gemini_4("gemini-helium", "Gemini Helium", "mid", 1.50, 7.50, _gemini_4_cache(0.075, 1.875),
            Scores(347, facts=46.5, coding=0.371, automation=0.805, terminal=0.586)),
    _gemini_4("gemini-4-hydrogen", "Gemini 4 Hydrogen", "mid", 1.50, 7.50, _gemini_4_cache(0.075, 1.875),
            Scores(344, facts=43.7, coding=0.363, automation=0.786, terminal=0.561)),
    _google("gemini-3.8-flash", "Gemini 3.8 Flash", "mid", 1.50, 7.50, _gemini_3_cache(0.15, 1.50),
            Scores(321, reading=0.813, facts=23.3, coding=0.187, terminal=0.182),
            note="Gemini 3.8 Flash is half price until 31 December 2026. We use the full price."),
    _google("gemini-3.5-flash-lite", "Gemini 3.5 Flash-Lite", "small", 0.30, 2.50, _gemini_3_cache(0.03, 0.30),
            Scores(273, reading=0.760, facts=6.9, coding=0.060, automation=0.341, terminal=0.010)),

    # Mistral publishes no separate output limit for its GA models, so the context window applies.
    _mistral("mistral-large-4", "Mistral Large 4", "flagship", 0.70, 2.10, _mistral_cache(0.07, 0.70),
             Scores(311, facts=5.1, coding=0.150, automation=0.588, terminal=0.247), context=1_000_000, max_output=1_000_000),
    _mistral("mistral-small-2603", "Mistral Small 4", "mid", 0.15, 0.60, _mistral_cache(0.015, 0.15),
             Scores(220, 0.482, 0.497, -31.0, 0.0, 0.006, 0.0), context=256_000, max_output=256_000),
    _mistral("ministral-3b-2512", "Ministral 3 3B", "small", 0.10, 0.10, _mistral_cache(0.01, 0.10),
             Scores(152, instructions=0.268, reading=0.170, terminal=0.0), context=256_000, max_output=256_000),
    _mistral("mistral-5-flash", "Mistral 5 Flash", "mid", 0.21, 0.60, _mistral_cache(0.025, 0.21),
             Scores(330, facts=8.2, coding=0.249, automation=0.793, terminal=0.444), context=1_000_000, max_output=256_000,
             status="preview", note="Mistral 5 Flash is a public preview since 17 December 2026, so we do not recommend it yet."),

    # DeepSeek sells two models. The list price is the peak rate.
    _deepseek("deepseek-v4-pro", "DeepSeek V4 Pro", "flagship", 1.32, 3.96, _deepseek_cache(0.044, 1.32),
              Scores(305, reading=0.793, facts=-6.5, coding=0.167, automation=0.390, terminal=0.061)),
    _deepseek("deepseek-flash", "DeepSeek V4.1 Flash", "small", 0.30, 1.20, _deepseek_cache(0.006, 0.30),
              Scores(330, facts=0.7, coding=0.269, automation=0.744, terminal=0.545)),

    _groq("openai/gpt-oss-120b", "GPT-OSS 120B", "flagship", 0.33, 0.71, _groq_cache(0.17, 0.33),
          Scores(240, 0.690, 0.520, -46.4, 0.0, 0.0, 0.0)),
    _groq("qwen/qwen3.8-27b", "Qwen3.8 27B", "mid", 0.80, 4, _groq_cache(0.80, 0.80),
          Scores(298, reading=0.820, facts=-6.4, coding=0.149, terminal=0.056), delayed=1.0,
          max_output=16_384, status="preview",
          note="Groq says not to use its preview of Qwen3.8 27B in production, so we do not recommend it."),
    _groq("openai/gpt-oss-20b", "GPT-OSS 20B", "small", 0.17, 0.36, _groq_cache(0.09, 0.17),
          Scores(218, instructions=0.651, reading=0.347, terminal=0.0)),
]
# fmt: on

MODELS: dict[str, Model] = {model.id: model for model in _ALL}
