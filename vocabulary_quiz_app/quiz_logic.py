from __future__ import annotations

import json
import random
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Word:
    term: str
    meaning: str


def check_answer(word: Word, user_input: str) -> bool:
    return word.meaning.strip().lower() == user_input.strip().lower()


def draw_word(words: list[Word], rng: random.Random) -> Word:
    return rng.choice(words)


def save_score_to_file(score: int, total: int) -> None:
    history_file = Path("score_history.txt")
    records = []
    if history_file.exists():
        try:
            records = json.loads(history_file.read_text(encoding="utf-8"))
        except Exception:
            records = []
    records.append({"score": score, "total": total})
    history_file.write_text(json.dumps(records), encoding="utf-8")


def load_highest_score() -> str:
    history_file = Path("score_history.txt")
    if not history_file.exists():
        return "Best: 0/0"
    try:
        records = json.loads(history_file.read_text(encoding="utf-8"))
        if not records:
            return "Best: 0/0"
        best = max(records, key=lambda r: r.get("score", 0))
        return f"Best: {best['score']}/{best['total']}"
    except Exception:
        return "Best: 0/0"