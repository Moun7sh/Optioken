# Build log

## Day 1 -- 2026-12-25
**Hours worked:** [YOU: your own hours, not the AI's]  
**Shipped today:** A first version in the morning, written with OpenAI Codex: the calculator, public reports, link previews and lead capture. An audit with Claude Code then scored it 41 out of 100 and found 17 bugs, so most of the rest of the day went into rebuilding it. New price and quality data for 52 models, a new cost engine, Postgres storage, an AI intake that has to quote the text, an import for usage exports, a TypeScript front end, automated tests and CI, and these documents. The code is on GitHub, and all CI jobs passed on the first run. In the evening the app took its repository's name, Optioken. Until then it was called TokenPilot.  
**Learned:** Savings overlap. Priced one at a time, the four changes would claim $7,002 on the example's $5,478 bill. In sequence they save $4,343. OpenAI's newest models charge extra to cache prompts by default, even text that never repeats. Neither OpenAI nor Anthropic says which columns its usage export has. On Windows, a browser that drops its connection can keep Python's test server from ever stopping, so a test run hung now and then. And when no framework is named, Vercel's build tool packs the source files as a website instead of running the app, and still reports success.  
**Stuck on:** There is no OpenAI or Resend key yet, so the AI helper and email have only been tested against stand-ins. The usage import has only seen sample files, never a real export.  
**Tomorrow:** Deploy, add the keys, run the seven prompt cases against the real model, measure Lighthouse on the live site, and hold the first customer conversation. Ask there for a real usage export.

## Day 2 -- 2026-12-26
**Hours worked:** [YOU: your own hours, not the AI's]  
**Shipped today:** Optioken is online at https://optioken.vercel.app. The first version went up late yesterday evening. Today it got its database, a free Postgres at Neon, so it can save reports. A script used the live site like a stranger would, partly in a real browser, and everything worked except the AI helper and email, which have no keys yet. Lighthouse gave the live pages 93 to 100 for performance and 100 for accessibility and best practices. `scripts/check_live.py` repeats the most important checks after a change to the hosting. The seven AI test cases can now run against the live site, so nobody has to copy the key to a laptop.  
**Learned:** Vercel gives new variables only to new deployments, so the site kept saying that its database was not answering until we deployed it again. The free database goes to sleep when nobody uses it: after seven quiet minutes, the first answer took 1.4 seconds instead of about 0.7. And each query costs about 70 ms online, because it opens a new connection. Our architecture page had claimed a few milliseconds.  
**Stuck on:** There is still no OpenAI or Resend key, and no customer conversation yet.  
**Tomorrow:** Add the keys, run the seven cases against the real model and fix what it gets wrong, send a first real email, and hold the first conversation.

<!-- Two spaces at the end of a line keep the lines apart on GitHub. Add an entry every day, on the day itself, in exactly this format, until all six days of the assignment are here. If you had the brief before 25 December, add those days too and renumber. For a day off, write 0 hours and one line why. -->

## Assumptions

The brief leaves some things open. This is what we assumed on 2026-12-25:

- Meterline's 20% applies to the bill that is left after the other savings, because that is what a customer would commit to. It is never part of a total.
- 30% of requests are easy enough for a small model. The share comes from the RouteLLM study. Code and agents were not in it, so we claim no routing savings there.
- Requests arrive evenly through the month, so the chance of a cache hit follows from volume and cache lifetime.
- Savings are shown for a year, so we use the prices that apply from January 2027. Gemini 3.8 Flash doubles on 1 January, and Gemini 4 starts to charge for cache writes on 12 January.
- A new model writes answers of the same length as the old one.
- "Must stay frontier" means within 20 points of the best score on the Progress Index.
- "Current models" are the ones we recommend. The list also has older models, because people still run them.
- DeepSeek sells two models, so it has no mid-tier here.
- Mistral's pricing page lists no token prices for these models, so we use its official documentation.
- "Public URL" means that anyone with the link can open a report. Search engines are told not to list it.
