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
