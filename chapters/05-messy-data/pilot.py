# chapter 5 state: lookup_load reads the clean loads view
"""Kestrel pilot: Claude drafts replies to ETA emails."""
import json
import sqlite3
import sys
from anthropic import Anthropic
from clean import norm_id, local
from config import MODEL, DB, EMAILS, OUT

client = Anthropic()

SYSTEM = """You draft replies to shipment ETA emails for
Kestrel Freight's dispatchers. Look up every load the email
mentions with the lookup_load tool. Reply with the load
number, its status and its ETA in the destination's local
time. Never guess an ETA. If a load is not found or has no
ETA, say a dispatcher will follow up within the hour.
Keep it under five sentences. Sign as Kestrel Dispatch."""

TOOLS = [{
    "name": "lookup_load",
    "description": "Get the latest TMS row for one load "
                   "by its load ID, for example L1024.",
    "input_schema": {
        "type": "object",
        "properties": {"load_id": {"type": "string"}},
        "required": ["load_id"],
    },
}]


def lookup_load(load_id):
    lid = norm_id(load_id)
    con = sqlite3.connect(DB)
    row = con.execute(
        "SELECT load_id, status, eta_utc, tz, dest"
        " FROM loads WHERE load_id = ?", (lid,)).fetchone()
    con.close()
    if row is None:
        return f"No load found with ID {load_id}", True
    lid, status, eta, tz, dest = row
    text = (f"load={lid} status={status}\n"
            f"eta={local(eta, tz)}\ndest={dest}")
    return text, False


def draft(email):
    messages = [{"role": "user", "content":
                 f"From: {email['from']}\n"
                 f"Subject: {email['subject']}\n\n"
                 f"{email['body']}"}]
    for _ in range(10):
        r = client.messages.create(
            model=MODEL, max_tokens=8000, system=SYSTEM,
            tools=TOOLS, messages=messages)
        if r.stop_reason != "tool_use":
            return "".join(b.text for b in r.content
                           if b.type == "text")
        results = []
        for b in r.content:
            if b.type != "tool_use":
                continue
            text, err = lookup_load(b.input["load_id"])
            print(f"  lookup_load({b.input['load_id']}) ->")
            print("    " + text.replace("\n", "\n    "))
            results.append({
                "type": "tool_result", "tool_use_id": b.id,
                "content": text, "is_error": err})
        messages.append({"role": "assistant",
                         "content": r.content})
        messages.append({"role": "user", "content": results})
    return "[stopped after 10 tool turns]"


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    folder = OUT / "pilot"
    folder.mkdir(parents=True, exist_ok=True)
    lines = (EMAILS / "pilot.jsonl").read_text().splitlines()
    for line in lines[:n]:
        email = json.loads(line)
        print(f"\n=== {email['id']}  {email['subject']}")
        reply = draft(email)
        print(reply)
        (folder / f"{email['id']}.txt").write_text(reply)
