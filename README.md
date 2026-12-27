# Optioken

[![CI](https://github.com/Moun7sh/Optioken/actions/workflows/ci.yml/badge.svg)](https://github.com/Moun7sh/Optioken/actions/workflows/ci.yml)

Optioken shows what your LLM bill could be. Describe the work you send to AI models, and it finds the cheapest setup that still meets your quality bar, explains every step and gives you a link to share. It is for engineers and founders who pay for LLM APIs and have no time to compare 52 models.

**Live app:** https://optioken.vercel.app (the AI helper and email do not work there yet: the OpenAI account has no credit, and Resend refuses the key)

**Demo video:** 81 seconds, no sound. It plays here on GitHub, and you can also [download it](https://github.com/Moun7sh/Optioken/raw/main/demo.mp4).

https://github.com/user-attachments/assets/16a1b65a-ce0c-40fe-820a-52667de311be

Optioken is a free tool by Meterline, a fictional company that sells committed LLM capacity.

## Screenshots

![A report: this stack could cost $4,343 less a month, with a chart of where the savings come from](screens/report.png)

![One workload: what to change, why, and the three cheapest models that meet the bar](screens/workload.png)

![The calculator, with a box for a plain-English description and a form](screens/calculator.png)

| On a phone, in dark mode | The link preview, drawn for each report |
|---|---|
| <img src="screens/phone.png" width="260" alt="The same report on a phone in dark mode"> | <img src="screens/preview.png" width="520" alt="Link preview: $4,343 less a month"> |

## What it does

- Prices up to eight workloads on 52 models from OpenAI, Anthropic, Google, Mistral, DeepSeek and Groq.
- Turns a plain-English description into a draft of the form, and marks every guess for you to check.
- Fills in the form from the usage CSV of your OpenAI or Claude console, without uploading it. So far this is tested with sample files only, not with a real export.
- Finds savings from batch prices, prompt caching, a cheaper model and routing, without counting a dollar twice.
- Says so when there is little to save, and offers to write when prices drop.
- Gives every report its own link and link preview, without your email or company.
- Shows a report inside a blog post, with one script tag.
- Asks for no account, and keeps working when AI is off.

To show a report in a blog post, paste this where it should appear. `data-report` is the last part of the report's address.

```html
<script async src="https://optioken.vercel.app/static/embed.js" data-report="example"></script>
```

## Built with

| Part | Choice |
|---|---|
| Server | Python 3.13 with FastAPI, Pydantic and Jinja |
| Browser | TypeScript without a framework, bundled by esbuild |
| Data | Postgres at Neon online, a SQLite file on a laptop |
| Services | OpenAI's Responses API for the AI helper, Resend for email, Vercel for hosting |
| Checks | pytest, Playwright, mypy, Ruff, Biome and GitHub Actions |

[ARCHITECTURE.md](ARCHITECTURE.md) has the diagram, the formulas and the reasons.

## Quick start

You need Python 3.13.

```sh
python -m venv .venv
.venv\Scripts\activate          # on Windows
source .venv/bin/activate       # on macOS and Linux
pip install -r requirements-dev.txt
uvicorn app:app
```

Open http://localhost:8000. You need no keys and no database: reports go into a SQLite file, and the AI helper and email are switched off.

To switch them on, copy `.env.example` to `.env`, fill it in and run `uvicorn app:app --env-file .env`.

The browser code lives in `web/`. After changing it, run `npm ci` once and then `npm run build` there.

## Settings

Only `DATABASE_URL` is mandatory, and only online. [ENVIRONMENT_SETUP.md](ENVIRONMENT_SETUP.md) says where each value comes from and where to enter it.

| Variable | What it is for | Without it |
|---|---|---|
| `DATABASE_URL` | Postgres address | Data goes into the SQLite file named in `DATABASE`, which Vercel does not keep |
| `OPENAI_API_KEY` | The AI helper | Visitors fill in the form by hand |
| `RESEND_KEY`, `FROM_EMAIL` | Email through Resend, from a domain you own | Leads are saved, but nobody gets an email |
| `LEADS_EMAIL` | Who hears about new leads | Leads are only in the database |
| `CRON_SECRET` | Protects the daily price alerts | No alerts are sent |
| `ORIGIN` | Public address, for emails and link previews | Vercel's own address, or localhost |
| `TRUSTED_PROXIES` | How many proxies stand in front, so that limits count the right visitor | 1 on Vercel, 0 elsewhere |

## Tests

```sh
pip install -r requirements-dev.txt
pytest
ruff check . && ruff format --check . && mypy
cd web && npm ci && npm test && npm run lint && npm run types
```

They need no keys and no internet connection. Without the first line, pytest stops at a missing package such as `httpx2`. GitHub runs the tests on every push, on SQLite and on Postgres, and [shows the results](https://github.com/Moun7sh/Optioken/actions). Nine more tests call the real OpenAI and Resend, but only if you ask for that and have keys. [TESTS.md](TESTS.md) lists every test and says what has not been tested.

## Deploy

On Vercel, with Postgres from Neon:

1. Import this repository in Vercel. It needs no build settings.
2. On the project's Storage page, create a free Neon database in Washington, D.C., where Vercel runs the app. Connect it to Production only, so that test versions cannot write to your real data. This sets `DATABASE_URL`. For any other Postgres, set it to the pooled connection string yourself.
3. Add a domain in Resend and wait until it is verified. Without one, Resend only delivers to your own address.
4. Add the other variables, as described in [ENVIRONMENT_SETUP.md](ENVIRONMENT_SETUP.md#on-vercel). `ORIGIN` and `TRUSTED_PROXIES` can stay empty.
5. Redeploy, because Vercel gives new variables only to new deployments. Then run `python -m scripts.check_live` with your address. It saves a report, checks the protections, and fails until the AI helper and email have their keys.
6. Set a monthly spend limit for the key in the OpenAI dashboard, as a second lock.

Vercel calls the price alerts once a day (`vercel.json`). Tables are created on first use.

Anywhere else, use the Dockerfile. It keeps a SQLite file on the `/data` volume unless you set `DATABASE_URL`:

```sh
docker build --tag optioken .
docker run --publish 8000:8000 --volume optioken:/data optioken
```

## Known limitations

- **The real AI model has not answered yet.** I called it on 27 December, but OpenAI refused, because the account has no credit. The code is tested with prepared answers.
- **No real email has been sent.** Resend refused the key that I entered on 27 December. Writing to other people also needs a verified domain. Leads are saved either way.
- **Prices are from 26 December 2026.** They do not update themselves. I compare them with the official pages, change `catalogue.py` and deploy.
- **Quality tiers come from public tests**, which have never seen your prompts. The 30% for routing comes from one study.
- **The usage import has only seen sample files**, because neither provider documents the columns.
- **An email that Resend refuses is not sent again later**, unless the visitor sends the form again.
- **No customer has confirmed the problem yet.** [CUSTOMER_CONVERSATIONS.md](CUSTOMER_CONVERSATIONS.md) holds three fictional samples, not real interviews.

## Decisions

1. **Savings are measured in sequence, not one at a time.** Added up separately, the four changes would claim $7,002 on the example's $5,478 bill. In sequence they save $4,343. The price is that each number depends on the order, so I had to pick one and defend it: easiest first, so that you can stop after any step.
2. **The AI has to quote the visitor's text.** Code looks up each quote, and anything without one is marked as a guess. Visitors have more to check that way, but no invented number looks like a fact. The first version let the AI list its own guesses, and nothing could tell whether that list was true.
3. **Quality comes from published tests, not from the visitor's prompts.** That covers 52 models in an instant and costs nothing. It also means the app cannot know how a model does on your work, so the report warns about clear steps down, marks my own judgements and says to test before switching.
4. **Anyone with the link can open a report.** No accounts means one step fewer and easy sharing, which is how this tool spreads. The price is that volumes are visible, so the form says so before you calculate. Links cannot be guessed, search engines are told to stay away, and contact details live in another table.
5. **Python on the server, TypeScript in the browser.** The first version was a Python API with untyped page scripts. I kept the language, the routes and the server-rendered pages, and rewrote the scripts in TypeScript. One language would be simpler, because a few formatting rules now exist twice. In return the report is finished HTML for every reader and every link preview.

## More

| | |
|---|---|
| [ARCHITECTURE.md](ARCHITECTURE.md) | Data flow, the formulas, database, limits and scaling |
| [ENVIRONMENT_SETUP.md](ENVIRONMENT_SETUP.md) | Every setting, and where to enter it |
| [PRICING_SOURCES.md](PRICING_SOURCES.md) and [MODEL_TIERS.md](MODEL_TIERS.md) | Where every price and quality tier comes from |
| [PROMPTS.md](PROMPTS.md) | The prompt, its schema and what did not work |
| [TESTS.md](TESTS.md) | Every automated test |
| [BUILD_LOG.md](BUILD_LOG.md), [DEVLOG.md](DEVLOG.md) and [RETRO.md](RETRO.md) | How it was built |
| [GTM.md](GTM.md), [UNIT_ECONOMICS.md](UNIT_ECONOMICS.md) and [METRICS.md](METRICS.md) | How it finds users and pays for itself |
| [CUSTOMER_SEGMENTATION.md](CUSTOMER_SEGMENTATION.md), [CUSTOMER_PROBLEM_VALIDATION.md](CUSTOMER_PROBLEM_VALIDATION.md) and [CUSTOMER_INSIGHTS.md](CUSTOMER_INSIGHTS.md) | Who it is for, which problems public data supports, and how other tools compare. Desk research |
| [CUSTOMER_CONVERSATIONS.md](CUSTOMER_CONVERSATIONS.md), [USER_INTERVIEWS.md](USER_INTERVIEWS.md), [the guide](CUSTOMER_INTERVIEW_GUIDE.md) and [the tracker](CUSTOMER_RESEARCH_TRACKER.md) | Three fictional sample conversations, and the questions and plan for real ones. None of those has taken place yet |
| [LANDING_COPY.md](LANDING_COPY.md) and [LAUNCH.md](LAUNCH.md) | The words of the home page and of the launch |
