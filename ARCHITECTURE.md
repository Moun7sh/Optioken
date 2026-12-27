# Architecture

Optioken is one small web server. It renders the pages, prices the workloads and keeps reports in Postgres. AI has a single job, which is filling in the form from a sentence, and everything else works without it.

## System diagram

```mermaid
flowchart TD
    visitor([Visitor]) -->|types numbers| form["Form<br>TypeScript, draft kept in the browser"]
    visitor -->|describes the workload| parse["POST /parse<br>hourly limit, then daily $5 budget"]
    parse -->|"text"| luna["GPT-6 Luna<br>copies facts, with quotes"]
    luna -->|"JSON"| check["Schema and quote checks"]
    check -->|draft with guesses marked| form
    parse -.->|AI off, over budget or failed| form
    visitor -->|opens a usage CSV| csv["Usage import<br>read in the browser, never uploaded"]
    csv -->|draft with guesses marked| form
    form -->|confirmed by the visitor| engine["POST /reports<br>validation, then the cost engine"]
    engine --> db[("Postgres<br>reports, leads, counters")]
    db --> page["/r/id<br>public report"]
    db --> image["/image/id<br>link preview with the savings"]
    page -->|email, optional| lead["POST /lead/id"]
    lead --> db
    lead --> resend["Resend<br>email with the report link"]
    cron["Daily price check"] --> db
    cron --> resend
    page -->|shared link| next([Next visitor]) --> form
    db --> embed["/embed/id<br>short version for blog posts"] --> next
```

| Where | What it does |
|---|---|
| `app.py` | Routes, security headers and error pages |
| `optioken/catalogue.py`, `tiers.py` | 52 models with their prices and test scores, and the quality bars |
| `optioken/engine.py` | All cost arithmetic |
| `optioken/advice.py` | Explains a plan in sentences: steps, reasons, warnings and assumptions |
| `optioken/report.py` | Adds up all workloads, and words the result |
| `optioken/words.py` | Number formats and names that the pages, emails and image share |
| `optioken/intake.py` | The only AI call |
| `optioken/store.py`, `limits.py` | Database, rate limits and the AI budget |
| `optioken/mail.py`, `alerts.py` | Email and price-drop alerts |
| `web/src` | The browser code, built into `static/` |

## From a sentence to a report

1. A visitor describes what they run, or skips this and opens a usage file or fills in the form.
2. `POST /parse` checks the text length and the visitor's hourly limit. It then sets aside the most this call can cost from the day's $5.
3. GPT-6 Luna copies the facts into a strict JSON schema, each with the words it came from.
4. Code checks the schema, looks up every quote in the text, converts volumes to a month and marks the rest as guesses. A volume counts as a fact only if its quote also names the period. `PROMPTS.md` has the details.
5. The browser shows the draft. No cost appears until the visitor confirms it. The draft stays in the browser, so a reload loses nothing.
6. `POST /reports` validates the workloads again, because anyone can call it, and the engine prices them.
7. The finished report is saved as a snapshot under a random 128-bit id. It keeps the prices and words it was made with, so a shared link never changes. Sending the same form twice gives the same report.
8. `/r/{id}` is finished HTML, `/image/{id}` is its link preview, and `/embed/{id}` is a short version that `static/embed.js` puts into a blog post. None of them holds personal data, so a CDN may keep all three.
9. A visitor can leave an email address. It goes into a separate table, and Resend sends the link.
10. Once a day the server prices watched reports again, and writes to people whose stack became at least 5% cheaper.

## From a usage file to a draft

A visitor can also choose the usage CSV from their OpenAI or Claude console. `web/src/usage.ts` reads it in the browser, so the file never reaches the server. It adds up the rows and drafts one workload per model, which the visitor checks like an AI draft.

