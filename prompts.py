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
