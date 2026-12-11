"""Take-home customer for Ch10: Bramble Dental Supply.

A made-up dental-supply distributor. Its support inbox gets
"where's my order" and "is it back in stock" emails from
dental offices. Fixed rules, no randomness.

    python takehome/make_bramble.py
"""
import json
import sqlite3
from pathlib import Path

HERE = Path(__file__).parent
OFFICES = [("Maple Street Dental", "frontdesk@maplest.example"),
           ("Riverside Family Dentistry", "ops@riverside.example"),
           ("Northgate Orthodontics", "kim@northgate.example")]
SKUS = [("GLV-M", "Nitrile gloves, medium", 140, None),
        ("GLV-L", "Nitrile gloves, large", 0, "2026-12-14"),
        ("BIB-2", "Patient bibs, 2-ply", 60, None),
        ("ALG-1", "Alginate impression material", 0, "2026-12-18"),
        ("SUC-T", "Suction tips", 300, None)]
STATUS_RAW = {"SHIPPED": ["shipped", "SHPD", "Shipped"],
              "BACKORDERED": ["B/O", "backordered"],
              "PROCESSING": ["processing", "PROC"],
              "DELIVERED": ["delivered", "DLVD"]}


def rows():
    out = []
    for i in range(24):
        ref = 20401 + i
        office = OFFICES[i % 3]
        sku = SKUS[i % 5]
        final = (["SHIPPED", "DELIVERED", "PROCESSING"][i % 3]
                 if sku[2] else "BACKORDERED")
        steps = ["PROCESSING"] + ([final] if final != "PROCESSING"
                                  else [])
        for k, st in enumerate(steps):
            day = 1 + (i % 6) + 2 * k
            raw_ref = [f"BR-{ref}", f"br{ref}", f"{ref}"][(i + k) % 3]
            ship = None
            if st in ("SHIPPED", "DELIVERED"):
                ship = (f"12/0{day}/2026" if i % 2
                        else f"2026-12-0{day}")
            tracking = (None if (st == "SHIPPED" and i % 4 == 1)
                        else (f"1Z{ref}X" if ship else None))
            out.append((raw_ref, office[0], office[1], sku[0],
                        10 + i, STATUS_RAW[st][(i + k) %
                                               len(STATUS_RAW[st])],
                        ship, "UPS" if ship else None, tracking,
                        f"2026-12-0{day} 1{k}:00"))
    return out


def main():
    con = sqlite3.connect(HERE / "bramble.db")
    con.executescript("""
    DROP TABLE IF EXISTS orders; DROP TABLE IF EXISTS stock;
    CREATE TABLE orders(order_ref, office, office_email, sku,
      qty, status, ship_date, carrier, tracking, updated_at);
    CREATE TABLE stock(sku, name, on_hand, restock_date);""")
    con.executemany("INSERT INTO orders VALUES "
                    "(?,?,?,?,?,?,?,?,?,?)", rows())
    con.executemany("INSERT INTO stock VALUES (?,?,?,?)", SKUS)
    con.commit()
    emails = []
    asks = [(20401, "Where is order BR-20401?"),
            (20402, "Has 20402 shipped yet?"),
            (20404, "Tracking for br20404 please"),
            (20405, "Order 20405 status?"),
            (20407, "Did BR-20407 go out?"),
            (20410, "Any update on order 20410?"),
            (20413, "Where's BR-20413?")]
    for n, (ref, subj) in enumerate(asks):
        office = OFFICES[(ref - 20401) % 3]
        emails.append({"id": f"B-{n + 1:02d}", "from": office[1],
                       "subject": subj, "body": subj +
                       f"\n\nThanks,\n{office[0]}"})
    for n, (sku, subj) in enumerate(
            [("GLV-L", "When are large gloves back in stock?"),
             ("ALG-1", "Is alginate (ALG-1) available yet?")]):
        emails.append({"id": f"B-{8 + n:02d}",
                       "from": OFFICES[n][1], "subject": subj,
                       "body": subj + "\n\nThanks"})
    emails.append({"id": "B-10", "from": OFFICES[2][1],
                   "subject": "Return BR-20409",
                   "body": "We received the wrong suction tips on "
                   "BR-20409 and need a refund.\n\nThanks"})
    with open(HERE / "emails.jsonl", "w") as f:
        for e in emails:
            f.write(json.dumps(e) + "\n")
    (HERE / "SOP.md").write_text(
        "# Bramble support SOP\n\n"
        "1. Reply with the order number (BR-#####), its status,\n"
        "   and the ship date and tracking number if shipped.\n"
        "2. For out-of-stock items, give the restock date.\n"
        "3. Returns, refunds and wrong items go to a person.\n"
        "   Never promise a refund.\n")
    print(f"bramble.db: {len(rows())} order rows, "
          f"{len(SKUS)} SKUs; emails: {len(emails)}")


if __name__ == "__main__":
    main()
