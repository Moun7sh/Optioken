# Unit economics

**This is a model, not a result.** Meterline is fictional and has sold nothing. Numbers without a link are assumptions, or follow from them. [GTM.md](GTM.md) and [METRICS.md](METRICS.md) use the same ones.

## What a customer is worth

| Per month | Assumption |
|---|---|
| Bill today, at list price ([where AI is the product](https://www.rho.co/blog/how-much-do-startups-spend-on-ai)) | $10,000 |
| Left after Optioken's advice | $5,000 |
| Paid to Meterline, 20% below list | $4,000 |
| Paid to the providers | $3,400 |
| **Gross profit**, a 15% margin | **$600** |

One source calls 15% [typical for thin cloud resale](https://www.cloudmagazin.com/en/2026/07/17/cloud-marketplace-when-partners-lose-out-on-margins/). The **annual contract value is $48,000**, and it brings **$7,200 of gross profit**. I count one year only.

The tool makes the deal smaller. But a customer who commits to $10,000 and finds the savings later cannot use what they bought, and does not renew.

## From report to customer

**100 reports lead to 4 booked calls (4%), and 4 calls to 1 paying customer (25%).**

[One collection of benchmarks](https://konabayev.com/blog/b2b-saas-conversion-benchmarks-2026/) lists 20 to 25% from sales-qualified lead to customer, but cannot say how it was measured. I found no figure for report to call, so I would measure that first.

## What a customer costs

An hour costs $50. A call takes two with preparation, so 4 calls cost $400. I leave out [hosting](https://vercel.com/pricing), [database](https://neon.com/pricing) and [email](https://resend.com/pricing), which cost far less.

| Channel | Hours | Reports | Cost per report | Cost per customer |
|---|---|---|---|---|
| Migration page and forum | 12 | 20 | $30 | $3,400 |
| Open-source issues | 8 | 10 | $40 | $4,400 |
| Reports for 60 leads | 20 | 15 | $67 | $7,067 |
| Show HN | 8 | 30 | $13 | $1,733 |
| Reddit, Discord, newsletter | 4 | 10 | $20 | $2,400 |
| Shared reports | 0 | 15 | $0 | $400 |
| **First month** | **52** | **100** | **$26** | **$3,000** |
| Invoice links, once built | 6 | 30 | $10 | $1,400 |

Cost per customer = 100 x cost per report + $400.

## Break-even

A customer must cost less than the $7,200 they bring:

$26 / (call rate x close rate) + $100 / close rate < $7,200

So at least 1.53% of reports must lead to a call if 25% of calls close, or 10.4% of calls must close at a call rate of 4%. In the base case, a customer pays back in 5 months ($3,000 / $600).

## $1M ARR in 18 months

$1M / $48,000 = 20.8, so 21 customers. If signing takes two months, all reports must come in the first 16. The first four rows are assumptions.

| | Conservative | Base | Optimistic |
|---|---|---|---|
| Report to call | 2% | 4% | 6% |
| Call to customer | 15% | 25% | 30% |
| Contract per month | $2,500 | $4,000 | $8,000 |
| Margin | 10% | 15% | 20% |
| Gross profit a year | $3,000 | $7,200 | $19,200 |
| Cost per customer | $9,333 | $3,000 | $1,778 |
| Customers for $1M | 34 | 21 | 11 |
| Reports a month | 709 | 132 | 39 |
| Calls a month | 14.2 | 5.3 | 2.3 |
| Customers a month | 2.1 | 1.3 | 0.7 |

The base case spends $63,000 (2,100 x $26 + 84 x $100) to earn $151,200 (21 x $7,200). The conservative case loses money.

## What could break this

- **Launches fade.** The base case needs 132 reports every month, against 100 at launch.
- **Smaller contracts.** If only $2,500 a month is left, $1M takes 42 customers.
- **Buying price.** Meterline has to buy at 32% below list. At 25% below, a year brings $3,000, exactly what the customer costs. I trust this least.
- **Renewals.** The first customers have to renew after a year.

ARR flatters a reseller. If only the margin counted, $1M would take 139 customers.
