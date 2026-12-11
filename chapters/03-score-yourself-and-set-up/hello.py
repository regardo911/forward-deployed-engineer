# chapter 3 state
import json
from anthropic import Anthropic
from config import MODEL, EMAILS

client = Anthropic()  # reads ANTHROPIC_API_KEY

lines = (EMAILS / "pilot.jsonl").read_text().splitlines()
email = json.loads(lines[0])

msg = client.messages.create(
    model=MODEL,
    max_tokens=2000,
    system="You are a freight dispatcher. Draft a short "
           "reply to this customer email.",
    messages=[{"role": "user", "content":
               f"Subject: {email['subject']}\n\n"
               f"{email['body']}"}],
)
print("EMAIL FROM:", email["from"])
print("SUBJECT:", email["subject"])
print("-" * 40)
print("".join(b.text for b in msg.content if b.type == "text"))
