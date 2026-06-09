from __future__ import annotations

import random

from vocabulary_quiz_app.quiz_logic import normalize_answer


def is_anagram(a: str, b: str) -> bool:
    return sorted(a) == sorted(b)


def scramble(term: str, rng: random.Random | None = None) -> str:
    chooser = rng if rng is not None else random
    letters = list(term)
    if len(set(letters)) <= 1:
        return term
    shuffled = letters[:]
    while True:
        chooser.shuffle(shuffled)
        if shuffled != letters:
            return "".join(shuffled)


def is_correct(term: str, user_input: str) -> bool:
    return normalize_answer(user_input) == normalize_answer(term)
