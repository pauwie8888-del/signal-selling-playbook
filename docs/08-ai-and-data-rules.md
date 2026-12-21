# 8. AI and data rules

## Delegated, verified, owned

| | What it means | Example |
| --- | --- | --- |
| **Delegated** | AI does the heavy first pass | Pulling registers, scoring, reading product pages, first drafts |
| **Verified** | A person checks every claim on its own source before it is used | Opening every page that triggered a signal |
| **Owned** | A person decides, and overrules the AI where it's wrong, writing down why | "This top-10 company isn't a buyer: it sells a different product" |

Keep a short log of **where the AI was wrong and how you caught it**. It's the best evidence that the process is under control, and every catch becomes a rule.

## The two-pass check

1. **Check pass:** the AI reads a page and writes each candidate signal with the exact quoted sentence and the link ([`prompts/signal-check.md`](../prompts/signal-check.md)).
2. **Audit pass:** a separate call gets only the quote and the claim and answers "does this quote support this claim?" ([`prompts/signal-audit.md`](../prompts/signal-audit.md)).
3. **Human pass:** you open the source. Only then does it count.

## Data rules

- **Public data** (registers, company websites, job posts, press) can go through any tool your employer allows.
- **Client and CRM data** (names, volumes, contacts, deal notes, losses) stays inside your employer's systems and only goes through AI tools your employer has **approved**. In regulated companies, AI tools often have to be validated before use; ask IT and compliance on day one which tools are approved.
- **Personal data** about prospects (names, roles, contact details) lives in the CRM only, not in personal spreadsheets or note apps.

## Outreach and the law

Cold outreach in Europe is regulated country by country, and the rules for email are stricter than for LinkedIn or phone. Check these with your legal team before the first message, not after:

- **Email marketing rules.** The EU ePrivacy rules are applied differently in each country. Some, such as Denmark, ban unsolicited marketing email without prior consent, and that can cover emails to companies, not only to consumers. Others allow business email with an easy opt-out. Find out what applies in each market you write to.
- **GDPR for prospect data.** Storing a prospect's name, role and contact details needs a lawful basis (usually legitimate interest, written down once), a clear way to object, and deletion when it's no longer needed.
- **Confidentiality.** What a prospect tells you on a call may be under an NDA. Share it with the teams that need it to deliver, and nowhere else.

This is not legal advice; it's the list of questions to take to legal on day one.

## Automating the loop

Build this once the method works by hand and your tools are approved.

```mermaid
flowchart LR
    T["Schedule: Monday 07:00"] --> S["Sheet / CRM: Watch list with page URLs"]
    S --> F["Fetch each page, strip to text"]
    F --> D{"Changed since last week?"}
    D -- no --> X["Skip"]
    D -- yes --> C["AI check pass: candidate signals with quotes"]
    C --> A["AI audit pass"]
    A --> Q["Review queue for a person"]
    Q --> CRM["Validated signals into the CRM"]
    CRM --> L["hot_loop: rotate Hot list, Monday report"]
```

Building blocks you could use (any equivalent works): a workflow tool (for example n8n or Zapier), an enrichment tool for company and hiring data (for example Clay or Apollo), an AI model API for the check and audit passes, and your CRM (for example HubSpot or Salesforce).

`scripts/page_watch.py` covers the "fetch and diff" step on its own, without an AI model, so you can start with plain change detection. `scripts/scan.py` and the weekly workflow put websites, job boards and news together: see [chapter 11](11-running-it-automatically.md).

### Known risks

- Some help centres block automated fetches or load text with JavaScript. If a page comes back empty, keep that account manual.
- The AI can misread a page. That's why it must quote, a second pass audits, and a person opens the page.
- Pages lag reality and contradict each other. The newest date wins; the call confirms.
