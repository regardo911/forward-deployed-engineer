"""Time your own manual pass through the 10 pilot emails."""
import json
import statistics
import time
from config import EMAILS, OUT

times = []
for line in (EMAILS / "pilot.jsonl").read_text().splitlines():
    e = json.loads(line)
    print(f"\n{e['id']}  FROM {e['from']}\n{e['subject']}\n")
    print(e["body"])
    input("\nEnter starts the clock > ")
    start = time.monotonic()
    input("Answer it by hand. Enter when it's written > ")
    times.append(time.monotonic() - start)
    print(f"  {times[-1] / 60:.1f} min")

OUT.mkdir(exist_ok=True)
minutes = [round(t / 60, 2) for t in times]
(OUT / "baseline.json").write_text(json.dumps(minutes))
print(f"\nbaseline: {statistics.mean(minutes):.1f} min per "
      f"email (mean of {len(minutes)}; "
      f"slowest {max(minutes):.1f})")
