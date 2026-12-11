"""Build Kestrel Freight's sample data: a messy TMS export,
carrier pings, three email sets and the answer key.

Kestrel Freight is a made-up customer. Every row is generated
from fixed rules (no randomness), so every reader gets the
same database and the same emails.

    python data/make_data.py

Writes data/kestrel.db, data/emails/*.jsonl.
"""
import json
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).parent
DB = HERE / "kestrel.db"
UTC = timezone.utc
# Wednesday 2 PM in Kansas City: the snapshot Ch4-Ch7 use.
SNAPSHOT = datetime(2026, 12, 9, 20, 0, tzinfo=UTC)
WEEK_START = datetime(2026, 12, 7, 14, 0, tzinfo=UTC)

LANES = [
    ("Dallas, TX", "Denver, CO", "America/Denver", 30),
    ("Reno, NV", "Boise, ID", "America/Boise", 22),
    ("Tulsa, OK", "Omaha, NE", "America/Chicago", 20),
    ("Kansas City, MO", "Phoenix, AZ", "America/Phoenix", 44),
    ("Memphis, TN", "Atlanta, GA", "America/New_York", 21),
    ("Wichita, KS", "Salt Lake City, UT", "America/Denver", 38),
    ("St. Louis, MO", "Kansas City, MO", "America/Chicago", 18),
    ("Oklahoma City, OK", "Albuquerque, NM", "America/Denver", 26),
    ("Omaha, NE", "Memphis, TN", "America/Chicago", 28),
    ("Kansas City, MO", "Reno, NV", "America/Los_Angeles", 50),
]
SHIPPERS = [
    ("Acme Tools", "dana@acmetools.example", "Dana"),
    ("Birch Home Goods", "omar@birchhome.example", "Omar"),
    ("Cobalt Supply", "jen@cobaltsupply.example", "Jen"),
    ("Delta Fasteners", "sam@deltafasteners.example", "Sam"),
    ("Evergreen Foods", "lena@evergreenfoods.example", "Lena"),
    ("Fairway Paper", "raj@fairwaypaper.example", "Raj"),
]
CARRIERS = ["Kestrel Fleet", "Bluestem Transport",
            "Haskell Bros Trucking"]
ABBR = {"America/Chicago": "CST", "America/Denver": "MST",
        "America/Boise": "MST", "America/New_York": "EST",
        "America/Los_Angeles": "PST"}
VARIANT = {"IN_TRANSIT": "in transit", "DELIVERED": "DLVD",
           "PICKED_UP": "Picked up", "DELAYED": "dly",
           "BOOKED": "booked"}
N_LOADS = 80


def load_plan(i):
    """The true story of load i (0-based): lane, shipper,
    pickup, planned ETA, delay hours."""
    lane = LANES[i % len(LANES)]
    shipper = SHIPPERS[(i * 5) % len(SHIPPERS)]
    carrier = CARRIERS[(i * 2) % len(CARRIERS)]
    # pickups spread Mon 8am CT .. Thu night, every 70 minutes
    pickup = WEEK_START + timedelta(minutes=70 * i)
    eta = pickup + timedelta(hours=lane[3])
    delay = [0, 0, 0, 3, 0, 0, 5, 0, 2, 0, 0][i % 11]
    return {
        "load_id": f"L{1001 + i}",
        "po": f"PO-{41000 + (i * 37) % 900 + 100}",
        "lane": lane, "shipper": shipper, "carrier": carrier,
        "booked": pickup - timedelta(hours=20),
        "pickup": pickup, "eta": eta, "delay": delay,
    }


def events(p):
    """(updated_at, status, eta_or_None) rows for one load."""
    ev = [(p["booked"], "BOOKED", p["eta"]),
          (p["pickup"], "PICKED_UP", p["eta"]),
          (p["pickup"] + timedelta(hours=2), "IN_TRANSIT",
           p["eta"])]
    final = p["eta"]
    if p["delay"]:
        final = p["eta"] + timedelta(hours=p["delay"])
        ev.append((p["pickup"] + timedelta(hours=4), "DELAYED",
                   final))
    late_week = datetime(2026, 12, 10, 0, 0, tzinfo=UTC)
    if final - timedelta(hours=2) >= late_week:
        # A status code Kestrel's TMS starts sending Thursday.
        ev.append((final - timedelta(hours=2), "OFD", final))
    ev.append((final + timedelta(minutes=10), "DELIVERED", final))
    return ev


def raw_id(p, k):
    n = p["load_id"][1:]
    i = int(n) - 1001
    if i % 7 == 2:
        return f"l-{n}"           # broken kind 2: id format
    if i % 11 == 4 and k > 1:
        return f" L{n} "          # broken kind 2: stray spaces
    return p["load_id"]


