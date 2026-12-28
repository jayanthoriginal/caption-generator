"""Keeps generated content in a list and saves it to history.json."""

import json
import os
from datetime import datetime
from pathlib import Path

HISTORY_FILE = Path(__file__).with_name("history.json")


class ContentHistory:
    def __init__(self, path=HISTORY_FILE):
        self.path = Path(path)
        self.items = []
        self.load()

    def add(self, content_type, topic, output):
        self.items.append({
            "type": content_type,
            "topic": topic,
            "output": output,
            "timestamp": datetime.now().isoformat(timespec="seconds"),
        })

    def load(self):
        if not self.path.exists():
            return
        try:
            self.items = json.loads(self.path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            backup = self.path.with_suffix(".bak")
            os.replace(self.path, backup)
            print(f"history.json was damaged. Moved it to {backup.name}.")

    def save(self):
        self.path.write_text(
            json.dumps(self.items, indent=2, ensure_ascii=False), encoding="utf-8"
        )

    def show(self, limit=5):
        if not self.items:
            print("No history yet.")
            return
        for item in self.items[-limit:]:
            print(f"\n[{item['timestamp']}] {item['type']} | {item['topic']}")
            print(item["output"])
