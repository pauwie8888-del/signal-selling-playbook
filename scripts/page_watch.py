#!/usr/bin/env python3
"""Watch public pages (help, pricing, careers, press) for changes. No AI needed.

Usage:
  python3 scripts/page_watch.py PAGES.csv --snapshots DIR [--keywords "currency,launch,coming soon"]

PAGES.csv columns: account_id, company, page_type, url
Each run fetches every page, strips it to text, compares with the last snapshot in DIR,
and prints what changed plus any keyword lines that appeared. Only for public pages,
and respect each site's terms. A person opens every change before it becomes a signal.
"""
import argparse
import difflib
import hashlib
import html
import os
import re
import urllib.request

from common import read_csv


def page_text(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": "page-watch/1.0 (public page change check)"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        raw = r.read().decode(r.headers.get_content_charset() or "utf-8", errors="replace")
    raw = re.sub(r"(?is)<(script|style|noscript|svg).*?</\1>", " ", raw)
    raw = re.sub(r"(?s)<[^>]+>", "\n", raw)
    lines = [re.sub(r"\s+", " ", html.unescape(l)).strip() for l in raw.splitlines()]
    return "\n".join(l for l in lines if l)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pages")
    ap.add_argument("--snapshots", required=True)
    ap.add_argument("--keywords", default="")
    a = ap.parse_args()
    os.makedirs(a.snapshots, exist_ok=True)
    kws = [k.strip().lower() for k in a.keywords.split(",") if k.strip()]

    for p in read_csv(a.pages):
        name = f"{p['account_id']}-{p['page_type']}-{hashlib.sha1(p['url'].encode()).hexdigest()[:8]}.txt"
        path = os.path.join(a.snapshots, name)
        label = f"{p['company']} · {p['page_type']}"
        try:
            text = page_text(p["url"])
        except Exception as e:  # keep going; note it for manual checking
            print(f"!! {label}: could not fetch ({e}). Check by hand.")
            continue
        if len(text) < 200:
            print(f"!! {label}: page came back almost empty (JavaScript-only?). Check by hand.")
        old = open(path, encoding="utf-8").read() if os.path.exists(path) else None
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        if old is None:
            print(f"-- {label}: first snapshot saved")
            continue
        if old == text:
            print(f"   {label}: no change")
            continue
        added = [l[1:] for l in difflib.unified_diff(old.splitlines(), text.splitlines(), lineterm="", n=0)
                 if l.startswith("+") and not l.startswith("+++")]
        removed = [l[1:] for l in difflib.unified_diff(old.splitlines(), text.splitlines(), lineterm="", n=0)
                   if l.startswith("-") and not l.startswith("---")]
        print(f"** {label}: CHANGED (+{len(added)} / -{len(removed)} lines) {p['url']}")
        hits = [l for l in added if any(k in l.lower() for k in kws)]
        for l in (hits or added)[:8]:
            print(f"     + {l[:160]}")


if __name__ == "__main__":
    main()
