# Unit economics

Every number is an assumption unless it has a link. Each one is stated, so you can replace it.

## What a customer is worth

| Per month | |
|---|---|
| Their bill today, at list price ([where AI is the product](https://www.rho.co/blog/how-much-do-startups-spend-on-ai)) | $10,000 |
| After Optioken's advice, if half remains | $5,000 |
| What they pay Meterline, at 20% off | $4,000 |
| What Meterline pays the providers | $3,400 |
| **Gross profit** | **$600** |

That is a 15% margin, which one source calls [typical for thin cloud resale](https://www.cloudmagazin.com/en/2026/07/17/cloud-marketplace-when-partners-lose-out-on-margins/). A one-year contract brings $48,000 of revenue and **$7,200 of gross profit**. I count one year only.

The tool itself makes the deal smaller. That is still the right order. A customer who commits to $10,000 and finds the savings later has bought capacity they cannot use, and does not renew.

## What a customer costs

- An hour of work costs $50.
- 4% of reports lead to a call, and 25% of calls to a contract. So one customer takes 100 reports and 4 calls.
- A call takes two hours with preparation, so 4 calls cost $400.
- [Hosting](https://vercel.com/pricing), [database](https://supabase.com/pricing), [email](https://resend.com/pricing) and AI cost about $66 for 100 reports. I leave that out.

| Channel | Hours | Reports | Cost per report | Cost per customer |
|---|---|---|---|---|
| Migration page and forum | 12 | 20 | $30 | $3,400 |
| Open-source issues | 8 | 10 | $40 | $4,400 |
| Personal reports to 60 leads | 20 | 15 | $67 | $7,067 |
| Show HN | 8 | 30 | $13 | $1,733 |
| Reddit, Discord, newsletter | 4 | 10 | $20 | $2,400 |
| Shared reports | 0 | 15 | $0 | $400 |
| **First month together** | **52** | **100** | **$26** | **$3,000** |
| Links in Meterline's invoices, once built | 6 | 30 | $10 | $1,400 |

Personal reports barely break even, but they also start conversations.

## The conversion it takes

A customer has to cost less than the $7,200 they bring:

$26 / (call rate x close rate) + $100 / close rate < $7,200

So at least 1.53% of reports must lead to a call if 25% of calls close. Or 10.4% of calls must close if 4% ask for one. [One collection of benchmarks](https://konabayev.com/blog/b2b-saas-conversion-benchmarks-2026/) lists 20 to 25% from sales-qualified lead to customer, and warns that nobody knows how it was measured. I found no figure for report to call, so that is the first thing to measure.

## $1M ARR in 18 months

If a contract takes two months to sign, all reports must come in the first 16 months.

| | Conservative | Base | Optimistic |
|---|---|---|---|
| Reports that lead to a call | 2% | 4% | 6% |
| Calls that close | 15% | 25% | 30% |
| Contract per month | $2,500 | $4,000 | $8,000 |
| Margin | 10% | 15% | 20% |
| Gross profit in one year | $3,000 | $7,200 | $19,200 |
| Cost per customer | $9,333 | $3,000 | $1,778 |
| Payback | 37 months | 5 months | 1 month |
| Customers for $1M | 34 | 21 | 11 |
| Reports a month | 709 | 132 | 39 |

The base case spends 2,100 x $26 + 84 x $100 = $63,000 to earn 21 x $7,200 = $151,200. The conservative case loses money on every customer, and `METRICS.md` says when to stop.

What would have to be true for the base case:

1. The tool makes 132 reports every month, against 100 in its launch month. Launches fade, so shared reports and invoice links have to carry it.
2. Customers still need $5,000 a month of capacity after optimising.
3. Meterline buys at 32% below list ($3,400 / $5,000). I trust this assumption least.
4. The first customers renew after a year.

ARR flatters a reseller. If only the margin counted, $1M would take 139 customers.
