"""Shared helpers: CSV in/out and date parsing. Standard library only."""
import csv
from datetime import date, datetime


def read_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def write_csv(path, rows, fields):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)


def parse_date(s):
    """Accepts YYYY-MM-DD (or YYYY-MM, read as the 1st). Returns None if empty or unreadable."""
    s = (s or "").strip()
    for fmt in ("%Y-%m-%d", "%Y-%m"):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            pass
    return None


def as_of(s):
    d = parse_date(s) if s else date.today()
    if d is None:
        raise SystemExit(f"Could not read date '{s}'. Use YYYY-MM-DD.")
    return d


def yes(v):
    return (v or "").strip().lower() in {"yes", "y", "true", "1"}
