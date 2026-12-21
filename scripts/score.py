#!/usr/bin/env python3
"""Score every Radar account on fit + fresh, validated signals.

Usage:
  python3 scripts/score.py RADAR.csv SIGNALS.csv --library templates/signal-library.csv \
      [--week YYYY-MM-DD] [--fit-threshold 2] --out scored.csv

Signal decay (shelf life comes from the library):
  age <= shelf_life/2  -> full points
  age <= shelf_life    -> half points
  older                -> 0
Only signals with validated=yes and source_grade green/yellow count.
"""
import argparse
from collections import defaultdict

from common import as_of, parse_date, read_csv, write_csv, yes

COUNTING_GRADES = {"green", "yellow"}


def signal_points(sig, lib, week):
    t = lib.get(sig["signal_type"])
    if not t:
        return 0.0, f"unknown signal type {sig['signal_type']}"
    d = parse_date(sig["date"])
    if d is None:
        return 0.0, "no date"
    if d > week:
        return 0.0, "dated in the future"
    age = (week - d).days
    pts, life = float(t["points"]), int(t["shelf_life_days"])
    if age <= life / 2:
        return pts, "fresh"
    if age <= life:
        return pts / 2, "ageing (half points)"
    return 0.0, "expired"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("radar")
    ap.add_argument("signals")
    ap.add_argument("--library", required=True)
    ap.add_argument("--week", help="the Monday you're scoring for (default: today)")
    ap.add_argument("--fit-threshold", type=float, default=2, help="minimum fit score to be on Watch")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    week = as_of(a.week)
    lib = {r["signal_id"]: r for r in read_csv(a.library)}
    by_acc = defaultdict(list)
    for s in read_csv(a.signals):
        by_acc[s["account_id"]].append(s)

    out = []
    for r in read_csv(a.radar):
        gates = yes(r.get("gates_passed"))
        fit = float(r.get("fit_score") or 0)
        sig_total, ids, notes, newest, best = 0.0, [], [], None, (0.0, "")
        for s in by_acc.get(r["account_id"], []):
            if not yes(s.get("validated")) or s.get("source_grade", "").lower() not in COUNTING_GRADES:
                notes.append(f"{s['signal_id']}: not counted (needs validation or a green/yellow source)")
                continue
            p, why = signal_points(s, lib, week)
            notes.append(f"{s['signal_id']} {s['signal_type']}: {p:g} pts ({why})")
            if p > 0:
                sig_total += p
                ids.append(s["signal_id"])
                d = parse_date(s["date"])
                newest = max(newest, d) if newest else d
                if p > best[0]:
                    best = (p, s["signal_type"])
        out.append({
            "account_id": r["account_id"],
            "company": r["company"],
            "on_watch": "yes" if gates and fit >= a.fit_threshold else "no",
            "fit_score": f"{fit:g}",
            "signal_score": f"{sig_total:g}",
            "total": f"{fit + sig_total:g}",
            "best_signal": best[1],
            "newest_signal_date": newest.isoformat() if newest else "",
            "signal_ids": " ".join(ids),
            "flags": r.get("flags", ""),
            "notes": "; ".join(notes),
        })

    out.sort(key=lambda o: (-float(o["total"]), o["newest_signal_date"] == "", o["company"]))
    fields = ["account_id", "company", "on_watch", "fit_score", "signal_score", "total",
              "best_signal", "newest_signal_date", "signal_ids", "flags", "notes"]
    write_csv(a.out, out, fields)
    w = sum(o["on_watch"] == "yes" for o in out)
    print(f"Scored {len(out)} Radar accounts for week {week}: {w} on Watch. Written to {a.out}")


if __name__ == "__main__":
    main()
