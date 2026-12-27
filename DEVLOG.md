# Dev log

The [build log](BUILD_LOG.md) says what I did on each day. This page keeps the technical side: the milestones, the state of each part, what broke and why, and what I decided. Every short code links to its commit, and all times are in IST. [RETRO.md](RETRO.md) says how I used AI tools.

## Milestones

| When | What was finished | Commits | Tests |
|---|---|---|---|
| 25 Dec, 09:59 | A repository with automatic checks | [`0271004`](https://github.com/Moun7sh/Optioken/commit/0271004) | – |
| 25 Dec, 13:21 | First version: calculator, public reports, lead capture and AI intake | [`aba833b`](https://github.com/Moun7sh/Optioken/commit/aba833b) | 18 |
| 25 Dec, 14:36 | A new cost engine on verified prices | [`6f16c6e`](https://github.com/Moun7sh/Optioken/commit/6f16c6e) | 187 |
| 25 Dec, 15:22 | Postgres storage, an AI intake that quotes its source, pages in TypeScript, and CI for every part | [`cd2c2f5`](https://github.com/Moun7sh/Optioken/commit/cd2c2f5), [`f36ab7b`](https://github.com/Moun7sh/Optioken/commit/f36ab7b), [`4b8c814`](https://github.com/Moun7sh/Optioken/commit/4b8c814), [`cbec1c1`](https://github.com/Moun7sh/Optioken/commit/cbec1c1) | 324 |
| 25 Dec, 20:17 | 52 models, and a form that reads usage exports | [`0121676`](https://github.com/Moun7sh/Optioken/commit/0121676), [`d6c09bb`](https://github.com/Moun7sh/Optioken/commit/d6c09bb) | 419 |
| 25 Dec, 21:51 | First push to GitHub, and the first green CI run | – | 419 |
| 25 Dec, about 22:30 | First deployment at Vercel, still without a database | – | 419 |
| 26 Dec, 15:24 | The live site saves its reports in Postgres | – | 419 |
| 26 Dec, 17:46 | The fixes of the second audit, and a blog widget | [`fb805ca`](https://github.com/Moun7sh/Optioken/commit/fb805ca), [`8cd44fe`](https://github.com/Moun7sh/Optioken/commit/8cd44fe) | 438 |
| 27 Dec, 11:48 | A second calculation that anyone can run, clearer advice in the report, and customer research from public sources | [`fbedea8`](https://github.com/Moun7sh/Optioken/commit/fbedea8), [`9add3fc`](https://github.com/Moun7sh/Optioken/commit/9add3fc), [`1f6db4e`](https://github.com/Moun7sh/Optioken/commit/1f6db4e) | 441 |
| 27 Dec, 12:15 | Three more fixes: a layout fault that GitHub's check found, an amount that the report did not explain, and an email that the page promised although none is sent | [`341b555`](https://github.com/Moun7sh/Optioken/commit/341b555), [`41cc3fc`](https://github.com/Moun7sh/Optioken/commit/41cc3fc), [`fe41d3d`](https://github.com/Moun7sh/Optioken/commit/fe41d3d) | 442 |
| 27 Dec, 13:34 | Settings that are checked at the start, one more attempt for calls that fail for a moment, an email to Meterline for every lead, and optional tests with the real services | [`221f672`](https://github.com/Moun7sh/Optioken/commit/221f672), [`4256c2e`](https://github.com/Moun7sh/Optioken/commit/4256c2e), [`3ce110b`](https://github.com/Moun7sh/Optioken/commit/3ce110b), [`d5e1d72`](https://github.com/Moun7sh/Optioken/commit/d5e1d72) | 543 |

The last column counts the automated tests at that point, in Python and TypeScript together. Since 13:28 on 27 December, nine of them call the real OpenAI and Resend, and none of those has passed yet. [TESTS.md](TESTS.md) lists all of them.

## Where each part stands

This is the state on 27 December 2026.

| Part | State | How to check it |
|---|---|---|
| Website | Live at Vercel. Every push to `main` deploys it again | https://optioken.vercel.app |
| Database | Neon Postgres, since 26 December | `python -m scripts.check_live https://optioken.vercel.app` saves a report and reads it back |
| CI | Runs the linters, type checks, all tests on SQLite and Postgres, the web build and the Docker image on every push | [GitHub Actions](https://github.com/Moun7sh/Optioken/actions) |
| AI helper | Built, and tested with prepared answers. It has a key online since 27 December, but OpenAI refuses every call, because the account has no credit. The form works without it | `python -m scripts.try_intake https://optioken.vercel.app` |
| Email and price alerts | Built, and tested with a stand-in for Resend. Email has a key online since 27 December, but Resend refuses it (error 401). Price alerts are off, because `CRON_SECRET` is not set | Leave an address on a report. The page says whether the email went out |
| Usage import | Works in the browser. It has only seen sample files, no real export | `web/test/usage.test.ts` |
| Speed and accessibility | Lighthouse for mobile gave 93 to 100 for performance, and 100 for accessibility and best practices | [TESTS.md](TESTS.md#lighthouse-on-the-live-site) |

## Day 5 — 2026-12-25

Development started on this day. By 13:21 there was a first version: a Python server, plain JavaScript in the browser and a SQLite file. I measured it against the brief, reproduced 17 bugs and rebuilt most of it. These changes mattered most.

- **Savings that did not exist ([`6f16c6e`](https://github.com/Moun7sh/Optioken/commit/6f16c6e)).** On a bill of $1.21, the first engine promised $1.95 from caching. It had moved the workload to a model that costs twice as much, and then counted a discount on that higher price as a saving. It also assumed that 90% of requests find their prompt in the cache, even with 12 requests a month. The new engine prices the same traffic again after every change. A saving is the difference between two of those prices. A test checks this on 1,500 random workloads.
- **Reports lost with every deployment ([`cd2c2f5`](https://github.com/Moun7sh/Optioken/commit/cd2c2f5)).** On a host without a disk, a SQLite file does not survive. Reports, contacts and limits moved to Postgres. The same queries still run on SQLite, and CI tests both.
- **Guesses that looked like facts ([`f36ab7b`](https://github.com/Moun7sh/Optioken/commit/f36ab7b)).** The AI used to say itself which values it had guessed. Now it has to quote the words behind each value, and code looks for them in the visitor's text.
- **Page scripts that nobody checked ([`4b8c814`](https://github.com/Moun7sh/Optioken/commit/4b8c814)).** Untyped scripts in one HTML file became typed modules with their own tests. The server sends a finished page, so a shared report shows its numbers before any script runs.
- **A build that succeeds and runs nothing ([`c8a3017`](https://github.com/Moun7sh/Optioken/commit/c8a3017)).** If `vercel.json` names no framework, Vercel's build tool can pack the source files as a website and still report success. The file names it now, and a test makes sure that it stays.
- **A start that waits for a backup ([`b448ded`](https://github.com/Moun7sh/Optioken/commit/b448ded)).** Every time the server started, it switched on row level security again. For that, Postgres waits until nobody reads the table, and holds up everyone who comes later. Now it only happens for tables that lack it. A test starts the app while another connection is reading.
- **Phone pages that scrolled sideways ([`7ff4445`](https://github.com/Moun7sh/Optioken/commit/7ff4445)).** The layout test passed, because it only knew the fonts of one computer. With the wider text spacing of WCAG 1.4.12, the top bar, the table of options and a very large amount were wider than the phone. They wrap now, and the test uses that spacing too.
- **Test runs that never ended ([`27c522f`](https://github.com/Moun7sh/Optioken/commit/27c522f)).** 6 of 206 test servers hung. When Chrome resets a connection on Windows, Python raises an error before it marks the connection as closed, so the server waits for it forever. With a time limit of one second, 0 of 233 hung.
- **Models compared on the wrong test ([`1db7e28`](https://github.com/Moun7sh/Optioken/commit/1db7e28)).** Reports compared models for data extraction on Terminal-Bench, a test for agents. It now only counts for code and agents. For other tasks, a general index steps in when a model has no result on the right test.
- **Older models and usage exports ([`0121676`](https://github.com/Moun7sh/Optioken/commit/0121676), [`d6c09bb`](https://github.com/Moun7sh/Optioken/commit/d6c09bb)).** Teams still run older models, so I added prices for 19 of them. The app compares them but never recommends them. The browser reads a usage export itself and uploads nothing. Neither provider documents the columns, so the import follows sample files from other tools.

## Day 6 — 2026-12-26

- **A database that is further away ([`8e009b7`](https://github.com/Moun7sh/Optioken/commit/8e009b7), [`5a5db38`](https://github.com/Moun7sh/Optioken/commit/5a5db38)).** A query takes about 70 ms on the live site, and my architecture page had claimed a few. I corrected the page. `scripts/check_live.py` now checks the deployed copy from the outside: it saves a report, compares the numbers with this code and tries the protections.
- **A crash on tiny bills ([`fb805ca`](https://github.com/Moun7sh/Optioken/commit/fb805ca), [`2afa548`](https://github.com/Moun7sh/Optioken/commit/2afa548)).** A workload that costs less than a cent a month got an error page, also on the live site. The page divided by a cost that had been rounded to zero. My random tests had missed it, because they priced workloads but never built a report. A new test builds 500 random reports.
- **Reasons that were not true ([`fb805ca`](https://github.com/Moun7sh/Optioken/commit/fb805ca)).** A script worked out 12,000 random workloads a second way. Every amount agreed, but some sentences were wrong. A report could say that a model "still clears" the quality bar when it never had.
- **Periods that nobody stated ([`4373572`](https://github.com/Moun7sh/Optioken/commit/4373572)).** "40k chats" could be read as 40,000 a day and still count as a fact. Now the quoted words have to name the period as well.
- **Absurd volumes ([`4349da7`](https://github.com/Moun7sh/Optioken/commit/4349da7)).** A reading of 1e308 requests a minute overflowed and ended in a server error. It now leads back to the form, like every other bad reading.
- **A promise the site could not keep ([`5e7c9d5`](https://github.com/Moun7sh/Optioken/commit/5e7c9d5)).** It promised to write when prices drop, although it could not send email. As long as the keys are missing, it now says that alerts are switched off.
- **A page that other websites may show ([`8cd44fe`](https://github.com/Moun7sh/Optioken/commit/8cd44fe)).** The blog widget puts a short report into a frame. That page has no scripts and no forms. Every other page still refuses to be framed.

## Day 7 — 2026-12-27

- **New IDs for 52 commits ([`a4d3a8b`](https://github.com/Moun7sh/Optioken/commit/a4d3a8b)).** I cleaned up the messages of 52 commits and pushed the history again at 09:30. Git calculates a commit's ID from its content, so these commits have new IDs. Their files, authors and dates did not change.
- **A second calculation that anyone can run ([`fbedea8`](https://github.com/Moun7sh/Optioken/commit/fbedea8)).** The script of Day 6 was a private one. `scripts/second_opinion.py` is a shorter version. The engine mixes prices first: a prompt costs so much if the cache has it, and so much if not. The script counts the tokens of each kind and multiplies them by their price at the end. To see whether it notices mistakes, I changed three numbers in the engine, one at a time: the highest hit rate, the minutes in a month and the share of easy requests. In 500 workloads each, it reported 421, 246 and 61 differences.
- **Advice that the report did not give ([`9add3fc`](https://github.com/Moun7sh/Optioken/commit/9add3fc)).** My documents said that the report tells people to test a new model first. It only did so for a clear step down in quality. This came up during the customer research. In [OpenAI's forum](https://community.openai.com/t/1411375), people who run GPT-4.1 write that GPT-6 Luna does worse on their own task, although it scores higher on published tests, and the app often suggests exactly that move. Now every step to a new model says to try it on your own examples first.
- **Links that nobody checked ([`591765d`](https://github.com/Moun7sh/Optioken/commit/591765d)).** A test looked at links, but only in the files that the brief requires, and it ignored the heading that a link points to. The new one checks both on every page.
- **Two amounts for the same bill ([`41cc3fc`](https://github.com/Moun7sh/Optioken/commit/41cc3fc)).** For one input, the calculator said $6,245 a month and the report $5,219. The calculator shows plain list prices. The report also counts the caching that OpenAI does by default for GPT-4.1. That is what the engine should do, but only a folded part of the page explained it. The report now names the list price whenever the two amounts differ. Older saved reports have no such value and look the same as before.
- **A promise that was corrected too late ([`fe41d3d`](https://github.com/Moun7sh/Optioken/commit/fe41d3d)).** Since 26 December, the site has admitted that it cannot send email, but only after a visitor had left an address. Now the page says it above the form, until the key is there. The page gets two yes/no values for this and never the settings themselves, because those hold the keys.
- **A test that failed only on GitHub ([`341b555`](https://github.com/Moun7sh/Optioken/commit/341b555)).** On a phone 320 pixels wide, a report with amounts in the billions was 334 pixels wide. The amount beside a saving could not wrap, and the new advice had brought longer words into the text next to it. My computer did not show it, because its fonts are narrower than those of GitHub's Linux machine. With Verdana I got 335 pixels here as well. The amount now moves below the text when there is no room, and the test uses a wide font everywhere. The example report looks exactly as before at every width I compared.
- **A key in the log ([`221f672`](https://github.com/Moun7sh/Optioken/commit/221f672)).** If a key is pasted with a line break, the HTTP library refuses it and quotes it in the error. The app wrote that error into its log. Three more wrong settings did harm: a malformed `DATABASE_URL` put part of its password into the log, a Resend key with a typographic dash made the contact form fail, and `TRUSTED_PROXIES=one` broke every page. Now all values are checked at the start. The log names a wrong setting without its value, and an error of a service only by its status and a short code.
- **Which failures get a second attempt ([`221f672`](https://github.com/Moun7sh/Optioken/commit/221f672)).** A busy service or a lost connection does. A timeout does not, because the work may be done and billed already. A wrong key does not either, because the answer would be the same. The app waits as long as the service asks for, and all attempts together end after 1.25 times the limit of one. Every attempt counts against the daily budget.
- **Leads that nobody heard about ([`4256c2e`](https://github.com/Moun7sh/Optioken/commit/4256c2e)).** Meterline was only told about requests for a call. Every new lead goes there now, after it is saved. Each email has a key made from its content, so Resend drops a repeat. The form had also accepted `Prize<ada@example.com>` as an address, and `ada+1@example.com` got around the limit of three emails a day. Both are closed.
- **A request that was not there ([`d5e1d72`](https://github.com/Moun7sh/Optioken/commit/d5e1d72)).** While I removed duplicated rules from the engine, I compared 12,001 random reports before and after. 61 of them differed in one sentence, although all tests passed: the share of cache hits had become "-0%". When all requests can wait, `requests * 100 / 100` is not always exactly `requests`, so the engine kept a tiny rest that could not wait. No amount was affected. The division comes first now, a test uses three such numbers, and the reports are identical again.

## Smaller decisions

The [README](README.md#decisions) explains the five largest trade-offs. These also shaped the code:

| Decision | Why | Commit |
|---|---|---|
| The same queries run on SQLite and Postgres | Working on the app needs no database server, and CI still tests the real one | [`cd2c2f5`](https://github.com/Moun7sh/Optioken/commit/cd2c2f5) |
| The highest possible price of an AI call is set aside before the call | A day of abuse stays under $5, even if many calls run at once | [`f36ab7b`](https://github.com/Moun7sh/Optioken/commit/f36ab7b) |
| No framework in the browser | The calculator has one list of workloads and little else to manage | [`4b8c814`](https://github.com/Moun7sh/Optioken/commit/4b8c814) |
| Models are compared only on tests that fit the task | A good score for agents says little about data extraction | [`1db7e28`](https://github.com/Moun7sh/Optioken/commit/1db7e28) |
| A failed call gets one more attempt, but never after a timeout | The first answer may have been written and billed already | [`221f672`](https://github.com/Moun7sh/Optioken/commit/221f672) |
| A lead is saved before any email is sent | An email can be sent again, but a lost address is gone | [`4256c2e`](https://github.com/Moun7sh/Optioken/commit/4256c2e) |
| A cheaper price has to save at least a cent and at least 5% | Changing a model costs work, and a tie is no reason for it | [`fb805ca`](https://github.com/Moun7sh/Optioken/commit/fb805ca) |

## What I take from it

- **Test with random inputs.** 419 passing tests missed the crash on tiny bills, because I had not thought of a bill that small. Random workloads found it within seconds.
- **Try wrong settings too, not only wrong input.** Every test had used correct keys, so none could notice a key in the log.
- **Check the deployed copy, not only the code.** The missing database address and the slow queries only showed online. Two amounts that did not match only showed in a test run from the form to the report.
- **Let another computer run the tests.** GitHub's machine found a layout fault that the same tests had missed on mine.
- **Read what people write about the models.** One forum thread showed a gap that no test could find.
- **Commit smaller pieces.** On 25 and 26 December, 22 of my commits fall into five single minutes. So the history shows when I saved my work, not how it grew.
