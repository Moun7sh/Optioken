# Customer insights

## Feedback from customers

**None so far.** No real conversation has taken place yet, and the samples in [CUSTOMER_CONVERSATIONS.md](CUSTOMER_CONVERSATIONS.md) are mock interviews. What a real person says replaces a sample there, and this section says what follows from it.

Everything below is desk research from 27 December 2026. Public reports and posts are not interviews. *(assumption)* marks my own guess.

## What I learned, and what follows from it

1. **The first saving needs no new model.** Where a model supports prompt caching, only 28% of calls read anything from the cache ([Datadog](https://www.datadoghq.com/state-of-ai-engineering/)).
   *What follows:* the engine already starts with batch prices and caching. My messages should do the same, because "you may save without changing your model" is easier to accept *(assumption)*.
2. **Price alone rarely makes a team leave its provider.** Within a year, 11% of builders changed provider, while 66% moved to a newer model of the same one ([Menlo Ventures, 2025](https://menlovc.com/perspective/2025-mid-year-llm-market-update/)).
   *What follows:* the app keeps a near tie with the current provider, and people can leave providers out. In interviews I ask what caused the last change, not whether someone would like to save money.
3. **A better test score does not settle it.** Whenever "cheapest that works" is enough, Optioken moves GPT-4.1 to GPT-6 Luna, OpenAI's named successor: it scores higher and costs about 95% less. In an [OpenAI forum thread](https://community.openai.com/t/1411375), people who run GPT-4.1 write that Luna does worse on their own task. Readers of a [similar tool](https://news.ycombinator.com/item?id=48816724) also asked how it knows that a cheaper answer is good enough.
   *What follows:* this is the largest gap in the product. The report says to test first, but it cannot test for you. If question 7 confirms it, a small comparison on the user's own prompt comes next.
4. **Agents are the wrong place to start.** On [OpenRouter](https://openrouter.ai/state-of-ai/2026#fig-III.5) they already read 91% of their input from the cache. Keys that behave like people reach 27%.
   *What follows:* I look first for support, search and document products.
5. **A calculator is not news.** A [search](https://hn.algolia.com/?dateEnd=1798329600&dateRange=custom&dateStart=1767225600&query=LLM%20cost%20calculator&sort=byPopularity&type=show_hn) finds ten LLM cost tools posted on Hacker News in 2026, and the best one got seven points. [Frugon](https://news.ycombinator.com/item?id=48816724), which names the calls that a cheaper model could handle, got 67.
   *What follows:* the launch leads with a finding. This research also corrected [GTM.md](GTM.md), which had missed Frugon.
6. **OpenAI's own commitment brings capacity, not a lower price.** Its [Reserved Tier](https://openai.com/api-reserved-tier/) is for Enterprise customers and is used up at list prices. Azure does give a [discount](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/provisioned-throughput-billing) for a month or a year.
   *What follows:* there is room for Meterline below the enterprise level, if small teams want to commit at all. Question 12 tests that.
7. **The bill depends on the product more than on the stage.** One [planning estimate](https://www.rho.co/blog/how-much-do-startups-spend-on-ai) gives a seed company $100 to $2,000 a month, but $10,000 or more to a company of any stage whose product is AI.
   *What follows:* the $10,000 bill in [UNIT_ECONOMICS.md](UNIT_ECONOMICS.md) only fits the second group, so [GTM.md](GTM.md) now starts there.

## Competitors

These pages were checked on 27 December 2026. "Not stated" means that the answer was not found there.

| Tool | What it does | What it needs first | Does it name a cheaper model that is good enough? | Price |
|---|---|---|---|---|
| Consoles of [OpenAI](https://help.openai.com/en/articles/20001072-exporting-monthly-usage-details-from-the-api-usage-dashboard) and [Claude](https://support.claude.com/en/articles/9534590-cost-and-usage-reporting-in-the-claude-console) | Show past usage and cost, with a CSV export | An account there | Not stated. Each one shows only its own usage | Included |
| [TokenHubs](https://tokenhubs.dev/) | Compares the monthly cost of one workload across providers and shares it as a link | Token counts | No, it compares prices. It leaves out what writing to a cache costs | Free, with affiliate links |
| [LLM Cost Calculator](https://llmcost.pitropatro.com/) | Prices requests and agent runs on 48 models, with caching, batch and long prompts | Token counts | Partly. It groups models as flagship, mid or small, without test scores | Free |
| [Frugon](https://github.com/Rodiun/frugon) | Reads your request logs on your own computer and says which calls could move | Logs in OpenAI's format, or its local proxy | Yes, by a public ranking. It can also run your own prompts through both models. Its README names no caching or batch prices | Free, open source |
| [Langfuse](https://langfuse.com/pricing), [Helicone](https://www.helicone.ai/pricing) | Record every call with its cost | A change in your code, then some traffic | Not stated for Langfuse. Helicone's gateway [says](https://docs.helicone.ai/guides/cookbooks/cost-tracking) that it lowers costs through routing | Free to start, then from $29 and $79 a month |
| [OpenRouter's Auto Router](https://openrouter.ai/docs/guides/routing/routers/auto-router), [Not Diamond](https://www.notdiamond.ai/pricing) | Choose a model for every single request | Your traffic, or a connection to your gateway | Yes, for each request | [5.5%](https://openrouter.ai/pricing) when you buy credits; $0.05 per million tokens routed |
| [Vantage](https://www.vantage.sh/pricing) | Shows, forecasts and watches cloud and [AI spending](https://www.vantage.sh/integrations/openai) | Access to your accounts | Not stated | Free up to $2,500 of tracked spend, $30 a month up to $7,500, $200 up to $20,000 |
| [Argmin AI](https://argminai.com) | Improves a company's LLM system as a service, checked with tests | An audit | Yes, as part of the work | Not stated |
| **Optioken** | Plans batch, caching, model and routing for a whole stack | A few numbers or a usage CSV, no account | Yes, by published tests for each kind of task | Free |

**Where the others are better.** Frugon, Langfuse and Helicone work with real requests, while Optioken works with averages. Frugon can try your own prompts. The LLM Cost Calculator prices the growing prompts of an agent step by step. Another [calculator](https://3ammarketer.com/data/model-pricing/calculator) covers 452 models with a dated price history. A router saves money on every request without further work.

**Not found on any of these pages.** One plan with all four changes in which each dollar counts once, and a quality bar for each kind of task with a source for every score.

**Alternatives to Meterline's offer.** OpenAI's Reserved Tier and Azure's reservations (insight 6), and a contract negotiated with a provider *(assumption)*.

## Sources

| Source | What it measured | Weak point |
|---|---|---|
| [Datadog](https://www.datadoghq.com/state-of-ai-engineering/), State of AI Engineering 2026 | LLM traffic of more than 1,000 of its customers, up to March 2026 | Only companies that pay for monitoring |
| [OpenRouter](https://openrouter.ai/state-of-ai/2026), State of AI 2026 | All traffic through its gateway, up to 30 November 2026 | People choose a gateway because they like to change models |
| [Harness](https://www.harness.io/state-of-ai-in-finops-2026), State of AI in FinOps 2026 | Survey of 700 engineering leaders and practitioners in five countries, May and June 2026 | Mostly large companies, and Harness sells cost tools |
| [Menlo Ventures](https://menlovc.com/perspective/2025-mid-year-llm-market-update/), 2025 mid-year update | Survey of 150 technical decision-makers, June and July 2025 | A year and a half old, by an investor in AI companies |
| [Rho](https://www.rho.co/blog/how-much-do-startups-spend-on-ai), November 2026 | Planning estimates built from public data and list prices | Not a survey. Rho sells banking to start-ups |
| Hacker News | Single public posts and comments | A few voices. I name nobody and quote nobody |
| Price lists and documentation of the tools | What a tool asks for and costs | They show a price, not what customers are willing to pay |
