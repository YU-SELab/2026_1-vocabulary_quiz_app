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

from vocabulary_quiz_app.quiz_logic import Word, make_hint


def test_make_hint_masks_meaning_except_first_letter():
    word = Word(term="apple", meaning="사과")

    assert make_hint(word) == "사○"


def test_make_hint_handles_one_letter_meaning():
    word = Word(term="water", meaning="물")

    assert make_hint(word) == "물"
