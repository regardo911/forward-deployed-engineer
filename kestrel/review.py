"""A dispatcher approves, edits or escalates each draft."""
import argparse
import json
import time
from config import OUT
from grader import grade
from worker import log


def ask(d):
    e = d["email"]
    print("\n" + "=" * 50)
    print(f"{e['id']}  FROM {e['from']}\n{e['subject']}\n")
    print(e["body"])
    print("-" * 50 + " DRAFT")
    print(d["reply"])
    if d.get("sources"):
        print("SOP:", ", ".join(d["sources"]))
    while True:
        key = input("[a]pprove  [e]dit  [x] escalate > ")
        if key in ("a", "e", "x"):
            break
    if key == "a":
        return "approved", d["reply"]
    if key == "x":
        return "escalated", None
    print("Type the reply. End with a line holding one dot.")
    lines = []
    while (line := input()) != ".":
        lines.append(line)
    return "edited", "\n".join(lines)


def by_rule(d):
    """The Ch7 grader plays the dispatcher."""
    if d["escalated"]:
        return "escalated", None
    verdict, _ = grade(d["email"], d)
    if verdict == "right":
        return "approved", d["reply"]
    return "edited", d["reply"] + "\n[fixed by dispatcher]"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--who", default="rosa")
    ap.add_argument("--rule", action="store_true")
    args = ap.parse_args()
    sent = OUT / "sent"
    sent.mkdir(exist_ok=True)
    for path in sorted((OUT / "drafts").glob("*.json")):
        d = json.loads(path.read_text())
        start = time.monotonic()
        if args.rule:
            action, text = by_rule(d)
            seconds = None
        else:
            action, text = ask(d)
            seconds = round(time.monotonic() - start)
        if text is not None:
            (sent / f"{d['id']}.txt").write_text(text)
        log(action, id=d["id"], day=d["email"]["day"],
            who=args.who, seconds=seconds)
        path.unlink()
        print(f"{d['id']}  {action}")


if __name__ == "__main__":
    main()
