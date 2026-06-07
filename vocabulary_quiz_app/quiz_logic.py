from __future__ import annotations

import random

from dataclasses import dataclass


@dataclass(frozen=True)
class Word:
    term: str
    meaning: str
    difficulty: str = "Easy"


def normalize_answer(text: str) -> str:
    return " ".join(text.strip().lower().split())


def check_answer(word: Word, user_input: str) -> bool:
    return normalize_answer(user_input) == normalize_answer(word.meaning)


def draw_word(words: list[Word], rng: random.Random | None = None) -> Word:
    if not words:
        raise ValueError("Word list is empty")
    chooser = rng if rng is not None else random
    return chooser.choice(words)

# 난이도별 필터링 함수 추가
def filter_words_by_difficulty(words: list[Word], difficulty: str) -> list[Word]:
    if difficulty == "All":
        return words
    return [w for w in words if w.difficulty == difficulty]