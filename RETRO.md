# Retro

## 1. The hardest bug, and how it was found

My first version could report savings that do not exist. For 12 requests a month it promised $1.95 from prompt caching, on a bill of $1.21. For a small model that "must stay frontier" it reported savings of minus $819, and drew them in the chart as if they were a gain.

It came out because I wanted an audit before any new feature, and proof for every bug. I had Claude Code run that audit on an untouched copy.

**The first suspicion.** The cache hit rate. The code assumed that 90% of requests find their prompt in the cache, however few requests there are. That cache lasts five minutes. With 12 requests a month, almost none would.

**What was tried.** The first script that should show the bug crashed, because it used API names where this engine wanted display names. The second one showed that the hit rate was only half of the problem. The chart said "model switch: -$1.21, caching: +$1.95". The engine had moved the workload to a model that costs twice as much, and then counted a discount on that higher price as a saving. A better hit rate would have made the numbers smaller and left the mistake in place.

**What worked.** Changing what a saving is. The engine now prices the same traffic five times: as it runs today, and again after each of the four changes. A saving is the difference between two neighbouring prices, and no change may raise the bill. The hit rate follows from the number of requests and how long the cache lasts. One test prices 1,500 random workloads and checks that no saving is negative and that the parts add up to the total.

**What I take from it.** Ask what a number means before you improve how it is calculated.

## 2. A decision I reversed

The first version used plain JavaScript in the browser, and its README defended that choice: a small form does not need a TypeScript build step. I reversed it the same day.

The audit showed why. The page scripts were the least checked code in the project: no types, no linter, and only a browser script that somebody had to run by hand. That is also where a real bug was. A draft saved in the browser could name a model that had been removed since, and then the whole page stopped loading. The code had treated a saved draft as its own data. In fact an older version of the app wrote it, so it is unknown input, just like a request to the server. The server had checked its input strictly from the start.

The argument for plain JavaScript was the missing build step, but the build takes two seconds.

So the page code is TypeScript now. Its `clean()` function accepts `unknown` and returns a valid draft, and its tests include a draft from an older version. What I kept is that the server renders every report, so a shared link shows its numbers even before a script has loaded. I also kept a framework out, because the calculator has one list of workloads and little else to manage.

The price is that the built files are in git, so that the server does not need Node. CI builds them again and fails if they differ.

## 3. How the intake prompt evolved

This is the example from the brief, and it broke the first version:

> We run a support bot on GPT-4-class models, about 40k chats a month, long system prompt, and a nightly job that tags 200k tickets.

The first prompt asked for the number of requests per month. The answer 200,000 passed every check, but a nightly job of 200,000 tickets is about 6 million a month. The bill for that workload would have been 30 times too small, and nothing on the page would have shown it. The first version also asked the model to list the values it had guessed. An empty list passed, even next to invented numbers.

The fix for both was to ask for less. The model no longer converts anything. It returns the number, its period ("day") and the exact words it read them from. Code does the rest:

- It multiplies: 200,000 x 365 / 12 = 6,083,333.
- It looks for the quote in the visitor's text, and for the number in the quote.
- If either is missing, the value is marked as a guess, and the visitor has to confirm it.

On 26 December the rule became stricter. "40k chats" could still be read as 40,000 a day and count as a fact. Now the quoted words have to name the period too.

OpenAI has refused every call so far, because my account has no credit, so the real model has never answered this prompt. All of these faults were found by giving the code made-up answers. What the real model would get wrong is still open. `scripts/try_intake.py` holds eight inputs for that first run.

## 4. How I used AI coding tools

**Which ones, and for what.** I used three, and they wrote nearly all of the code.

- OpenAI Codex wrote the first version on 25 December, in six commits.
- Claude Code audited it, rebuilt the engine, the server and the pages, wrote the tests, did the research and drafted the documents, including this one.
- ChatGPT reworked a second copy of the project on 26 December, Optioken-Plus. Its blog widget and its stricter check of periods are in this version, written again in the style of the rest. Its price for Gemini 3.8 Flash is not. That price was right on the day, but it doubles on 1 January, and the reports show savings for a year.

My part was the goal, the rules and the decisions: audit first, prove every bug, take every price from an official page, keep the git history truthful, and label everything that is made up.

**What I did not trust them with.** Prices, because a model repeats old ones with confidence. Each was read from the provider's page, and a test fails if `PRICING_SOURCES.md` and the engine differ. Arithmetic, so no AI calculates a cost in this app. And facts about people, such as interviews and working hours.

**When they were wrong.** Codex gave OpenAI's batch discount as 40% and Google's and Groq's as zero. All three are 50%. All 18 of its tests passed, because they compared the code with its own numbers. It only showed when a second tool checked every number against the official pages. Claude Code was wrong too. Its first rate limiter could put every visitor into one bucket, so a single busy person would have blocked everyone. A test caught that. Its code also wrote an API key into the log if the key had been pasted with a line break. That only came out on the last day, when I asked for a check of everything around the keys.

**One mistake I caught myself.** The drafted documents said "we", as if a team had built this app. I work on it alone. I had that corrected on 27 December ([`cde9d15`](https://github.com/Moun7sh/Optioken/commit/cde9d15), [`f7d7332`](https://github.com/Moun7sh/Optioken/commit/f7d7332)).

## 5. Self-rating

| | 1 to 10 | Why |
|---|---|---|
| Discipline | 4 | I started four days after the assessment opened, committed on three days instead of five, and did not write down my hours. |
| Code quality | 7 | The code is typed, linted and covered by 536 tests on every push, but AI tools wrote nearly all of it, so this number depends on how well I can explain it. |
| Design sense | 7 | The report answers the main question in its first line and works on a small phone, in dark mode and with a keyboard, but no outside user has tried it yet. |
| Problem-solving | 7 | All 17 bugs of the first audit were reproduced before they were fixed, but a crash on very small bills got past 419 tests and reached the live site. |
| Product thinking | 5 | The app says so when there is nothing to save, but what I know about customers comes from public reports and not from a single conversation. |

**What worked** were the random inputs, which found faults that nobody had thought of, and one file for all prices, which a test compares with my sources.

**What is still open:** the AI helper has never met the real model, no real email has been sent, and no customer has told me whether this problem is worth solving. The first two only need credit at OpenAI and a valid Resend key. The third needs conversations.

The two low numbers have the same cause. I started late, so the work that depends on other people was left for the last day. Next time I would write to possible customers on the first day, before writing any code, and commit small pieces every day.
