# Customer segmentation

Who would use Optioken, who would buy from Meterline, and how much of that I really know.

**This is desk research from 27 December 2026. No customer has confirmed it yet.** A statement with a link comes from that source. *(assumption)* marks my own guess. [CUSTOMER_INSIGHTS.md](CUSTOMER_INSIGHTS.md#sources) says how far each source can be trusted, and [CUSTOMER_RESEARCH_TRACKER.md](CUSTOMER_RESEARCH_TRACKER.md) shows the state of the interviews.

## The three segments

| | 1. Engineering lead or founder | 2. Independent developer | 3. Engineer with several LLM APIs |
|---|---|---|---|
| **Who** | CTO, engineering lead or technical founder at a seed or Series A company whose product runs on an LLM | One person, or a team of two or three, with a product or side project on an LLM API | Software or platform engineer who maintains a company's LLM features |
| **LLM bill per month** | $100 to $2,000 at seed, $1,000 to $20,000 at Series A, and $10,000 or more where AI is the product ([planning estimate](https://www.rho.co/blog/how-much-do-startups-spend-on-ai)) | $0 to $200 before funding ([same estimate](https://www.rho.co/blog/how-much-do-startups-spend-on-ai)) | The company's. They see the usage, but not always the invoice *(assumption)* |
| **Role** | Buys | Spreads the tool | Checks the numbers and passes them on |
| **Worth to Meterline** | High, from about $10,000 a month | Low | Indirect, because they bring segment 1 |

## 1. Engineering lead or founder

| | |
|---|---|
| **Problems** | The bill comes as a surprise, and finding the cause takes time. Of 700 engineering leaders and practitioners, 72% had an unexpected AI cost spike or bill within a year, and 79% need a day or more to trace one ([Harness](https://www.harness.io/state-of-ai-in-finops-2026)). Most of them work at larger companies, so for start-ups this is an assumption. Savings also go unused: where a model supports prompt caching, only 28% of calls read from the cache ([Datadog](https://www.datadoghq.com/state-of-ai-engineering/)) |
| **What they use today** | The provider's usage page and CSV export, a spreadsheet (more than 4 in 10 in the Harness survey), or a tool that records every call, such as Langfuse or Helicone |
| **Willingness to pay** | The analysis is free. For comparison, tools that show spending start at [$29 a month](https://langfuse.com/pricing), and one costs [$200 a month](https://www.vantage.sh/pricing) for up to $20,000 of tracked spend. For capacity they would redirect money they already spend, without a new budget. Whether they would commit to a year is open (guess G in the [tracker](CUSTOMER_RESEARCH_TRACKER.md#what-the-product-guesses)) |
| **Why they would act** | The invoice grows faster than revenue *(assumption)*, or a deadline comes: OpenAI [switches off](https://developers.openai.com/api/docs/deprecations) GPT-4o and GPT-4.1 on 14 January 2027. They want one number that they can defend in front of founders or investors *(assumption)* |
| **What would stop them** | Fear of worse answers, no time to test, and doubts about a tool whose maker sells capacity *(assumption)* |
| **Tested by** | Questions 2, 3, 4 and 12 in the [guide](CUSTOMER_INTERVIEW_GUIDE.md#twelve-questions) |

## 2. Independent developer

| | |
|---|---|
| **Problems** | They pay for every surprise themselves. One developer [wrote](https://news.ycombinator.com/item?id=48591866) that forgotten system prompt tokens led to a $340 invoice. That is one post, not a statistic |
| **What they use today** | Free calculators. [Ten LLM cost tools](https://hn.algolia.com/?dateEnd=1798329600&dateRange=custom&dateStart=1767225600&query=LLM%20cost%20calculator&sort=byPopularity&type=show_hn) were posted on Hacker News in 2026 alone. Or they start with the smallest model *(assumption)* |
| **Willingness to pay** | None for an analysis *(assumption)*. Every calculator in the [comparison](CUSTOMER_INSIGHTS.md#competitors) is free, and so is [Frugon](https://github.com/Rodiun/frugon), an open-source tool that reads request logs |
| **Why they would act** | A quick check before a launch or after a surprise, without an account |
| **What would stop them** | The amount. Half of a $200 bill is $100, and switching takes work. Optioken calls a saving under $50 a month small instead of selling it |
| **Tested by** | Questions 2, 5 and 8 |

## 3. Engineer with several LLM APIs

| | |
|---|---|
| **Problems** | Every provider prices caching, batch work and long prompts in its own way, as [PRICING_SOURCES.md](PRICING_SOURCES.md) shows. Several models are normal: more than 70% of organisations in [Datadog's data](https://www.datadoghq.com/state-of-ai-engineering/) use three or more, and the typical start-up on [OpenRouter](https://openrouter.ai/state-of-ai/2026#fig-VII.1) used four in October. They also have to show that a new model is good enough for their task, which published scores [do not settle](https://community.openai.com/t/1411375) |
| **What they use today** | Price tables, their own tests, a gateway such as LiteLLM or OpenRouter, or Frugon on their logs |
| **Willingness to pay** | They choose free or self-hosted tools themselves, and ask their lead for anything paid *(assumption)*. For comparison, LangSmith costs [$39 per seat](https://www.langchain.com/pricing) |
| **Why they would act** | A ticket: replace a model before it is switched off, or explain a cost spike *(assumption)* |
| **What would stop them** | Published scores say little about their own task, and averages hide how different their requests are *(assumption)* |
| **Tested by** | Questions 4, 6, 7, 9, 10 and 11 |

## Which segment comes first

| | Segment 1 | Segment 2 | Segment 3 |
|---|---|---|---|
| Is the bill large enough for Meterline? | Yes, where AI is the product | No | It is not theirs |
| Can they say yes? | Yes | Yes | No, but they can convince someone |
| Do they have a reason to look now? | Yes | Sometimes | Yes |
| Are they easy to reach? | No, one message at a time | Yes | Yes, in forums |

**Segment 1 comes first, because only it can become a customer.** But an engineer from segment 3 will probably check the report before anyone acts on it *(assumption)*. So every price needs a source and every step a reason. Segment 2 is the easiest to reach and brings links and readers, so I build nothing only for it. [GTM.md](GTM.md) follows this order.

## Who it is not for

- **Large companies with a FinOps team.** Two in three organisations in the [Harness survey](https://www.harness.io/state-of-ai-in-finops-2026) spend more than $250,000 a month on AI. They negotiate their prices *(assumption)*, and Optioken only knows list prices.
- **Teams whose traffic comes mostly from agents.** On OpenRouter, agents already [read 91% of their input from the cache](https://openrouter.ai/state-of-ai/2026#fig-III.5). Optioken also claims no routing savings for agents, so there is less to find.
- **People with a flat subscription** for a chat or coding assistant. They have no token bill.

## What would change this page

A real conversation. If two of three people contradict a segment, I change it here and in [GTM.md](GTM.md), and name the conversation in the commit.
