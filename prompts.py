"""All prompts for ContentForge. Each template is a plain function that returns a string."""

SYSTEM_PROMPT = (
    "You are ContentForge, a social media assistant that writes concise, "
    "platform-appropriate content. Rules: stay on the given topic, use plain "
    "English, do not invent facts or statistics, and reply with the content only "
    "(no introductions or explanations)."
)

# Few-shot examples: they show the model the exact length and style we want.
TWEET_EXAMPLES = """Topic: morning walks
Tweet: 20 minutes outside before your first screen. That's the whole habit.

What does your morning start with? #Wellness

Topic: learning to cook
Tweet: Your first dal will be average. Your tenth will be yours.

Which dish are you still practising? #Cooking
"""


def caption(topic, tone):
    return (
        f"Write one Instagram caption about: {topic}\n"
        f"Tone: {tone}\n"
        "Length: 1 to 3 short sentences. Do not add hashtags."
    )


def tweet(topic, use_examples=True):
    if not use_examples:
        return f"Write one tweet about: {topic}"
    return (
        "Write one tweet, under 280 characters, in exactly the same style and "
        "layout as these examples.\n\n"
        f"{TWEET_EXAMPLES}\n"
        f"Topic: {topic}\n"
        "Tweet:"
    )


def blog_outline(topic):
    return (
        f"Create a blog outline about: {topic}\n"
        "Give a title and 4 to 6 sections. Use exactly this format, with no markdown:\n\n"
        "Title: <blog title>\n"
        "1. <section heading> - <one-line description>\n"
        "2. <section heading> - <one-line description>"
    )


def hashtag_suggestions(topic):
    return (
        f"Suggest 5 to 8 relevant hashtags for: {topic}\n"
        "Reply with the hashtags only, on one line, separated by spaces."
    )


# ----- Week 3: structured JSON output -----

JSON_SYSTEM_PROMPT = (
    "You are ContentForge, a social media planner. Stay on the given topics, use "
    "plain English and do not invent facts or statistics. Respond with only valid "
    "JSON: no markdown, no code fences, no explanations."
)

EXAMPLE_ITEM = (
    '{"day": "Monday", "type": "caption", "topic": "morning walks", '
    '"text": "Start slow, start outside.", "hashtags": ["#Wellness", "#MorningWalk"]}'
)

SCHEMA_RULES = (
    'Each object must have exactly these keys: "day", "type", "topic", "text", "hashtags".\n'
    '"type" is one of "caption", "tweet" or "blog_outline". "hashtags" is a list of strings.\n'
    '"text" is a single string under 280 characters.\n'
    f"Example of one object: {EXAMPLE_ITEM}"
)


def content_calendar(plan):
    """plan is a list of (day, topic) pairs."""
    lines = "\n".join(f"- {day}: {topic}" for day, topic in plan)
    return (
        "Create a content calendar as a JSON array with one object per day, "
        "in this order:\n"
        f"{lines}\n\n{SCHEMA_RULES}"
    )


def single_day(day, content_type, topic, old_text):
    return (
        "Return a JSON array containing exactly one object.\n"
        f'Use "day": "{day}", "type": "{content_type}" and this topic: {topic}\n'
        f"Write something clearly different from: {old_text}\n\n{SCHEMA_RULES}"
    )


def fix_json(original_prompt, bad_response, error):
    return (
        f"{original_prompt}\n\n"
        f"Your previous reply was:\n{bad_response}\n\n"
        f"This was not valid JSON for the schema ({error}). "
        "Please fix it and return only JSON."
    )


def with_voice(system_prompt, brand_voice=""):
    """Week 4: add an optional brand voice to a system prompt."""
    voice = brand_voice.strip()
    if not voice:
        return system_prompt
    return f"{system_prompt}\nWrite in this brand voice: {voice}"
