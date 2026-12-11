# Chapter 3: score yourself, then get Kestrel on your machine

| File | Goes to |
|---|---|
| `scorecard.md` | `~/career/scorecard.md`. The book's sample: a backend engineer aiming at the AWS post. Put your own scores in. |
| `config.py`, `hello.py` | `kestrel/`. Type them; these copies are for checking. |
| `NOTEBOOK.md` | `kestrel/NOTEBOOK.md`, your Day 1 entry. Three lines every build day after this. |

## Run it

From `kestrel/`, after the setup block in the [main README](../../README.md#im-starting-the-book):

```bash
python data/make_data.py
export ANTHROPIC_API_KEY="sk-ant-..."
python hello.py
```

`make_data.py` prints the two lines every later chapter starts from:

```text
kestrel.db: 189 shipment rows, 329 pings
emails: 10 pilot, 10 design, 50 history, 60 week
```

`hello.py` sends Raj's email to Claude on your key and prints his header with Claude's draft under it:

```text
EMAIL FROM: raj@fairwaypaper.example
SUBJECT: ETA on L1014?
----------------------------------------
<Claude's draft reply>
```

`TypeError: "Could not resolve authentication method..."` means the key isn't in this terminal. `401 invalid x-api-key` means the key is wrong; make a new one in the Console.

**Windows:** add `tzdata` to the install line (`uv pip install anthropic mcp pytest tzdata`), or `make_data.py` stops with `ZoneInfoNotFoundError`. [BOOK-FIXES.md](../../BOOK-FIXES.md#chapter-3-windows-needs-tzdata) has the proof.

Scoring your own target? Your weights are the tag counts from your `target-role.md`, not the AWS sample's. Gap = (3 − score) × weight. Your two biggest gaps point to the chapters to over-prepare.
