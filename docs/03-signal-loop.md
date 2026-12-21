# 3. The weekly signal loop

Every week, new companies enter the Hot zone because something changed for them, and quiet ones leave to make room.

```mermaid
flowchart LR
    M["Monday: signal list"] --> WA["Watch: registers, product pages, jobs, press"]
    WA --> F["Signal fires: company comes in"]
    F --> AI["AI checks and writes it up with source"]
    AI --> AU["Second AI pass audits it"]
    AU --> V["I validate: open the source, decide"]
    V --> S["Added to the sequence: one real fact, one question"]
    S --> L["Reply logged against the signal"]
    L --> K["Keep, sharpen or drop the signal"]
    K --> M
```

**AI checks, you validate, AI audits.** Nothing moves to Hot and nothing is sent without a person opening the source.

## The week

| When | Step | Who | Output |
| --- | --- | --- | --- |
| Monday morning | **Scan.** Check every Watch account against the [signal library](04-signal-library.md): product/help pages, careers page, press page, registers, funding news | AI / script | List of candidate signals, each with a link and a quoted sentence |
| Monday morning | **Audit.** A second pass checks each candidate against its quoted source and flags anything the quote doesn't support | AI | Same list, with ✅ supported / ⚠ unsupported |
| Monday | **Validate.** Open every source. Accept, reject or correct. Write *why* when you reject | You | `signals.csv` updated |
| Monday | **Score and rotate.** Run the loop: score every account, decide who enters and leaves Hot | Script (`hot_loop.py`) | New Hot list + Monday report |
| Tue–Thu | **Work new Hot accounts.** Map the buying group, write the first message (one real fact, one question) | You | Messages sent, logged in the CRM with the signal id |
| Friday | **Log.** Every reply, meeting and "no" logged against the signal that started it | You | `activity-log.csv` / CRM |
| Monthly | **Refresh Radar.** Re-pull the registers and market lists, diff against last month | Script (`radar_diff.py`) | New entrants added to Radar, often already with a signal |
| Monthly | **Tune signals.** Which signal types led to replies and calls? Keep, sharpen or drop | You + manager | Signal library updated |

## Entering the Hot zone

An account **enters Hot** when all of these are true:

1. It is on Watch (passes the profile gates).
2. It has at least one **validated** signal: a person opened the source.
3. Its signal score is above the threshold (default **3**), counting only signals that are still fresh (see decay below).
4. It is **not in cooldown**: it didn't leave Hot as quiet in the last 8 weeks, and it isn't waiting in nurture, unless a newer signal has fired since.
5. There is a free slot, **or** it scores higher than the weakest Hot account that has already completed its sequence.

New entrants are ranked by: total score (fit + fresh signals), then the newest signal date, then the strongest single signal.

## Leaving the Hot zone

An account **leaves Hot** when one of these is true:

- **Advanced:** it replied and booked a call. It moves to the conversation funnel and frees a Hot slot.
- **Quiet:** the full sequence is done (default 4 touches), no reply for 21 days, and no new signal. Back to Watch, with an 8-week cooldown.
- **Stale:** its only signal is past its shelf life and there were no touches. Back to Watch, no cooldown.
- **Nurture:** "not now", "not interested right now" or "we already signed with a provider". Back to Watch, with a follow-up date in the notes (the contract renewal, the launch date they mentioned). It comes back only when a new signal fires or the date comes round. A company that just signed with someone is often the best second-provider prospect a year later.
- **Disqualified:** a compliance "no", or the company no longer fits the profile (sold, closed, changed business). Off Watch, with a note saying why.

A new, validated signal **resets the cooldown**. That's the point: you don't chase, you wait for the next reason to talk.

## Signal decay

Signals lose value with time. Each signal type has a **shelf life** in the library (for example, a job post is fresh for 60 days, a new market licence for 180). The loop counts:

- full points while the signal is younger than half its shelf life,
- half points until the end of its shelf life,
- zero after that.

This keeps the Hot list about *now*, and it stops an old signal from keeping a dead account on the list.

## Why the loop gets better every month

Every reply is logged against the signal that started the conversation. After a few months you can answer: *which signals actually start conversations?* Weak signals get dropped or sharpened, strong ones get more weight. That learning, written in [the signal library](04-signal-library.md), is the real asset. The scripts only make it faster.
