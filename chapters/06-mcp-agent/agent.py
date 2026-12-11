# chapter 6 state; chapter 7's optional prompt sentence is not in it
"""Kestrel agent: Claude, the MCP server and the SOPs."""
import asyncio
import json
import sys
from anthropic import Anthropic
from mcp import Client, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp_types import TextContent
from config import MODEL, SOPS, HERE, EMAILS

claude = Anthropic()

SYSTEM = """You draft replies to shipment emails for Kestrel
Freight. A dispatcher reads every draft before it is sent.
Look up every load the email mentions with the tools.
Follow the SOPs. If SOP 4 says a person must handle it,
call escalate_to_dispatcher and write one line for the
dispatcher instead of a customer reply. Write load numbers
like L1024. Copy each ETA exactly as the tool prints it.
Never guess."""


def sop_blocks():
    blocks = []
    for path in sorted(SOPS.glob("*.md")):
        text = path.read_text()
        blocks.append({
            "type": "search_result",
            "source": path.name,
            "title": text.splitlines()[0].lstrip("# "),
            "content": [{"type": "text", "text": text}],
            "citations": {"enabled": True},
        })
    blocks[-1]["cache_control"] = {"type": "ephemeral"}
    return blocks


SOP_BLOCKS = sop_blocks()


def server_params():
    return StdioServerParameters(
        command=sys.executable,
        args=[str(HERE / "server.py")])


async def claude_tools(client):
    listed = await client.list_tools()
    return [{"name": t.name, "description": t.description,
             "input_schema": t.input_schema}
            for t in listed.tools]


async def draft_reply(client, tools, email):
    text = (f"From: {email['from']}\n"
            f"Subject: {email['subject']}\n\n{email['body']}")
    messages = [{"role": "user", "content":
                 SOP_BLOCKS + [{"type": "text", "text": text}]}]
    calls, tokens = [], {"in": 0, "out": 0, "cached": 0}
    for _ in range(10):
        r = claude.messages.create(
            model=MODEL, max_tokens=8000, system=SYSTEM,
            tools=tools, messages=messages)
        tokens["in"] += r.usage.input_tokens
        tokens["out"] += r.usage.output_tokens
        tokens["cached"] += (
            r.usage.cache_read_input_tokens or 0)
        uses = [b for b in r.content if b.type == "tool_use"]
        if not uses:
            break
        results = []
        for u in uses:
            out = await client.call_tool(u.name, u.input)
            got = "\n".join(b.text for b in out.content
                            if isinstance(b, TextContent))
            calls.append([u.name, u.input, got])
            results.append({
                "type": "tool_result", "tool_use_id": u.id,
                "content": got, "is_error": out.is_error})
        messages.append({"role": "assistant",
                         "content": r.content})
        messages.append({"role": "user", "content": results})
    reply = "".join(b.text for b in r.content
                    if b.type == "text")
    cited = sorted({c.source for b in r.content
                    if b.type == "text"
                    for c in b.citations or []
                    if c.type == "search_result_location"})
    return {"id": email["id"], "reply": reply,
            "sources": cited,
            "calls": calls, "stop": r.stop_reason,
            "escalated": any(c[0] == "escalate_to_dispatcher"
                             for c in calls),
            "tokens": tokens}


async def main(name, n):
    lines = (EMAILS / name).read_text().splitlines()[:n]
    async with Client(stdio_client(server_params())) as client:
        tools = await claude_tools(client)
        print("tools:", ", ".join(t["name"] for t in tools))
        for line in lines:
            email = json.loads(line)
            d = await draft_reply(client, tools, email)
            print(f"\n=== {email['id']}  {email['subject']}")
            for name_, args, got in d["calls"]:
                print(f"  {name_}({args}) ->")
                print("    " + got.replace("\n", "\n    "))
            print(d["reply"])
            if d["sources"]:
                print("sources:", ", ".join(d["sources"]))


if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "pilot.jsonl"
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    asyncio.run(main(name, n))
