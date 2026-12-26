# Metrics

## North Star: qualified leads per week

A qualified lead is a person who leaves an email address on a report that found more than $1,000 a month.

It is the one number that needs everything to work. The right people have to arrive, trust us with real volumes, find savings that matter and want to hear more. It is also what Meterline gets out of a free tool. People need Optioken when a bill or a price changes, a few times a year, so counting daily users would say nothing.

## Three numbers that drive it

1. **Reports per week.** Do people find us, and is the form easy enough to finish?
2. **Share of reports that find more than $1,000 a month.** Are they the right people?
3. **Share of reports started from someone else's report.** Does sharing bring new users?

The database already has all of them:

```sql
select date_trunc('week', to_timestamp(created_at)) as week,
       count(*) as reports,
       avg(((data::json ->> 'save')::numeric > 1000)::int) as find_over_1000,
       avg((parent is not null)::int) as from_another_report
from reports
where from_alert = 0
group by 1 order by 1;
```

```sql
select date_trunc('week', to_timestamp(leads.created_at)) as week,
       count(distinct email) as qualified_leads,
       sum(wants_call) as calls
from leads join reports on reports.id = report_id
where (data::json ->> 'save')::numeric > 1000
group by 1 order by 1;
```

## What we would instrument first

Where people give up. We count finished reports, not visits, so today we cannot tell a weak audience from a hard form. We would count four moments, without cookies or personal data: the calculator opened, a first value changed, an AI draft confirmed, and a report made.

## What would change our direction

| After 200 reports | What it means | What we do |
|---|---|---|
| Fewer than 20 find $1,000 a month | We reach hobbyists | Change channels, not the product |
| Fewer than 4 people ask for a call | They like the answer but do not want Meterline. Below 1.53% we lose money on each customer (`UNIT_ECONOMICS.md`) | Stop promoting, and test invoice links and price alerts instead |
| Fewer than 1 in 5 people who open the calculator finish | The form is too hard | Simplify it before finding more visitors |

One number should not grow: people who tell us that a recommended model was not good enough. Each case means checking a quality tier, however many leads that week brought.
