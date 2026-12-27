# Build log

The assessment opened on 21 December 2026 and closes on 27 December at 11:59 PM IST. I started development on 25 December. This repository therefore has commits on fewer days than the five the brief asks for, and the log says so instead of hiding it. Every commit has its real date. The short codes below are commits: `git show 32d2da2` opens one.

## Day 1 — 2026-12-21
**Hours worked:** 0 — the assessment opened today, but I had not started development.

## Day 2 — 2026-12-22
**Hours worked:** 0 — the assessment was open, but I had not started development.

## Day 3 — 2026-12-23
**Hours worked:** 0 — the assessment was open, but I had not started development.

## Day 4 — 2026-12-24
**Hours worked:** 0 — the assessment was open, but I had not started development.

## Day 5 — 2026-12-25
**Hours worked:** Not tracked. The commits run from 04:29 to 22:19, with two long gaps.  
**Shipped today:** The app, from its first line of code to its first deployment.

- **Development:** OpenAI Codex wrote a first version in six commits before 8 a.m.: the calculator, public reports, link previews and lead capture. In the afternoon I had Claude Code audit it. The audit gave it 41 of 100 points and reproduced 17 bugs, so the rest of the day went into a rebuild. New are the cost engine (`32d2da2`), Postgres storage (`f455ac4`), an AI intake that has to quote the text (`e820d92`), the TypeScript pages (`ad575c1`), prices for 19 older models, 52 in total (`0842540`), and an import for usage exports (`340fee9`). In the evening the app took its repository's name, Optioken (`d85ed3b`). Until then it was called TokenPilot.
- **Local testing:** 419 automated tests by the evening, on SQLite, on Postgres 17 and in Chrome. Lighthouse and axe ran against a local copy.
- **Integration:** OpenAI and Resend are wired up, but I have no keys yet. The AI helper and email have only talked to stand-ins.
- **Deployment:** I pushed to GitHub at 21:51, and CI passed on its first run. At about 22:30 the first version went online at Vercel. It had no database yet, so it could not save reports.
- **Documentation:** First versions of all required documents. The customer conversations are an empty form, because I have not held any.

**Learned:** Savings overlap. Priced one at a time, the four changes would claim $7,002 on the example's $5,478 bill. In sequence they save $4,343. OpenAI's newest models charge extra to cache prompts by default, even for text that never repeats. And when `vercel.json` names no framework, Vercel packs the source files as a website and still reports success (`380059d`).

**Stuck on:** Test runs that hung now and then. On Windows, a browser that drops its connection can keep Python's test server from ever stopping. A time limit fixed it (`ae01674`). Still open: the missing keys, and a real usage export. The import has only seen sample files.

**Tomorrow:** Connect a database, add the keys, run the seven prompt cases against the real model, measure Lighthouse on the live site and hold the first customer conversation.

## Day 6 — 2026-12-26
**Hours worked:** Not tracked. The commits run from 15:38 to 17:46.  
**Shipped today:** A live site that saves its reports, and the fixes from a second audit.

- **Deployment:** I connected a free Neon Postgres database. Since 15:24, https://optioken.vercel.app saves reports.
- **Development:** With Claude Code I audited the whole project a second time. It found a crash that was also live: a workload costing less than a cent a month got an error page instead of a report. It also found moves that saved nothing and reasons that were not true (all in `7066fad`). An AI reading without a stated period now counts as a guess (`f17d469`), and price alerts are only promised while they can be sent (`7dd442d`).
- **Bonus:** A report can now be shown in a blog post with one script tag (`cf6bb27`), and `LAUNCH.md` holds a launch post that is not published yet. The widget and the stricter check of periods started in Optioken-Plus, a second copy of this project that ChatGPT had reworked. Claude Code compared the two and wrote both parts again for this one.
- **Local testing:** 438 automated tests. A new one builds 500 random reports. Apart from the tests, a script worked out 12,000 random workloads a second way and agreed with the engine on every amount.
- **Integration:** The database is connected. The AI helper, email and price alerts are built but still switched off online, because there are no OpenAI and Resend keys.
- **Documentation and verification:** All 52 prices were compared with the official pages again, and none had changed. A script used the live site in a real browser like a stranger would. Lighthouse for mobile gave it 93 to 100 for performance, and 100 for accessibility and best practices. `scripts/check_live.py` repeats the most important checks (`74cb2e3`). `UNIT_ECONOMICS.md` now has a conservative, a base and an optimistic case.

**Learned:** Vercel gives new variables only to new deployments, so the site kept saying that its database was not answering until it was deployed again. The free database falls asleep: after seven quiet minutes, the first answer took 1.4 seconds instead of about 0.7. Each query takes about 70 ms online, where our architecture page had claimed a few milliseconds. And 419 passing tests missed the crash, because none of them had a bill under a cent. Random workloads found it within seconds.

**Stuck on:** Nobody has seen the AI helper or email work with the real services yet. I have not held a customer conversation either.

**Tomorrow:** The last day. Add the keys, run the seven prompt cases on the real model, send a first real email, hold three customer conversations and submit before 11:59 PM.

## Day 7 — 2026-12-27
**Hours worked:** Not tracked. The first commit is from 09:10.  
**Shipped today:** So far, one correction: `RETRO.md` now names all three AI coding tools, Codex, Claude Code and ChatGPT, which made Optioken-Plus. All 438 tests passed again.

**Learned:** Nothing new yet.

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
