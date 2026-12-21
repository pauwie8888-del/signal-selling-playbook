# 2. The funnel

The funnel has two halves: the account funnel decides which companies get your attention, and the conversation funnel tracks what happens once you talk.

```mermaid
flowchart TB
    R["Radar · everyone who can buy (e.g. ~400)"] --> W["Watch · fits the profile, no signal yet (e.g. ~100)"]
    W -->|signal fires| H["Hot · live signal, worked now (e.g. 30 at a time, ~60–70 over 90 days)"]
    H --> RE["Replied (e.g. 10–12)"] --> D["Discovery (e.g. 6–8)"] --> Q["Qualified (e.g. 2–3)"]
    H -.->|goes quiet| W
```

The example numbers are for one seller over 90 days in a market of a few hundred possible buyers.

**How the numbers fit together.** The Hot list holds 30 accounts at a time. Accounts leave as they reply, go quiet or get replaced, so about 60–70 accounts pass through Hot in 90 days (the first small batch only goes out at the end of month 1). A reply counts per *account*: anyone in the buying group answering, including via a warm intro. 10–12 replies from 60–70 accounts is a 15–20% account reply rate. That is an assumption for signal-timed, multithreaded, warm-first outreach, not a benchmark for cold email; replace it with your own numbers after the first month.

## The stages

| Stage | Entry gate | How you work it | Effort |
| --- | --- | --- | --- |
| **Radar** | Allowed and able to buy (right licence, right business model, right markets) | Re-checked once a month for new entries and changes | 1:many, automated |
| **Watch** | On Radar **and** fits the ideal customer profile | Watched weekly for signals. No outreach. | 1:few |
| **Hot** | On Watch **and** at least one verified, recent signal | Researched, mapped, contacted with a signal-based message | 1:1 |
| **Replied** | A real reply (not an out-of-office) | Book a discovery call | 1:1 |
| **Discovery** | A call happened | Map how their process works today, who decides, what it costs them | 1:1 |
| **Qualified** | Need + timing + champion + a clear picture of how it would work | Into the deal process (stakeholders, technical fit, proposal) | 1:1 |

The Qualified gate is a light version of MEDDICC: need = identified pain, champion = champion, timing and how it would work = decision process and criteria. Teams that already run MEDDICC or MEDDPICC can use their own fields here; the gate just has to be written down.

## The Hot zone is a rolling list

The Hot list has a **fixed size** (for example 30), because that's how many accounts one person can work properly. The *names* change every week:

- When a Watch account's signal fires, it **enters** Hot (if there's a free slot or it outranks the weakest Hot account).
- When a Hot account has had its full sequence with no reply and its signal is old, it **leaves** Hot and goes back to Watch. It can come back when the next signal fires.
- New companies enter **Radar** every month (new licences, new market entries), so the funnel keeps refilling from the top.

The details are in [the weekly signal loop](03-signal-loop.md).

## Reading the funnel

- **Few replies, but the Hot accounts are right?** Change the message, keep the signals.
- **Replies but no discovery calls?** The message promises something the call doesn't deliver, or you're talking to the wrong role.
- **Discovery calls but nothing qualifies?** The profile or the segment is wrong. That's a bigger problem: see the day-75 stop rule.
- Change **one variable at a time**, and only when the rest of the funnel works. Otherwise you can't tell what fixed it.
