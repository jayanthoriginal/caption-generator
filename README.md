# ContentForge (Week 2)

A command-line assistant that writes captions, tweets and blog outlines from reusable prompt templates.

## Features
- System prompt that fixes the voice and rules
- Templates for captions, tweets and blog outlines
- Few-shot examples for tweets
- Regenerate the last result with a new instruction
- History saved to `history.json` and loaded on startup
- Hashtags added to captions

## Setup
1. `pip install -r requirements.txt`
2. Create a `.env` file containing `GEMINI_API_KEY=your_key`

## Run
- `python menu.py` for the app
- `python compare.py` to compare tweets with and without examples

## Week 3: content calendar
- Menu `6` generates a 7-day calendar as JSON and saves it to `calendar.json`
- Menu `7` loads and shows it as a table
- Menu `8` regenerates one day and keeps the rest
- Replies are validated, with up to 2 retries for invalid output
- `python test_retry.py` demonstrates the retry logic with broken JSON

Schema of one item:
```json
{"day": "Monday", "type": "caption", "topic": "...", "text": "...", "hashtags": ["..."]}
```
