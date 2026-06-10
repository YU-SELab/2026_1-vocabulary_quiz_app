from __future__ import annotations

import random
from dataclasses import dataclass


@dataclass(frozen=True)
class Word:
    term: str
    meaning: str
    example: str = ""  # <- [추가] 예문 필드를 추가하고 기본값을 빈 문자열로 설정합니다.


def normalize_answer(text: str) -> str:
    return " ".join(text.strip().lower().split())


def check_answer(word: Word, user_input: str) -> bool:
    return normalize_answer(user_input) == normalize_answer(word.meaning)


def draw_word(words: list[Word], rng: random.Random | None = None) -> Word:
    if not words:
        raise ValueError("Word list is empty")
    chooser = rng if rng is not None else random
    return chooser.choice(words)