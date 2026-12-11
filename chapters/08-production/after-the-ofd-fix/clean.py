# chapter 8, after the OFD fix the chapter describes in words: STATUS maps OFD
"""Clean Kestrel's TMS export into tables the agent trusts."""
import re
import sqlite3
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from config import DB

UTC = timezone.utc
TZ = {"CST": "America/Chicago", "CDT": "America/Chicago",
      "MST": "America/Denver", "MDT": "America/Denver",
      "PST": "America/Los_Angeles",
      "PDT": "America/Los_Angeles",
      "EST": "America/New_York", "EDT": "America/New_York"}
STATUS = {"BOOKED": "BOOKED", "PICKEDUP": "PICKED_UP",
          "INTRANSIT": "IN_TRANSIT", "DELAYED": "DELAYED",
          "DLY": "DELAYED", "DELIVERED": "DELIVERED",
          "DLVD": "DELIVERED", "OFD": "OUT_FOR_DELIVERY"}
FORMATS = ["%Y-%m-%d %H:%M", "%m/%d/%Y %I:%M %p"]


def norm_id(raw):
    """'l-1024', ' L1024 ', '1024' -> 'L1024'; else None."""
    s = re.sub(r"[\s#-]", "", raw or "").upper()
    m = re.fullmatch(r"L?(\d{4})", s)
    return f"L{m.group(1)}" if m else None


def iana(tz):
    """'CST' -> 'America/Chicago'. IANA names pass through."""
    return TZ.get(tz.strip().upper(), tz.strip())


def parse_time(text, tz="UTC"):
    """Either date format, in zone tz -> UTC datetime."""
    if not text:
        return None
    for fmt in FORMATS:
        try:
            dt = datetime.strptime(text.strip(), fmt)
        except ValueError:
            continue
        zone = UTC if tz == "UTC" else ZoneInfo(iana(tz))
        return dt.replace(tzinfo=zone).astimezone(UTC)
    raise ValueError(f"unknown time format: {text!r}")


def norm_status(raw):
    key = re.sub(r"[\s_-]", "", raw or "").upper()
    return STATUS.get(key, "UNKNOWN")


def iso(dt):
    return dt.strftime("%Y-%m-%d %H:%M") if dt else None


CLEAN = """
DROP VIEW IF EXISTS loads;
DROP TABLE IF EXISTS updates;
CREATE TABLE updates(
  load_id TEXT, po_number TEXT, shipper TEXT,
  shipper_email TEXT, origin TEXT, dest TEXT, tz TEXT,
  pickup_utc TEXT, eta_utc TEXT, status TEXT,
  raw_status TEXT, carrier TEXT, updated_utc TEXT);
CREATE INDEX idx_updates_load
  ON updates(load_id, updated_utc);
CREATE VIEW loads AS
WITH tms AS (
  SELECT *, ROW_NUMBER() OVER (
    PARTITION BY load_id ORDER BY updated_utc DESC) AS rn
  FROM updates),
ping AS (
  SELECT *, ROW_NUMBER() OVER (
    PARTITION BY load_id ORDER BY pinged_at DESC) AS rn
  FROM carrier_pings)
SELECT t.load_id, t.po_number, t.shipper, t.dest, t.tz,
       t.status, t.raw_status, t.updated_utc,
       CASE WHEN p.pinged_at > t.updated_utc
                 OR t.eta_utc IS NULL THEN p.eta_utc
            ELSE t.eta_utc END AS eta_utc,
       CASE WHEN p.pinged_at > t.updated_utc
                 OR t.eta_utc IS NULL THEN 'carrier'
            ELSE 'tms' END AS eta_source,
       p.pinged_at, p.miles_out
FROM tms t LEFT JOIN ping p
  ON p.load_id = t.load_id AND p.rn = 1
WHERE t.rn = 1;
"""


def rebuild(con):
    raw = con.execute("SELECT * FROM shipments").fetchall()
    fixed = {"load IDs": 0, "time zones": 0,
             "US-style dates": 0, "status words": 0,
             "missing ETAs": 0}
    rows = []
    for (lid, po, shipper, email, origin, dest, pickup,
         eta, tz, status, carrier, updated) in raw:
        clean_id = norm_id(lid)
        fixed["load IDs"] += clean_id != lid
        fixed["time zones"] += iana(tz) != tz
        fixed["US-style dates"] += "/" in (updated + pickup
                                           + (eta or ""))
        fixed["status words"] += norm_status(status) != status
        fixed["missing ETAs"] += eta is None
        rows.append((
            clean_id, po, shipper, email, origin, dest,
            iana(tz), iso(parse_time(pickup, tz)),
            iso(parse_time(eta, tz)), norm_status(status),
            status, carrier, iso(parse_time(updated))))
    con.executescript(CLEAN)
    con.executemany(
        "INSERT INTO updates VALUES "
        "(?,?,?,?,?,?,?,?,?,?,?,?,?)", rows)
    con.commit()
    return len(raw), fixed


def local(utc_text, tz):
    """UTC text -> local text, like 'Thu Dec 10, 5:50 AM MST'."""
    if not utc_text:
        return "none on file"
    dt = parse_time(utc_text).astimezone(ZoneInfo(tz))
    hour = dt.hour % 12 or 12
    return (f"{dt:%a %b} {dt.day}, {hour}:{dt:%M} "
            f"{dt:%p} {dt.tzname()}")


if __name__ == "__main__":
    con = sqlite3.connect(DB)
    n, fixed = rebuild(con)
    print(f"read {n} raw rows")
    for kind, count in fixed.items():
        print(f"  {kind:<16}{count:>4} rows")
    loads = con.execute("SELECT count(*) FROM loads")
    print(f"wrote {n} clean rows, "
          f"{loads.fetchone()[0]} loads in the loads view")
