# Example: a fictional market

Everything here is invented: the companies, the markets (A, B, C), the pages (example.com) and the dates. It exists so you can run the scripts and see how the loop behaves.

**The story:** you sell infrastructure to investing apps expanding into markets A, B and C. Last week you had 6 accounts in Hot (the demo uses `--size 6`; a real list is ~30).

What happens in the week of 11 Jan 2027 (`sample-output/monday-report.md`):

| Account | What happened | Loop decision |
| --- | --- | --- |
| Northwind Invest | 4 touches, no reply for 4 weeks, no new signal | **Leaves** (quiet), 8-week cooldown |
| Brightpath Markets | Replied, call booked | **Leaves** Hot, moves to the conversation funnel |
| Lumen Wealth | "Already signed with a provider for market C" | **Leaves** (nurture): back on Watch with a follow-up date before the contract renews |
| Harbor & Pine Capital | Finished its sequence, weak score | **Replaced** by a stronger newcomer |
| Orbit Brokerage | New permission for market C + "card only" deposit page | **Enters** |
| Saffron Apps | "Coming to market B in spring" + hired a market B manager | **Enters** |
| Vantage Row | New on Radar this month (radar_diff) with a fresh permission | **Enters** |
| Meridian Savings App | Forum complaints after a provider change, confirmed on its own status page | **Enters** |
| Copperline Markets | Signal fired but list is full | **Waits** for a slot |
| Quill Capital | Funding only (1 point) | Below threshold, stays on Watch |
| Halcyon Invest | Search snippet only, not validated | **Not counted** until someone opens the source |

Re-run it with `--size 30` to see what happens when there's room for everyone.
