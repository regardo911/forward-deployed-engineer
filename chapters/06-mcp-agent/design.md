<!-- Chapter 6's design page: the Mermaid diagram and the decision table, verbatim. Copy it to kestrel/notes/design.md. -->
```mermaid
flowchart LR
  inbox[eta@ inbox] --> agent[agent.py loop]
  agent <--> claude[Claude API]
  sops[4 SOPs as search_result, cached] --> agent
  agent <--> mcp[MCP server: 3 tools]
  mcp --> db[(kestrel.db: loads view)]
  mcp --> esc[escalations log]
  agent --> drafts[draft replies]
  drafts --> human{dispatcher approves}
  human --> sent[reply sent]
```

| Decision | What I chose | Why | Alternative I rejected |
|---|---|---|---|
| Model | One `MODEL` constant in `config.py` | One place to change it after evals; pick by score and cost, not by hype | Hard-coding the model in every script |
| Tools | 3 narrow MCP tools (lookup, carrier ping, escalate) | IT can read every query; the agent can't touch anything else | One "run any SQL" tool |
| Memory | The email thread itself | Each ETA question is self-contained | Claude's memory tool for cross-email preferences |
| Caching | Cache tools + system + SOPs; only the email varies | Every email reuses the same prefix | No caching (pay full price every email) |
| Retrieval | SOPs as `search_result` blocks with citations | Four documents; the dispatcher sees the source | Embeddings in a vector database (a second vendor) |
| Human approval | Drafts only; dispatcher approves; SOP 4 escalates | Rosa: never send without one of us seeing it | Auto-send with spot checks |
