# chapter 8, after the OFD fix: test 6 maps OFD; ARVD is made up and in none of Kestrel's data
import sqlite3
from datetime import datetime, timezone
from clean import (norm_id, iana, parse_time, norm_status,
                   rebuild)

UTC = timezone.utc
RAW = ("CREATE TABLE shipments(load_id, po_number, shipper,"
       " shipper_email, origin, dest, pickup_at, eta, tz,"
       " status, carrier, updated_at);"
       "CREATE TABLE carrier_pings(load_id, pinged_at,"
       " miles_out, eta_utc, tz, note);")


def db(rows, pings=()):
    con = sqlite3.connect(":memory:")
    con.executescript(RAW)
    con.executemany("INSERT INTO shipments VALUES "
                    "(?,?,?,?,?,?,?,?,?,?,?,?)", rows)
    con.executemany("INSERT INTO carrier_pings VALUES "
                    "(?,?,?,?,?,?)", pings)
    rebuild(con)
    return con


def row(lid, status, eta, updated, tz="America/Chicago"):
    return (lid, "PO-1", "Acme", "a@x", "A", "B",
            "2026-12-09 08:00", eta, tz, status, "K", updated)


def latest(con, lid):
    return con.execute("SELECT status, eta_utc, eta_source "
                       "FROM loads WHERE load_id = ?",
                       (lid,)).fetchone()


# 1. duplicate rows: the newest update wins, even when the
#    newest one was written in US date format
def test_duplicates_newest_wins():
    con = db([
        row("L1037", "booked", "2026-12-09 20:00",
            "2026-12-08 12:00"),
        row("L1037", "in transit", "2026-12-09 20:00",
            "12/09/2026 10:00 AM"),
        row("L1037", "dly", "2026-12-09 23:00",
            "12/09/2026 12:00 PM"),
    ])
    assert latest(con, "L1037")[0] == "DELAYED"


# 2. load IDs typed every which way
def test_load_id_formats():
    for raw in ["l-1024", " L1024 ", "1024", "L-1024", "#1024"]:
        assert norm_id(raw) == "L1024"
    assert norm_id("PO-41347") is None


# 3. no ETA on the newest row: fall back to the carrier
def test_missing_eta_uses_carrier_ping():
    con = db([row("L1029", "DELAYED", None,
                  "2026-12-09 02:40")],
             [("L1029", "2026-12-09 19:40", 41,
               "2026-12-10 07:40", "America/Chicago", "")])
    status, eta, source = latest(con, "L1029")
    assert (eta, source) == ("2026-12-10 07:40", "carrier")


# 4. time zone abbreviations ZoneInfo cannot read
def test_tz_abbreviations():
    assert iana("CST") == "America/Chicago"
    assert iana("America/Phoenix") == "America/Phoenix"
    got = parse_time("2026-12-09 20:00", "CST")
    assert got == datetime(2026, 12, 10, 2, 0, tzinfo=UTC)


# 5. two date formats for the same moment
def test_two_date_formats():
    a = parse_time("12/09/2026 08:00 PM", "America/Denver")
    b = parse_time("2026-12-09 20:00", "America/Denver")
    assert a == b


# 6. status words: variants map, strangers are flagged
def test_status_variants():
    assert norm_status("dly") == "DELAYED"
    assert norm_status("DLVD") == "DELIVERED"
    assert norm_status("in transit") == "IN_TRANSIT"
    assert norm_status("Picked up") == "PICKED_UP"
    assert norm_status("OFD") == "OUT_FOR_DELIVERY"
    assert norm_status("ARVD") == "UNKNOWN"


# 7. (Ch7) the carrier pinged after the TMS row: trust it
def test_newer_carrier_ping_wins():
    con = db([row("L1033", "IN_TRANSIT", "2026-12-09 17:20",
                  "2026-12-09 05:20")],
             [("L1033", "2026-12-09 19:20", 208,
               "2026-12-10 02:20", "America/Chicago", "")])
    status, eta, source = latest(con, "L1033")
    assert (eta, source) == ("2026-12-10 02:20", "carrier")
