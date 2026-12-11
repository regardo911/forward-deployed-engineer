<!-- Chapter 8's runbook, verbatim. Copy it to kestrel/handoff/RUNBOOK.md. -->
# Kestrel ETA drafts: runbook

## Every day
1. python replay.py N        (at Kestrel: the inbox sync)
2. python worker.py          drafts every waiting email
3. python review.py --who <name>   dispatcher reviews
4. Friday: python report.py <baseline>   send to Glen

## When report.py prints a DATA: line
The TMS sent a status word clean.py doesn't know.
1. Ask Rosa what it means. Don't guess.
2. Add it to STATUS in clean.py.
3. In test_clean.py, assert the new mapping, and change
   the "stranger" assert to a word that is still unknown.
4. python -m pytest -q, then python clean.py
5. Re-run the day's emails that hit it.

## When a draft is wrong
Reproduce its tool line: python check.py lookup_load <load>
Name the cause: data, retrieval, tool or prompt.
Fix one thing, add a test, re-score.

## Restore the Wednesday test data
python data/make_data.py && python clean.py

## Who to call
Workflow: Rosa. Budget and credits: Glen. Access: Priya.
