"""Feeds broken JSON to the retry logic on purpose. Needs no API key."""

from content_calendar import CalendarError, request_items

GOOD = (
    '[{"day": "Monday", "type": "tweet", "topic": "focus", '
    '"text": "One task. One timer.", "hashtags": ["#Study"]}]'
)


def fake_model(replies):
    queue = iter(replies)
    return lambda prompt: next(queue)


print("Test 1: broken JSON, then a missing key, then a good reply")
items = request_items(
    fake_model(['[{"day": "Monday", ', '[{"day": "Monday"}]', GOOD]), "demo", ["Monday"]
)
print(f"Recovered with {len(items)} item.\n")

print("Test 2: broken every time")
try:
    request_items(fake_model(["oops"] * 3), "demo", ["Monday"])
except CalendarError as error:
    print(f"Handled without crashing: {error}")
