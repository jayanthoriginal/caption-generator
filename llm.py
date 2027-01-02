"""The only file that talks to the AI model."""

import os
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
_client = None


def generate(system_prompt, prompt):
    global _client
    if _client is None:
        key = os.getenv("GEMINI_API_KEY")
        if not key:
            raise RuntimeError("GEMINI_API_KEY is missing. Add it to your .env file.")
        _client = genai.Client(api_key=key)

    # A busy model (500/503) is usually temporary: wait and try again
    for wait in (5, 15, 30, None):
        try:
            response = _client.models.generate_content(
                model=MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(system_instruction=system_prompt),
            )
            break
        except Exception as error:
            if wait is None or getattr(error, "code", None) not in (500, 503):
                raise
            print(f"Model is busy. Retrying in {wait} seconds...")
            time.sleep(wait)
    if not response.text:
        raise RuntimeError("The model returned an empty reply. Try again.")
    return response.text.strip()
