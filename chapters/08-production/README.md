# Chapter 8: pilot to production

The four scripts that run a day (`replay.py`, `worker.py`, `review.py`, `report.py`) already sit in `kestrel/`, because Chapter 7 uses them first. This folder holds the hand-off pack and the files you copy after Thursday's surprise.

![One day at Kestrel as four commands. replay.py 1 rebuilds data/kestrel.db as it was at 4 PM and puts 12 emails in out/inbox. worker.py drafts a reply to each into out/drafts and logs it. review.py --who rosa asks a, e or x per draft and logs your decision and time. report.py prints the day table, the time saved and any DATA lines. Notes: the log only grows, and make_data.py plus clean.py restores Wednesday.](../../docs/images/one-day.png)

## Monday

```bash
python replay.py 1
python worker.py
python review.py --who rosa
```

`replay.py 1` prints `day 1: TMS as of Mon Dec 7, 4:00 PM CST, 12 emails in out/inbox`. `worker.py` drafts on your API key. `review.py` times you on each draft: that's where the minutes-saved number comes from.

In hand mode, press `x` on every draft `worker.py` printed as `ESCALATED`: it holds a note for the dispatcher, and `a` would log it as approved.

## The rest of the week

The chapter's loop, exactly as printed:

```bash
for d in 1 2 3 4 5; do
  python replay.py $d && python worker.py
  if [ $d -le 3 ]; then python review.py --who rosa
  else python review.py --rule --who team; fi
done
python report.py <your baseline minutes>
```

Ran Monday by hand? Loop over `2 3 4 5`, or the report counts Monday twice ([proof](../../BOOK-FIXES.md#chapter-8-running-monday-by-hand-then-the-week-loop-counts-monday-twice)).

The report's last line, from Friday's data:

```text
DATA: status word 'OFD' not in clean.py (39 rows)
```

Save that report before you fix anything; it's the one your Chapter 9 demo shows:

```bash
mkdir -p handoff && python report.py <baseline> > handoff/weekly-report.txt
```

## The OFD fix

Don't copy `after-the-ofd-fix/` until you've seen the `DATA:` line yourself. The book describes this fix in words; these two files apply it: `"OFD": "OUT_FOR_DELIVERY"` in `STATUS`, and test 6 mapping `OFD` while a made-up word, `ARVD`, stays `UNKNOWN`.

```bash
cp ../chapters/08-production/after-the-ofd-fix/*.py .
python -m pytest -q
python clean.py
```

`7 passed`, and `report.py` stops printing the `DATA:` line. Re-running the affected day counts it twice in the live report, so quote the week from `handoff/weekly-report.txt`.

`RUNBOOK.md` and `OPERATOR_GUIDE.md` go to `kestrel/handoff/`. Chapter 11 adds a section to the runbook.

## At a real customer

`PER_DAY = 90` in `report.py` is Kestrel's volume from Rosa's interview. Change it to your customer's.

At a real mailbox the worker reads the shared inbox, not `out/inbox/`, and creates each reply as a draft there: Gmail's `users.drafts.create`, or Microsoft Graph's `createReply` (needs `Mail.ReadWrite`). Drafts only, never a sent message. Ask IT for the access on day one. It's the slow approval.
