# ContentForge

An AI assistant that writes captions, tweets and blog outlines, and plans a week of posts. Built with Python, Gemini and Streamlit.

## Setup
1. `pip install -r requirements.txt`
2. Create a `.env` file containing `GEMINI_API_KEY=your_key`

## Usage
| Command | What it does |
|---|---|
| `streamlit run app.py` | Web app: generate, edit, regenerate and export a week |
| `python menu.py` | Command-line menu |
| `python evaluate.py` | Runs the test topics and prints a pass/fail summary |
| `python test_retry.py` | Shows the retry logic with broken JSON |
| `python compare.py` | Tweets with and without few-shot examples |

## Features
- Reusable prompt templates with few-shot examples
- Structured JSON output with validation and up to 2 retries
- Editable calendar table with per-day regeneration
- CSV and JSON export
- Banned-words guardrail, applied before and after generation
- Optional brand voice, with a side-by-side comparison

## Weak spots fixed
- The prompt asked for text under 280 characters, but nothing enforced it. The validator now rejects longer text and retries.
- Joined hashtags such as `#GamblingTips` could slip past a whole-word check. The guardrail now splits them first.
- A busy model (503 error) stopped generation. The app now waits and retries up to 3 times.

## Known limitations
- The guardrail is a short word list. It misses synonyms, misspellings and other languages, and can block harmless phrases such as "kill procrastination".
- The checks do not verify facts or tone, so review posts before publishing.
- Free API limits or a busy model can cause errors. Wait and try again.
- Unsaved table edits are lost if the page is refreshed.
