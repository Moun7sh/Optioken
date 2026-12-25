# TokenPilot
TokenPilot helps engineering leads estimate the monthly cost of text inference. Compare models by task, inspect each discount and share a public estimate with finance.

[15-second screenshot walkthrough](demo.mp4) · Live URL pending deployment

![Calculator](screens/home.png)
![Estimate](screens/result.png)
![Alternatives](screens/options.png)

## Quick start
Use Python 3.12 in this directory.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app:app
```

Open http://localhost:8000. Manual reports work offline. Run ruff check . then mypy app.py engine.py and python -m pytest -q.

## Deploy
Build the included Dockerfile on a single persistent Linux host. Mount writable storage at /data and expose port 8000 behind HTTPS. Set ORIGIN to the canonical HTTPS URL, DATABASE to /data/pilot.db, OPENAI_API_KEY to an isolated key, RESEND_KEY and FROM_EMAIL to a verified sender's credentials and address respectively. Inject secrets at runtime. Check proxy IP forwarding only from trusted infrastructure. Confirm live intake, delivery and card rendering. Replace the pending URL above and check mobile Lighthouse (85 performance, 90 accessibility, 90 best practices).

## Decisions
1. Python keeps the pricing code in the language I can most readily audit. Plain JavaScript handles a small form without a TypeScript build step. Server-side Pydantic enforces the contract.
2. SQLite gives transactional counters on one host but requires durable storage.
3. Snapshot reports remain reproducible when prices change at the expense of freshness.
4. Separating delayed requests sacrifices some stackable discounts to avoid overstating savings.
5. Public links allow quick review but reveal volumes. Contact fields are stored separately.

## Before submission
Complete interviews, replace reflection prompts with personal observations, log each day honestly and verify the date window. Recheck tier evidence and current model availability. Push main to a public repository and confirm green Actions. Submit both URLs in one Google Form. Do not publish local databases or keys.
