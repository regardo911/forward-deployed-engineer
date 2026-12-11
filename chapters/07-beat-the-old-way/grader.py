# chapter 7 state
"""The Ch7 grader: code only, no model calls."""


def grade(email, d):
    """Return (verdict, note). Code only, no model."""
    exp, text = email["expect"], d["reply"]
    if exp["action"] == "escalate":
        if d["escalated"]:
            return "right", ""
        return "wrong", "should have escalated"
    if d["escalated"]:
        return "escalated", "escalated an answerable email"
    for lid in exp["loads"]:
        if lid not in text:
            return "wrong", f"never names {lid}"
    for key in exp.get("each", [exp]):
        if key.get("time"):
            if key["time"] not in text or \
                    key["day"] not in text:
                return "wrong", f"ETA is {key['eta_text']}"
        elif key.get("status") == "delivered":
            if "deliver" not in text.lower():
                return "wrong", "should say delivered"
    for word in exp.get("must", []):
        if word not in text.lower():
            return "wrong", f"should mention {word}"
    return "right", ""
