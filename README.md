# Forward Deployed Engineer: companion repo

**You build a Claude agent for a sample freight customer. Then you turn it into a case study, ten applications and an offer plan.**

Companion code to the book *How to Land a Forward Deployed Engineer Job*, from [youcanbuildthings.com](https://youcanbuildthings.com).

This repo holds Kestrel Freight, the made-up carrier you work for all through the book. Its whole world is in `kestrel/`, and that's where you build. `chapters/` holds each chapter's files as they look at the end of that chapter. Fall behind? Copy a chapter's files in and carry on. (MCP, the protocol your agent uses to reach Kestrel's data, comes in Chapter 6.) Pick your line below.

![Headline: Build a Claude agent for a sample customer, then use it to land the job. A dark panel shows real output from Kestrel's sample data: 189 shipment rows, 329 pings and 130 emails in Chapter 3; 64 loads and 6 tests passed in Chapter 5; the replayed Monday and the warning about the new OFD status word in Chapter 8. Three columns below list the files by chapter: Kestrel's data, the agent, and the job-search sheets.](docs/images/hero.png)

## Start here

### "I'm starting the book"

No uv yet? Chapter 3 installs it with `curl -LsSf https://astral.sh/uv/install.sh | sh` (or `brew install uv`). Then:

```bash
git clone https://github.com/regardo911/forward-deployed-engineer.git
mkdir -p ~/career
cp -n forward-deployed-engineer/chapters/02-decode-the-post/target-role.md ~/career/
cd forward-deployed-engineer/kestrel
uv venv -p 3.13
source .venv/bin/activate
uv pip install anthropic mcp pytest
python data/make_data.py
```

The last line builds Kestrel's database and emails on your machine. You should see:

```text
kestrel.db: 189 shipment rows, 329 pings
emails: 10 pilot, 10 design, 50 history, 60 week
```