**I have not tried a real export yet.** Neither provider documents the columns. The names in the code come from the sample files of [one independent tool](https://tools.finitizer.com/ai-usage-analyzer), and [two](https://nanobook.cc/ai-api-cost-calculator/) [others](https://github.com/framp/claude-cost-analyzer) use nearly the same ones. A file without a model or token column that the code knows gets a message, not a draft.

| What the file does not say | The rule |
|---|---|
| The task and the quality bar | Guess, mark the guess, and show no costs until the visitor confirms |
| How many requests, in a Claude file | Ask the visitor, then divide the file's tokens by the answer |
| What a whole month looks like | Take 28 to 31 days as a month, and scale anything else |
| How much of the prompt repeats | Use the share that came from the cache. It is a lower limit, because a repeated prompt can miss the cache |
| Prices | Use those in the catalogue, and name the models it lacks with their share of the tokens |

Batch jobs become a workload of their own, because they already cost half. So do OpenAI's Flex requests, which cost the same as batch. Faster tiers cost more, but the app prices them as standard, so today's cost comes out too low for that traffic.

## How the cost engine works

It prices the same traffic five times: as it runs today, then after each change. A saving is the difference between two neighbouring prices, so no dollar can be saved twice. This is the first workload of the [example report](README.md#screenshots), at prices of 26 December 2026:

| Step | Monthly cost | Saving |
|---|---|---|
| Claude Sonnet 4.6, as it runs today | $2,070.00 | |
| 1. Batch: nothing here can wait | $2,070.00 | $0 |
| 2. Cache the 2,800 tokens that repeat | $1,220.76 | $849.24 |
| 3. Move to GPT-6.2 Sol | $781.92 | $438.84 |
| 4. Send the easiest 30% to GPT-6 Luna | $559.55 | $222.37 |

Priced one at a time, the four changes would claim $7,002 a month on the example's $5,478 bill. In sequence they save $4,343.

**Why this order.** It goes from least to most work and risk. Batch and caching change how you pay, and the same model still answers. A new model needs testing. Routing needs testing and new infrastructure. A team that stops after any step keeps exactly the savings shown up to there.

**Rules that keep savings honest**

- A request gets the batch or the cache discount, never both, unless the provider's price list combines them.
- Caching that a provider already does by default is part of today's cost, so it never counts as a saving. If today's bill differs from the plain list price, the report names both.
- Cache hits follow from traffic. If requests come further apart than the cache lifetime, caching saves nothing. Misses pay the write price.
- A model has to meet the user's bar for that kind of task (`MODEL_TIERS.md`), fit twice the average prompt, and be a current model.
- Switching must save at least 5% and at least a cent. Near ties stay with the user's provider.
- Routing is counted only if the user allows it, and only for tasks the RouteLLM study covers.
- Meterline's flat 20% is applied to the bill that is left, and shown apart from every total.

**How wrong can it be?** These are the assumptions that matter, and what the example would still save if each were too kind:

| Assumption | Too kind if | Example saves, instead of $4,343 |
|---|---|---|
| 30% of requests are easy ([RouteLLM](https://arxiv.org/abs/2406.18665)) | only 10% are | $4,195 |
| Up to 95% of requests find the cache warm | only 50% do | $3,792 |
| New models write answers of the same length | they write twice as much | $3,734 |
| All three at once | | $2,886 |

The largest risk is not in the table. A benchmark cannot tell whether a cheaper model is good enough for your prompts, so the report says to test it first.

## Why this stack

- **TypeScript without a framework in the browser.** There are two pages: a form and a document. The report is complete HTML before any script runs, so link previews, printers and people without JavaScript get the same numbers. The whole home page is about 16 KB compressed. The price is that dialogs, lists and drafts are written by hand.
- **Python on the server.** The first version of the engine and API was already Python, and Pydantic checks the form, the AI's answer and lead details in one style. The price is two toolchains, and a few formatting rules that exist in both languages.
- **Postgres online, SQLite on a laptop.** Every query is one statement that both understand, and CI runs the tests on both. Reports, leads and limits survive restarts and are shared between servers, while a new contributor needs no database.
- **Vercel, with a Dockerfile as the way out.** The app keeps nothing in memory that matters, so it runs as a function or as a container.
- **Resend for email.** One HTTP call, so no library. Its idempotency keys stop double sends.

## Keeping AI cost and latency bounded

- **Cost per call.** At most 1,800 characters in and 4,000 tokens out, thinking included. A token is at least one byte, so the size of the request in bytes is an upper limit for its tokens. At GPT-6 Luna's highest prices a call costs at most $0.0043. A typical one should cost about $0.0006.
- **Cost per day.** Before each call the server sets aside the highest possible cost of both attempts in one database statement, so simultaneous requests cannot pass $5 together. After the call it gives back what was not used. An attempt that failed counts as the most it can cost, because OpenAI may still bill for it.
- **When the $5 is gone.** Visitors read "The AI helper has used its budget for today and is back tomorrow. Please fill in the form below instead." Everything else keeps working. The budget resets at midnight UTC.
- **A second lock.** Use a separate OpenAI project with its own [monthly spend limit](https://developers.openai.com/api/docs/guides/spend-limits), in case the key leaks or this code is wrong.
- **Latency.** Low reasoning effort and a 20-second timeout. A short problem at OpenAI gets one more attempt, and all of it ends after 25 seconds. The form stays usable while the AI reads. Calculating a report never waits for AI.

## Abuse and privacy

| Risk | Protection |
|---|---|
| One visitor floods the site | 12 AI drafts, 12 lead forms and 90 reports an hour for each IP address. IPv6 is counted per /64 block |
| Faked addresses | The app trusts `X-Forwarded-For` only as far as `TRUSTED_PROXIES` says |
| Someone floods another person's inbox | 3 emails a day for each recipient, and nothing a visitor types is sent to anyone but Meterline |
| Huge requests | Reading stops at 16 KB |
| Bots | A hidden field that only bots fill in |
| Leaking who made a report | Email, company and role are in another table and never reach the page |
| Knowing more than necessary | Limits store only a keyed hash of an address, and delete it after the hour or day. OpenAI is told not to store descriptions |
| Changing one's mind | Every email has a link that deletes the sender's details |
| Script injection | Templates escape everything, and a content security policy allows only the app's own files |
| Another website frames these pages to trick a visitor | Browsers refuse. Only `/embed/{id}` may appear elsewhere, and it has no scripts and no forms |

A public report is unlisted, not secret: anyone with the link can read the models, volumes and savings. The form says so above the button.

## At 10,000 reports a day

That is 7 reports a minute on average, and perhaps one or two a second at peak. Pricing one takes about 2 ms, so computing is not the problem. These would break, in this order:

1. **The AI budget.** 10,000 descriptions at $0.0006 come to $6 a day. I would first reuse the draft when the same text comes in again, then raise the cap on purpose.
2. **Email.** Resend's [free plan](https://resend.com/pricing) sends 100 a day. If one visitor in ten leaves an address, that makes 1,000. That means a paid plan, and a queue so that a slow Resend never holds up a visitor.
3. **Storage.** A report takes about 8 KB, so 80 MB a day fills a free database in one to two weeks ([500 MB at Supabase](https://supabase.com/pricing), [1 GB at Neon](https://neon.com/pricing)). I would delete reports nobody opened for 90 days, unless someone left an email address.
4. **Price alerts.** One request goes through every watched report, and Vercel stops a function after [300 seconds](https://vercel.com/docs/functions/limitations) on the free plan. The job would take the watchers in batches and remember where it stopped.
5. **Database connections.** Each query opens its own connection through the provider's pooler. That is simple and safe for functions, but it takes about 70 ms on the live site (measured on 26 December 2026), and saving a report needs two queries. I would keep a small pool of open connections on each server instead.
6. **Link previews.** Drawing one takes about 70 ms, and the CDN keeps it for a day. If previews become the main load, I would draw each once when the report is saved.

The engine, the snapshots and the cached pages would stay as they are.
