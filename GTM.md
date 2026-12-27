# Go-to-market

## Who it is for

The engineering lead, often the CTO, at a seed or Series A company with 5 to 30 engineers whose product runs on an LLM, such as support automation or document processing. They chose a frontier model at launch and now sign off its invoice. Nobody is paid to lower it. One [planning estimate](https://www.rho.co/blog/how-much-do-startups-spend-on-ai) puts such bills at $1,000 to $20,000 a month at Series A, and from $10,000 where AI is the product. Those come first. [CUSTOMER_SEGMENTATION.md](CUSTOMER_SEGMENTATION.md) compares them with two other segments.

## The moment they need it

- **The invoice.** It grew faster than the customer count, and the founder asks why. They search "reduce Claude API cost" or "prompt caching vs batch price".
- **A deadline.** OpenAI [switches off](https://developers.openai.com/api/docs/deprecations) GPT-4o, GPT-4.1 and their mini versions on 14 January 2027. Every team on them has to choose a new model before then. They search "GPT-4.1 replacement".

The deadline brings users now. The invoice brings customers: moving from GPT-4.1 to its named successor cuts a bill by about 95%, which leaves Meterline little to sell.

## Where they are

- The OpenAI developer forum, where people are [asking OpenAI to keep GPT-4.1](https://community.openai.com/t/1411375)
- r/LLMDevs and r/LocalLLaMA
- The Latent Space Discord
- Hacker News
- The TLDR AI newsletter
- Replies to @OpenAIDevs on X

## The first 100 users in 30 days

A user is someone who makes a report with their own numbers. There is no paid budget, and every number is a guess to be checked.

| What I would do | The guess behind it | Users |
|---|---|---|
| Days 1 to 14: publish "GPT-4.1 ends on 14 January: what each replacement costs". In forum threads, price the person's own case instead of dropping a link | 2,000 views, 1 in 20 clicks, 1 in 5 of those finishes | 20 |
| Days 3 to 14: find 25 active open-source projects whose default model is about to stop, and open one helpful issue in each, with the fix, a priced example and a note that I made the tool | 50 visits, 1 in 5 finishes | 10 |
| Days 5 to 25: send 60 engineering leads who have written about their LLM use a finished report of that workload, and ask what it got wrong | 1 in 4 corrects it | 15 |
| Day 15: Show HN, "Check whether OpenAI's default caching raises your bill" | 300 visits, 1 in 10 finishes | 30 |
| Days 16 to 20: post the same finding in r/LLMDevs and the Latent Space Discord, and offer it to TLDR AI | 100 visits, 1 in 10 finishes | 10 |
| All month: each shared report asks its reader "What would yours save?", also inside a blog post | The 85 users above bring 15 more | 15 |
| **Total** | | **100** |

The Show HN leads with a finding because a calculator is not news. Of ten LLM cost tools [posted there](https://hn.algolia.com/?dateEnd=1798329600&dateRange=custom&dateStart=1767225600&query=LLM%20cost%20calculator&sort=byPopularity&type=show_hn) in 2026, the best got seven points. [Frugon](https://news.ycombinator.com/item?id=48816724), which names the calls a cheaper model could handle, got 67. My finding is real: OpenAI's newest models charge 1.25x to cache prompts by default, [even text that never repeats](https://developers.openai.com/api/docs/guides/prompt-caching).

## The channel only Meterline has

Its gateway. It already sees which models each customer calls, how often and with how many tokens. So every monthly invoice can link to a report that is filled in from real traffic. Nobody types a token count, the hardest part of the form. Invoices get forwarded to finance and founders, and each report invites its reader to check another stack. No other calculator has that inbox. It would also replace an assumption, that 30% of requests are easy, with a measured number.

## A good first week

- 25 reports with the visitor's own numbers
- 8 of them find more than $1,000 a month
- 3 were started from someone else's report
- 1 person asks for a call

If many people open the calculator and few finish, I would fix the form before looking for more visitors.
