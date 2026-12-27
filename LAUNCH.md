# Launch post

**Not published yet.** The AI helper and email have to work on the live site first. The post is meant for Meterline's blog and the thread for X, both on the day of the Show HN in [GTM.md](GTM.md). The numbers come from Optioken's example, at prices of 26 December 2026.

## Blog post

### How to save $2,673 a month on a $2,070 AI bill

You can't, of course. But three good tips will tell you that you can.

Take a support chatbot that answers 120,000 requests a month with Claude Sonnet 4.6. Each prompt is 4,000 tokens long, and 70% of it is the same every time. At list price that costs $2,070 a month. This is what three common tips save:

| Tip | On its own | One after the other |
|---|---|---|
| Cache the text that repeats | $849 | $849 |
| Move to a cheaper model that scores at least as well on a published test | $1,216 | $439 |
| Send the easiest 30% to a small model | $608 | $222 |
| **Together** | **$2,673** | **$1,510** |

Every number in the first column is right. You just can't have them all, because they cut the same dollars. Once the repeated text is cached, there is less left for a cheaper model to save.

[Optioken](https://optioken.vercel.app) works out the second column for you. Tell it what you send to which model, and it prices your stack again after every change. It compares 52 models from six providers, and shows where each price comes from. It only suggests a model that meets your quality bar on a published test for that kind of work. If there is nothing worth changing, it says so.

Here is the chatbot together with two more workloads:

```html
<script async src="https://optioken.vercel.app/static/embed.js" data-report="example"></script>
```

A benchmark has never seen your prompts, so try a new model on your own examples before you switch.

Optioken is free and needs no account. Anyone with the link to a report can see its models and volumes, but never your email. We made it at Meterline, where we sell committed AI capacity. What that would save you is shown apart from everything else.

What would yours save? https://optioken.vercel.app

## X thread

1. > Three good tips will save you $2,673 a month on a $2,070 AI bill.
   >
   > Cache your prompts: $849  
   > Move to a cheaper model: $1,216  
   > Send easy requests to a small one: $608
   >
   > Each number is right. Together they are impossible.

2. > They cut the same dollars. Once the repeated text is cached, there is less left for a cheaper model to save.
   >
   > One after the other, the three tips save $849, $439 and $222. That makes $1,510 a month, and still 73% off.

3. > So we built a calculator that prices your stack again after every change and counts each dollar once.
   >
   > 52 models, six providers, and a source for every price. It only suggests a model that meets your bar on a published test.

4. > Sometimes the answer is that your setup is already fine. Then it says so.

5. > Free, and no account. You get a link for your team, and your email is never on it.
   >
   > We are Meterline, and we sell committed AI capacity.
   >
   > What would yours save? https://optioken.vercel.app
