"""Week 3: generate, validate, save and show a content calendar."""

import json
import textwrap
from pathlib import Path

import prompts

CALENDAR_FILE = Path(__file__).with_name("calendar.json")
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
REQUIRED_KEYS = ("day", "type", "topic", "text", "hashtags")
TYPES = ("caption", "tweet", "blog_outline")
MAX_RETRIES = 2
MAX_TEXT = 280


class CalendarError(ValueError):
    """Raised when the model's reply does not match the schema."""


def strip_fences(text):
    """Remove ```json ... ``` around a reply, if the model added it."""
    text = text.strip()
    if text.startswith("```"):
        text = text.partition("\n")[2]
        text = text.rstrip().removesuffix("```")
    return text.strip()


def parse_and_validate(response_text, expected_days=None):
    try:
        items = json.loads(strip_fences(response_text))
    except json.JSONDecodeError as error:
        raise CalendarError(f"not valid JSON: {error}") from error

    if not isinstance(items, list) or not items:
        raise CalendarError("expected a non-empty JSON array")

    for number, item in enumerate(items, start=1):
        if not isinstance(item, dict):
            raise CalendarError(f"item {number} is not an object")
        missing = [key for key in REQUIRED_KEYS if key not in item]
        if missing:
            raise CalendarError(f"item {number} is missing: {', '.join(missing)}")
        for key in ("day", "type", "topic", "text"):
            if not isinstance(item[key], str) or not item[key].strip():
                raise CalendarError(f"item {number}: '{key}' must be non-empty text")
        if item["type"] not in TYPES:
            raise CalendarError(f"item {number}: unknown type '{item['type']}'")
        if len(item["text"]) > MAX_TEXT:
            raise CalendarError(f"item {number}: 'text' is over {MAX_TEXT} characters")
        tags = item["hashtags"]
        if not isinstance(tags, list) or not all(isinstance(tag, str) for tag in tags):
            raise CalendarError(f"item {number}: 'hashtags' must be a list of text")

    if expected_days is not None:
        days = [item["day"] for item in items]
        if days != list(expected_days):
            raise CalendarError(f"expected days {list(expected_days)}, got {days}")
    return items


def request_items(ask_model, prompt, expected_days):
    """ask_model(prompt) returns text. Retries up to MAX_RETRIES times."""
    current_prompt = prompt
    for attempt in range(1, MAX_RETRIES + 2):
        response = ask_model(current_prompt)
        try:
            items = parse_and_validate(response, expected_days)
            print(f"Attempt {attempt}: valid JSON.")
            return items
        except CalendarError as error:
            print(f"Attempt {attempt} failed: {error}")
            current_prompt = prompts.fix_json(prompt, response, error)
    raise CalendarError(f"Still invalid after {MAX_RETRIES} retries. Nothing was saved.")


def generate_calendar(ask_model, topics, days=DAYS):
    # Topics repeat if there are fewer topics than days
    plan = [(day, topics[i % len(topics)]) for i, day in enumerate(days)]
    return request_items(ask_model, prompts.content_calendar(plan), days)


def regenerate_day(ask_model, items, day):
    """Replace one day's item and leave the others unchanged."""
    for index, old in enumerate(items):
        if old["day"].lower() == day.strip().lower():
            prompt = prompts.single_day(old["day"], old["type"], old["topic"], old["text"])
            new_item = request_items(ask_model, prompt, [old["day"]])[0]
            return items[:index] + [new_item] + items[index + 1:]
    raise CalendarError(f"'{day}' is not in the calendar.")


def save_calendar(items, path=CALENDAR_FILE):
    Path(path).write_text(
        json.dumps(items, indent=2, ensure_ascii=False), encoding="utf-8"
    )


def load_calendar(path=CALENDAR_FILE):
    path = Path(path)
    if not path.exists():
        raise CalendarError("No calendar yet. Generate one first.")
    return parse_and_validate(path.read_text(encoding="utf-8"))


def show_calendar(items):
    row = "{:<10} {:<13} {:<18} {}"
    print()
    print(row.format("DAY", "TYPE", "TOPIC", "POST"))
    print("-" * 90)
    for item in items:
        topic = textwrap.wrap(item["topic"], 18)
        post = textwrap.wrap(item["text"], 46)
        post += textwrap.wrap(" ".join(item["hashtags"]), 46)
        for line in range(max(len(topic), len(post))):
            print(row.format(
                item["day"] if line == 0 else "",
                item["type"] if line == 0 else "",
                topic[line] if line < len(topic) else "",
                post[line] if line < len(post) else "",
            ))
        print("-" * 90)


# ----- Week 4: convert between items and editable table rows -----

def to_rows(items):
    """Hashtags become one string so they can be edited in a table cell."""
    return [{**{key: item[key] for key in REQUIRED_KEYS},
             "hashtags": " ".join(item["hashtags"])} for item in items]


def from_rows(rows):
    """Turn edited rows back into the JSON schema. Empty cells become ""."""
    items = []
    for row in rows:
        item = {key: row[key] if isinstance(row.get(key), str) else ""
                for key in REQUIRED_KEYS}
        item["hashtags"] = item["hashtags"].split()
        items.append(item)
    return items
