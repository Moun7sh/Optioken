# Build log

The assessment opened on 21 December 2026 and closes on 27 December at 11:59 PM IST. We started development on 25 December. This repository therefore has commits on fewer days than the five the brief asks for, and the log says so instead of hiding it. Every commit has its real date. The short codes below are commits: `git show 6f16c6e` opens one. All times are in IST. Git shows the first six commits in UTC, so its 04:29 is 09:59 here.

## Day 1 — 2026-12-21
**Hours worked:** 0 — the assessment opened today, but we had not started development.

## Day 2 — 2026-12-22
**Hours worked:** 0 — the assessment was open, but we had not started development.

## Day 3 — 2026-12-23
**Hours worked:** 0 — the assessment was open, but we had not started development.

## Day 4 — 2026-12-24
**Hours worked:** 0 — the assessment was open, but we had not started development.

## Day 5 — 2026-12-25
**Hours worked:** Not tracked. The commits run from 09:59 to 22:19, with two gaps of about three hours.  
**Shipped today:** The app, from its first line of code to its first deployment.

- **Setup and first version:** We set up the repository with automatic checks. By 13:21 we had a first version with the calculator, public reports, link previews, lead capture and an AI intake on the server.
- **First audit:** We measured that version against the brief. It earned 41 of 100 points, and we reproduced 17 bugs, so we rebuilt most of it the same day.
- **Architecture:** We designed three separate parts: a Python server that renders the pages, a cost engine that never uses AI, and page scripts in TypeScript.
- **Cost engine and catalogue:** We implemented the engine again on verified prices and published test scores (`6f16c6e`). It prices a workload again after every change, so each saved dollar counts once. In the evening we added 19 older models, which makes 52 (`0121676`).
- **Database and reports:** We developed the storage for reports, contacts and limits on Postgres, with SQLite for local work (`cd2c2f5`).
- **AI intake:** We designed it to quote the text for every value, so that guesses are visible (`f36ab7b`). When the AI fails, the form still works by hand.
- **Frontend:** We rebuilt the calculator and the report pages in TypeScript (`4b8c814`) and added an import for usage exports (`d6c09bb`).
- **Testing:** We tested on SQLite, on Postgres 17 and in Chrome, with 419 automated tests by the evening. Lighthouse and axe ran against a local copy.
- **Integration:** We integrated OpenAI and Resend, but without keys. The AI helper and email have only talked to stand-ins.
- **Deployment:** Nothing was on GitHub until the evening. At 21:51 we pushed all commits so far together, and CI passed on its first run. At about 22:30 the app went online at Vercel, still without a database, so it could not save reports.
- **Documentation:** We wrote first versions of all required documents. The customer conversations are an empty form, because we have not held any. In the evening the app took its repository's name, Optioken (`0d43647`). Until then it was called TokenPilot.

**Learned:** Savings overlap. Priced one at a time, the four changes would claim $7,002 on the example's $5,478 bill. In sequence they save $4,343. OpenAI's newest models charge extra to cache prompts by default, even for text that never repeats. And when `vercel.json` names no framework, Vercel packs the source files as a website and still reports success (`c8a3017`).

**Stuck on:** Test runs that hung now and then. On Windows, a browser that drops its connection can keep Python's test server from ever stopping. A time limit fixed it (`27c522f`). Still open: the missing keys, and a real usage export. The import has only seen sample files.

**Tomorrow:** Connect a database, add the keys, run the seven prompt cases against the real model, measure Lighthouse on the live site and hold the first customer conversation.

## Day 6 — 2026-12-26
**Hours worked:** Not tracked. The commits run from 15:38 to 17:46.  
**Shipped today:** A live site that saves its reports, and the fixes from a second audit.

