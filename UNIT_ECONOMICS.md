# Unit economics

Every number is an assumption unless it has a link. Each one is stated, so you can replace it.

## What a customer is worth

| Per month | |
|---|---|
| Their bill today, at list price | $10,000 |
| After TokenPilot's advice, if half remains | $5,000 |
| What they pay Meterline, at 20% off | $4,000 |
| What Meterline pays the providers | $3,400 |
| **Gross profit** | **$600** |

That is a 15% margin, which one source calls [typical for thin cloud resale](https://www.cloudmagazin.com/en/2026/07/17/cloud-marketplace-when-partners-lose-out-on-margins/). A one-year contract brings $48,000 of revenue and **$7,200 of gross profit**. We count one year only.

Our own tool makes the deal smaller. That is still the right order. A customer who commits to $10,000 and finds the savings later is left with capacity they cannot use, and does not renew.

## What a customer costs

- An hour of our time costs $50.
- 4% of reports lead to a call. 25% of calls lead to a contract. So one customer takes 100 reports and 4 calls.
- A call takes two hours with preparation, so 4 calls cost $400.
- Paid plans for [hosting](https://vercel.com/pricing), [database](https://supabase.com/pricing) and [email](https://resend.com/pricing) cost $65 a month, about 50 cents a report. AI costs less than a cent. We leave both out.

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

Cost per customer is 100 reports plus $400. Together the channels pay back in five months ($3,000 / $600). Personal reports barely break even. We would still send them in the first month, because they also start conversations.

## The conversion we need

At $26 a report, a customer has to cost less than $7,200:

$26 / (call rate x close rate) + $100 / close rate < $7,200

| | We assume | Break-even |
|---|---|---|
| Report to call | 4% | 1.5%, if 25% of calls close |
| Call to customer | 25% | 10.4%, if 4% ask for a call |

A [collection of benchmarks](https://konabayev.com/blog/b2b-saas-conversion-benchmarks-2026/) lists 20 to 25% from sales-qualified lead to customer, and warns that nobody knows how it was measured. We found no usable figure for report to call, so that is the first rate to measure.

## $1M ARR in 18 months

- $1,000,000 / $48,000 = 21 customers
- 21 customers x 100 = 2,100 reports and 84 calls
- If a contract takes two months to sign, those reports must come in the first 16 months: 131 a month
- Cost: 2,100 x $26 + 84 x $100 = $63,000, against $151,200 of first-year gross profit

What would have to be true:

1. The tool makes 131 reports every month, against 100 in its launch month. Launches fade, so shared reports and invoice links have to carry it.
2. Customers still need $5,000 a month of capacity after optimising.
3. Meterline can buy at 32% below list ($3,400 / $5,000). We trust this assumption least.
4. The first customers renew after a year.

ARR also flatters a reseller. If only the margin counted as revenue, $1M would take 139 customers ($1,000,000 / $7,200).
