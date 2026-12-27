# Retro

> [YOU: Claude Code drafted this page from what happened in this project. Correct it, put it in your own words, fill in every "YOU" and delete this note.]

## 1. The hardest bug, and how we found it

The first version could report savings that do not exist. For 12 requests a month it promised $1.95 from prompt caching, on a bill of $1.21. For a small model that "must stay frontier" it reported savings of minus $819, and drew them in the chart as if they were a gain.

**What we suspected.** The cache hit rate. The code assumed that 90% of requests find their prompt in the cache, however few requests there are. That cache lasts five minutes. With 12 requests a month, almost none would.

**What we tried.** Claude Code reproduced it on an untouched copy before changing anything. The first script crashed, because it used API names where this engine wanted display names. The second one showed that the hit rate was only half of the problem. The chart said "model switch: -$1.21, caching: +$1.95". The engine had moved the workload to a model that costs twice as much, and then counted a discount on that higher price as a saving. A better hit rate would have made the numbers smaller and left the mistake in place.

**What worked.** Changing what a saving is. The engine now prices the same traffic five times: as it runs today, and again after each of the four changes. A saving is the difference between two neighbouring prices, and no change may raise the bill. The hit rate follows from the number of requests and how long the cache lasts. One test prices 1,500 random workloads and checks that no saving is negative and that the parts add up to the total.

## 2. A decision we reversed

The first version used plain JavaScript in the browser, and its README defended that choice: a small form does not need a TypeScript build step. We reversed it the same day.

The audit changed our mind. The page scripts were the least checked code in the project: no types, no linter, and only a browser script that somebody had to run by hand. That is also where a real bug was. A draft saved in the browser could name a model that we had removed since, and then the whole page stopped loading. We had treated a saved draft as our own data. In fact an older version of the app wrote it, so it is unknown input, just like a request to the server. The server had checked its input strictly from the start.

The argument for plain JavaScript was the missing build step. We measured it, and the build takes two seconds.

So the page code is TypeScript now. Its `clean()` function accepts `unknown` and returns a valid draft, and its tests include a draft from an older version. What we kept is that the server renders every report, so a shared link shows its numbers even before a script has loaded. We also kept a framework out, because the calculator has one list of workloads and little else to manage.

The price is that the built files are in git, so that the server does not need Node. CI builds them again and fails if they differ.

## 3. How the intake prompt evolved

This is the example from the brief, and it broke the first version:

> We run a support bot on GPT-4-class models, about 40k chats a month, long system prompt, and a nightly job that tags 200k tickets.

The first prompt asked for the number of requests per month. The answer 200,000 passed every check, but a nightly job of 200,000 tickets is about 6 million a month. The bill for that workload would have been 30 times too small, and nothing on the page would have shown it. The first version also asked the model to list the values it had guessed. An empty list passed, even next to invented numbers.

We fixed both by asking for less. The model no longer converts anything. It returns the number, its period ("day") and the exact words it read them from. Code does the rest:

- It multiplies: 200,000 x 365 / 12 = 6,083,333.
- It looks for the quote in the visitor's text, and for the number in the quote.
- If either is missing, the value is marked as a guess, and the visitor has to confirm it.

We have no OpenAI key yet. So we found this by giving both versions the same made-up answers, not by watching the real model fail. `scripts/try_intake.py` holds seven inputs for the first live run.

[YOU: Run it, and write here what the real model got wrong and what you changed.]

## 4. How we used AI coding tools

**Which ones, and for what.** OpenAI Codex wrote the first version on the morning of 25 December, in six commits. Claude Code then audited it, rebuilt the engine, the server and the pages, wrote the tests and drafted the documents, including this one. On 26 December ChatGPT reworked a second copy of the project, Optioken-Plus, and Claude Code compared the two. Its blog widget and its stricter check of periods are in this version, written again in the style of the rest. Its price for Gemini 3.8 Flash is not. That price was right on the day, but it doubles on 1 January, and our reports show savings for a year. My part was the goal and the rules: audit first, prove every bug, take every price from an official page, keep the git history truthful, and invent no interviews or results.

**What we did not trust them with.**

- Prices. A model repeats old prices with confidence. Each one was read from the provider's page, and a test fails if `PRICING_SOURCES.md` and the engine differ.
- Arithmetic. No AI calculates a cost in this app.
- Facts about people. The tools left interviews, hours and self-ratings blank.

**When they were wrong.** Codex gave OpenAI's batch discount as 40% and Google's and Groq's as zero. All three are 50%. It looked plausible, and all 18 of its tests passed, because they compared the code with its own numbers. The mistake only showed when a second tool checked every number against the official pages. Claude Code was wrong too. Its first rate limiter could put every visitor into one bucket, so that a single busy person would have blocked everyone. A test caught that. Its report page called a stack "already efficient" while showing how to save $3,750 a month on it. And a workload that cost less than a cent a month got an error page. 398 passing Python tests had missed that, because none of them tried so small a bill.

[YOU: Add one mistake that you caught yourself: what the tool said, how you noticed, and what you did about it.]

## 5. Self-rating

[YOU: Replace each row with your own number and one sentence. The facts are here to help you judge, and some of them count against us.]

| | 1 to 10 | Facts to weigh |
|---|---|---|
| Discipline | [YOU] | Development started on 25 December, four days after the assessment opened. The brief asks for commits on five days, and this history cannot have more than three. The build log says so. |
| Code quality | [YOU] | Python and TypeScript are typed, linted and tested, and the engine is a set of plain functions. AI tools wrote nearly all of it, so the real question is how much of it you can explain and change. |
| Design sense | [YOU] | The report answers the main question in its first line, works on a 320-pixel phone and in dark mode, and can be used from the keyboard. No outside user has tried it yet. |
| Problem-solving | [YOU] | We reproduced each bug before we fixed it, and the audit's 17 are closed. Some answers came from reading provider documentation closely, such as who pays to write to a cache. |
| Product thinking | [YOU] | The app says so when there is nothing to save. It has not been shaped by a single customer conversation yet. |
