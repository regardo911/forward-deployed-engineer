# chapter 7 state: lookup_load takes a load ID or a PO
"""Kestrel's MCP server: the agent's only door into the TMS."""
import json
import sqlite3
from datetime import datetime, timezone
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from clean import norm_id, local
from config import DB, OUT

mcp = MCPServer("kestrel")


def one(sql, *args):
    con = sqlite3.connect(DB)
    row = con.execute(sql, args).fetchone()
    con.close()
    return row


@mcp.tool()
def lookup_load(reference: str) -> str:
    """Latest status and ETA for one load. Takes a load ID
    (L1024, 1024, l-1024) or the shipper's PO (PO-41347)."""
    ref = reference.strip().upper()
    if ref.startswith("PO"):
        hit = one("SELECT load_id FROM loads"
                  " WHERE po_number = ?", ref)
        lid = hit[0] if hit else None
    else:
        lid = norm_id(ref)
    if lid is None:
        raise ToolError(f"No load matches {reference!r}")
    row = one("SELECT load_id, status, dest, tz, eta_utc,"
              " eta_source, updated_utc FROM loads"
              " WHERE load_id = ?", lid)
    if row is None:
        raise ToolError(f"No load {lid} in the TMS")
    lid, status, dest, tz, eta, source, updated = row
    return (f"load={lid} status={status} dest={dest}\n"
            f"eta={local(eta, tz)} (from {source})\n"
            f"tms_updated={local(updated, tz)}")


@mcp.tool()
def check_carrier_status(load_id: str) -> str:
    """Latest GPS ping from the truck for one load."""
    lid = norm_id(load_id)
    row = one("SELECT pinged_at, miles_out, eta_utc, tz,"
              " note FROM carrier_pings WHERE load_id = ?"
              " ORDER BY pinged_at DESC LIMIT 1", lid)
    if row is None:
        return f"No carrier ping for {lid} yet"
    pinged, miles, eta, tz, note = row
    return (f"load={lid} pinged={local(pinged, tz)}\n"
            f"miles_out={miles} carrier_eta={local(eta, tz)}\n"
            f"note={note}")


@mcp.tool()
def escalate_to_dispatcher(load_id: str, reason: str) -> str:
    """Hand this email to a human dispatcher. Use it for
    anything SOP 4 lists, or when you cannot answer."""
    OUT.mkdir(exist_ok=True)
    now = datetime.now(timezone.utc).isoformat(
        timespec="seconds")
    with open(OUT / "escalations.jsonl", "a") as f:
        f.write(json.dumps({"load_id": load_id,
                            "reason": reason, "at": now}) + "\n")
    return f"Escalated {load_id} to dispatch: {reason}"


if __name__ == "__main__":
    mcp.run(transport="stdio")
