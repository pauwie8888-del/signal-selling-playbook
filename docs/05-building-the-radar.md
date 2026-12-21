# 5. Building the Radar

The Radar is **everyone who is allowed and able to buy** from you. It answers "who *can* buy?", not "who *needs* to?".

## Where the list comes from

In regulated markets the best source is free and official: the regulators' **public licence registers**. They tell you:

- which companies hold which licence,
- which countries each company is allowed to serve, including foreign companies that are "passported in" (allowed to serve another country on the strength of their home-country licence),
- the date each permission started, which is itself a signal.

Other sources: industry association member lists, conference exhibitor lists, app-store rankings in your category, competitors' public customer lists.

## Steps

1. **Pull every relevant register** into one table: one row per legal entity, with licence types, countries and dates. Keep the raw files and the download date.
2. **Apply the hard gates**: yes/no tests that a company must pass to be able to buy. Example: "must hold customer money", "must not be a bank itself", "must serve retail customers". Gates are yes/no.
3. **Flag, don't delete, the risky ones.** If compliance hasn't decided on a type of business yet (for example a high-risk side product), keep it on Radar with a flag. Compliance decides, not your spreadsheet.
4. **Record one row per legal entity**, and note brands with several entities. You'll merge them by hand later.
5. **Save the month's Radar** as a dated file. Next month, `scripts/radar_diff.py` shows who is new, who left and whose permissions changed.

## What you will probably find

When you compare your past wins to the whole Radar, the licence pattern alone barely separates anyone: most companies that can buy look the same on paper. That's the evidence for signal-based selling. **Registers show who can buy; live signals show who needs to.**

## From Radar to Watch

Score every Radar account on **fit**: how much it looks like your best customers. Use 4–6 simple traits, each worth points, and write down the reason for every point. The `fit_score` column in [`templates/radar.csv`](../templates/radar.csv) holds it. Accounts above your fit threshold go on Watch.

Typical fit traits (adapt them):

| Trait | Points |
| --- | --- |
| Cross-border player entering your markets (not a local incumbent) | +1 |
| Already permitted in all your target markets | +1 |
| Moves other people's money / data / goods for a living (like your past wins) | +2 |
| Many end-customers, so volume grows with them | +1 |
| Serves other companies that build on it (one deal reaches many) | +2 |

Where the scoring is wrong, overrule it, write why, and turn the reason into a new rule. That loop of "machine suggests, person overrules, rule improves" is how the scoring gets good.
