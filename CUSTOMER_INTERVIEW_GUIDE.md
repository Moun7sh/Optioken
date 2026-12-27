# Customer interview guide

How to hold the three conversations that the brief asks for: 10 to 15 minutes each, with people who pay for an LLM API. [CUSTOMER_RESEARCH_TRACKER.md](CUSTOMER_RESEARCH_TRACKER.md) shows where each one stands, and [CUSTOMER_CONVERSATIONS.md](CUSTOMER_CONVERSATIONS.md) holds fictional samples until real results replace them. What public sources already say is in [CUSTOMER_PROBLEM_VALIDATION.md](CUSTOMER_PROBLEM_VALIDATION.md).

## Rules

- Only real conversations count. A post that somebody wrote online is not an interview, and neither is the [illustrative section](#sample-customer-feedback-illustrative-only) at the end.
- Quotes are word for word. If the exact words are gone, it is not a quote.
- Names and unapproved notes stay out of this public repository.
- An answer that contradicts the product is worth more than a compliment.

## Whom to ask

A founder, a CTO or the engineer who runs the feature, at a company that pays for an LLM API and has seen the bill. In [CUSTOMER_SEGMENTATION.md](CUSTOMER_SEGMENTATION.md) these are segments 1 and 3. Someone who only uses ChatGPT cannot help here.

## Where to find them

| Place | How to ask | Good to know |
|---|---|---|
| People you know: alumni, former colleagues, founders from your university's incubator | Write to them directly, and ask each one who else has such a bill | The fastest way, so start here |
| LinkedIn | Look for a CTO or founding engineer among second-degree contacts, check that their product uses an LLM, and ask the shared contact to introduce you | One personal message per person. No collected lists and no automated messages |
| People who wrote or spoke about their LLM in production | Mention one detail of what they published, and use the contact they give there | Their text is a reason to talk to them, not a source of quotes |
| [Latent Space Discord](https://www.latent.space/p/community) | Introduce yourself, then ask who has had to explain an LLM bill | Read the rules of the channel first |
| [OpenAI developer forum](https://community.openai.com/guidelines) | Help with a question about cost, then ask that person for 15 minutes | Its rules forbid pitches to other members |
| [GenerativeAI Community](https://genaicommunity.ai/), mostly in Bangalore | Ask how others keep their production costs under control, and say that you are building a tool | Joining needs approval, and promoting your own product can get you banned |
| [r/LLMDevs](https://www.reddit.com/r/LLMDevs/) | Ask the moderators before you post | It removes self-promotion |
| Local AI and startup meetups | Ask after a talk | Too slow for a deadline within days |

## Outreach message

To one person:

> Hi [name], I'm building a free tool that shows where a team can spend less on LLM APIs. You run [product], so you have probably seen one of those bills. Could I ask you about it for 15 minutes, today if possible? I'm not selling anything. I'd like to quote you in the project's public notes, but only if you agree, and by initials if you prefer.

In a community that allows such questions:

> I'm building a free calculator for LLM API costs, and I'd like to learn from people who pay such a bill. When did yours last surprise you, and what did you do about it? If you have 15 minutes for a call today, please send me a message.

Fit the second sentence to each person. If nobody answers within a day, send one reminder. Then ask someone else.

## Ask for permission first

> May I take notes and quote you in a public document? I can use your initials and leave out your company's name.

If they say no, thank them. What they say can still help, but it cannot be one of the three conversations.

## Twelve questions

The six with a star fit into ten minutes. The letters are the guesses in the [tracker](CUSTOMER_RESEARCH_TRACKER.md#what-the-product-guesses) that an answer can support or contradict.

| | Question | Guess |
|---|---|---|
| 1 ★ | What does your product use LLM APIs for, and which models? | |
| 2 ★ | Roughly how much was the last monthly bill, and who looks at it? | A |
| 3 ★ | When did a bill last surprise you, and what did you do? | A |
| 4 ★ | What have you tried to bring it down, and what got in the way? | D |
| 5 | How did you choose your current model? What made you change it the last time? | D |
| 6 | Will one of your models be switched off soon? What is the plan? | E |
| 7 ★ | How would you notice that a cheaper model is not good enough? | C |
| 8 | Where would you look up how many tokens a request uses? | B |
| 9 | Which part of the work could wait a few hours, and how much of each prompt is always the same? | B |
| 10 ★ | Put their numbers into Optioken together, or let them open their usage CSV. What do you not believe here? | B, C |
| 11 | Whom would you send this report to, and what would they ask? | F |
| 12 | Have you ever committed to a yearly amount for a discount, with a cloud or an AI provider? What decided it? | G |

- Ask about what they did, not what they would do. After an answer, wait, then ask "What happened then?"
- Show the tool last, so that it does not shape the other answers.
- If they use OpenAI or Claude directly, also ask for the first line of a usage CSV. It holds only column titles, no usage. Neither provider publishes those titles, so one real file shows whether the import works.

## Notes for one conversation

Copy this for each person into the folder `private`, which git ignores.

```text
Code:                    P1, P2, ... as in the tracker
Date and length:
Call or in person:
May I take notes?        yes / no
May I quote them?        yes / no, as: name / initials / role only
Role:
Company stage:           pre-seed / seed / Series A / later
LLM spend per month:     under $1,000 / $1,000 to $10,000 / $10,000 to $50,000 / over $50,000
Models, and what for:

Answers, by question number:

Quotes, word for word (at least three):
1.
2.
3.

What surprised me most:
Guesses it supports:
Guesses it contradicts:
What I will change, and where:
```

## After each conversation

1. Write out the notes within an hour, while the exact words are still there.
2. Put what they agreed to into [CUSTOMER_CONVERSATIONS.md](CUSTOMER_CONVERSATIONS.md), in 150 to 300 words.
3. Update the tracker: the status, and what the conversation says about each guess.
4. Change the product, [GTM.md](GTM.md) or [UNIT_ECONOMICS.md](UNIT_ECONOMICS.md) only where a conversation gives a reason, and name the conversation in the commit message. If it changed nothing, say so and why.

## Sample Customer Feedback (Illustrative Only)

**Nobody said any of this.** The three profiles below are hypothetical. No person, company or interview is behind them, and they are not customer validation. I wrote them to prepare my questions. The three conversations in [CUSTOMER_CONVERSATIONS.md](CUSTOMER_CONVERSATIONS.md) are fictional samples too, until real ones replace them.

### Hypothetical profile 1: an independent AI developer

- **Likely problem (hypothetical):** They pay the bill alone. They picked a model on the first day and have not compared it with another since, because reading price lists takes longer than the change itself.
- **What they would want (hypothetical):** An answer within minutes, without an account or a sales call.
- **Potential objections (hypothetical):** The bill is too small to be worth the work of switching. They do not know how many tokens a request uses.
- **Features they may find useful (hypothetical):** No account, the import of a usage CSV, and a report that says so when there is little to save.
- **Questions that would test this:** 2, 5 and 8.

### Hypothetical profile 2: a startup founder

- **Likely problem (hypothetical):** The LLM bill grows faster than revenue. Nobody can say whether the model, the prompts or the volume is the reason, or what the bill will be when usage doubles.
- **What they would want (hypothetical):** One figure for the possible savings each month, with reasons that an engineer can check.
- **Potential objections (hypothetical):** A cheaper model could give customers worse answers. A tool from a company that sells LLM capacity could be a sales pitch.
- **Features they may find useful (hypothetical):** The chart of what each change saves, saved scenarios that compare two volumes, a report link to pass on, and savings that never include Meterline's own offer.
- **Questions that would test this:** 3, 7, 11 and 12.

### Hypothetical profile 3: a software engineer working with multiple LLM APIs

- **Likely problem (hypothetical):** Every provider bills caching, batch work and long prompts differently. List prices alone do not show which model is cheaper.
- **What they would want (hypothetical):** The cost of the same traffic at several providers, with each provider's own rules applied.
- **Potential objections (hypothetical):** Published test scores say little about their own task. Averages hide how different their requests are. Another provider means new prompts and new tests.
- **Features they may find useful (hypothetical):** Up to eight workloads in one report, the three cheapest models that meet the quality bar, and the choice to leave providers out.
- **Questions that would test this:** 4, 6, 7, 9 and 10.

If a real conversation contradicts a profile, the person is right, and I correct or remove the profile.