def raw_time(dt, tzname, i):
    local = dt.astimezone(ZoneInfo(tzname))
    if i % 4 == 2:                # broken kind 5: US format
        return local.strftime("%m/%d/%Y %I:%M %p")
    return local.strftime("%Y-%m-%d %H:%M")


def raw_updated(dt, i, k):
    """updated_at is UTC. Two loads' later rows came from a
    second TMS screen that writes US-style dates."""
    if k >= 2 and (i % 4 == 2 or i % 12 == 0):
        return dt.strftime("%m/%d/%Y %I:%M %p")  # broken kind 5
    return dt.strftime("%Y-%m-%d %H:%M")


def build_rows():
    rows, pings = [], []
    for i in range(N_LOADS):
        p = load_plan(i)
        origin, dest, tz, _ = p["lane"]
        for k, (upd, status, eta) in enumerate(events(p)):
            tz_col = tz
            if i % 5 == 0 and tz in ABBR:
                tz_col = ABBR[tz]          # broken kind 4: tz abbr
            st = status
            if i % 3 == 0 and status in VARIANT:
                st = VARIANT[status]       # broken kind 6: status
            eta_txt = raw_time(eta, tz, i)
            if i % 9 == 1 and status in ("IN_TRANSIT",
                                         "DELAYED"):
                eta_txt = None             # broken kind 3: no ETA
            rows.append((
                raw_id(p, k), p["po"], p["shipper"][0],
                p["shipper"][1], origin, dest,
                raw_time(p["pickup"], tz, i), eta_txt, tz_col, st,
                p["carrier"], raw_updated(upd, i, k), upd))
        # carrier pings: every 3 hours while on the road
        final = p["eta"] + timedelta(hours=p["delay"])
        t = p["pickup"] + timedelta(hours=1)
        # loads whose TMS row never caught the truck running late
        stale = i % 13 == 6
        while t < final:
            left = (final - t).total_seconds() / 3600
            ping_eta = final + (timedelta(hours=3) if stale
                                else timedelta(0))
            pings.append((
                p["load_id"], t.strftime("%Y-%m-%d %H:%M"),
                round(left * 52), ping_eta.strftime(
                    "%Y-%m-%d %H:%M"), tz,
                "driver reports heavy traffic" if stale else
                "on schedule"))
            t += timedelta(hours=3)
        # broken kind 1 (duplicates) is every load: several rows
    rows.sort(key=lambda r: r[12])   # TMS export order: by time
    return rows, pings


SCHEMA = """
DROP TABLE IF EXISTS shipments;
DROP TABLE IF EXISTS carrier_pings;
CREATE TABLE shipments(
  load_id TEXT, po_number TEXT, shipper TEXT,
  shipper_email TEXT, origin TEXT, dest TEXT,
  pickup_at TEXT, eta TEXT, tz TEXT, status TEXT,
  carrier TEXT, updated_at TEXT);
CREATE TABLE carrier_pings(
  load_id TEXT, pinged_at TEXT, miles_out INTEGER,
  eta_utc TEXT, tz TEXT, note TEXT);
"""


def write_db(until=SNAPSHOT, path=DB):
    """Write every TMS row and ping stamped at or before `until`."""
    rows, pings = build_rows()
    cut = until.strftime("%Y-%m-%d %H:%M")
    con = sqlite3.connect(path)
    con.executescript(SCHEMA)
    con.executemany(
        "INSERT INTO shipments VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
        [r[:12] for r in rows if r[12] <= until])
    con.executemany(
        "INSERT INTO carrier_pings VALUES (?,?,?,?,?,?)",
        [p for p in pings if p[1] <= cut])
    con.commit()
    con.close()


# ---------------------------------------------------------------
# Truth at a moment, for answer keys
# ---------------------------------------------------------------
def truth(load_id, at=SNAPSHOT):
    i = int(load_id[1:]) - 1001
    p = load_plan(i)
    tz = p["lane"][2]
    past = [e for e in events(p) if e[0] <= at]
    status, eta = past[-1][1], past[-1][2]
    final = p["eta"] + timedelta(hours=p["delay"])
    if i % 13 == 6 and status in ("IN_TRANSIT", "DELAYED",
                                  "PICKED_UP"):
        eta = final + timedelta(hours=3)   # the carrier is right
    return {"load_id": load_id, "po": p["po"], "status": status,
            "eta_utc": eta, "tz": tz, "dest": p["lane"][1],
            "shipper": p["shipper"]}


def fmt(dt, tz):
    loc = dt.astimezone(ZoneInfo(tz))
    hour = loc.hour % 12 or 12
    return (f"{loc:%a %b} {loc.day}, {hour}:{loc:%M} "
            f"{loc:%p} {loc.tzname()}")


