from __future__ import annotations

import random

from dataclasses import dataclass


LEVELS: tuple[str, ...] = ("초급", "중급", "고급")


@dataclass(frozen=True)
class Word:
    term: str
    meaning: str
    category: str = "기타"
    level: str = "초급"


def normalize_answer(text: str) -> str:
    return " ".join(text.strip().lower().split())


def check_answer(word: Word, user_input: str) -> bool:
    return normalize_answer(user_input) == normalize_answer(word.meaning)


def draw_word(words: list[Word], rng: random.Random | None = None) -> Word:
    if not words:
        raise ValueError("Word list is empty")
    chooser = rng if rng is not None else random
    return chooser.choice(words)


def available_categories(words: list[Word]) -> list[str]:
    seen: list[str] = []
    for word in words:
        if word.category not in seen:
            seen.append(word.category)
    return seen


def filter_words(
    words: list[Word],
    category: str | None = None,
    level: str | None = None,
) -> list[Word]:
    return [
        word
        for word in words
        if (category is None or word.category == category)
        and (level is None or word.level == level)
    ]
