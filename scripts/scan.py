#!/usr/bin/env python3
"""Automatic signal scan: website changes, job posts and news, in one run.

Usage:
  python3 scripts/scan.py --watch-dir watch [--today YYYY-MM-DD] [--delay 2]

Reads (in WATCH_DIR):
  watchlist.csv     account_id, company, source_type, target, label
                    source_type = page | greenhouse | lever | lever-eu | ashby | news
                      page        target = a public URL (help, pricing, careers, press page)
                      greenhouse  target = board token  (boards-api.greenhouse.io, free, public)
                      lever       target = company slug (api.lever.co, free, public)
                      lever-eu    same, for companies in Lever's EU region (api.eu.lever.co)
                      ashby       target = board name   (api.ashbyhq.com, free, public)
                      news        target = search words, e.g. "Acme Invest" launch
                                  (Google News RSS, free, no key; links are Google redirects,
                                   and Google's terms describe the feeds as non-commercial)
  signal-rules.csv  signal_type, applies_to, keywords
                    applies_to = page;jobs;news (any mix) · keywords separated by ";"

Writes:
  signals.csv        new candidate rows, validated=no, source_grade=red
                     (a person opens the source, then sets validated=yes and the grade)
  scan-report.md     what was checked, what changed, what was found, what failed
  state/             page snapshots and the ids of jobs and news already seen

Manners: checks robots.txt before fetching any page, identifies itself, waits between
requests, only reads public pages, and never logs in. Respect each site's terms.
"""
import argparse
import csv
import difflib
import hashlib
import html
import json
import os
import re
import time
import urllib.parse
import urllib.request
import urllib.robotparser
import xml.etree.ElementTree as ET
from datetime import date, datetime, timezone
from email.utils import parsedate_to_datetime

UA = "signal-scan/1.0 (+public page change check; respects robots.txt)"
SIG_FIELDS = ["signal_id", "account_id", "signal_type", "date", "source_url", "quote",
              "source_grade", "validated", "validated_by", "notes"]
_robots = {}


# ---------- fetching --------------------------------------------------------------
def allowed(url):
    p = urllib.parse.urlparse(url)
    if p.scheme not in ("http", "https"):
        return True  # file:// used in tests
    base = f"{p.scheme}://{p.netloc}"
    if base not in _robots:
        rp = urllib.robotparser.RobotFileParser(base + "/robots.txt")
        try:
            req = urllib.request.Request(base + "/robots.txt", headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=15) as r:
                rp.parse(r.read().decode("utf-8", "replace").splitlines())
        except urllib.error.HTTPError as e:
            rp.parse([] if e.code in (401, 403, 404, 410) else ["User-agent: *", "Disallow: /"])
        except Exception:
            rp.parse([])  # no robots.txt reachable: treat as allowed, like most crawlers
        _robots[base] = rp
    return _robots[base].can_fetch(UA, url)


def fetch(url, timeout=25):
    if not allowed(url):
        raise PermissionError("robots.txt disallows this page")
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        cs = r.headers.get_content_charset() if hasattr(r, "headers") and r.headers else None
        return r.read().decode(cs or "utf-8", errors="replace")


def html_to_text(raw):
    raw = re.sub(r"(?is)<(script|style|noscript|svg|nav|footer).*?</\1>", " ", raw)
    raw = re.sub(r"(?i)<br\s*/?>|</(p|div|li|h\d|tr|section|article)>", "\n", raw)
    raw = re.sub(r"(?s)<[^>]+>", " ", raw)
    lines = [re.sub(r"\s+", " ", html.unescape(l)).strip() for l in raw.splitlines()]
    return "\n".join(l for l in lines if l)


# ---------- rules -----------------------------------------------------------------
def load_rules(path):
    rules = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            kws = [k.strip().lower() for k in r["keywords"].split(";") if k.strip()]
            where = {w.strip() for w in r["applies_to"].split(";")}
            rules.append((r["signal_type"].strip(), where, kws))
    return rules


def match(text, rules, where):
    t = text.lower()
    return [(sig, kw) for sig, w, kws in rules if where in w for kw in kws if kw in t]


# ---------- sources ---------------------------------------------------------------
def scan_page(acc, state_dir):
    url = acc["target"]
    snap = os.path.join(state_dir, "snapshots",
                        f"{acc['account_id']}-{hashlib.sha1(url.encode()).hexdigest()[:10]}.txt")
    text = html_to_text(fetch(url))
    note = ""
    if len(text) < 200:
        note = "page almost empty (JavaScript-only?): check by hand"
    old = open(snap, encoding="utf-8").read() if os.path.exists(snap) else None
    os.makedirs(os.path.dirname(snap), exist_ok=True)
    with open(snap, "w", encoding="utf-8") as f:
        f.write(text)
    if old is None:
        return "first snapshot", [], note
    if old == text:
        return "no change", [], note
    added = [l[1:] for l in difflib.unified_diff(old.splitlines(), text.splitlines(), lineterm="", n=0)
             if l.startswith("+") and not l.startswith("+++")]
    return f"CHANGED (+{len(added)} lines)", [(l, url, None) for l in added], note


