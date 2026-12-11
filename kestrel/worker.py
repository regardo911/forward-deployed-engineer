"""Draft a reply for every email waiting in the inbox."""
import asyncio
import json
import time
from datetime import datetime, timezone
from mcp import Client
from mcp.client.stdio import stdio_client
from agent import draft_reply, server_params, claude_tools
from config import OUT


def log(event, **fields):
    fields["event"] = event
    fields["at"] = datetime.now(timezone.utc).isoformat(
        timespec="seconds")
    with open(OUT / "log.jsonl", "a") as f:
        f.write(json.dumps(fields) + "\n")


async def main():
    inbox, drafts = OUT / "inbox", OUT / "drafts"
    drafts.mkdir(parents=True, exist_ok=True)
    waiting = sorted(inbox.glob("*.json"))
    async with Client(stdio_client(server_params())) as client:
        tools = await claude_tools(client)
        for path in waiting:
            email = json.loads(path.read_text())
            start = time.monotonic()
            d = await draft_reply(client, tools, email)
            d["email"] = email
            (drafts / path.name).write_text(json.dumps(d))
            path.unlink()
            log("drafted", id=email["id"], day=email["day"],
                escalated=d["escalated"],
                seconds=round(time.monotonic() - start, 1),
                tokens=d["tokens"])
            tag = "ESCALATED" if d["escalated"] else "draft"
            print(f"{email['id']}  {tag}")
    print(f"{len(waiting)} drafts waiting in out/drafts")


if __name__ == "__main__":
    asyncio.run(main())
