import os
import time

from dotenv import load_dotenv
from google import genai

load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = "gemini-3.5-flash-lite"


def generate_caption(topic):
    client = genai.Client(api_key=API_KEY)
    prompt = (
        f"Write 3 short Instagram captions about '{topic}'. "
        "Make each one a different tone: upbeat, funny, and thoughtful. "
        "Number them 1 to 3 and add 2 hashtags to each. No introduction."
    )
    interaction = client.interactions.create(model=MODEL, input=prompt)
    return interaction.output_text


def main():
    if not API_KEY:
        print("No API key found. Add GEMINI_API_KEY to your .env file.")
        return

    print("Caption Generator (type 'quit' to exit)")
    while True:
        topic = input("\nEnter a topic: ").strip()

        if topic.lower() == "quit":
            print("Goodbye!")
            break
        if not topic:
            print("Please type a topic first.")
            continue

        print("Generating captions, please wait...")
        for attempt in range(1, 4):
            try:
                print("\n" + generate_caption(topic))
                break
            except Exception as error:
                code = getattr(error, "status_code", None)
                if code in (429, 500, 503) and attempt < 3:
                    print(f"Server is busy, retrying ({attempt}/2)...")
                    time.sleep(10 * attempt)
                else:
                    print("Sorry, I couldn't get captions. Please try again.")
                    print(f"Details: {type(error).__name__}: {str(error)[:200]}")
                    break

        time.sleep(1)


if __name__ == "__main__":
    main()py -0