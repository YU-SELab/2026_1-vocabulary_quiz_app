from __future__ import annotations

import json
import random
from datetime import date, timedelta
from pathlib import Path
from typing import Any

from vocabulary_quiz_app.quiz_logic import Word

_DATA_DIR = Path.home() / ".vocabulary_quiz"
_CHALLENGE_FILE = _DATA_DIR / "daily_challenge.json"
DAILY_WORD_COUNT = 5


def today_key() -> str:
    return date.today().isoformat()


def get_daily_words(words: list[Word]) -> list[Word]:
    seed = int(today_key().replace("-", ""))
    rng = random.Random(seed)
    count = min(DAILY_WORD_COUNT, len(words))
    return rng.sample(words, count)


def load_record() -> dict[str, Any]:
    if not _CHALLENGE_FILE.exists():
        return {}
    try:
        with _CHALLENGE_FILE.open(encoding="utf-8") as f:
            data: dict[str, Any] = json.load(f)
            return data
    except (json.JSONDecodeError, OSError):
        return {}


def save_record(record: dict[str, Any]) -> None:
    _DATA_DIR.mkdir(parents=True, exist_ok=True)
    with _CHALLENGE_FILE.open("w", encoding="utf-8") as f:
        json.dump(record, f, ensure_ascii=False, indent=2)


def calculate_streak(record: dict[str, Any]) -> int:
    today = date.today()
    today_entry = record.get(today.isoformat())
    start = today if (today_entry and today_entry.get("completed")) else today - timedelta(days=1)
    streak = 0
    current = start
    while True:
        if record.get(current.isoformat(), {}).get("completed"):
            streak += 1
            current -= timedelta(days=1)
        else:
            break
    return streak
