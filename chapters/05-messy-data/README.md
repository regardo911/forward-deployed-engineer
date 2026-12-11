# Chapter 5: working the customer's messy data

Kestrel's 189 raw rows hide six kinds of breakage. This chapter's three files, at the end of the chapter:

- `clean.py` builds the `updates` table, its index and the `loads` view, keeping every raw value.
- `test_clean.py` holds six tests, one per broken kind.
- `pilot.py` is the Chapter 4 pilot with `lookup_load` reading the clean view and printing local times.

## Count before you fix

Profile first, the way the chapter does, with the raw table open in `sqlite3 -header -column data/kestrel.db`. The first query alone gives you four of the problems:

```sql
SELECT count(*) AS rows,
       count(DISTINCT load_id) AS ids,
       sum(eta IS NULL) AS no_eta,
       sum(updated_at LIKE '%/%') AS us_updated
FROM shipments;
```

```text
rows  ids  no_eta  us_updated
----  ---  ------  ----------
189   67   7       29
```

## Clean, then prove it

From `kestrel/`, with `clean.py` and `test_clean.py` in place:

```bash
python clean.py
python -m pytest -q
```

```text
read 189 raw rows
  load IDs          31 rows
  time zones        38 rows
  US-style dates    57 rows
  status words      65 rows
  missing ETAs       7 rows
wrote 189 clean rows, 64 loads in the loads view
```

and `6 passed`. Sixty-four is the number to check: Kestrel has 64 loads, so 67 would mean your ID cleaning missed a spelling.

Then speed: `EXPLAIN QUERY PLAN` on the raw lookup says `SCAN shipments`, on the clean table `SEARCH updates USING INDEX idx_updates_load (load_id=?)`. You add the ping index (`idx_pings_load`) yourself, in `sqlite3`.

Finally re-run `python pilot.py` (your API key again). P-02, P-04 and P-06 now come back right: L1024 in transit to Phoenix, L1029's ETA from the truck's ping, L1037 delayed to 11:00 PM CST.

## On a customer's own table

The same four questions find most of the mess in any export. Point them at the customer's table with its own column names:

1. Rows against distinct IDs. Many rows per ID: you need "newest row wins". More IDs than real things: IDs spelled several ways.
2. Blanks in the column the customer cares about (here, `eta`).
3. Every column that should hold a short list (status, time zone, units): `GROUP BY` it and read every spelling.
4. Date columns with more than one format: `LIKE '%/%'` is a quick first check.

Then copy `clean.py`'s shape: one small function per broken kind, the raw value kept beside the clean one, and `UNKNOWN` for anything you don't recognise, with a test for each.
