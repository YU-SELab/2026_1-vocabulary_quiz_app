from __future__ import annotations

import random

from dataclasses import dataclass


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


# 0610_정답 포함 n개의 보기를 섞어서 반환
def get_choices(correct: Word, words: list[Word], rng: random.Random | None = None, n: int = 4) -> list[str]:
    chooser = rng if rng is not None else random
    others = [w for w in words if w != correct]
    wrong_words = chooser.sample(others, min(n - 1, len(others)))
    choices = [w.meaning for w in wrong_words] + [correct.meaning]
    chooser.shuffle(choices)
    return choices