"""Shows tweets with and without few-shot examples. Run with: python compare.py"""

import prompts
from llm import generate

topic = input("Topic: ").strip() or "staying focused while studying"

for label, use_examples in (("WITHOUT examples", False), ("WITH examples", True)):
    print(f"\n===== {label} =====")
    for number in range(1, 4):
        text = generate(prompts.SYSTEM_PROMPT, prompts.tweet(topic, use_examples))
        print(f"\n--- Run {number} ({len(text)} characters) ---\n{text}")
