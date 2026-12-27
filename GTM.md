# Go-to-market

**This is a plan, not a result.** Every number without a link is an assumption. [UNIT_ECONOMICS.md](UNIT_ECONOMICS.md) and [METRICS.md](METRICS.md) use the same ones.

## Who it is for

- **Job:** the engineering lead, often the CTO, who signs off the LLM invoice
- **Company:** seed or Series A, 5 to 30 engineers, with a product that runs on an LLM, such as support automation or document processing
- **LLM bill:** $1,000 to $20,000 a month, a [planning estimate](https://www.rho.co/blog/how-much-do-startups-spend-on-ai) for Series A. Bills from $10,000 come first

They chose a frontier model at launch, and nobody is paid to lower its bill. [CUSTOMER_SEGMENTATION.md](CUSTOMER_SEGMENTATION.md) compares them with two other segments.

## The moment they need it

- **The invoice** grew faster than the customer count, and the founder asks why. They search "reduce Claude API cost" or "prompt caching vs batch price".
- **A deadline:** OpenAI [switches off](https://developers.openai.com/api/docs/deprecations) GPT-4o, GPT-4.1 and their mini versions on 14 January 2027. They search "GPT-4.1 replacement".

The deadline brings users now. The invoice brings customers: moving from GPT-4.1 to its named successor cuts a bill by about 95%, which leaves Meterline little to sell.

## Where they are

- **Forums:** the OpenAI developer forum, where people [ask OpenAI to keep GPT-4.1](https://community.openai.com/t/1411375), r/LLMDevs and r/LocalLLaMA
- **Discord:** Latent Space
- **Newsletter:** TLDR AI
- **Developer platforms:** Hacker News and GitHub
- **X:** replies to @OpenAIDevs

## The first 100 users in 30 days

A user is someone who makes a report with their own numbers. Nothing here is paid advertising.

| What I would do | The guess behind it | Week 1 | 2 | 3 | 4 | Users |
|---|---|---|---|---|---|---|
| Publish "GPT-4.1 ends on 14 January: what each replacement costs". In forum threads, price the person's own case | 2,000 views, 1 in 20 clicks, 1 in 5 of those finishes | 12 | 8 | | | 20 |
| Open an issue in 25 open-source projects whose default model is about to stop, with the fix and its price | 50 visits, 1 in 5 finishes | 4 | 6 | | | 10 |
| Send 60 engineering leads a finished report of the workload they wrote about | 1 in 4 corrects it | 2 | 5 | 5 | 3 | 15 |
| Day 15: Show HN, "Check whether OpenAI's default caching raises your bill" | 300 visits, 1 in 10 finishes | | | 30 | | 30 |
| Post that finding in r/LLMDevs and Latent Space, and offer it to TLDR AI | 100 visits, 1 in 10 finishes | | | 10 | | 10 |
| Each shared report asks its reader "What would yours save?" | The 85 users above bring 15 more | 2 | 1 | 5 | 7 | 15 |
| **Target** | | **20** | **20** | **50** | **10** | **100** |

The message to an engineering lead:

> Hi [name], you wrote about [workload]. With public prices I get about $[today] a month, and $[after] with batch prices and caching. Every assumption is in the report: [link]. What did I get wrong? I built the tool, and it is free.

The Show HN leads with a finding, because a calculator is not news. Of ten LLM cost tools [posted there](https://hn.algolia.com/?dateEnd=1798329600&dateRange=custom&dateStart=1767225600&query=LLM%20cost%20calculator&sort=byPopularity&type=show_hn) in 2026, the best got seven points. [Frugon](https://news.ycombinator.com/item?id=48816724), which names the calls a cheaper model could handle, got 67. My finding is real: OpenAI's newest models charge 1.25x to cache prompts by default, [even text that never repeats](https://developers.openai.com/api/docs/guides/prompt-caching).

## The channel only Meterline has

Its gateway sees which models each customer calls, how often and with how many tokens. So every monthly invoice can link to a report filled in from real traffic. Invoices reach finance and founders, and each report invites its reader to check another stack. No other calculator has that inbox.

## A good first week

- 20 reports with the visitor's own numbers
- 6 of them find more than $1,000 a month (30%)
- 2 were started from someone else's report
- 1 person asks for a call (4% of reports)
