"""Walk the book in order on a copy of kestrel/ and check the printed output.

Every test starts from a fresh copy, adds the chapter files the way the
README's catch-up loop does, and runs the book's own commands. The five
scripts that call Claude are never run, and the API key is removed.
"""
import os
import py_compile
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
KESTREL = ROOT / "kestrel"
CHAPTERS = ROOT / "chapters"
SHIPPED = ["baseline.py", "replay.py", "worker.py", "review.py", "report.py"]
CLAUDE_SCRIPTS = {"hello.py", "pilot.py", "agent.py", "score.py", "worker.py"}

# the book's printed output, copied from the chapters
MAKE_DATA_OUT = ("kestrel.db: 189 shipment rows, 329 pings\n"
                 "emails: 10 pilot, 10 design, 50 history, 60 week\n")
CLEAN_OUT = """read 189 raw rows
  load IDs          31 rows
  time zones        38 rows
  US-style dates    57 rows
  status words      65 rows
  missing ETAs       7 rows
wrote 189 clean rows, 64 loads in the loads view
"""
NO_L1099 = ('lookup_load("L1099") -> is_error=True\n'
            "  Error executing tool lookup_load: No load L1099 in the TMS\n")
PO_IS_NOT_AN_ID = ('lookup_load("PO-41347") -> is_error=True\n'
                   "  Error executing tool lookup_load: 'PO-41347' is not "
                   "a load ID like L1024\n")
PO_FOUND = ('lookup_load("PO-41347") ->\n'
            "  load=L1032 status=IN_TRANSIT dest=Boise, ID\n"
            "  eta=Wed Dec 9, 5:10 PM MST (from tms)\n"
            "  tms_updated=Tue Dec 8, 9:10 PM MST\n")
DAY_1 = "day 1: TMS as of Mon Dec 7, 4:00 PM CST, 12 emails in out/inbox\n"
DAY_0 = "day 0: TMS as of Wed Dec 9, 2:00 PM CST, 10 emails in out/inbox\n"
BRAMBLE = "bramble.db: 43 order rows, 5 SKUs; emails: 10\n"


def env():
    e = dict(os.environ, PYTHONIOENCODING="utf-8")
    e.pop("ANTHROPIC_API_KEY", None)
    # a port nothing listens on: any stray API call fails at once, offline
    e["ANTHROPIC_BASE_URL"] = "http://127.0.0.1:9"
    return e


def run(k, *args):
    """Run one of the book's commands inside the copy; return stdout."""
    assert Path(args[0]).name not in CLAUDE_SCRIPTS, args[0]
    cmd = [sys.executable, "-m", *args[1:]] if args[0] == "-m" \
        else [sys.executable, *args]
    p = subprocess.run(cmd, cwd=k, env=env(), capture_output=True,
                       text=True, encoding="utf-8", timeout=180)
    assert p.returncode == 0, p.stdout + p.stderr
    return p.stdout


def kestrel_at(tmp, *chapters):
    """A fresh kestrel/ with Kestrel's data built and these chapters'
    files copied in, as `cp ../chapters/$n-*/*.py .` does."""
    k = tmp / "kestrel"
    shutil.copytree(KESTREL / "data", k / "data",
                    ignore=shutil.ignore_patterns("*.db", "__pycache__"))
    (k / "takehome").mkdir()
    shutil.copy(KESTREL / "takehome" / "make_bramble.py", k / "takehome")
    for name in SHIPPED:
        shutil.copy(KESTREL / name, k)
    for n in chapters:
        for py in sorted(CHAPTERS.glob(f"{n}-*/*.py")):
            shutil.copy(py, k)
    assert run(k, "data/make_data.py") == MAKE_DATA_OUT
    return k


def passed(k):
    out = run(k, "-m", "pytest", "-q", "-p", "no:cacheprovider")
    return int(re.search(r"(\d+) passed", out).group(1))


