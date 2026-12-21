#!/usr/bin/env python3
"""Compare last month's Radar with this month's: who is new, who is gone, what changed.

Usage:
  python3 scripts/radar_diff.py LAST.csv THIS.csv [--key account_id] [--fields markets,licences]

New entrants are often a signal on their own (a fresh licence or market entry):
review them first, then add them to Watch if they fit.
"""
import argparse

from common import read_csv


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("last")
    ap.add_argument("this")
    ap.add_argument("--key", default="account_id")
    ap.add_argument("--fields", default="markets,licences,gates_passed",
                    help="comma-separated columns to compare")
    a = ap.parse_args()

    old = {r[a.key]: r for r in read_csv(a.last)}
    new = {r[a.key]: r for r in read_csv(a.this)}
    fields = [f.strip() for f in a.fields.split(",") if f.strip()]

    added = [new[k] for k in new if k not in old]
    removed = [old[k] for k in old if k not in new]
    changed = []
    for k in new.keys() & old.keys():
        diffs = [f"{f}: '{old[k].get(f, '')}' -> '{new[k].get(f, '')}'" for f in fields
                 if old[k].get(f, "") != new[k].get(f, "")]
        if diffs:
            changed.append((new[k], diffs))

    print(f"New on Radar ({len(added)}):")
    for r in added:
        print(f"  + {r.get('company', r[a.key])}  [{r.get('markets', '')}]  added {r.get('date_added', '')}")
    print(f"Gone from Radar ({len(removed)}):")
    for r in removed:
        print(f"  - {r.get('company', r[a.key])}")
    print(f"Changed ({len(changed)}):")
    for r, d in changed:
        print(f"  * {r.get('company', r[a.key])}: " + "; ".join(d))


if __name__ == "__main__":
    main()
