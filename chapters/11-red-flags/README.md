# Chapter 11: red flags, and the first hour when it breaks

`red-flags.md` is the eight-line scorecard. Copy it to `~/career/red-flags.md`, change the thresholds to fit your life, then score all ten rows of `~/career/applications.md`: anything with two reds, or a red on line 5, comes off the list.

`first-hour.md` belongs at the end of your runbook. From this folder (the `tail` skips the file's first line, a note for this repo):

```bash
tail -n +2 first-hour.md >> ../../kestrel/handoff/RUNBOOK.md
```

## Rehearse the three breaks

1. The new status word: Chapter 8's `OFD`, again, against the clock.
2. The server won't start. From `kestrel/`:

   ```bash
   mv server.py server.py.off
   python worker.py
   mv server.py.off server.py
   ```

   `worker.py` stops with `MCPError: Connection closed` before it drafts anything, and the day's emails stay in `out/inbox/`.
3. The data is a day old and nothing errors. The chapter's hint is the newest `updated_utc` in `updates`, compared with now. On Kestrel's replayed week, "now" is 4 PM on the day you replayed, because the sample week is frozen in December; your wall clock would call every day stale.

The quiet one, number 3, is the one worth practising.
