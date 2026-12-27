# Build log

This is my day-by-day log of building Optioken for this assignment. The assessment opened on 21 December 2026 and closes on 27 December at 11:59 PM IST.

**Development and GitHub dates.** I started development on 25 December. I worked locally that day and pushed to GitHub for the first time at 21:51, so the work began about twelve hours before anything was visible there. Each commit has the date on which I made it, not the date of the upload. My commits fall on three days, and the brief asks for five. I say so here instead of hiding it.

**Checking an entry.** The short codes are commits: `git show 6f16c6e` opens one. All times are in IST. Git shows the first six commits in UTC, so its 04:29 is 09:59 here. I often saved several pieces of work at once, so a commit shows when I saved something, not how long it took.

**Tools.** [RETRO.md](RETRO.md) says which tools I used, what each one did and where it was wrong. In git, one of them is the author of the first six commits.

## Day 1 — 2026-12-21
**Hours worked:** 0 — the assessment opened today. I had not started development yet.

## Day 2 — 2026-12-22
**Hours worked:** 0 — I had not started development yet.

## Day 3 — 2026-12-23
**Hours worked:** 0 — I had not started development yet.

## Day 4 — 2026-12-24
**Hours worked:** 0 — I had not started development yet. My first commit followed the next morning.

## Day 5 — 2026-12-25
**Hours worked:** Not tracked. The commits run from 09:59 to 22:19, with two gaps of about three hours.  
**Shipped today:** The app, from its first line of code to its first deployment.

- **Setup and first version (09:59 to 13:21):** I set up the repository with automatic checks. Then I finished a first version with the calculator, public reports, link previews, lead capture and an AI intake on the server.
- **First audit (early afternoon):** I measured that version against the brief. It earned 41 of 100 points, and I reproduced 17 bugs, so I rebuilt most of it the same day. My notes from that audit are private, but `DEVLOG.md` explains the bugs that mattered most.
- **Architecture:** I designed three separate parts: a Python server that renders the pages, a cost engine that never uses AI, and page scripts in TypeScript.
- **Cost engine and catalogue (14:36):** I implemented the engine again on verified prices and published test scores (`6f16c6e`). It prices a workload again after every change, so each saved dollar counts once. At 20:04 I added 19 older models, which makes 52 (`0121676`).
- **Database and reports (15:22):** I developed the storage for reports, contacts and limits on Postgres, with SQLite for local work (`cd2c2f5`).
- **AI intake (15:22):** I designed it to quote the text for every value, so that guesses are visible (`f36ab7b`). When the AI fails, the form still works by hand.
- **Frontend (15:22):** I rebuilt the calculator and the report pages in TypeScript (`4b8c814`).
- **Usage import (20:17):** I added a way to fill in the form from a usage export (`d6c09bb`). The browser reads the file, and nothing is uploaded.
- **Testing and debugging:** I tested on SQLite, on Postgres 17 and in Chrome, with 419 automated tests by the evening. Lighthouse and axe ran against a local copy. I resolved a server start that waited for backups (`b448ded`) and phone pages that scrolled sideways (`7ff4445`).
- **Integration:** I integrated OpenAI and Resend, but without keys. The AI helper and email have only talked to stand-ins.
- **First push to GitHub (21:51):** I pushed all commits so far together, and CI passed on its first run.
- **Deployment (about 22:30):** The app went online at Vercel, still without a database, so it could not save reports.
- **Documentation:** I wrote first versions of all required documents. The customer conversations are an empty form, because I have not held any. In the evening the app took its repository's name, Optioken (`0d43647`). Until then it was called TokenPilot.

**Learned:** Savings overlap. Priced one at a time, the four changes would claim $7,002 on the example's $5,478 bill. In sequence they save $4,343. OpenAI's newest models charge extra to cache prompts by default, even for text that never repeats. And when `vercel.json` names no framework, Vercel packs the source files as a website and still reports success (`c8a3017`).

**Stuck on:** Test runs that hung now and then. On Windows, a browser that drops its connection can keep Python's test server from ever stopping. A time limit fixed it (`27c522f`). Still open: the missing keys, and a real usage export. The import has only seen sample files.

**Tomorrow:** Connect a database, add the keys, run the seven prompt cases against the real model, measure Lighthouse on the live site and hold the first customer conversation.

## Day 6 — 2026-12-26
**Hours worked:** Not tracked. The commits run from 15:38 to 17:46.  
**Shipped today:** A live site that saves its reports, and the fixes from a second audit.