def scan_jobs(acc):
    kind, t = acc["source_type"], acc["target"]
    if kind == "greenhouse":
        data = json.loads(fetch(f"https://boards-api.greenhouse.io/v1/boards/{t}/jobs"))
        # first_published when the board returns it; updated_at is the last edit, not the posting date
        jobs = [(j["title"] + " · " + (j.get("location") or {}).get("name", ""), j["absolute_url"],
                 (j.get("first_published") or j.get("updated_at") or "")[:10], str(j["id"])) for j in data.get("jobs", [])]
    elif kind in ("lever", "lever-eu"):
        host = "api.eu.lever.co" if kind == "lever-eu" else "api.lever.co"
        data = json.loads(fetch(f"https://{host}/v0/postings/{t}?mode=json"))
        jobs = [(j["text"] + " · " + (j.get("categories") or {}).get("location", ""), j["hostedUrl"],
                 datetime.fromtimestamp(j.get("createdAt", 0) / 1000, timezone.utc).date().isoformat(),
                 j["id"]) for j in data]
    else:  # ashby
        data = json.loads(fetch(f"https://api.ashbyhq.com/posting-api/job-board/{t}"))
        jobs = [(j["title"] + " · " + (j.get("location") or ""), j.get("jobUrl", ""),
                 (j.get("publishedAt") or "")[:10], j.get("id", j.get("jobUrl", ""))) for j in data.get("jobs", [])]
    return jobs


def scan_news(acc):
    q = urllib.parse.quote(acc["target"])
    url = acc["target"] if acc["target"].startswith(("http", "file:")) else \
        f"https://news.google.com/rss/search?q={q}&hl=en&gl=US&ceid=US:en"
    root = ET.fromstring(fetch(url))
    items = []
    for it in root.iter("item"):
        title = (it.findtext("title") or "").strip()
        link = (it.findtext("link") or "").strip()
        try:
            d = parsedate_to_datetime(it.findtext("pubDate") or "").date().isoformat()
        except Exception:
            d = ""
        items.append((title, link, d, it.findtext("guid") or link))
    return items


# ---------- main ------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--watch-dir", default="watch")
    ap.add_argument("--today")
    ap.add_argument("--delay", type=float, default=2.0, help="seconds between requests")
    a = ap.parse_args()

    W = a.watch_dir
    today = a.today or date.today().isoformat()
    state_dir = os.path.join(W, "state")
    os.makedirs(state_dir, exist_ok=True)
    seen_path = os.path.join(state_dir, "seen.json")
    seen = json.load(open(seen_path)) if os.path.exists(seen_path) else {}
    rules = load_rules(os.path.join(W, "signal-rules.csv"))
    with open(os.path.join(W, "watchlist.csv"), newline="", encoding="utf-8-sig") as f:
        watch = list(csv.DictReader(f))

    sig_path = os.path.join(W, "signals.csv")
    existing = []
    if os.path.exists(sig_path):
        with open(sig_path, newline="", encoding="utf-8-sig") as f:
            existing = list(csv.DictReader(f))
    known = {(r["account_id"], r["source_url"], r["quote"]) for r in existing}
    n = sum(r["signal_id"].startswith(f"C{today.replace('-', '')}") for r in existing)

    found, log, failed = [], [], []
    for acc in watch:
        kind = acc["source_type"].strip().lower()
        label = f"{acc['company']} · {acc.get('label') or kind}"
        try:
            if kind == "page":
                status, lines, note = scan_page(acc, state_dir)
                hits = [(l, u, d, sig, kw) for l, u, d in lines for sig, kw in match(l, rules, "page")]
                log.append(f"- {label}: {status}" + (f" ⚠ {note}" if note else ""))
            elif kind in ("greenhouse", "lever", "lever-eu", "ashby", "news"):
                items = scan_jobs(acc) if kind != "news" else scan_news(acc)
                key = f"{acc['account_id']}|{kind}|{acc['target']}"
                first = key not in seen
                old = set(seen.get(key, []))
                new = [i for i in items if i[3] not in old]
                seen[key] = sorted(old | {i[3] for i in items})
                where = "news" if kind == "news" else "jobs"
                # first run only records what exists, so old posts don't flood the list
                hits = [] if first else [(t, u, d, sig, kw) for t, u, d, _ in new for sig, kw in match(t, rules, where)]
                log.append(f"- {label}: {len(items)} items, {len(new)} new" + (" (first run: baseline saved)" if first else ""))
            else:
                log.append(f"- {label}: unknown source_type '{kind}', skipped")
                continue
        except Exception as e:
            failed.append(f"- {label}: {type(e).__name__}: {str(e)[:120]}. Check by hand.")
            continue
        finally:
            time.sleep(a.delay)
        best = {}
        for text, url, d, sig, kw in hits:
            best.setdefault((sig, text), (url, d, kw))
        for (sig, text), (url, d, kw) in best.items():
            k = (acc["account_id"], url, text[:300])
            if k in known:
                continue
            known.add(k)
            n += 1
            found.append({"signal_id": f"C{today.replace('-', '')}-{n:03d}", "account_id": acc["account_id"],
                          "signal_type": sig, "date": d or today, "source_url": url, "quote": text[:300],
                          "source_grade": "red", "validated": "no", "validated_by": "",
                          "notes": f"auto: {kind} matched '{kw}' ({acc['company']}); open the source, then set validated=yes and the grade"})

    with open(sig_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=SIG_FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(existing + found)
    with open(seen_path, "w") as f:
        json.dump(seen, f, indent=1, sort_keys=True)

    R = [f"# Signal scan · {today}", "",
         f"Checked **{len(watch)}** sources · new candidate signals **{len(found)}** · failed **{len(failed)}**", "",
         "## New candidate signals (open each source before you use it)", ""]
    R += [f"- **{s['account_id']}** {s['signal_type']} · \"{s['quote'][:140]}\" · [source]({s['source_url']}) · `{s['signal_id']}`"
          for s in found] or ["- None this week"]
    R += ["", "## What was checked", ""] + log + ["", "## Could not check (do these by hand)", ""] + (failed or ["- None"])
    with open(os.path.join(W, "scan-report.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(R) + "\n")
    print("\n".join(R[:3]))


if __name__ == "__main__":
    main()
