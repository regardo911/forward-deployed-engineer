# chapter 3 state, unchanged to the end of the book
from pathlib import Path

MODEL = "claude-sonnet-5-5"   # the one place the model is set

HERE = Path(__file__).parent
DB = HERE / "data" / "kestrel.db"
EMAILS = HERE / "data" / "emails"
SOPS = HERE / "data" / "sops"
OUT = HERE / "out"