- **Database and deployment (15:24):** I connected a free Neon Postgres database. Since then, https://optioken.vercel.app saves reports.
- **Bug fixes and edge cases (17:16):** I audited the whole project a second time and found a crash that was also live: a workload costing less than a cent a month got an error page instead of a report. I resolved it, and I removed moves that saved nothing and reasons that were not true (all in `fb805ca`).
- **AI intake (17:16 and 17:24):** A reading without a stated period now counts as a guess (`4373572`), and an absurd volume is refused instead of causing an error (`4349da7`).
- **Blog widget (17:40):** I developed a widget that shows a report in a blog post with one script tag (`8cd44fe`). The widget and the stricter check of periods started in Optioken-Plus, a second copy of this project. I compared the two and wrote both parts again for this one. `RETRO.md` says how the copy was made.
- **Testing:** 438 automated tests pass. A new one builds 500 random reports (`2afa548`). Apart from the tests, a script worked out 12,000 random workloads a second way and agreed with the engine on every amount. A shorter version has been in the repository since 27 December, as `scripts/second_opinion.py`.
- **Integration:** The AI helper, email and price alerts are built but still switched off online, because there are no OpenAI and Resend keys. The site now promises price alerts only while it can send them (`5e7c9d5`).
- **Verification:** I compared the prices of all 52 models with the official pages again, and none had changed. A script used the live site in a real browser like a stranger would, and `scripts/check_live.py` repeats the most important checks (`5a5db38`). Lighthouse for mobile gave the site 93 to 100 for performance, and 100 for accessibility and best practices.
- **Documentation:** `UNIT_ECONOMICS.md` now has a conservative, a base and an optimistic case. `LAUNCH.md` holds a launch post that is not published yet.

**Learned:** Vercel gives new variables only to new deployments, so the site kept saying that its database was not answering until I deployed it again. The free database falls asleep: after seven quiet minutes, the first answer took 1.4 seconds instead of about 0.7. Each query takes about 70 ms online, where my architecture page had claimed a few milliseconds. And 419 passing tests missed the crash, because none of them had a bill under a cent. Random workloads found it within seconds.

**Stuck on:** Nobody has seen the AI helper or email work with the real services yet. I have not held a customer conversation either.

**Tomorrow:** The last day. Add the keys, run the seven prompt cases on the real model, send a first real email, hold three customer conversations and submit before 11:59 PM.

## Day 7 — 2026-12-27
**Hours worked:** Not tracked. The first commit is from 09:10.  
**Shipped today:** So far, documents and a script that checks the cost engine.

- **Build log:** I rewrote this log by area and in the first person. That also corrected a mistake: the first six commits of 25 December stood here five and a half hours too early.
- **Other documents:** I completed what `RETRO.md` says about Optioken-Plus. I added `DEVLOG.md` with technical notes, because the submission form asks for it (`e98611e`). The other documents now say "I" as well, except the marketing texts.
- **Git history:** I cleaned up the messages of 52 commits, which gave those commits new IDs but the same dates (`a4d3a8b`).
- **Customer research:** I prepared the three conversations with a guide and a public tracker (`20b6ea5`). The tracker lists seven guesses behind the product, and what changes if a conversation contradicts one. The guide also has three hypothetical customer profiles that help me prepare my questions. They are labelled as made up, and they are not evidence. No conversation has taken place yet.
- **Cost engine:** Anyone can now repeat yesterday's second calculation with `python -m scripts.second_opinion 12000` (`fbedea8`). All 97,678 amounts agreed. It also noticed three wrong numbers that I put into the engine, one at a time, to test it.
- **Testing:** All 439 tests pass.

**Learned:** Git shows each commit in the time zone of the computer that made it. My first six are in UTC and the rest in IST, so their clock times cannot be compared directly.

**Stuck on:** The same as yesterday: no OpenAI and Resend keys, and no customer conversations.

**Tomorrow:** Nothing, because the deadline is tonight. Still to do today: the keys, the seven prompt cases on the real model, a first real email, three customer conversations and the submission form.

## Assumptions

The brief leaves some things open. This is what I assumed:

- The six days start on the day the assessment opened, 21 December. The deadline is the evening of the seventh date, 27 December, so that day has an entry too.
- Meterline's 20% applies to the bill that is left after the other savings, because that is what a customer would commit to. It is never part of a total.
- 30% of requests are easy enough for a small model. The share comes from the RouteLLM study. Code and agents were not in it, so I claim no routing savings there.
- Requests arrive evenly through the month, so the chance of a cache hit follows from volume and cache lifetime.
- Savings are shown for a year, so I use the prices that apply from January 2027. Gemini 3.8 Flash doubles on 1 January, and Gemini 4 starts to charge for cache writes on 12 January.
- A new model writes answers of the same length as the old one.
- "Must stay frontier" means within 20 points of the best score on the Progress Index.
- "Current models" are the ones the app recommends. The list also has older models, because people still run them.
- DeepSeek sells two models, so it has no mid-tier here.
- Mistral's pricing page has no price list for the API, so I use its official documentation.
- "Public URL" means that anyone with the link can open a report. Search engines are told not to list it.
- The submission form asks for a `DEVLOG.md`, which the brief does not describe. I use it for technical notes: what broke, why, and how I fixed it.
