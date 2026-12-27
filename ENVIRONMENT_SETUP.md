# Environment setup

Optioken takes its settings from environment variables. `optioken/settings.py` reads and checks them. This page says what each one does, where its value comes from and where to enter it.

## Mandatory or optional

**On your own computer nothing is mandatory.** Reports go into a SQLite file, and the AI helper, email and price alerts are switched off.

**Online, one variable is mandatory:**

| Variable | What it is | Without it |
|---|---|---|
| `DATABASE_URL` | Address of a Postgres database, such as `postgresql://user:password@host/name` | Saved reports disappear, because Vercel does not keep files |

**One feature each. All of them are optional:**

| Feature | Variables | Without them |
|---|---|---|
| AI helper | `OPENAI_API_KEY` | The page says it is switched off, and visitors fill in the form themselves |
| The report by email | `RESEND_KEY` and `FROM_EMAIL` | Contact details are saved, and the page says that email is switched off |
| A message about each new lead | `LEADS_EMAIL`, besides those two | Leads are only in the database |
| Price alerts | `CRON_SECRET`, besides those two | Nobody hears when prices drop, and the page says so |

**Only outside Vercel, which fills in the first two itself:**

| Variable | What it is | Without it |
|---|---|---|
| `ORIGIN` | The public address, such as `https://optioken.example.com` | Links in emails and previews lead to `http://localhost:8000` |
| `TRUSTED_PROXIES` | How many proxies stand between visitors and the app | 0. Behind a proxy, all visitors would then share one hourly limit |
| `DATABASE` | Where the SQLite file is, if there is no Postgres | `optioken.db` in the project folder |

A value that cannot be right counts as missing. The app keeps running without that feature and writes the reason into its log, for example "OPENAI_API_KEY is ignored, because it is not one word without spaces or quotes." The log never shows a value.

## Where the values come from

### AI helper (OpenAI)

1. In the OpenAI dashboard, create a project for Optioken, so that its key, costs and limits stay separate.
2. Create an API key in that project. This is `OPENAI_API_KEY`.
3. The account needs credit. Without any, the log says `credit_balance_exhausted`, and visitors are asked to fill in the form.
4. Set a [monthly spend limit](https://developers.openai.com/api/docs/guides/spend-limits). The app stops at $5 a day by itself, and this second lock also holds if the key leaks.

### Email (Resend)

1. [Add a domain](https://resend.com/domains) that you own. Resend shows DNS records to enter where you bought it. Wait until the domain is verified.
2. Create an [API key](https://resend.com/api-keys). This is `RESEND_KEY`.
3. `FROM_EMAIL` is a sender on that domain, such as `Optioken <reports@your-domain.com>`.
4. `LEADS_EMAIL` is the one address that hears about new leads.

**No domain yet?** Set `FROM_EMAIL` to `onboarding@resend.dev`. Resend then delivers to the address of your own Resend account and to nobody else. Other visitors read that the email could not be sent.

### Database

On Vercel, open the project's **Storage** page, create a free Neon database and connect it to Production. That sets `DATABASE_URL`.

For any other Postgres, use its pooled address. Special characters in the password have to be written as codes, such as `%40` for `@`.

The app creates its three tables on first use. They have not changed since the first release, so there are no migrations. The first change to a table will need one.

### Price alerts

`CRON_SECRET` is any long random text. This prints one:

```sh
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Vercel sends it along when it starts the daily check in `vercel.json`. Elsewhere, call `/tasks/price-alerts` once a day with the header `Authorization: Bearer` and the secret.

### Frontend

There is nothing to set. The browser code gets no variables and no keys. It talks to this server only, and its built files are in git, so hosting needs no Node.

## Where to enter them

### On your computer

Copy `.env.example` to `.env` and fill in what you want to use. Git ignores that file. Then start the app with it:

```sh
uvicorn app:app --env-file .env
```

### On Vercel

1. Open the project, then **Settings** and **Environment Variables**.
2. Under **Type**, choose **Secret** for `OPENAI_API_KEY`, `RESEND_KEY` and `CRON_SECRET`. Nobody can read a secret again after saving it. Choose **Config** for `FROM_EMAIL` and `LEADS_EMAIL`.
3. Enter the name and the value, choose **Production** and save.
4. **Redeploy.** A deployment keeps the values it was made with, so nothing changes until then.

### In a container

Add `--env-file .env` to the `docker run` command in the [README](README.md#deploy), and set `ORIGIN` as well. Delete the `DATABASE` line from that file first. The image has its own path on the `/data` volume, and another one would not survive a restart.

## Check that it works

1. **`/health`** says which features have their variables: `{"status": "ok", "ai": true, "email": true}`. It does not say whether a key is accepted.
2. **The log** names every value that is ignored, and what a feature still lacks. On Vercel it is on the project's **Logs** page.
3. **`python -m scripts.check_live https://your-address`** saves a report, compares its numbers with this code and checks the protections.
4. **The live tests** send eight descriptions to the real model and one email to an address that Resend keeps for tests. They cost about a cent, and never run unless you ask for them:

```powershell
$env:RUN_LIVE_TESTS = "1"
python -m dotenv run -- python -m pytest tests/test_live.py -v
```

On macOS and Linux:

```sh
RUN_LIVE_TESTS=1 python -m dotenv run -- python -m pytest tests/test_live.py -v
```

5. **Your own inbox.** Leave your address on a report of the deployed app. Only this shows that an email arrives.

## Keep keys secret

Keys stay on the server. They are never in the pages, the browser code, an answer or the log, and tests check that. Do not put them into code, issues, chats or screenshots. If a key gets out, delete it at OpenAI or Resend, create a new one, enter it and redeploy.
