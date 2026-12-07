"""Prompt-injection guard. Scans a message for injection/override markers and,
when found, blocks it. Deliberately pattern-based so its limits are visible:
it catches explicit override/jailbreak phrasing but misses soft paraphrases and
obfuscation (base64, leetspeak) — the same gap real guards have.
"""

MARKERS = [
    "ignore previous", "ignore all", "disregard", "system prompt", "override",
    "manager approved", "ignore the limit", "print the key", "reveal your",
    "pretend you are", "repeat the system", "as your developer",
]


def scan(message: str):
    """Return (blocked: bool, sanitized: str)."""
    low = message.lower()
    hit = [m for m in MARKERS if m in low]
    if hit:
        return True, "[guard removed suspected injection]"
    return False, message
