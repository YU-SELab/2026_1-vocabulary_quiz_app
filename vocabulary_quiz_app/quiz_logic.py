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


def generate_choices(
    word: Word,
    words: list[Word],
    count: int = 4,
    rng: random.Random | None = None,
) -> list[str]:
    chooser = rng if rng is not None else random
    distractor_pool = [w.meaning for w in words if w.meaning != word.meaning]
    unique_distractors = list(dict.fromkeys(distractor_pool))
    sample_size = min(count - 1, len(unique_distractors))
    distractors = chooser.sample(unique_distractors, sample_size)
    choices = [word.meaning, *distractors]
    chooser.shuffle(choices)
    return choices
