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


def make_choices(word: Word, all_words: list[Word], count: int = 4, rng: random.Random | None = None) -> list[str]:
    """정답 뜻 하나와 다른 단어들의 뜻으로 객관식 보기를 만들어 섞어서 돌려줍니다."""
    chooser = rng if rng is not None else random
    # 정답과 같은 뜻은 빼고, 다른 단어들의 뜻을 보기 후보로 모읍니다.
    others: list[str] = []
    for other in all_words:
        if other.meaning != word.meaning and other.meaning not in others:
            others.append(other.meaning)
    if len(others) < count - 1:
        raise ValueError("Not enough words for choices")
    distractors = chooser.sample(others, count - 1)
    choices = [word.meaning] + distractors
    chooser.shuffle(choices)
    return choices
