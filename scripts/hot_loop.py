#!/usr/bin/env python3
"""The weekly Hot-zone loop: who enters Hot, who leaves, who waits.

Usage:
  python3 scripts/hot_loop.py SCORED.csv --hot HOT.csv --activity ACTIVITY.csv \
      [--history HISTORY.csv] [--week YYYY-MM-DD] [--size 30] [--threshold 3] \
      [--sequence 4] [--quiet-days 21] [--cooldown-weeks 8] --out-dir DIR

Inputs
  SCORED.csv    output of score.py
  HOT.csv       last week's Hot list (account_id, company, entered, entry_reason)
  ACTIVITY.csv  date, account_id, signal_id, type, notes
                type = touch | reply | call | nurture | not_interested | disqualified
                nurture / not_interested: put a follow-up date (YYYY-MM-DD) in notes,
                e.g. the contract renewal; the account may come back on that date
  HISTORY.csv   optional: earlier exits (account_id, company, left, exit_reason)

Outputs in DIR
  hot-list.csv, hot-history.csv, monday-report.md

Rules (see docs/03-signal-loop.md)
  Leave:  advanced (reply/call) | nurture (nurture/not_interested: not now, already signed)
          | disqualified (compliance no or no longer fits)
          | quiet (sequence done, no reply for quiet-days, no new signal since entering)
          | stale (no fresh signal left and never touched)
  Enter:  on Watch, signal_score >= threshold, not in cooldown (unless a newer signal),
          not in nurture (unless a newer signal or its follow-up date has come), not disqualified; fill free slots by rank, then replace a Hot account
          that has finished its sequence if the newcomer scores higher.
"""
import argparse
import os
import re
from collections import defaultdict
from datetime import timedelta

from common import as_of, parse_date, read_csv, write_csv

