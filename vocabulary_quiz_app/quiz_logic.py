from __future__ import annotations

import random

from dataclasses import dataclass
from typing import Sequence


@dataclass(frozen=True)
class Word:
    term: str
    meaning: str


class WrongAnswerReview:
    def __init__(self) -> None:
        self._words: list[Word] = []

    @property
    def words(self) -> tuple[Word, ...]:
        return tuple(self._words)

    def __len__(self) -> int:
        return len(self._words)

    def add(self, word: Word) -> None:
        if word not in self._words:
            self._words.append(word)

    def mark_mastered(self, word: Word) -> None:
        if word in self._words:
            self._words.remove(word)


def normalize_answer(text: str) -> str:
    return " ".join(text.strip().lower().split())


def check_answer(word: Word, user_input: str) -> bool:
    return normalize_answer(user_input) == normalize_answer(word.meaning)


def draw_word(words: Sequence[Word], rng: random.Random | None = None) -> Word:
    if not words:
        raise ValueError("Word list is empty")
    chooser = rng if rng is not None else random
    return chooser.choice(words)
