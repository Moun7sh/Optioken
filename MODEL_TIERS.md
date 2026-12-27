# Model tiers

A tier says whether a model is good enough for a kind of task. It comes from published test results, never from a model's name or price. The rules live in `optioken/tiers.py`, and `tests/test_docs.py` fails if this page and the engine disagree.

- **3, frontier:** meets "Must stay frontier".
- **2, good enough:** meets "Good enough".
- **1, basic:** meets "Cheapest that works".
- **0:** below every bar. The app never recommends it for that task.

The app recommends current models only. Older and preview models are here so you can pick them as the model you use today.

## Tiers by task

An asterisk marks a judgement: the test for that task has no result for the model, so I used the closest one that does.

| Model | Chat | Extraction | Summary | Code | RAG / Q&A | Agent |
|---|---|---|---|---|---|---|
| GPT-6.3 Astra | 3 | 3* | 3* | 3 | 3* | 3 |
| GPT-6.2 Sol | 3 | 3* | 3* | 3 | 3* | 3 |
| GPT-6.1 Terra | 2 | 2* | 2 | 2 | 2 | 2 |
| GPT-6 Luna | 2 | 2* | 2 | 1 | 1 | 1 |
| GPT-6.2 Astra (older) | 3 | 3* | 3* | 3 | 3* | 3 |
| GPT-6.1 Sol (older) | 3 | 3* | 3 | 2 | 3 | 3* |
| GPT-6 Astra (older) | 3 | 3* | 3 | 3 | 3 | 3* |
| GPT-6 Sol (older) | 2 | 2* | 2 | 1* | 2* | 1* |
| GPT-5.6 Sol (older) | 2 | 2 | 2 | 1* | 2* | 1* |
| GPT-5.6 Terra (older) | 2 | 2 | 2 | 0* | 1 | 0* |
| GPT-5.6 Luna (older) | 2 | 2* | 2 | 0* | 1* | 0* |
| GPT-5.5 (older) | 2 | 2 | 2 | 0* | 2* | 0* |
| GPT-5.4 (older) | 2 | 2 | 2 | 0* | 2* | 0* |
| GPT-5.4 mini (older) | 1 | 2 | 2 | 0* | 1* | 0* |
| GPT-5.4 nano (older) | 1 | 2 | 2 | 0* | 1* | 0* |
| GPT-5.2 (older) | 2 | 2 | 2 | 0* | 2* | 0* |
| GPT-5.1 (older) | 1 | 2 | 2 | 0* | 1* | 0* |
| GPT-4.1 (older) | 1 | 1 | 1 | 0* | 1* | 0* |
| GPT-4.1 mini (older) | 1 | 1 | 1 | 0* | 1* | 0* |
| GPT-4o (older) | 1 | 1 | 1 | 0* | 1* | 0* |
| GPT-4o mini (older) | 1 | 1 | 1* | 0* | 1* | 0* |
| Claude Fable 5.2 | 3 | 3* | 3 | 3 | 3 | 3 |
| Claude Opus 5.6 | 3 | 3* | 3* | 3 | 3* | 3 |
| Claude Sonnet 5.6 | 3 | 3* | 3* | 3 | 3* | 3 |
| Claude Haiku 5.5 | 2 | 2* | 2 | 1 | 2 | 1 |
| Claude Fable 5.1 (older) | 2 | 2* | 2 | 2 | 2 | 2* |
| Claude Fable 5 (older) | 2 | 2 | 2 | 2* | 2* | 2* |
| Claude Opus 5.5 (older) | 3 | 3* | 3 | 2 | 3 | 2 |
| Claude Sonnet 5.5 (older) | 2 | 2* | 2 | 1 | 2 | 2 |
| Claude Opus 5 (older) | 2 | 2* | 2 | 2* | 2* | 2* |
| Claude Sonnet 5 (older) | 2 | 2* | 2 | 0* | 2* | 0* |
| Claude Opus 4.8 (older) | 2 | 2 | 2 | 1* | 2* | 1* |
| Claude Opus 4.7 (older) | 2 | 2 | 2 | 0* | 2* | 0* |
| Claude Opus 4.6 (older) | 2 | 1 | 2 | 0* | 2* | 0* |
| Claude Sonnet 4.6 (older) | 2 | 2 | 2 | 0* | 2* | 0* |
| Claude Opus 4.5 (older) | 1 | 2 | 2 | 0* | 1* | 0* |
| Claude Haiku 4.5 (older) | 1 | 1 | 1 | 0 | 1 | 0* |
| Gemini 4 Carbon | 3 | 3* | 3* | 3 | 3* | 3 |
| Gemini 4 Neon | 3 | 3* | 3* | 3 | 3* | 3 |
| Gemini Helium | 3 | 3* | 3* | 2 | 3* | 3 |
| Gemini 4 Hydrogen | 3 | 3* | 3* | 2 | 3* | 3 |
| Gemini 3.8 Flash | 2 | 2* | 2 | 1 | 2 | 1* |
| Gemini 3.5 Flash-Lite | 1 | 1* | 2 | 0 | 2 | 1 |
| Mistral Large 4 | 2 | 2* | 2* | 1 | 2* | 2 |
| Mistral Small 4 | 1 | 1 | 1 | 0 | 0 | 0 |
| Ministral 3 3B | 0 | 0 | 0 | 0* | 0* | 0* |
| Mistral 5 Flash (preview) | 2 | 2* | 2* | 1 | 2* | 2 |
| DeepSeek V4 Pro | 2 | 2* | 2 | 1 | 1 | 1 |
| DeepSeek V4.1 Flash | 2 | 2* | 2* | 2 | 1* | 2 |
| GPT-OSS 120B | 1 | 2 | 1 | 0 | 0 | 0 |
| Qwen3.8 27B (preview) | 2 | 2* | 2 | 1 | 1 | 0* |
| GPT-OSS 20B | 1 | 2 | 0 | 0* | 0* | 0* |