HOT_FIELDS = ["account_id", "company", "entered", "entry_reason", "total", "touches", "last_touch"]
HIST_FIELDS = ["account_id", "company", "left", "exit_reason"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scored")
    ap.add_argument("--hot", required=True)
    ap.add_argument("--activity", required=True)
    ap.add_argument("--history")
    ap.add_argument("--week")
    ap.add_argument("--size", type=int, default=30)
    ap.add_argument("--threshold", type=float, default=3)
    ap.add_argument("--sequence", type=int, default=4)
    ap.add_argument("--quiet-days", type=int, default=21)
    ap.add_argument("--cooldown-weeks", type=int, default=8)
    ap.add_argument("--out-dir", required=True)
    a = ap.parse_args()

    week = as_of(a.week)
    scored = {r["account_id"]: r for r in read_csv(a.scored)}
    hot = read_csv(a.hot) if os.path.exists(a.hot) else []
    history = read_csv(a.history) if a.history and os.path.exists(a.history) else []
    acts = defaultdict(list)
    for r in read_csv(a.activity):
        d = parse_date(r["date"])
        if d and d <= week:
            acts[r["account_id"]].append((d, r["type"].strip().lower(), r))

    # ---- 1. Who leaves Hot -------------------------------------------------
    stay, left = [], []
    for h in hot:
        aid, entered = h["account_id"], parse_date(h["entered"]) or week
        s = scored.get(aid, {})
        since = [(d, t) for d, t, _ in acts[aid] if d >= entered]
        follow_up = ""
        for d, t, r in acts[aid]:
            if d >= entered and t in ("nurture", "not_interested"):
                m = re.search(r"\d{4}-\d{2}-\d{2}", r.get("notes", ""))
                follow_up = m.group(0) if m else follow_up
        touches = [d for d, t in since if t == "touch"]
        h["touches"] = str(len(touches))
        h["last_touch"] = max(touches).isoformat() if touches else ""
        h["total"] = s.get("total", h.get("total", "0"))
        types = {t for _, t in since}
        newest = parse_date(s.get("newest_signal_date", ""))
        reason = None
        if "disqualified" in types:
            reason = "disqualified"
        elif types & {"nurture", "not_interested"}:
            reason = "nurture" + (f" until {follow_up}" if follow_up else "")
        elif types & {"reply", "call"}:
            reason = "advanced"
        elif (len(touches) >= a.sequence and (week - max(touches)).days >= a.quiet_days
              and not (newest and newest > entered)):
            reason = "quiet"
        elif not touches and float(s.get("signal_score", 0) or 0) == 0:
            reason = "stale"
        if reason:
            left.append({"account_id": aid, "company": h["company"], "left": week.isoformat(), "exit_reason": reason})
        else:
            stay.append(h)

    history = history + left

    # ---- 2. Who is allowed in ----------------------------------------------
    last_exit = {}
    for e in history:
        d = parse_date(e["left"])
        if d and (e["account_id"] not in last_exit or d > last_exit[e["account_id"]][0]):
            last_exit[e["account_id"]] = (d, e["exit_reason"])
    in_hot = {h["account_id"] for h in stay}
    cooldown = timedelta(weeks=a.cooldown_weeks)

    candidates, blocked = [], []
    for aid, s in scored.items():
        if aid in in_hot or s["on_watch"] != "yes" or float(s["signal_score"] or 0) < a.threshold:
            continue
        ex = last_exit.get(aid)
        newest = parse_date(s["newest_signal_date"])
        if ex:
            d, why = ex
            if why == "disqualified":
                continue
            if why == "advanced":
                continue  # already in the conversation funnel
            if why == "quiet" and week - d < cooldown and not (newest and newest > d):
                blocked.append((s, f"cooldown until {(d + cooldown).isoformat()}"))
                continue
            if why.startswith("nurture"):
                until = parse_date(why.split("until")[-1]) if "until" in why else None
                if not (newest and newest > d) and not (until and week >= until):
                    blocked.append((s, why + " (or a new signal)"))
                    continue
        candidates.append(s)

    candidates.sort(key=lambda s: (-float(s["total"]), -(parse_date(s["newest_signal_date"]) or week).toordinal()))

    # ---- 3. Fill slots, then replace finished accounts --------------------------
    entered = []

    def admit(s):
        row = {"account_id": s["account_id"], "company": s["company"], "entered": week.isoformat(),
               "entry_reason": f"{s['best_signal']} (signals {s['signal_ids']}; newest {s['newest_signal_date']})",
               "total": s["total"], "touches": "0", "last_touch": ""}
        stay.append(row)
        entered.append(row)

    queue = list(candidates)
    while queue and len(stay) < a.size:
        admit(queue.pop(0))

    replaced = []
    for s in list(queue):
        finished = [h for h in stay if int(h["touches"] or 0) >= a.sequence and h not in entered]
        if not finished:
            break
        weakest = min(finished, key=lambda h: float(h["total"] or 0))
        if float(s["total"]) > float(weakest["total"] or 0):
            stay.remove(weakest)
            ex = {"account_id": weakest["account_id"], "company": weakest["company"],
                  "left": week.isoformat(), "exit_reason": f"replaced by {s['company']}"}
            history.append(ex)
            left.append(ex)
            replaced.append(ex)
            admit(s)
            queue.remove(s)
    waiting = queue

    # ---- 4. Write ---------------------------------------------------------------
    os.makedirs(a.out_dir, exist_ok=True)
    stay.sort(key=lambda h: -float(h["total"] or 0))
    write_csv(os.path.join(a.out_dir, "hot-list.csv"), stay, HOT_FIELDS)
    write_csv(os.path.join(a.out_dir, "hot-history.csv"), history, HIST_FIELDS)

    L = [f"# Monday report · week of {week.isoformat()}", "",
         f"Hot list: **{len(stay)} / {a.size}** · entered **{len(entered)}** · left **{len(left)}** · waiting **{len(waiting)}**", ""]
    L += ["## Entered Hot this week", ""]
    L += [f"- **{e['company']}** (score {e['total']}): {e['entry_reason']}" for e in entered] or ["- Nobody"]
    L += ["", "## Left Hot this week", ""]
    L += [f"- **{e['company']}**: {e['exit_reason']}" for e in left] or ["- Nobody"]
    L += ["", "## Waiting for a slot (signal fired, list full)", ""]
    L += [f"- {s['company']} (score {s['total']}, {s['best_signal']})" for s in waiting] or ["- Nobody"]
    L += ["", "## Waiting (cooldown or nurture, no newer signal yet)", ""]
    L += [f"- {s['company']}: {why}" for s, why in blocked] or ["- Nobody"]
    L += ["", "## To do this week", "",
          "- [ ] Open the source of every new entrant's signal before writing to them",
          "- [ ] Map the buying group for each new entrant",
          "- [ ] First message: one real fact, one question; log it with the signal id",
          "- [ ] Log every reply and 'no' against its signal by Friday", ""]
    with open(os.path.join(a.out_dir, "monday-report.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    print("\n".join(L[:3]))
    print(f"Written to {a.out_dir}/")


if __name__ == "__main__":
    main()
