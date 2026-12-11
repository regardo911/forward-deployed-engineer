<!-- Chapter 9's one-page case study, verbatim. It becomes kestrel/README.md in your own repo. -->
# Shipment-ETA email agent: a sample freight deployment

**The customer (a sample):** Kestrel Freight, a realistic
practice customer: a regional carrier whose dispatchers
answer "where's my load" emails by hand. I interviewed the
operator (scripted), mapped the 7-step workflow, and timed
my own manual pass: __ min per email.

**What I built (Python, Claude API, MCP, SQLite):**
- A pilot in 48 hours: Claude reads an email, looks up the
  load with a tool, drafts the reply for a dispatcher.
- A clean data layer for 6 kinds of broken rows, with tests.
- An MCP server (3 tools) and an agent that cites the
  customer's SOPs as sources.
- A 50-email scorecard graded by code, 10 emails held out.
- A drafts-only deployment, logged, rolled out over a
  replayed week, with a runbook and a weekly report.

**Results (my run):**
- __ of 40 right on dev emails; __ of 10 on held-out emails
- __ min to review a draft vs __ min by hand: __ min saved
- __% of drafts sent unchanged across the replayed week

**What broke, and what I did:**
- PO-only emails failed: added PO lookup to the tool.
- Stale dispatch ETAs: newest source now wins (test added).
- Thursday of the replayed week: the system began sending
  "OFD"; my report flagged it; mapped with the operator,
  test updated, day re-run.

**Next:** use the time saved to have dispatchers call
carriers before loads go late (the operator's own ask).

Code and data: this repository. Demo: <link>.