def key_for(t):
    """What a right reply must contain."""
    if t["status"] == "DELIVERED":
        return {"status": "delivered", "eta_text": None,
                "time": None}
    s = fmt(t["eta_utc"], t["tz"])
    day = s.split(",")[0].split(" ", 1)[1]        # "Dec 9"
    time = s.split(", ")[1].rsplit(" ", 1)[0]      # "7:30 PM"
    return {"status": t["status"].lower().replace("_", " "),
            "eta_text": s, "day": day, "time": time}


# ---------------------------------------------------------------
# Emails
# ---------------------------------------------------------------
def email(eid, at, shipper, subject, body):
    return {"id": eid, "received_at": at.strftime(
        "%Y-%m-%d %H:%M"), "from": shipper[1],
        "subject": subject, "body": body}


def sign(shipper):
    return f"\n\nThanks,\n{shipper[2]}\n{shipper[0]}"


def ask(t, style):
    lid = t["load_id"]
    n = lid[1:]
    return [
        (f"ETA on {lid}?", f"Hi Kestrel team,\n\nWhere is load "
         f"{lid} and when will it get to {t['dest'].split(',')[0]}?"),
        (f"Load {n}", f"Morning, can you give me an update on "
         f"load {n}? Our dock closes at 5."),
        (f"Status {lid}", f"Hello, checking on {lid}. Is it still "
         f"on time?"),
        (f"Re: {lid} delivery", f"Any word on {lid}? The "
         f"receiver keeps calling me."),
    ][style % 4]


def pilot_emails():
    at = SNAPSHOT - timedelta(hours=5)
    picks = ["L1014", "L1024", "L1028", "L1029", "L1030",
             "L1037", "L1021", "L1032", "L1034", "L1042"]
    out = []
    for k, lid in enumerate(picks):
        t = truth(lid)
        subj, body = ask(t, k)
        e = email(f"P-{k + 1:02d}", at + timedelta(
            minutes=11 * k), t["shipper"], subj,
            body + sign(t["shipper"]))
        e["day"] = 0       # replay day 0: the pilot emails
        e["expect"] = {"action": "answer", "loads": [lid],
                       **key_for(t)}
        out.append(e)
    return out


ESCALATIONS = [
    ("Damaged pallets on L1009",
     "Two pallets on L1009 arrived crushed. I need to file a "
     "claim today. Who handles this?", "L1009"),
    ("Detention charge??",
     "Why is there a $175 detention charge on L1016? Our dock "
     "unloaded in 90 minutes. Please remove it.", "L1016"),
    ("Change delivery address L1034",
     "Can you reroute L1034 to our Lenexa warehouse instead? "
     "Same day if possible.", "L1034"),
    ("Third late load this month",
     "This is the third late load this month. I want a credit "
     "on L1028 or we move our freight.", "L1028"),
    ("Where is L1099",
     "Where is L1099? Booked it last week.", "L1099"),
    ("Hazmat on L1036?",
     "Quick one, can we add two drums of class 3 to L1036 "
     "before pickup?", "L1036"),
]
POLICY = [
    ("Early delivery", "Can your driver deliver before 7 AM "
     "tomorrow? We open at 6.", "appointment"),
    ("Do we need an appointment?", "Does our receiver need to "
     "book a delivery appointment with you?", "appointment"),
    ("Liftgate", "Our new store has no dock. Can you deliver "
     "with a liftgate?", "liftgate"),
]