## What earns a tier

A model needs every score in the cell. Tests are described below.

| Task | Tier 3 | Tier 2 | Tier 1 |
|---|---|---|---|
| Chat | Progress 343 | Progress 292 | Progress 156 |
| Extraction | Progress 343 | IFBench 55% | IFBench 31% |
| Summary | Progress 343 | AA-LCR 75% | AA-LCR 44% |
| Code | Progress 343 and FrontierCode 39.9% | FrontierCode 26.6% | FrontierCode 13.3% |
| RAG / Q&A | Progress 343 | AA-LCR 75% and Omniscience 0 | AA-LCR 44% and Omniscience -20 |
| Agent | Progress 343 and AutomationBench 65.5% | AutomationBench 43.7% | AutomationBench 21.8% |

Where the bars come from:

- **Frontier** is within 20 points of the best Progress Index score, now 363 for GPT-6.3 Astra. It moves up when a better model appears.
- **Tier 2** for chat is Claude Sonnet 4.6, an older mid-priced model. The bars for extraction and summaries sit just below its scores.
- **Tier 1** is the small GPT-4 models: GPT-4o mini for chat and extraction, GPT-4.1 mini for summaries.
- **Code and agents** are far from solved, so their bars are 75%, 50% and 25% of the best score.
- **RAG** also needs facts. An Omniscience score of 0 means a model is right as often as it makes something up.

## Scores and sources

All scores were read on 2026-12-25 from the linked Artificial Analysis pages, at high reasoning effort where a model offers levels. Those of the current and preview models were checked again on 2026-12-26. GPT-5.2 and the GPT-5.4 models have no result at that level, so I list extra-high. Claude Fable 5, Opus 4.6 and Opus 4.7 only have one at maximum effort. A dash means there is no published result. DeepSeek V4.1 Flash is version 1214, DeepSeek V4 Pro is 0813 and GPT-4o is the November 2024 version.