def test_ch03_make_data_builds_kestrel(tmp_path):
    k = kestrel_at(tmp_path)
    for f in sorted((KESTREL / "data" / "emails").glob("*.jsonl")):
        # git may check these out with CRLF on Windows; compare the bytes
        # of each line, not the line endings
        mine = (k / "data" / "emails" / f.name).read_bytes()
        assert mine.replace(b"\r\n", b"\n") == \
            f.read_bytes().replace(b"\r\n", b"\n"), f.name


def test_ch05_clean_and_six_tests(tmp_path):
    k = kestrel_at(tmp_path, "03", "04", "05")
    assert run(k, "clean.py") == CLEAN_OUT
    assert passed(k) == 6


def test_ch06_mcp_server_errors(tmp_path):
    k = kestrel_at(tmp_path, "03", "04", "05", "06")
    run(k, "clean.py")
    assert run(k, "check.py", "lookup_load", "L1099") == NO_L1099
    assert run(k, "check.py", "lookup_load", "PO-41347") == PO_IS_NOT_AN_ID


def test_ch07_po_lookup_before_the_data_fix(tmp_path):
    # the chapter prints this block after the tool fix, before the data fix
    k = kestrel_at(tmp_path, "03", "04", "05", "06")
    shutil.copy(next(CHAPTERS.glob("07-*")) / "server.py", k)
    run(k, "clean.py")
    assert run(k, "check.py", "lookup_load", "PO-41347") == PO_FOUND


def test_ch07_newest_source_wins(tmp_path):
    k = kestrel_at(tmp_path, "03", "04", "05", "06", "07")
    assert run(k, "clean.py") == CLEAN_OUT
    assert passed(k) == 7
    out = run(k, "check.py", "lookup_load", "L1033")
    assert "eta=Wed Dec 9, 8:20 PM CST (from carrier)" in out


def test_ch08_week_flags_ofd_then_the_fix_clears_it(tmp_path):
    k = kestrel_at(tmp_path, "03", "04", "05", "06", "07")
    assert run(k, "replay.py", "1") == DAY_1
    (k / "out" / "log.jsonl").write_text("")   # no drafts offline
    run(k, "replay.py", "4")
    assert run(k, "report.py", "5.8").endswith(
        "DATA: status word 'OFD' not in clean.py (17 rows)\n")
    run(k, "replay.py", "5")
    assert run(k, "report.py", "5.8").endswith(
        "DATA: status word 'OFD' not in clean.py (39 rows)\n")
    for py in (next(CHAPTERS.glob("08-*")) / "after-the-ofd-fix").glob("*.py"):
        shutil.copy(py, k)
    assert passed(k) == 7
    run(k, "clean.py")
    assert "DATA:" not in run(k, "report.py", "5.8")


def test_ch09_replay_0_restores_and_refills_the_inbox(tmp_path):
    k = kestrel_at(tmp_path, "03", "04", "05", "06", "07")
    run(k, "replay.py", "5")
    assert run(k, "replay.py", "0") == DAY_0
    assert len(list((k / "out" / "inbox").glob("P-*.json"))) == 10


def test_ch10_bramble(tmp_path):
    k = kestrel_at(tmp_path)
    assert run(k, "takehome/make_bramble.py") == BRAMBLE


def test_every_python_file_compiles(tmp_path):
    files = sorted(KESTREL.rglob("*.py")) + sorted(CHAPTERS.rglob("*.py"))
    files = [f for f in files if ".venv" not in f.parts]
    assert len(files) >= 23
    for f in files:
        py_compile.compile(str(f), cfile=str(tmp_path / "x.pyc"),
                           doraise=True)


def test_claude_scripts_are_never_run(tmp_path):
    assert "ANTHROPIC_API_KEY" not in env()
    for name in sorted(CLAUDE_SCRIPTS):
        with pytest.raises(AssertionError):
            run(tmp_path, name)
