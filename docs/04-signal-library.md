# 4. The signal library

A **signal** is a dated, public, checkable event that suggests a company needs what you sell *now*. Intent data (someone at the company read an article about your topic) is weaker: it shows interest, not need. This library focuses on **events**.

The working copy is [`templates/signal-library.csv`](../templates/signal-library.csv). The scripts read the points and shelf life from it.

## Starter library (generic B2B infrastructure)

| ID | Signal | Where to see it | Points | Shelf life (days) | Strength | Why it matters |
| --- | --- | --- | --- | --- | --- | --- |
| S01 | New licence or permission in a target market | Regulator / public registers | 3 | 180 | Strong | They are allowed to launch; the build starts now |
| S02 | New local product, currency or market launch, or "coming soon" | Product / help pages, press | 3 | 120 | Strong | They're building what you sell into right now |
| S03 | Gap: live in some target markets but missing one you cover | Product / help pages | 2 | 180 | Strong | A concrete, specific opening line |
| S04 | Local market or country lead hired | Careers page, LinkedIn, press | 2 | 90 | Medium | Someone now owns the launch and the budget |
| S05 | Hiring for the function you serve (e.g. payments, partnerships) | Careers page | 1 | 60 | Medium | Building the capability; may be a buyer persona arriving |
| S06 | New partner announced in your category | Press, partner pages | 2 | 120 | Medium | They're buying in your category; you can be the second provider |
| S07 | Funding round tied to expansion | Press, funding databases | 1 | 120 | Weak | Money is there, but not always for your use case |
| S08 | Provider exit, outage or complaints about the current provider | Press, review sites, forums | 3 | 90 | Strong | Pain is visible and urgent |
| S09 | Existing relationship with your company (vendor, partner, shared client) | Your own CRM / partner list | 2 | 365 | Strong | Warm path in; often the strongest source of past wins |
| S10 | A champion changed jobs: a past user moved to a prospect | LinkedIn, CRM | 2 | 120 | Strong | Someone inside already knows you |
| S11 | Local tax or regulatory product launched (e.g. a local savings account type) | Product pages, press | 2 | 180 | Medium | Commitment to the market, needs local infrastructure |
| S12 | New legal entity in or near the target region | Company registers | 1 | 180 | Weak | Often a precursor to launch |
| S13 | Regulatory deadline that forces a change (new rule, licence condition, provider must be replaced) | Regulator publications, company statements | 3 | 180 | Strong | A date they can't move; the decision has to happen before it |
| S14 | New senior leader in a buying role (CFO, COO, head of product or payments) | LinkedIn, press, company news page | 2 | 120 | Medium | New leaders review vendors in their first 6 months |
| S15 | Merger, acquisition or new owner | Press, company registers | 2 | 180 | Medium | Systems and providers get consolidated; someone has to choose |

Start with these, then **replace the points with what your own back-test and reply data show** (see [back-testing](06-backtest.md)).

## Rules for a good signal

- **Dated.** If you can't say when it happened, it isn't a signal.
- **Sourced.** A link and a quoted sentence. A company's own page beats a news article, which beats a blog post, which beats your memory.
- **Specific.** "They are growing" is not a signal. "They launched in market A in January, not yet in market B" is.
- **Actionable.** It must give you something true and relevant to say in the first line of a message.

## Source strength

| Grade | Meaning | Example |
| --- | --- | --- |
| 🟢 | The company's own words, or an official register | Help page, press release, licence register |
| 🟡 | A reputable third party quoting the company | Trade press article |
| 🔴 | Hearsay, search summaries, AI output not yet opened | Search snippet, a model's answer, a forum or review post |

Only 🟢 and 🟡 signals can move an account into Hot. 🔴 means "open it before you act". A forum complaint (S08) stays 🔴 until the company's own status page, help page or statement confirms it.

## When pages disagree

Companies' own pages contradict each other: a help page says one thing, a pricing page another. The **newest dated page wins**, and the call confirms. Write the conflict down; it makes a good discovery question.
