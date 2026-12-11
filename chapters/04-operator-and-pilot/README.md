# Chapter 4: sit with the operator, ship a pilot

Rosa's interview is already in `kestrel/data/operator-interview.md`, and `baseline.py` is already in `kestrel/`. This folder holds what you write this weekend:

- `rosa-prompt.txt`: paste it into a Claude chat, with the interview file pasted where it says, to practise the five questions.
- `discovery.md`: the notes template and Rosa's seven-step map. From `kestrel/`, run `mkdir -p notes` once (Chapters 6 and 7 write there too), then copy it to `notes/discovery.md`.
- `pilot.py`: the Chapter 4 state, where `lookup_load` reads the raw `shipments` table.

From `kestrel/`:

```bash
sqlite3 -header -column data/kestrel.db \
  "SELECT load_id, status, eta, tz, updated_at
   FROM shipments WHERE load_id LIKE '%1024%';"
python baseline.py
python pilot.py
```

The lookup shows Rosa's three `l-1024` rows. `baseline.py` times your own pass through the ten pilot emails and writes `out/baseline.json`; write your mean at the top of your discovery notes before the pilot runs. `pilot.py` needs your API key and drafts ten replies into `out/pilot/`. Its tool lines come from Kestrel's data, so P-02, P-04 and P-06 come back wrong exactly as the chapter prints them. That's the point: you name the data cause of each.

## At a real business

Run the five questions on a real operator for thirty minutes. To time their work, give `baseline.py` ten of their real requests: save them as a `.jsonl` file with `id`, `from`, `subject` and `body` on each line, and change `EMAILS / "pilot.jsonl"` to your file.
