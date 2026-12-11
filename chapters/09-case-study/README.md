# Chapter 9: one page, one demo, ten applications

- `case-study.md` becomes `kestrel/README.md`, the first thing a hiring manager sees in your repo. Fill in your three numbers from `notes/result.md` and `handoff/weekly-report.txt`.
- `messages.md` holds the five résumé lines, the LinkedIn headline, the public post and the message to a named person.
- `applications.md` is the tracker. It goes to `~/career/`, never into your repo.

The case study, the résumé lines, the post and the message all say the customer is a sample, at the top. Keep it that way in every version you send.

## Before the demo

The demo and the scorecard need Wednesday's data, and Chapter 8 left Friday's in place. Restore it with:

```bash
python data/make_data.py && python clean.py
```

The chapter also offers `python replay.py 0`, which puts the ten pilot emails back in `out/inbox/` too, so the next `worker.py` counts day 0 twice ([proof](../../BOOK-FIXES.md#chapter-9-python-replaypy-0-restores-the-data-and-refills-the-inbox)). If you've used it, clear the inbox with `rm out/inbox/*.json`.

## Publish

From `kestrel/`, which already carries the chapter's `.gitignore`:

```bash
git init && git add . && git commit -m "Kestrel ETA agent"
gh repo create kestrel-eta-agent --public --source . --push
```

`git init` inside this clone works; git keeps the two repos apart. Check that the case study renders as your repo's front page.

Then send ten, by name, and log every row in `~/career/applications.md`. Done when the case study fits on one page with three numbers you measured and ten rows are logged.
