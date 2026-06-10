from __future__ import annotations

import random

from dataclasses import dataclass, field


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


@dataclass
class WrongAnswerBook:
    _words: list[Word] = field(default_factory=list)

    def add(self, word: Word) -> None:
        if word not in self._words:
            self._words.append(word)

    def get_words(self) -> list[Word]:
        return list(self._words)

    def clear(self) -> None:
        self._words.clear()

    def is_empty(self) -> bool:
        return len(self._words) == 0