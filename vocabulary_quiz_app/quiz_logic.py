from __future__ import annotations

import random

from dataclasses import dataclass


@dataclass(frozen=True)
class Word:
    term: str
    meaning: str
    difficulty: int


def normalize_answer(text: str) -> str:
    return " ".join(text.strip().lower().split())


def check_answer(word: Word, user_input: str) -> bool:
    return normalize_answer(user_input) == normalize_answer(word.meaning)

# 난이도별로 단어 데이터 분리
def make_word_pool(words: list[Word], diff: int) -> Word:
    word_pool = []
    for i in words:
        if i.difficulty == diff:
            word_pool.append(i)
    return word_pool


def draw_word(words: list[Word], diff: int, rng: random.Random | None = None) -> Word:
    if not words:
        raise ValueError("Word list is empty")
    word_pool = make_word_pool(words, diff) # 선택한 난이도의 단어만 다음 단어로 출현함
    chooser = rng if rng is not None else random
    return chooser.choice(word_pool)
