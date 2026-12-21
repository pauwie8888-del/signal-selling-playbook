# 11. Running it automatically

The goal: every Monday morning, without anyone pressing a button, the watch list is checked for new signals, every account is re-scored, and a short report says who should enter the Hot zone. A person still opens every source before anything is sent.

## How the pieces connect

```mermaid
flowchart TB
    subgraph SRC["Where signals come from"]
        P["Company websites: help, pricing, press, careers pages"]
        J["Job boards: Greenhouse, Lever, Ashby public APIs"]
        N["News: Google News RSS search per company"]
        R["Registers: monthly download (radar_diff.py)"]
    end
    SCH["Scheduler: GitHub Actions, every Monday 05:00 UTC"] --> SC
    P & J & N --> SC["scan.py: fetch, compare with last week, match signal keywords"]
    R --> RAD["radar.csv"]
    SC --> CAND["signals.csv: new candidates (validated = no)"]
    CAND --> AIc["Optional: AI check + audit pass"]
    AIc --> YOU["You: open the source, set validated = yes"]
    CAND --> YOU
    YOU --> SCORE["score.py + hot_loop.py"]
    RAD --> SCORE
    SCORE --> REP["Monday report: who enters Hot, who leaves, who waits"]
    REP --> CRM["Optional: push to CRM"]
```

## What each source catches

| Source | How it's read | Signals it can catch | Watch out for |
| --- | --- | --- | --- |
| **Website pages** (help, pricing, press, careers) | Fetch the page, strip to text, compare with last week's copy, match keywords on the **new lines only** | New market or product live / "coming soon" (S02), gaps (S03), new partner (S06), problems (S08) | Pages built with JavaScript come back empty: keep those manual or use a browser-based scraper. Always check robots.txt and the site's terms. |
| **Job boards** | Many companies post jobs through an applicant-tracking system with a free public job feed: Greenhouse, Lever, Ashby | Country lead hired (S04), hiring for your function (S05) | Find the board name in the company's careers page link. Not every company uses one of these. Lever accounts hosted in its EU region only answer on `api.eu.lever.co`: use `lever-eu` as the source type for those. Greenhouse dates show when a post was last edited, so check the real posting date. LinkedIn jobs can't be scraped: its terms forbid it. |
| **News** | Google News RSS search per company, e.g. `"Company" launch OR partnership` | Launches (S02), partners (S06), funding (S07), outages (S08), new entities (S12) | Noisy. Use quotes around the name and add words that narrow it. The links are Google redirects, so open the publisher's own page before you validate. Google describes these feeds as meant for non-commercial use, so check its current terms (or use Google Alerts or a paid news API) for work use. |
| **Registers** | Monthly download, then `radar_diff.py` | New licence or market permission (S01), new entrants to the Radar | Each regulator publishes differently; some need a manual export. |

The first run of each job board and news feed only records what exists, as a baseline, so old posts don't flood you. From the second run on, only new items are matched.

## Setting it up (step by step)

1. **Use a private copy for real prospects.** Keep this repo as the clean template: tick "Template repository" in its Settings, then "Use this template" → private. Put your real watch list only in the private copy, because company names, notes and signals about prospects shouldn't be public.
2. **Create a `watch/` folder** in the private repo by copying `templates/watch/`:
   - `watchlist.csv`: one row per source per account (a company can have several pages, a job board and a news search).
   - `signal-rules.csv`: keywords per signal type. Add your market and product words.
   - `radar.csv`: your Radar (from [chapter 5](05-building-the-radar.md)).
   - `signals.csv`, `hot-list.csv`, `activity-log.csv`: start from the empty templates.
3. **Turn on Actions** in the repo's Actions tab. The workflow then runs every Monday and commits `scan-report.md`, `monday-report.md` and the updated lists back into `watch/`. You can also press "Run workflow" to run it by hand.
4. **Every Monday:** read `scan-report.md`, open each candidate's source, set `validated` to `yes` and the grade (`green`/`yellow`) or delete the row. Then re-run the workflow (or wait for next week) so the Hot list uses the validated signals.
5. **Every Friday:** log touches, replies and "no"s in `activity-log.csv` (or in the CRM, see below).

Cost: GitHub Actions is free for public repos and has a monthly allowance of free minutes for private ones; one weekly scan of a few hundred pages should fit comfortably, but check your plan.

Two practical limits. Scheduled runs can start late when GitHub is busy, so don't rely on 05:00 exactly. And many websites behind bot protection block requests from cloud servers like GitHub's: those pages will show up under "Could not check" in `scan-report.md`. Keep them manual, or run `scan.py` from your own computer.

## Optional add-ons

**AI check and audit pass.** Add a step after the scan that sends each candidate (page text + quote) to an AI model with [`prompts/signal-check.md`](../prompts/signal-check.md), then a second call with [`prompts/signal-audit.md`](../prompts/signal-audit.md). Store the API key as a GitHub **secret**, never in the files. Only public page text goes to the model. The AI pass marks candidates ✅/⚠; it never sets `validated = yes`, a person does.

**CRM push.** After a person validates, push Hot entrants to the CRM as a task or a property ("Hot since", "signal", "source link") using the CRM's API and a secret token. Keep personal data (names, emails of prospects) in the CRM only, not in the repo.

**Slack or email alert.** A last step that posts the top lines of `monday-report.md` to a channel or inbox.

## Tools it would work well with

These are options, not requirements. Everything above runs on free tools; these make parts of it faster or bigger. Check each tool's current pricing and terms, and in a company setting, use only tools your employer has approved.

| Step in the loop | Tool options | What it would add |
| --- | --- | --- |
| **Scheduling and glue** | GitHub Actions (free, used here), n8n, Make, Zapier | Runs the weekly scan. n8n/Make/Zapier give a visual flow and ready-made connectors to CRMs and Slack, so non-coders can change it |
| **Company and people data** | Clay, Apollo | Enrich accounts (size, HQ, tech used), find the right roles for the buying group, track job changes (S10: champion moved). Clay can also run AI steps per row |
| **Hiring signals at scale** | Greenhouse / Lever / Ashby public feeds (free, used here); paid job-data providers | Job-post signals for companies not on a public job board |
| **Scraping hard pages** | A headless browser (Playwright, free) or a hosted scraping service | Reads pages that only load with JavaScript |
| **Page change alerts** | Visualping, Distill, changedetection.io (open source) | Point-and-click page watching if you don't want to run `scan.py` |
| **News** | Google News RSS (free, used here), Google Alerts, a paid news API | Wider or cleaner news coverage |
| **Reading and checking** | Claude or another large language model, via API or inside Clay / n8n | The check and audit pass: quotes the sentence, flags unsupported claims, drafts a first message for you to rewrite |
| **CRM** | HubSpot, Salesforce, Pipedrive | Where Hot accounts, the buying group, sequences and replies live; reply rates per signal come from here |
| **Sequencing** | The CRM's own sequences, Outreach, Salesloft, Lemlist | Sends and tracks the 4-touch sequence; logs replies against the signal |
| **Alerts** | Slack, Microsoft Teams, email | Monday summary where the team already looks |

### A typical stack, three sizes

- **Free, one person:** GitHub Actions + `scan.py` + a spreadsheet or free CRM tier + manual AI checks.
- **Small team:** n8n or Make for the flow + Clay for enrichment and job changes + an AI model API for the check pass + HubSpot as CRM, with HubSpot sequences.
- **Larger team:** the same flow feeding Salesforce, a sequencing tool, and a shared signal library reviewed monthly with sales leadership.

Whatever the stack, the order stays: **machines find, a person checks, the CRM remembers, and the reply data decides which signals to keep.**
