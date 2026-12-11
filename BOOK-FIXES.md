# Book fixes

Three places where following the printed book gives a wrong result. The code here is the book's, at the end of each chapter, plus a one-line header comment. Each fix is an instruction, and the chapter README repeats it where you meet it.

## Chapter 3: Windows needs `tzdata`

**The book prints** `uv pip install anthropic mcp pytest` for every platform.

**What happens on Windows:** `make_data.py` and `clean.py` use `zoneinfo`, which reads the OS time-zone database. Windows ships none, so Python needs the `tzdata` package. The book's install line doesn't bring it: `uv pip compile --python-platform windows` on those three packages resolves no `tzdata`. Same failure on a Mac with the database switched off:

```text
$ PYTHONTZPATH="" python data/make_data.py
zoneinfo._common.ZoneInfoNotFoundError: 'No time zone found with key America/Denver'
$ uv pip install tzdata
 + tzdata==2026.6
$ PYTHONTZPATH="" python data/make_data.py
kestrel.db: 189 shipment rows, 329 pings
emails: 10 pilot, 10 design, 50 history, 60 week
```

**This repo:** the README's Windows line is `uv pip install anthropic mcp pytest tzdata`, and `kestrel/requirements.txt` carries `tzdata; sys_platform == "win32"`. The Windows CI job runs the fixed install.

## Chapter 8: running Monday by hand, then the week loop, counts Monday twice

**The book prints** a BUILD STEP that runs Monday by hand (`python replay.py 1`, `python worker.py`, `python review.py --who rosa`), and a week loop that starts at day 1: `for d in 1 2 3 4 5`. Step 5 then says to re-run the affected day after the `OFD` fix.

**What happens:** `worker.py` and `review.py` only ever add lines to `out/log.jsonl`, and `report.py` counts every line. Chapter 7's pilot run (day 0), then Monday by hand, then the loop, gives these `drafted` lines per day:

```text
{0: 10, 1: 24, 2: 12, 3: 12, 4: 12, 5: 12}
```

The report's day 1 row then says 24 drafted, against 12 in the chapter's sample. Re-running Friday after the fix does the same to day 5 (24). Counted from `out/log.jsonl` with a local stand-in for the API; the count doesn't depend on what Claude writes. Check your own with `grep -c '"day": 1, .*"drafted"' out/log.jsonl`.

Here, the Chapter 8 README says: loop over `2 3 4 5` if you ran Monday by hand, and quote the week from the `handoff/weekly-report.txt` saved before the fix.

## Chapter 9: `python replay.py 0` restores the data and refills the inbox

**The book prints** `python replay.py 0` as the way to get Wednesday's data back before the demo (Chapter 9) and Mock 2 (Chapter 10).

**What happens:** it also puts the ten pilot emails back in `out/inbox/`:

```text
$ python replay.py 0
day 0: TMS as of Wed Dec 9, 2:00 PM CST, 10 emails in out/inbox
```

The next `python worker.py` drafts all ten again and adds a second day 0 to the log: `drafted` lines for day 0 went from 10 to 20 (counted from `out/log.jsonl`, same stand-in as above).

**This repo:** the Chapter 9 README restores with the book's other command, `python data/make_data.py && python clean.py`, which leaves `out/inbox/` alone. If you've already used `replay.py 0`, clear the inbox with `rm out/inbox/*.json` (it can also hold the last replayed day's emails).
