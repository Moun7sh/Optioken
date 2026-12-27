# Metrics

**All targets are proposals. Nothing has been measured with real visitors yet.** [GTM.md](GTM.md) and [UNIT_ECONOMICS.md](UNIT_ECONOMICS.md) use the same numbers.

## North Star: qualified leads per week

A qualified lead is a person who leaves an email address on a report that found more than $1,000 a month. That takes everything at once: the right people arrive, trust the tool with real volumes, and find savings that matter. It is also what Meterline gets from a free tool.

**Daily and monthly active users (DAU, MAU) would mislead.** People need Optioken when a bill or a price changes, a few times a year. Someone who saves $3,000 a month and comes back next quarter would count as lost.

## Three numbers that drive it

1. **Reports per week.** Do people find it, and is the form easy enough to finish?
2. **Share of reports that find more than $1,000 a month.** Are they the right people?
3. **Share of reports started from someone else's report.** Does sharing bring new users?

## The funnel

| Step | Target, first month | Counted by |
|---|---|---|
| Opens the calculator | 700 | `calculator_opened` |
| Starts the form | 250 | `form_started` |
| Completes a report | 100 | `reports` table |
| Finds more than $1,000 a month | 30 | `reports` table |
| **Qualified lead** | **10** | `leads` table |
| Asks for a call | 4 | `leads` table |

## Events to build first

The app stores finished reports, not visits. So today I cannot tell a weak audience from a hard form. These events need no cookies or personal data:

| Event | Fires when | Also says |
|---|---|---|
| `calculator_opened` | the home page has loaded | whether a shared report led there |
| `form_started` | the first value changes | by hand, usage file or AI |
| `draft_confirmed` | someone confirms an AI draft | how many values they corrected |
| `report_opened` | someone opens a report's link | nothing else |

The database already holds the rest. [scripts/metrics.sql](scripts/metrics.sql) counts it per week, and a test runs both queries.

## What would change the direction

| After 200 reports | What it means | What I would do |
|---|---|---|
| Fewer than 20 find $1,000 a month (target: 60) | It reaches hobbyists | Change channels, not the product |
| Fewer than 4 people ask for a call (target: 8) | Below 1.53%, each customer costs more than they bring | Stop promoting, and test invoice links and price alerts |
| Fewer than 1 in 5 who start the form finish it (target: 2 in 5) | The form is too hard | Simplify it before finding more visitors |

One number should not grow: people who say that a recommended model was not good enough. Each case means checking a quality tier.