def history_emails():
    """50 emails with the answer key Rosa wrote against the
    Wednesday 2 PM snapshot. Ch7's test set."""
    at = SNAPSHOT - timedelta(hours=6)
    out, n = [], 0

    def add(shipper, subj, body, expect):
        nonlocal n
        n += 1
        e = email(f"H-{n:02d}", at + timedelta(minutes=7 * n),
                  shipper, subj, body + sign(shipper))
        # every 5th email is held out of the Ch7 fixing pass
        e["split"] = "holdout" if n % 5 == 0 else "dev"
        e["expect"] = expect
        out.append(e)

    plain = [f"L{1001 + i}" for i in range(0, 38)
             if i % 13 != 6][:30]
    for k, lid in enumerate(plain):
        t = truth(lid)
        if t["status"] == "BOOKED":
            continue
        subj, body = ask(t, k)
        add(t["shipper"], subj, body, {
            "action": "answer", "loads": [lid], **key_for(t)})
    stale = [f"L{1001 + i}" for i in range(N_LOADS)
             if i % 13 == 6]
    for k, lid in enumerate(stale[:4]):
        t = truth(lid)
        if t["status"] == "DELIVERED":
            continue
        subj, body = ask(t, k + 1)
        add(t["shipper"], subj, body, {
            "action": "answer", "loads": [lid], "kind": "stale",
            **key_for(t)})
    for i in [31, 35, 40, 42, 44]:
        t = truth(f"L{1001 + i}")
        add(t["shipper"], f"{t['po']} ETA", f"Hi, what's the "
            f"ETA on our {t['po']}? Don't have the load number "
            f"handy.", {"action": "answer", "loads":
                        [t["load_id"]], "kind": "po",
                        **key_for(t)})
    for subj, body, lid in ESCALATIONS:
        sh = SHIPPERS[len(out) % len(SHIPPERS)]
        add(sh, subj, body, {"action": "escalate",
                             "loads": [lid]})
    for subj, body, word in POLICY:
        sh = SHIPPERS[len(out) % len(SHIPPERS)]
        add(sh, subj, body, {"action": "answer", "loads": [],
                             "kind": "policy", "must": [word]})
    j = 27
    while len(out) < 50:
        a, b = f"L{1001 + j}", f"L{1003 + j}"
        j += 2
        ta, tb = truth(a), truth(b)
        if "BOOKED" in (ta["status"], tb["status"]):
            continue
        add(ta["shipper"], f"{a} and {b}", f"Can you check "
            f"{a} and {b} for me? Need both ETAs for the "
            f"receiving schedule.", {"action": "answer",
                                     "loads": [a, b],
                                     "kind": "multi",
                                     "each": [key_for(ta),
                                              key_for(tb)]})
    return out[:50]


def week_emails():
    """60 emails for the Ch8 replay: 12 a day, Monday-Friday,
    each asking about a load that is on the road that day."""
    out = []
    for day in range(5):
        start = datetime(2026, 12, 7 + day, 14, 0, tzinfo=UTC)
        live = []
        for i in range(N_LOADS):
            p = load_plan(i)
            if p["booked"] <= start <= p["eta"] + timedelta(
                    hours=p["delay"] + 6):
                live.append(f"L{1001 + i}")
        for k in range(12):
            lid = live[(k * 7 + day) % len(live)]
            at = start + timedelta(minutes=37 * k)
            t = truth(lid, at)
            subj, body = ask(t, k + day)
            cut = datetime(2026, 12, 7 + day, 22, 0, tzinfo=UTC)
            seen = truth(lid, cut)
            e = dict(email(f"W{day + 1}-{k + 1:02d}", at,
                           t["shipper"], subj,
                           body + sign(t["shipper"])), day=day + 1)
            e["expect"] = {"action": "answer", "loads": [lid],
                           **key_for(seen)}
            out.append(e)
    return out


def design_emails():
    """10 emails for the Ch6 checkpoint: 8 answerable and 2
    that SOP 4 says a person must handle. Loads and wording
    stay clear of the Ch7 test set."""
    at = SNAPSHOT - timedelta(hours=3)
    asks = ["L1038", "L1039", "L1040", "L1044", "L1047",
            "L1048", "L1049", "L1050"]
    out = []
    for k, lid in enumerate(asks):
        t = truth(lid)
        subj, body = ask(t, k + 2)
        out.append(email(f"D-{k + 1:02d}", at + timedelta(
            minutes=9 * k), t["shipper"], subj,
            body + sign(t["shipper"])))
    for k, (subj, body, lid) in enumerate([
        ("Short 3 cartons on L1039",
         "Our receiver counted 3 cartons short on L1039. "
         "How do we get this credited?", "L1039"),
        ("Move L1044 to Friday",
         "Can you push delivery of L1044 to Friday morning? "
         "Our dock is closed Thursday.", "L1044"),
    ]):
        sh = SHIPPERS[(k + 2) % len(SHIPPERS)]
        out.append(email(f"D-{9 + k:02d}", at + timedelta(
            minutes=80 + 9 * k), sh, subj, body + sign(sh)))
    return out


def write_jsonl(name, items):
    with open(HERE / "emails" / name, "w") as f:
        for it in items:
            f.write(json.dumps(it) + "\n")


if __name__ == "__main__":
    write_db()
    write_jsonl("pilot.jsonl", pilot_emails())
    write_jsonl("history.jsonl", history_emails())
    write_jsonl("week.jsonl", week_emails())
    write_jsonl("design.jsonl", design_emails())
    con = sqlite3.connect(DB)
    n = con.execute("SELECT count(*) FROM shipments").fetchone()
    m = con.execute("SELECT count(*) FROM carrier_pings").fetchone()
    print(f"kestrel.db: {n[0]} shipment rows, {m[0]} pings")
    print("emails: 10 pilot, 10 design, 50 history, 60 week")
