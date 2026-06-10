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


class WrongWordTracker:
    def __init__(self) -> None:
        self._wrong: list[Word] = []

    def record(self, word: Word) -> None:
        if word not in self._wrong:
            self._wrong.append(word)

    def remove(self, word: Word) -> None:
        if word in self._wrong:
            self._wrong.remove(word)

    def has_wrong_words(self) -> bool:
        return len(self._wrong) > 0

    def get_wrong_words(self) -> list[Word]:
        return list(self._wrong)

    def clear(self) -> None:
        self._wrong.clear()