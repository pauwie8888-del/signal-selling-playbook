# 6. Back-testing signals

Before you trust a signal list, check it against the past: **did your past wins show any of these signals before the deal?**

## How

1. List every won deal you can date (the public announcement or the CRM close date).
2. For each, search for the signals in your library in the 3–24 months **before** the deal.
3. Fill in the table:

| Win | Deal date | Signal found before it | Signal type | Lead time |
| --- | --- | --- | --- | --- |
| Customer A | 2024-10 | Opened in a new market, 2024-02 | S02 | 8 months |
| Customer B | 2023-12 | Hired a country lead, 2022-02 | S04 | 22 months |
| Customer C | 2026-03 | Already a partner of the company | S09 | n/a |
| Customer D | 2023-06 | None found | – | – |

4. Do the same for **lost deals and churned customers** from the CRM. A signal that shows up before losses as often as before wins isn't telling you much.

## How to read it

- **Signals show when to *start*, not when to close.** Lead times of 8–22 months are normal in long-cycle B2B. A signal means "start the relationship now".
- **Look for the source you're missing.** Often a share of wins came through an **existing relationship** rather than a public event. Add that as a signal (S09) and ask for the internal list on day one.
- **Be honest about sample size.** Six dated wins is a direction, not proof. Say so, and re-run the back-test every quarter as real replies come in.

## Forward check

Back-tests look backwards. Also run a **forward check**: take the top 10 accounts your scoring produces today and open each one by hand. Typical findings:

- some are real and strong (good),
- some are false positives the data can't see (for example a company that looks like a buyer in the register but sells something else). Write a rule to catch them next time,
- some strong accounts score low because your fit traits miss them. Overrule and add a rule.

Track how many of your hand-picked accounts the scoring also ranks in its top 30. If it's most of them, the scoring is sensible; if it's few, fix the traits before you automate anything.

## A back-test on one real market

I built the Radar, scoring, back-test and forward check for one real market: selling infrastructure to regulated companies in Europe. Names are left out. It took about two days, on public data (licence registers, press releases, company help pages), with AI doing the first pass and me opening the sources.

- **Radar:** about 380 companies were allowed to serve the target countries and held client money, taken from the regulators' registers. Most were foreign firms "passported in".
- **Registers alone didn't separate buyers.** About 7 in 10 payment firms in the registers had permission for every EEA country, so the licence pattern of past wins looked like everyone else's. That is what pushed me to signals.
- **Back-test:** for 6 of the provider's public client wins I could date the deal. A signal from the library appeared before 2 of them, 8 and 22 months ahead. Signals tell you when to start, not when to close.
- **The missing signal:** 2 or 3 of the wins came through an existing relationship with the provider (it was already their customer or partner), with no public event at all. That became S09, and in a real role it would be the first internal ask on day one.
- **Forward check:** the scoring put 7 of my 9 hand-picked accounts in its top 30 of about 380. Opening the ranking by hand also found its mistakes: trading firms outside the target profile scored high on paper, and one strong account ranked only 58th because the traits missed that it serves other apps. Each turned into a scoring rule or a manual override with a written reason.
- **AI catches:** search summaries and the companies' own pages often disagreed, for example on whether a currency was live or still in testing, and two help pages of the same company contradicted each other. Only opening the page settled it, which is why every signal needs a person to open its source.

Small sample, public data, one market: a direction, not proof. Several sources were search summaries that I only later opened by hand.
