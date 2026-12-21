# Signal-based outbound playbook

![The weekly signal loop](docs/images/signal-loop.png)

A reusable playbook for **signal-based selling**: contacting a company because something just changed for it, not because it is on a list. It fits a B2B market where:

- the industry is small and everybody knows each other, so mass emailing hurts you,
- sales cycles are long (6–12 months), so the first 90 days build pipeline rather than close deals,
- you can see public evidence of need: licences, product pages, job posts, press releases.

It was written for selling infrastructure (for example payments, banking or data services) to regulated companies, but the method works for any account-based motion with a small, knowable market.

> **One line:** Positioning tells you *what* to say. Signals tell you *who* to say it to, and *when*.

## What's inside

| Folder | What it is |
| --- | --- |
| [`docs/`](docs/) | The playbook itself, written to be read start to finish |
| [`templates/`](templates/) | Empty sheets and note templates to copy for your own market |
| [`prompts/`](prompts/) | AI prompts for checking signals, auditing the check, and watching pages |
| [`scripts/`](scripts/) | Small Python scripts (standard library only): scoring, the Hot-zone loop, Radar diff, and an automatic signal scan of websites, job boards and news |
| [`.github/workflows/`](.github/workflows/) | A weekly GitHub Actions run that scans, scores and writes the Monday report |
| [`examples/`](examples/) | A fictional market with made-up companies, so you can run the scripts and see the output |

## Read in this order

1. [The motion in one page](docs/01-the-motion.md): the idea and the 90-day plan
2. [The funnel](docs/02-funnel.md): Radar → Watch → Hot → Replied → Discovery → Qualified
3. [The weekly signal loop](docs/03-signal-loop.md): how new companies enter the Hot zone every week, and how they leave
4. [The signal library](docs/04-signal-library.md): which signals to watch, where, and how strong each one is
5. [Building the Radar](docs/05-building-the-radar.md): finding everyone who *can* buy
6. [Back-testing signals](docs/06-backtest.md): checking your signals against past wins before you trust them
7. [Messaging](docs/07-messaging.md): one real fact, one question
8. [AI and data rules](docs/08-ai-and-data-rules.md): what AI does, what you check, what you own
9. [Handover](docs/09-handover.md): from qualified deal to the teams that deliver it
10. [Metrics and the 90-day scorecard](docs/10-metrics.md)
11. [Running it automatically](docs/11-running-it-automatically.md): weekly scan of websites, job posts and news, and tools it would work well with

## Try the loop in two minutes

Needs Python 3.9+ and nothing else.

```bash
python3 scripts/score.py   examples/sample-data/radar.csv examples/sample-data/signals.csv \
                           --library templates/signal-library.csv --week 2027-01-11 \
                           --out examples/sample-output/scored.csv
python3 scripts/hot_loop.py examples/sample-output/scored.csv --hot examples/sample-data/hot-list.csv \
                           --activity examples/sample-data/activity-log.csv --week 2027-01-11 \
                           --size 6 --out-dir examples/sample-output
python3 scripts/radar_diff.py examples/sample-data/radar-last-month.csv examples/sample-data/radar.csv
```

`hot_loop.py` writes the new Hot list and a short Monday report: who entered Hot this week and why, who left and why, and who is waiting for a free slot.

## How the parts fit

- The method (funnel, signal library, weekly loop, back-test, messaging rules) is the core of this repo. A worked back-test on one real market, anonymised, is in [docs/06](docs/06-backtest.md#a-back-test-on-one-real-market).
- The scripts are small helpers on CSV files. Try them on the fictional market in `examples/`.
- The automation (`scripts/scan.py` and the weekly GitHub Actions workflow) checks websites, job boards and news. How to connect it, plus the optional AI pass, CRM push and tool options, is in [docs/11](docs/11-running-it-automatically.md).
- The **signal library is the asset**, not the automation. A good library run by hand beats a fast machine running weak signals.

All company names in `examples/` are invented.

## About

Written by **Paulina Wieczorek**.
