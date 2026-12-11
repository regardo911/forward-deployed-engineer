<!-- Chapter 4's discovery notes and Rosa's workflow map, verbatim. Copy them to kestrel/notes/discovery.md. -->
# Discovery notes: Kestrel Freight, ETA emails

Operator: Rosa (lead dispatcher). Also: Marcus, Tam.
Buyer: Glen (ops manager). IT: Priya.

## The work, step by step
1. Email arrives in eta@ ...
2. ...

## What makes it slow (exceptions)
- three rows per load; scroll to the newest
- no ETA on newest row -> carrier page -> call driver
- PO number, no load number
- load number typed wrong / stored as l-1024
- time zone check (Phoenix)

## Never automate
- sending without a dispatcher seeing it
- damage, billing, reroutes

## Volume (sample, from the interview)
- about 90 a day; Rosa's 10 timed: 6.6 min average

## Payoff, in her words
- "Call carriers before loads go late instead of after."

## Workflow map

```text
1. Email lands in eta@            (shared inbox)
2. Copy the load number           (or the PO, if that's all)
3. Search Dispatch Pro            (exact match only)
4. Pick the newest of N rows      (by eye)
5. Read status + ETA + zone       (convert if needed)
6. If no ETA: carrier page, then call the driver
7. Type reply, send               (no template)
```
