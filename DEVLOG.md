# Dev log

The [build log](BUILD_LOG.md) says what I did on each day. This page keeps the technical notes: what broke, why, how I fixed it and how I know. The codes are commits, so `git show 27c522f` opens one. Development started on 25 December, so the notes start with Day 5. [RETRO.md](RETRO.md) says how I used AI tools.

## Day 5 — 2026-12-25

By 13:21 there was a first version: a Python server, plain JavaScript in the browser and a SQLite file. I measured it against the brief, reproduced 17 bugs and rebuilt most of it. These changes mattered most.

- **Savings that did not exist (`6f16c6e`).** On a bill of $1.21, the first engine promised $1.95 from caching. It had moved the workload to a model that costs twice as much, and then counted a discount on that higher price as a saving. It also assumed that 90% of requests find their prompt in the cache, even with 12 requests a month. The new engine prices the same traffic again after every change. A saving is the difference between two of those prices. A test checks this on 1,500 random workloads.
- **Reports lost with every deployment (`cd2c2f5`).** On a host without a disk, a SQLite file does not survive. Reports, contacts and limits moved to Postgres. The same queries still run on SQLite, so nobody needs a database server to work on the app. CI tests both.
- **Guesses that looked like facts (`f36ab7b`).** The AI used to say itself which values it had guessed. Now it has to quote the words behind each value, and code looks for them in the visitor's text. The most a call could cost is set aside before the call, so a day of abuse stays under $5.
- **Page scripts that nobody checked (`4b8c814`).** Untyped scripts in one HTML file became typed modules with their own tests. The server sends a finished page, so a shared report shows its numbers before any script runs.
- **A build that succeeds and runs nothing (`c8a3017`).** If `vercel.json` names no framework, Vercel's build tool can pack the source files as a website and still report success. The file names it now, and a test makes sure that it stays.
- **A start that waits for a backup (`b448ded`).** Every time the server started, it switched on row level security again. For that, Postgres waits until nobody reads the table, and holds up everyone who comes later. Now it only happens for tables that lack it. A test starts the app while another connection is reading.
- **Phone pages that scrolled sideways (`7ff4445`).** The layout test passed, because it only knew the fonts of one computer. With the wider text spacing of WCAG 1.4.12, the top bar, the table of options and a very large amount were wider than the phone. They wrap now, and the test uses that spacing too.
- **Test runs that never ended (`27c522f`).** 6 of 206 test servers hung. When Chrome resets a connection on Windows, Python raises an error before it marks the connection as closed, so the server waits for it forever. With a time limit of one second, 0 of 233 hung.
- **Models compared on the wrong test (`1db7e28`).** Reports compared models for data extraction on Terminal-Bench, a test for agents. It now only counts for code and agents. For other tasks, a general index steps in when a model has no result on the right test.
- **Older models and usage exports (`0121676`, `d6c09bb`).** Teams still run older models, so I added prices for 19 of them. The app compares them but never recommends them. The browser reads a usage export itself and uploads nothing. Neither provider documents the columns, so the import follows sample files from other tools.

## Day 6 — 2026-12-26

- **A database that is further away (`8e009b7`, `5a5db38`).** The site got its Postgres database at 15:24. A query takes about 70 ms there, and my architecture page had claimed a few. I corrected the page. `scripts/check_live.py` now checks the deployed copy from the outside: it saves a report, compares the numbers with this code and tries the protections.
- **A crash on tiny bills (`fb805ca`, `2afa548`).** A workload that costs less than a cent a month got an error page, also on the live site. The page divided by a cost that had been rounded to zero. My random tests had missed it, because they priced workloads but never built a report. A new test builds 500 random reports. To be recommended for its price, a change now has to save at least a cent and at least 5%.
- **Reasons that were not true (`fb805ca`).** A script worked out 12,000 random workloads a second way. Every amount agreed, but some sentences were wrong. A report could say that a model "still clears" the quality bar when it never had.
- **Periods that nobody stated (`4373572`).** "40k chats" could be read as 40,000 a day and still count as a fact. Now the quoted words have to name the period as well.
- **Absurd volumes (`4349da7`).** A reading of 1e308 requests a minute overflowed and ended in a server error. It now leads back to the form, like every other bad reading.
- **A promise the site could not keep (`5e7c9d5`).** It promised to write when prices drop, although it could not send email. As long as the keys are missing, it now says that alerts are switched off.
- **A page that other websites may show (`8cd44fe`).** The blog widget puts a short report into a frame. That page has no scripts and no forms. Every other page still refuses to be framed.

## Day 7 — 2026-12-27

- **New IDs for 52 commits (`a4d3a8b`).** I cleaned up the messages of 52 commits and pushed the history again at 09:30. Git calculates a commit's ID from its content, so these commits have new IDs. Their files, authors and dates did not change.
- **One more document.** The submission form asks for this file, which the brief does not mention. The test that looks for the required documents now looks for it too.
- **A second calculation that anyone can run (`fbedea8`).** The script of Day 6 was a private one. `scripts/second_opinion.py` is a shorter version. The engine mixes prices first: a prompt costs so much if the cache has it, and so much if not. The script counts the tokens of each kind and multiplies them by their price at the end. To see whether it notices mistakes, I changed three numbers in the engine, one at a time: the highest hit rate, the minutes in a month and the share of easy requests. In 500 workloads each, it reported 421, 246 and 61 differences.
