# Customer problem validation

Do the problems that Optioken solves really exist, and what would prove me wrong?

**State on 27 December 2026: no customer has validated any of them.** The brief asks for three conversations, and none has taken place. Public data shows that some of these problems exist somewhere. It cannot show that my users have them, or that they would use Optioken.

## Summary

| | Problem | Public evidence | Customer validation | Question |
|---|---|---|---|---|
| 1 | The bill comes as a surprise, and nobody can explain it | Yes, but mostly from larger companies | Pending | 2, 3 |
| 2 | Prompt caching goes unused | Yes | Pending | 9 |
| 3 | An old model stays because nobody compares | Mixed | Pending | 5, 6 |
| 4 | Simple jobs run on an expensive model | Mixed | Pending | 1, 5 |
| 5 | Nobody can say whether a cheaper model is good enough | Yes, but only from single posts | Pending | 7 |
| 6 | People do not know how many tokens they use | Only one public post | Pending | 8 |
| 7 | Savings tips overlap, so their sum is too high | Proven as arithmetic, but not as a customer's problem | Pending | 4 |
| 8 | Nobody uses batch prices | None found | Pending | 9 |
| 9 | A commitment made too early buys too much | None found | Pending | 12 |

The numbers in the last column are questions in the [interview guide](CUSTOMER_INTERVIEW_GUIDE.md#twelve-questions).

## The evidence, for and against

[CUSTOMER_INSIGHTS.md](CUSTOMER_INSIGHTS.md#sources) lists who was asked in each source, and its weak points.

**1. The bill comes as a surprise.** *For:* of 700 engineering leaders and practitioners, 72% had an unexpected AI cost spike or bill within a year, and 79% need a day or more to trace one ([Harness](https://www.harness.io/state-of-ai-in-finops-2026)). *Against:* two in three of their organisations spend more than $250,000 a month, far more than my segment. And in October only 2% of the API keys with a spend limit on [OpenRouter](https://openrouter.ai/state-of-ai/2026#fig-VII.4) reached it.

**2. Prompt caching goes unused.** *For:* in [Datadog's data](https://www.datadoghq.com/state-of-ai-engineering/), 69% of all input tokens are system prompts, which tend to repeat. Still, where a model supports caching, only 28% of calls read anything from the cache. *Against:* agents do use it. On [OpenRouter](https://openrouter.ai/state-of-ai/2026#fig-III.5) they read 91% of their input from the cache, against 27% for keys that behave like people.

**3. An old model stays.** *For:* GPT-4o was still the most common model in [Datadog's traces](https://www.datadoghq.com/state-of-ai-engineering/) from March 2026. Of 150 technical decision-makers, 23% had changed nothing within a year ([Menlo Ventures, 2025](https://menlovc.com/perspective/2025-mid-year-llm-market-update/)). *Against:* 66% of the same group had moved to a newer model of their provider. On [OpenRouter](https://openrouter.ai/state-of-ai/2026#fig-IV.10), models less than three months old handled 82% of all tokens in October.

**4. Simple jobs run on an expensive model.** *For:* the brief says so, and the [RouteLLM study](https://arxiv.org/abs/2406.18665) shows that a weaker model can answer part of the requests almost as well. *Against:* at six of ten labs on [OpenRouter](https://openrouter.ai/state-of-ai/2026#fig-V.10), traffic already gathers at the cheapest models.

**5. Nobody can say whether a cheaper model is good enough.** *For:* in an [OpenAI forum thread](https://community.openai.com/t/1411375) from October 2026, people who run GPT-4.1 write that its named successor, GPT-6 Luna, does worse on their own task, although it scores higher on published tests. Readers of a [similar tool](https://news.ycombinator.com/item?id=48816724) asked how it decides that a cheaper answer is acceptable. *Against:* one reply in the forum says that they picked the wrong model for that kind of task. And a few posts are no sample.

**6. People do not know how many tokens they use.** *For:* the brief calls this the hardest part of the form, and one developer [wrote](https://news.ycombinator.com/item?id=48591866) that a forgotten system prompt led to a $340 invoice. *Against:* [OpenAI](https://help.openai.com/en/articles/20001072-exporting-monthly-usage-details-from-the-api-usage-dashboard) and [Claude](https://support.claude.com/en/articles/9534590-cost-and-usage-reporting-in-the-claude-console) both export usage as a CSV file.

**7. Savings tips overlap.** *For:* on the app's example, four tips would claim $7,002 a month on a bill of $5,478. One after the other they save $4,343 ([ARCHITECTURE.md](ARCHITECTURE.md#how-the-cost-engine-works)). *Against:* nobody has told me that such a sum misled them.

**8 and 9. Batch prices and early commitments.** I found no public number for either one. Both stay assumptions until someone who pays a bill tells me about them.

## From problem to feature

| Problem | What Optioken does about it | Works online today? | What is missing |
|---|---|---|---|
| 1. Surprise bills | Shows what each workload costs, and gives a reason for each change | Yes | It sees an average month, so it cannot say which day or feature caused a spike |
| 2. Unused caching | Applies each provider's own rules: the price of writing, the minimum length and how long an entry lives | Yes | Cache hits are estimated from the volume, not measured |
| 3. Old models | Compares 52 models, 29 of them older ones, and names the date when a model is switched off | Yes | A reason to come back. Price alerts are built, but switched off online |
| 4. Simple jobs | Sends the easiest 30% to a small model, if the user agrees and the study covers the task | Yes | The 30% come from one study, not from the user's traffic |
| 5. Doubts about quality | Sets a bar for each kind of task from published tests, warns about a clear step down, and says to test first | Yes | It cannot try the user's own prompts, and for GPT-4.1 it often suggests the very model that the forum complains about |
| 6. Unknown tokens | Reads a usage CSV in the browser, or a description in plain words | The CSV import works. The description does not, because the AI key is missing | A real usage export and a first run with the real model |
| 7. Overlapping tips | Prices the same traffic again after every change, so each dollar counts once | Yes | – |
| 8. Batch prices | Asks which share can wait, and gives only that share the batch price | Yes | – |
| 9. Early commitment | Shows Meterline's 20% apart from the savings, and only on the bill that is left | Yes | – |

Features that answer none of these problems: the report link, its preview and the blog widget. They exist so that people pass a report on. That is guess F in the [tracker](CUSTOMER_RESEARCH_TRACKER.md#what-the-product-guesses).

## How the conversations will decide

I set these rules before the first conversation, so that I cannot bend them to fit the answers.

- **Supported:** at least two of three people describe the problem before I mention it.
- **Contradicted:** at least two say that they do not have it, or have already solved it.
- **Open:** everything else.

Three conversations cannot prove that a market exists. They can show where I am wrong. The [tracker](CUSTOMER_RESEARCH_TRACKER.md#what-the-product-guesses) says what I would change then.
