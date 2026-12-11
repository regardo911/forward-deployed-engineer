# Chapter 6: an MCP server in front of Kestrel's data

Four files. `server.py`, `agent.py` and `check.py` go in `kestrel/`; `design.md` (the Mermaid diagram and the six-row decision table) goes to `kestrel/notes/design.md`, where you add the two lines about what changes at a real customer.

Run `python clean.py` first so the `loads` view is current. Then, from `kestrel/`:

```bash
python check.py lookup_load L1099
python check.py lookup_load PO-41347
```

```text
lookup_load("L1099") -> is_error=True
  Error executing tool lookup_load: No load L1099 in the TMS
lookup_load("PO-41347") -> is_error=True
  Error executing tool lookup_load: 'PO-41347' is not a load ID like L1024
```

`check.py` starts the server and calls one tool with no Claude in the loop, so it needs no API key. Each call also prints a `Tool 'lookup_load' failed:` line from the server's error stream; that's normal. The second error is the PO gap Chapter 7 fixes.

The health check in Claude Code needs absolute paths. From `kestrel/`, `$PWD` fills them in:

```bash
claude mcp add kestrel -- "$PWD/.venv/bin/python" "$PWD/server.py"
claude mcp list
claude mcp remove kestrel
```

The `kestrel` line in `claude mcp list` should end in `Connected`. Then `python agent.py design.jsonl 10` runs the agent on your API key: the tool list first, then each email's tool calls and draft, with a `sources:` line when a draft cites an SOP. The chapter's checkpoint is D-09 and D-10 escalated into `out/escalations.jsonl`; check yours.

## Another customer's database

Three places change. In `config.py`, point `DB` at their database. In `server.py`, rewrite the three tools' SQL against their tables and their ID format, keeping one narrow tool per step of the operator's job and a `ToolError` for every failure. In each tool's docstring, say what IDs it takes, because that's what Claude reads. Chapter 10's Bramble take-home moves your pilot to a second customer, with a hand-written tool loop instead of an MCP server.
