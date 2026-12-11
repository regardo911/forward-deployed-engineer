"""Replay Kestrel's week, one day at a time."""
import json
import sqlite3
import sys
from datetime import datetime, timezone
from clean import local, rebuild
from config import DB, EMAILS, OUT

sys.path.insert(0, str(DB.parent))
from make_data import SNAPSHOT, write_db  # noqa: E402


def replay(day):
    if day == 0:      # the 10 pilot emails, Wednesday 2 PM
        cut, name = SNAPSHOT, "pilot.jsonl"
    else:             # 4 PM in Kansas City, Monday 1..Friday 5
        cut = datetime(2026, 12, 6 + day, 22,
                       tzinfo=timezone.utc)
        name = "week.jsonl"
    write_db(until=cut)
    con = sqlite3.connect(DB)
    rebuild(con)
    con.close()
    inbox = OUT / "inbox"
    inbox.mkdir(parents=True, exist_ok=True)
    n = 0
    for line in (EMAILS / name).read_text().splitlines():
        email = json.loads(line)
        if email["day"] == day:
            path = inbox / f"{email['id']}.json"
            path.write_text(json.dumps(email))
            n += 1
    now = local(cut.strftime("%Y-%m-%d %H:%M"),
                "America/Chicago")
    print(f"day {day}: TMS as of {now}, "
          f"{n} emails in out/inbox")


if __name__ == "__main__":
    replay(int(sys.argv[1]))
