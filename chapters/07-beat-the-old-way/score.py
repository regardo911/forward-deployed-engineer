# chapter 7 state
"""Score the agent on Kestrel's 50-email test set."""
import asyncio
import csv
import json
import sys
from collections import Counter
from mcp import Client
from mcp.client.stdio import stdio_client
from agent import draft_reply, server_params, claude_tools
from config import EMAILS, OUT
from grader import grade


async def main(only):
    emails = [json.loads(x) for x in
              (EMAILS / "history.jsonl").read_text().splitlines()]
    if only:
        emails = [e for e in emails if e["id"] in only]
    rows = []
    async with Client(stdio_client(server_params())) as client:
        tools = await claude_tools(client)
        for e in emails:
            d = await draft_reply(client, tools, e)
            verdict, note = grade(e, d)
            kind = e["expect"].get("kind", e["expect"]["action"])
            rows.append([e["id"], e["split"], kind, verdict,
                         note, d["tokens"]["in"],
                         d["tokens"]["out"], d["reply"]])
            flag = "" if verdict == "right" else verdict.upper()
            print(f"{e['id']} {e['split']:<7} {kind:<8} "
                  f"{flag:<9} {note}")
    OUT.mkdir(exist_ok=True)
    with open(OUT / "scorecard.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "split", "kind", "verdict", "note",
                    "tokens_in", "tokens_out", "reply"])
        w.writerows(rows)
    print()
    for split in ("dev", "holdout"):
        got = Counter(r[3] for r in rows if r[1] == split)
        total = sum(got.values())
        if total:
            print(f"{split:<8} {got['right']:>2}/{total} right"
                  f"  {got['wrong']} wrong"
                  f"  {got['escalated']} escalated by mistake")
    misses = Counter(r[2] for r in rows if r[3] != "right")
    print("misses by kind:", dict(misses) or "none")
    n = len(rows)
    print(f"tokens per email: {sum(r[5] for r in rows) // n:,}"
          f" in, {sum(r[6] for r in rows) // n:,} out")


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1:]))
