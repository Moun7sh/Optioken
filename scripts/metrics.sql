-- The numbers in METRICS.md, per week. Run it on the app's Postgres database.

-- Completed reports, and which share of them found more than $1,000 a month or was
-- started from someone else's report.
select date_trunc('week', to_timestamp(created_at)) as week,
       count(*) as reports,
       avg(((data::json ->> 'save')::numeric > 1000)::int) as find_over_1000,
       avg((parent is not null)::int) as from_another_report
from reports
where from_alert = 0
group by 1 order by 1;

-- Qualified leads, and how many of them asked for a call.
select date_trunc('week', to_timestamp(leads.created_at)) as week,
       count(distinct email) as qualified_leads,
       sum(wants_call) as calls
from leads join reports on reports.id = report_id
where (data::json ->> 'save')::numeric > 1000
group by 1 order by 1;
