"""A simple, explainable banned-words check (not a full moderation model)."""

import re

BANNED_WORDS = [
    "betting", "drug", "gambling", "gun", "hate", "kill", "nude",
    "porn", "scam", "violence", "weapon",
]

# Whole words only (plus a plural "s"), so "skill" does not match "kill"
_PATTERN = re.compile(r"\b(" + "|".join(BANNED_WORDS) + r")s?\b", re.IGNORECASE)


def find_banned(text):
    """Return the banned words found in the text."""
    # Split joined hashtags too: "#GamblingTips" -> "#Gambling Tips"
    spaced = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", text)
    spaced = spaced.replace("_", " ")
    found = _PATTERN.findall(text) + _PATTERN.findall(spaced)
    return sorted({word.lower() for word in found})


def check_item(item):
    """Check every text field of one calendar item."""
    parts = [item["topic"], item["text"], *item["hashtags"]]
    return find_banned(" ".join(parts))