On Windows, install uv with `winget install --id=astral-sh.uv -e`, open a new PowerShell window, and add `tzdata` to the install line ([why](BOOK-FIXES.md#chapter-3-windows-needs-tzdata)):

```powershell
git clone https://github.com/regardo911/forward-deployed-engineer.git
cd forward-deployed-engineer\kestrel
uv venv -p 3.13
.venv\Scripts\activate
uv pip install anthropic mcp pytest tzdata
python data/make_data.py
```

Then copy `chapters\02-decode-the-post\target-role.md` into a `career` folder in your home folder, outside the clone.

Next stop is Chapter 2: three job posts, tagged by hand in `~/career/target-role.md`. Chapter 3 then has you make an API key and type `config.py` and `hello.py` into `kestrel/`.

Type every file yourself and keep `chapters/` for when you're stuck: `diff clean.py ../chapters/05-messy-data/clean.py` shows what you missed (its first line, a `# chapter 5 state` comment, always differs). The project deep-dive round asks about your own code, and typing it is how you learn it.

### "I'm partway through and want to catch up"

From `kestrel/` (after the block above, on a fresh clone), copy in the files of every chapter you've finished; end the list at your last one. Chapter 8's four scripts are already in `kestrel/`.

```bash
for n in 03 04 05 06 07; do cp ../chapters/$n-*/*.py .; done
python clean.py
python -m pytest -q
```

From Chapter 5 on, the last two lines print `6 passed` (Chapter 5) or `7 passed` (Chapter 7). The copy overwrites your files of the same name, so move what you want to keep first. On Windows, run the loop in Git Bash or copy by hand.

### "I only want the job-search sheets"

```bash
git clone https://github.com/regardo911/forward-deployed-engineer.git
mkdir -p ~/career
cd forward-deployed-engineer/chapters
cp -n 02-*/target-role.md 03-*/scorecard.md 09-*/applications.md \
  10-*/mock-loop.md 11-*/red-flags.md 12-*/offer-comparison.md \
  12-*/negotiation.md 12-*/90-day-plan.md ~/career/
```

These are the eight sheets Chapter 12 lists for your private `career/` folder. Fill them by hand, in chapter order. `-n` leaves any sheet you've already filled alone.

### "I finished the book and want the files"

Every file and where it goes is in [the table below](#what-goes-where).

## What goes where

| Chapter | In this repo | Where it goes |
|---|---|---|
| 1 | (the 14-day plan; no files) | |
| [2](chapters/02-decode-the-post) | `target-role.md` | `~/career/` |
| [3](chapters/03-score-yourself-and-set-up) | `config.py`, `hello.py` · `NOTEBOOK.md` · `scorecard.md` | `kestrel/` · `kestrel/` · `~/career/` |
| [4](chapters/04-operator-and-pilot) | `pilot.py` · `discovery.md` · `rosa-prompt.txt` | `kestrel/` · `kestrel/notes/` · a Claude chat, with `data/operator-interview.md` |
| [5](chapters/05-messy-data) | `clean.py`, `test_clean.py`, `pilot.py` | `kestrel/` |
| [6](chapters/06-mcp-agent) | `server.py`, `agent.py`, `check.py` · `design.md` | `kestrel/` · `kestrel/notes/` |
| [7](chapters/07-beat-the-old-way) | `grader.py`, `score.py`, `server.py`, `clean.py`, `test_clean.py` · `result.md` | `kestrel/` · `kestrel/notes/` |
| [8](chapters/08-production) | `RUNBOOK.md`, `OPERATOR_GUIDE.md` · `after-the-ofd-fix/` | `kestrel/handoff/` · `kestrel/`, once you've seen the `DATA:` line |
| [9](chapters/09-case-study) | `case-study.md` · `messages.md` · `applications.md` | `kestrel/README.md` · résumé, LinkedIn, messages · `~/career/` |
| [10](chapters/10-interview-loop) | `mock-loop.md` · `dana-prompt.txt` · `takehome-brief.md` | `~/career/` · a fresh Claude chat · your take-home folder |
| [11](chapters/11-red-flags) | `red-flags.md` · `first-hour.md` | `~/career/` · the end of `kestrel/handoff/RUNBOOK.md` |
| [12](chapters/12-offers) | `offer-comparison.md`, `negotiation.md`, `90-day-plan.md` | `~/career/` |

## Chapter map

Run the commands from `kestrel/`.

| Chapter | What you build | The command | Success looks like |
|---|---|---|---|
| 2 | Your target role | by hand | every requirement line carries one skill tag |
| 3 | Your setup, with Kestrel loaded | `python data/make_data.py` | the two lines above |
| 4 | A timed baseline and a pilot | `python baseline.py`, `python pilot.py` | ten drafts in `out/pilot/`, and the cause of the three wrong ones |
| 5 | A clean data layer with tests | `python clean.py`, `python -m pytest -q` | `64 loads in the loads view`, `6 passed` |
| 6 | An MCP server and the agent | `python check.py lookup_load L1099` | two `is_error=True` lines (L1099, then PO-41347) |
| 7 | A 50-email scorecard | `python score.py`, `python -m pytest -q` | a held-out score beside the dev score, and `7 passed` |
| 8 | A replayed week, logged | `python replay.py 1` to `python report.py <baseline>` | `DATA: status word 'OFD' not in clean.py (39 rows)` |
| 9 | Case study, your repo, ten applications | `gh repo create kestrel-eta-agent --public --source . --push` | ten rows logged in `~/career/applications.md` |
| 10 | Six mock rounds and a take-home | `python takehome/make_bramble.py` | `bramble.db: 43 order rows, 5 SKUs; emails: 10` |
| 11 | Red-flag scores and a recovery routine | by hand | every application scored |
| 12 | Offer sheet, script and 90-day plan | by hand | every line has a source or the question that fills it |

[BOOK-FIXES.md](BOOK-FIXES.md) lists three places the printed book needs a correction; each chapter README repeats its fix.

## What you need

- Python 3.10 or newer. The book builds 3.13 with uv.
- git, and the `sqlite3` command line tool. macOS and most Linux ship it; on Windows, Chapter 4 gives a four-line Python lookup instead.
- An Anthropic API key with credits, from Chapter 3.
- Claude Code, if you want Chapter 6's `claude mcp list` health check.

Five scripts call Claude with your API key: `hello.py`, `pilot.py`, `agent.py`, `score.py` and `worker.py`. They hand back draft replies, your score out of 50 and the tokens each email used. Everything else in `kestrel/` runs with no key and no network.

`tests/test_book.py` replays the book's no-key commands in chapter order (`make_data.py`, `clean.py`, your tests, `check.py`, `replay.py`, `report.py`, `make_bramble.py`) and checks each against the book's printed output. It passes on Python 3.13 with anthropic 2.20.0, mcp 2.3.0 and pytest 9.2.0. If a newer release breaks something, `uv pip install -r requirements.txt` from `kestrel/` installs those exact versions.

## Publishing your own repo (Chapter 9)

Run `git init` inside `kestrel/` where it sits (git keeps the two repos apart), or copy `kestrel/` out of this clone first. `~/career/` stays outside both. The license lets you publish it all as your own, no notice needed.

## Contributing

Fixes welcome as pull requests; name the chapter. `python -m pytest -q tests` from the repo root replays the book on your change, and CI runs it on Linux, macOS and Windows.

## License

MIT No Attribution (MIT-0). See [LICENSE](LICENSE).

Educational software, provided as-is with no warranty. Pay figures and results in the book are examples.
