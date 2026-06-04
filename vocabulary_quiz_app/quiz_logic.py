from __future__ import annotations
import os
import random
from dataclasses import dataclass
from datetime import datetime

@dataclass(frozen=True)
class Word:
    term: str
    meaning: str

def normalize_answer(text: str) -> str:
    return " ".join(text.strip().lower().split())

def check_answer(word: Word, user_input: str) -> bool:
    return normalize_answer(user_input) == normalize_answer(word.meaning)

def draw_word(words: list[Word], rng: random.Random | None = None) -> Word:
    if not words:
        raise ValueError("Word list is empty")
    chooser = rng if rng is not None else random
    return chooser.choice(words)

HISTORY_FILE = "score_history.txt"

def save_score_to_file(score: int, total: int) -> None:
    if total == 0:
        return
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(HISTORY_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{current_time}] {score}/{total}\n")

def load_highest_score() -> str:
    if not os.path.exists(HISTORY_FILE):
        return "Best: None"
    max_score = -1
    best_record = ""
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or "]" not in line:
                    continue
                try:
                    score_part = line.split("] ")[1]
                    score = int(score_part.split("/")[0])
                    if score > max_score:
                        max_score = score
                        best_record = score_part
                except (IndexError, ValueError):
                    continue
    except Exception:
        return "Best: Error"
    if max_score == -1:
        return "Best: None"
    return f"Best: {best_record}"
