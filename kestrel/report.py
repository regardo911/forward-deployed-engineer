"""Kestrel's weekly report, built from the log alone."""
import json
import sqlite3
import statistics
import sys
from collections import Counter, defaultdict
from config import DB, OUT

PER_DAY = 90  # ETA emails a day, from Rosa's interview


def main(baseline_min):
    events = [json.loads(x) for x in
              (OUT / "log.jsonl").read_text().splitlines()]
    days = defaultdict(Counter)
    who = defaultdict(set)
    for e in events:
        days[e["day"]][e["event"]] += 1
        if e.get("who"):
            who[e["day"]].add(e["who"])
    print("day  drafted  sent as-is  edited  escalated  who")
    total = Counter()
    for day in sorted(days):
        c = days[day]
        total += c
        names = ", ".join(sorted(who[day]))
        print(f"{day:>3}  {c['drafted']:>7}  "
              f"{c['approved']:>10}  {c['edited']:>6}  "
              f"{c['escalated']:>9}  {names}")
    reviewed = total["approved"] + total["edited"]
    pct = 100 * total["approved"] // max(reviewed, 1)
    print(f"\nsent as-is: {total['approved']} of {reviewed} "
          f"sent ({pct}%)")
    timed = [e["seconds"] for e in events
             if e["event"] in ("approved", "edited")
             and e.get("seconds")]
    if timed:
        after = statistics.median(timed) / 60
        saved = baseline_min - after
        print(f"review time: {after:.1f} min per email "
              f"(median of {len(timed)} timed reviews)")
        print(f"baseline:    {baseline_min:.1f} min per email")
        print(f"saved:       {saved:.1f} min per email = "
              f"{saved * PER_DAY / 60:.1f} hours a day "
              f"at {PER_DAY} emails")
    con = sqlite3.connect(DB)
    odd = con.execute("SELECT raw_status, count(*) FROM updates"
                      " WHERE status = 'UNKNOWN'"
                      " GROUP BY raw_status").fetchall()
    for raw, n in odd:
        print(f"DATA: status word {raw!r} not in clean.py "
              f"({n} rows)")


if __name__ == "__main__":
    main(float(sys.argv[1]))
