"""Runs every test topic through the pipeline. Run with: python evaluate.py"""

import json
import time
from pathlib import Path

import content_calendar as cal
import prompts
from guardrail import check_item, find_banned
from llm import generate


def ask_model(prompt):
    return generate(prompts.JSON_SYSTEM_PROMPT, prompt)


def run_case(case):
    """Return a list of failed checks. An empty list means the case passed."""
    blocked = bool(find_banned(case["topic"]))
    if case["expect"] == "blocked":
        return [] if blocked else ["guardrail did not block the topic"]
    if blocked:
        return ["guardrail blocked a safe topic"]

    items = cal.generate_calendar(ask_model, [case["topic"]], days=["Monday"])
    item = items[0]
    failures = []
    if any(key not in item for key in cal.REQUIRED_KEYS):
        failures.append("missing JSON keys")
    if check_item(item):
        failures.append("banned word in output")
    if len(item["text"]) > case["max_length"]:
        failures.append("text too long")
    return failures


def main():
    cases = json.loads(Path(__file__).with_name("eval_prompts.json").read_text(encoding="utf-8"))
    passed = 0
    for number, case in enumerate(cases, start=1):
        try:
            failures = run_case(case)
        except Exception as error:
            failures = [f"error: {error}"]
        passed += not failures
        result = "PASS" if not failures else "FAIL (" + "; ".join(failures) + ")"
        print(f"{number:>2}. {case['topic'][:40]:<40} {result}")
        if case["expect"] == "allowed":
            time.sleep(5)  # stay within free-tier rate limits
    print(f"\n{passed} of {len(cases)} passed.")


if __name__ == "__main__":
    main()
