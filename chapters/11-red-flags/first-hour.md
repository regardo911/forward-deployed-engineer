<!-- Chapter 11's first-hour routine, verbatim. Append it to kestrel/handoff/RUNBOOK.md. -->
## First hour when something breaks

0-10 min  Stop wrong answers going out.
          Pause worker.py. Dispatchers review every draft by
          hand, or answer the old way. Tell Rosa which emails.
10-20 min Tell Glen: what's affected, since when, what you're
          doing, when he'll hear next.
20-40 min Find the cause. Read out/log.jsonl and report.py's
          DATA: lines. Reproduce with one tool call
          (python check.py lookup_load <load>) or
          python score.py <ids>. Name it: data, retrieval,
          tool or prompt.
40-55 min Fix one thing. Add a test. python -m pytest -q.
          Re-run the affected emails.
55-60 min Write the incident line for the weekly report:
          what, when, impact, fix, how it won't recur.