- **Database and deployment:** We connected a free Neon Postgres database. Since 15:24, https://optioken.vercel.app saves reports.
- **Bug fixes and edge cases:** We audited the whole project a second time and found a crash that was also live: a workload costing less than a cent a month got an error page instead of a report. We also removed moves that saved nothing and reasons that were not true (all in `fb805ca`).
- **AI intake:** A reading without a stated period now counts as a guess (`4373572`), and an absurd volume is refused instead of causing an error (`4349da7`).
- **New feature:** We developed a widget that shows a report in a blog post with one script tag (`8cd44fe`). The widget and the stricter check of periods started in Optioken-Plus, a second copy of this project. We compared the two and wrote both parts again for this one. `RETRO.md` says how the copy was made.
- **Testing:** 438 automated tests pass. A new one builds 500 random reports. Apart from the tests, a script worked out 12,000 random workloads a second way and agreed with the engine on every amount.
- **Integration:** The AI helper, email and price alerts are built but still switched off online, because there are no OpenAI and Resend keys. The site now promises price alerts only while it can send them (`5e7c9d5`).
- **Verification:** We compared the prices of all 52 models with the official pages again, and none had changed. A script used the live site in a real browser like a stranger would, and `scripts/check_live.py` repeats the most important checks (`5a5db38`). Lighthouse for mobile gave the site 93 to 100 for performance, and 100 for accessibility and best practices.
- **Documentation:** `UNIT_ECONOMICS.md` now has a conservative, a base and an optimistic case. `LAUNCH.md` holds a launch post that is not published yet.

**Learned:** Vercel gives new variables only to new deployments, so the site kept saying that its database was not answering until it was deployed again. The free database falls asleep: after seven quiet minutes, the first answer took 1.4 seconds instead of about 0.7. Each query takes about 70 ms online, where our architecture page had claimed a few milliseconds. And 419 passing tests missed the crash, because none of them had a bill under a cent. Random workloads found it within seconds.

**Stuck on:** Nobody has seen the AI helper or email work with the real services yet. We have not held a customer conversation either.

**Tomorrow:** The last day. Add the keys, run the seven prompt cases on the real model, send a first real email, hold three customer conversations and submit before 11:59 PM.

## Day 7 — 2026-12-27
**Hours worked:** Not tracked. The first commit is from 09:10.  
**Shipped today:** So far, only documents. We completed what `RETRO.md` says about Optioken-Plus and rewrote this log by area. The rewrite corrects a mistake: the first six commits of 25 December stood here five and a half hours too early. We cleaned up the messages of 52 commits, which gave those commits new IDs but the same dates (`a4d3a8b`). And we added `DEVLOG.md`, because the submission form asks for it. All 439 tests pass.

**Learned:** Git shows each commit in the time zone of the computer that made it. Our first six are in UTC and the rest in IST, so their clock times cannot be compared directly.

**Stuck on:** The same as yesterday: no OpenAI and Resend keys, and no customer conversations.

**Tomorrow:** Nothing, because the deadline is tonight. Still to do today: the keys, the seven prompt cases on the real model, a first real email, three customer conversations and the submission form.

## Assumptions

The brief leaves some things open. This is what we assumed:

- The six days start on the day the assessment opened, 21 December. The deadline is the evening of the seventh date, 27 December, so that day has an entry too.
- Meterline's 20% applies to the bill that is left after the other savings, because that is what a customer would commit to. It is never part of a total.
- 30% of requests are easy enough for a small model. The share comes from the RouteLLM study. Code and agents were not in it, so we claim no routing savings there.
- Requests arrive evenly through the month, so the chance of a cache hit follows from volume and cache lifetime.
- Savings are shown for a year, so we use the prices that apply from January 2027. Gemini 3.8 Flash doubles on 1 January, and Gemini 4 starts to charge for cache writes on 12 January.
- A new model writes answers of the same length as the old one.
- "Must stay frontier" means within 20 points of the best score on the Progress Index.
- "Current models" are the ones we recommend. The list also has older models, because people still run them.
- DeepSeek sells two models, so it has no mid-tier here.
- Mistral's pricing page has no price list for the API, so we use its official documentation.
- "Public URL" means that anyone with the link can open a report. Search engines are told not to list it.
- The submission form asks for a `DEVLOG.md`, which the brief does not describe. We use it for technical notes: what broke, why, and how we fixed it.