| Model and source | Progress | IFBench | AA-LCR | Omniscience | FrontierCode | AutomationBench | Terminal-Bench |
|---|---|---|---|---|---|---|---|
| [GPT-6.3 Astra](https://artificialanalysis.ai/models/gpt-6-3-astra) | 363 | - | - | 43.1 | 45.0% | 77.7% | 64.1% |
| [GPT-6.2 Sol](https://artificialanalysis.ai/models/gpt-6-2-sol) | 352 | - | - | 38.3 | 40.2% | 67.4% | 58.1% |
| [GPT-6.1 Terra](https://artificialanalysis.ai/models/gpt-6-1-terra) | 335 | - | 82.3% | 27.8 | 37.5% | 60.3% | 42.9% |
| [GPT-6 Luna](https://artificialanalysis.ai/models/gpt-6-luna) | 306 | - | 79.3% | -12.8 | 18.6% | 38.6% | 5.1% |
| [GPT-6.2 Astra](https://artificialanalysis.ai/models/gpt-6-2-astra) | 360 | - | - | 46.8 | 47.1% | 76.9% | 62.1% |
| [GPT-6.1 Sol](https://artificialanalysis.ai/models/gpt-6-1-sol) | 344 | - | 82.3% | 41 | 36.7% | - | 51.0% |
| [GPT-6 Astra](https://artificialanalysis.ai/models/gpt-6-astra) | 348 | - | 80.0% | 44.6 | 40.1% | - | 54.5% |
| [GPT-6 Sol](https://artificialanalysis.ai/models/gpt-6-sol) | 324 | - | 83.7% | - | - | - | 25.8% |
| [GPT-5.6 Sol](https://artificialanalysis.ai/models/gpt-5-6-sol) | 320 | 69.2% | 81.7% | - | - | - | 21.2% |
| [GPT-5.6 Terra](https://artificialanalysis.ai/models/gpt-5-6-terra) | 302 | 64.4% | 77.7% | -12.3 | - | - | 1.5% |
| [GPT-5.6 Luna](https://artificialanalysis.ai/models/gpt-5-6-luna) | 296 | - | 80.3% | - | - | - | 2.5% |
| [GPT-5.5](https://artificialanalysis.ai/models/gpt-5-5) | 312 | 71.6% | 84.3% | - | - | - | 9.1% |
| [GPT-5.4](https://artificialanalysis.ai/models/gpt-5-4) | 309 | 73.9% | 82.0% | - | - | - | - |
| [GPT-5.4 mini](https://artificialanalysis.ai/models/gpt-5-4-mini) | 287 | 73.3% | 77.0% | - | - | - | 2.0% |
| [GPT-5.4 nano](https://artificialanalysis.ai/models/gpt-5-4-nano) | 269 | 75.9% | 76.7% | - | - | - | 0.5% |
| [GPT-5.2](https://artificialanalysis.ai/models/gpt-5-2) | 294 | 75.4% | 82.7% | - | - | - | - |
| [GPT-5.1](https://artificialanalysis.ai/models/gpt-5-1) | 275 | 72.9% | 80.0% | - | - | - | - |
| [GPT-4.1](https://artificialanalysis.ai/models/gpt-4-1) | 199 | 43.0% | 68.3% | - | - | - | - |
| [GPT-4.1 mini](https://artificialanalysis.ai/models/gpt-4-1-mini) | 196 | 38.3% | 44.0% | - | - | - | - |
| [GPT-4o](https://artificialanalysis.ai/models/gpt-4o) | 170 | 34.3% | 49.3% | - | - | - | - |
| [GPT-4o mini](https://artificialanalysis.ai/models/gpt-4o-mini) | 156 | 31.0% | - | - | - | - | - |
| [Claude Fable 5.2](https://artificialanalysis.ai/models/claude-fable-5-2) | 361 | - | 83.3% | 64 | 49.1% | 68.6% | 60.1% |
| [Claude Opus 5.6](https://artificialanalysis.ai/models/claude-opus-5-6) | 362 | - | - | 66.2 | 53.2% | 83.7% | 67.7% |
| [Claude Sonnet 5.6](https://artificialanalysis.ai/models/claude-sonnet-5-6) | 353 | - | - | 59 | 52.4% | 79.0% | 57.1% |
| [Claude Haiku 5.5](https://artificialanalysis.ai/models/claude-haiku-5-5) | 316 | - | 77.3% | 5.3 | 23.2% | 33.7% | 22.7% |
| [Claude Fable 5.1](https://artificialanalysis.ai/models/claude-fable-5-1) | 339 | - | 83.7% | 39.9 | 30.3% | - | 52.0% |
| [Claude Fable 5](https://artificialanalysis.ai/models/claude-fable-5) | 330 | 63.5% | 82.3% | - | - | - | 41.9% |
| [Claude Opus 5.5](https://artificialanalysis.ai/models/claude-opus-5-5) | 346 | - | 82.7% | 42.4 | 35.9% | 54.7% | 56.1% |
| [Claude Sonnet 5.5](https://artificialanalysis.ai/models/claude-sonnet-5-5) | 335 | - | 78.0% | 18.7 | 25.5% | 49.6% | 43.9% |
| [Claude Opus 5](https://artificialanalysis.ai/models/claude-opus-5) | 330 | - | 79.0% | - | - | - | 45.5% |
| [Claude Sonnet 5](https://artificialanalysis.ai/models/claude-sonnet-5) | 294 | - | 76.7% | - | - | - | 5.1% |
| [Claude Opus 4.8](https://artificialanalysis.ai/models/claude-opus-4-8) | 317 | 62.2% | 77.7% | - | - | - | 21.7% |
| [Claude Opus 4.7](https://artificialanalysis.ai/models/claude-opus-4-7) | 311 | 58.6% | 78.7% | - | - | - | - |
| [Claude Opus 4.6](https://artificialanalysis.ai/models/claude-opus-4-6) | 295 | 53.1% | 78.0% | - | - | - | - |
| [Claude Sonnet 4.6](https://artificialanalysis.ai/models/claude-sonnet-4-6) | 292 | 56.6% | 80.0% | - | - | - | 2.5% |
| [Claude Opus 4.5](https://artificialanalysis.ai/models/claude-opus-4-5) | 284 | 58.0% | 77.3% | - | - | - | - |
| [Claude Haiku 4.5](https://artificialanalysis.ai/models/claude-4-5-haiku) | 246 | 54.3% | 74.3% | -1.8 | 0.4% | - | 0.0% |
| [Gemini 4 Carbon](https://artificialanalysis.ai/models/gemini-4-carbon) | 353 | - | - | 53.5 | 40.6% | 77.5% | 66.7% |
| [Gemini 4 Neon](https://artificialanalysis.ai/models/gemini-4-neon) | 357 | - | - | 53.8 | 43.3% | 87.3% | 63.6% |
| [Gemini Helium](https://artificialanalysis.ai/models/gemini-helium) | 347 | - | - | 46.5 | 37.1% | 80.5% | 58.6% |
| [Gemini 4 Hydrogen](https://artificialanalysis.ai/models/gemini-4-hydrogen) | 344 | - | - | 43.7 | 36.3% | 78.6% | 56.1% |
| [Gemini 3.8 Flash](https://artificialanalysis.ai/models/gemini-3-8-flash) | 321 | - | 81.3% | 23.3 | 18.7% | - | 18.2% |
| [Gemini 3.5 Flash-Lite](https://artificialanalysis.ai/models/gemini-3-5-flash-lite) | 273 | - | 76.0% | 6.9 | 6.0% | 34.1% | 1.0% |
| [Mistral Large 4](https://artificialanalysis.ai/models/mistral-large-4) | 311 | - | - | 5.1 | 15.0% | 58.8% | 24.7% |
| [Mistral Small 4](https://artificialanalysis.ai/models/mistral-small-4) | 220 | 48.2% | 49.7% | -31 | 0.0% | 0.6% | 0.0% |
| [Ministral 3 3B](https://artificialanalysis.ai/models/ministral-3-3b) | 152 | 26.8% | 17.0% | - | - | - | 0.0% |
| [Mistral 5 Flash](https://artificialanalysis.ai/leaderboards/models) | 330 | - | - | 8.2 | 24.9% | 79.3% | 44.4% |
| [DeepSeek V4 Pro](https://artificialanalysis.ai/models/deepseek-v4-pro) | 305 | - | 79.3% | -6.5 | 16.7% | 39.0% | 6.1% |
| [DeepSeek V4.1 Flash](https://artificialanalysis.ai/models/deepseek-v4-1-flash) | 330 | - | - | 0.7 | 26.9% | 74.4% | 54.5% |
| [GPT-OSS 120B](https://artificialanalysis.ai/models/gpt-oss-120b) | 240 | 69.0% | 52.0% | -46.4 | 0.0% | 0.0% | 0.0% |
| [Qwen3.8 27B](https://artificialanalysis.ai/models/qwen3-8-27b) | 298 | - | 82.0% | -6.4 | 14.9% | - | 5.6% |
| [GPT-OSS 20B](https://artificialanalysis.ai/models/gpt-oss-20b) | 218 | 65.1% | 34.7% | - | - | - | 0.0% |

| Test | What it measures |
|---|---|
| [Progress Index](https://artificialanalysis.ai/evaluations/artificial-analysis-progress-index) | General ability on one scale for old and new models |
| [IFBench](https://artificialanalysis.ai/evaluations/ifbench) | Following precise instructions |
| [AA-LCR](https://artificialanalysis.ai/evaluations/artificial-analysis-long-context-reasoning) | Answering questions about long documents |
| [Omniscience](https://artificialanalysis.ai/evaluations/omniscience) | Correct facts minus invented ones, from -100 to 100 |
| [FrontierCode](https://artificialanalysis.ai/evaluations/frontiercode-2-0) | Code changes in real open-source projects |
| [AutomationBench](https://artificialanalysis.ai/evaluations/automationbench-aa) | Multi-step work across business apps |
| [Terminal-Bench](https://artificialanalysis.ai/evaluations/terminalbench-4-1) | Multi-step work in a terminal |

## Where I used judgement

- **Missing results.** IFBench and AA-LCR were not run on most of the newest models, and Omniscience not on many older ones. Those cells use the Progress Index instead. For code and agents I use Terminal-Bench, with the same 75%, 50% and 25% rule.
- **Older models on code and agents.** The GPT-4 models, GPT-5.1, GPT-5.2, GPT-5.4 and Claude Opus 4.5 to 4.7 have no result on any of the three tests, so they get tier 0. On the older [Terminal-Bench Hard](https://artificialanalysis.ai/evaluations/terminalbench-hard), none of them solved more than 58%. GPT-5.5 solved 60% there, and it is tier 0 here.
- **DeepSeek V4.1 Flash on RAG** gets tier 1, not 2. When it does not know an answer, it invents one 60% of the time.
- **GPT-5.6 Luna on RAG** gets tier 1, because the larger GPT-5.6 Terra already misses the tier 2 bar for facts.
- **GPT-OSS 20B on RAG** gets tier 0. Its long-document score of 35% is below the tier 1 bar on its own.
- **Extraction** has no test of its own here. IFBench is the closest, because extraction is mostly following exact instructions.
- **Your own examples matter more.** A benchmark cannot see your prompts. The report warns you when a model is a clear step down, and you should test any switch on real examples first.
