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


class WrongAnswerNote:
    def __init__(self) -> None:
        self.wrong_words: set[Word] = set()
    
    def add(self, word: Word) -> None:
        self.wrong_words.add(word)
    
    def remove(self, word: Word) -> None:
        self.wrong_words.discard(word)
    
    def get_words(self) -> list[Word]:
        return list(self.wrong_words)
    
    def is_empty(self) -> bool:
        return len(self.wrong_words) == 0
    
    def clear(self) -> None:
        self.wrong_words.clear()
