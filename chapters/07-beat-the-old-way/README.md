# Chapter 7: beat the old way, with a number

`grader.py` and `score.py` are new; copy those two first. `server.py`, `clean.py` and `test_clean.py` are the end-of-chapter versions: `lookup_load` takes a load ID or a PO, the newest source wins, and test 7 proves it. Hold them back until you have your "before" score. `result.md` is the blank result line for `kestrel/notes/result.md`.

Start from Wednesday's data and score with your Chapter 6 `server.py` and `clean.py`. That's your "before":

```bash
python data/make_data.py && python clean.py
python score.py
```

One line per email, then the dev and held-out totals, the misses by kind and the average tokens per email. Every number is your run's. Now copy in this folder's `server.py`, `clean.py` and `test_clean.py` (or make the fixes yourself), re-score just the emails you touched with `python score.py H-31 H-32 H-33 H-34 H-36 H-37 H-38 H-43`, then run the full `python score.py` for your "after".

After the tool and data fixes, with no key needed:

```bash
python clean.py
python -m pytest -q
python check.py lookup_load PO-41347
python check.py lookup_load L1033
```

`7 passed`, then L1032 found by its PO, and L1033 at `Wed Dec 9, 8:20 PM CST (from carrier)`. The book prints the PO lookup before the data fix, so it says `(from tms)`; same ETA.

Two things the chapter leaves out:

- To see why a failure answered the way it did, run its lookup: `python check.py lookup_load <load>`. To watch every call, run `python agent.py history.jsonl <n>`. (`score.py` saves no tool trace.)
- `python score.py H-31 ...` rewrites `out/scorecard.csv` with only those emails. Run the full `python score.py` last, before the Chapter 9 demo.

The optional prompt fix, only if your run left H-43 unescalated, is one sentence added to `SYSTEM` in `agent.py`: "If a lookup says no load matches, escalate it; never reply that a load doesn't exist." Chapter 6's copy doesn't have it.

Minutes saved: day 0 runs on Chapter 8's scripts, already in `kestrel/`: `python replay.py 0`, `python worker.py`, `python review.py --who you`, `python report.py <your baseline minutes>`.

## For a real customer

Write the answer key before you run anything: fifty of their real requests, each with an `expect` like the H-13 record in the chapter, and every fifth one held out. Lead with the held-out score.
