# Chapter 10: the loop, under a clock

`mock-loop.md` is the score sheet. Chapter 7 already started `~/career/mock-loop.md`: paste this file's table header above your Chapter 7 line and delete the sample Mock 1 row. No file yet? Copy it there and clear that row. `dana-prompt.txt` goes into a fresh Claude chat for Mock 4. `takehome-brief.md` is the Bramble brief, word for word, for your take-home folder.

Mock 2 needs Wednesday's data: `python data/make_data.py && python clean.py` from `kestrel/`.

The take-home's customer is built by one command from `kestrel/`:

```bash
python takehome/make_bramble.py
```

```text
bramble.db: 43 order rows, 5 SKUs; emails: 10
```

It writes `takehome/bramble.db`, `emails.jsonl` and `SOP.md`. You write the answer key; it's item 1 of the brief, done before you build, the way Rosa's fifty answers came first in Chapter 7. The same goes for Mock 1 and the Chapter 7 grader mock: the code you bring to them is yours.

Score every round on its rubric before you read any feedback, and give every row a "fix next" line. Your lowest total is the first round you re-run.
