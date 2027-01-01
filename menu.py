"""ContentForge menu. Run with: python menu.py"""

import re

import content_calendar as cal
import prompts
from history import ContentHistory
from llm import generate

MENU = """
1) Caption
2) Tweet
3) Blog outline
4) View history
5) Quit
r) Regenerate last
6) Generate calendar
7) View calendar
8) Regenerate one day
"""


def ask(label):
    while True:
        value = input(f"{label}: ").strip()
        if value:
            return value
        print("Please type something.")


def run(prompt):
    return generate(prompts.SYSTEM_PROMPT, prompt)


def check_outline(text):
    sections = re.findall(r"^\d+\.\s", text, flags=re.MULTILINE)
    if not text.startswith("Title:") or not 4 <= len(sections) <= 6:
        print("(Warning: the outline did not follow the requested format.)")


def create(choice, history):
    """Generate new content and return what is needed to regenerate it."""
    topic = ask("Topic")
    extra = ""

    if choice == "1":
        content_type = "caption"
        tone = input("Tone (default: friendly): ").strip() or "friendly"
        prompt = prompts.caption(topic, tone)
    elif choice == "2":
        content_type = "tweet"
        prompt = prompts.tweet(topic)
    else:
        content_type = "blog_outline"
        prompt = prompts.blog_outline(topic)

    output = run(prompt)
    if content_type == "caption":
        extra = "\n\n" + run(prompts.hashtag_suggestions(topic))

    finish(content_type, topic, output, extra, history)
    return {"type": content_type, "topic": topic, "prompt": prompt,
            "output": output, "extra": extra}


def regenerate(last, history):
    change = input("What should change? (default: make it shorter): ").strip()
    change = change or "make it shorter"
    prompt = (
        f"{last['prompt']}\n\n"
        f"Your previous answer was:\n{last['output']}\n\n"
        f"Write a new version and {change}."
    )
    output = run(prompt)
    finish(last["type"], last["topic"], output, last["extra"], history)
    last["output"] = output


def finish(content_type, topic, output, extra, history):
    print(f"\n{output}{extra}")
    if content_type == "blog_outline":
        check_outline(output)
    history.add(content_type, topic, output + extra)


def ask_json(prompt):
    return generate(prompts.JSON_SYSTEM_PROMPT, prompt)


def new_calendar():
    topics = [t.strip() for t in ask("Topics (separate with commas)").split(",") if t.strip()]
    if not topics:
        print("Enter at least one topic.")
        return
    items = cal.generate_calendar(ask_json, topics)
    cal.save_calendar(items)
    cal.show_calendar(items)
    print("Saved to calendar.json")


def redo_day():
    items = cal.load_calendar()
    items = cal.regenerate_day(ask_json, items, ask("Day"))
    cal.save_calendar(items)
    cal.show_calendar(items)


def main():
    history = ContentHistory()
    last = None
    print(f"ContentForge ({len(history.items)} saved items loaded)")

    try:
        while True:
            print(MENU)
            choice = input("Choose: ").strip().lower()
            try:
                if choice in ("1", "2", "3"):
                    last = create(choice, history)
                elif choice == "4":
                    history.show()
                elif choice == "5":
                    break
                elif choice == "r":
                    if last:
                        regenerate(last, history)
                    else:
                        print("Generate something first.")
                elif choice == "6":
                    new_calendar()
                elif choice == "7":
                    cal.show_calendar(cal.load_calendar())
                elif choice == "8":
                    redo_day()
                else:
                    print("Invalid choice.")
            except Exception as error:  # keep the menu running if the API fails
                print(f"Error: {error}")
    except (KeyboardInterrupt, EOFError):
        print()
    finally:
        history.save()
        print("History saved. Bye!")


if __name__ == "__main__":
    main()
