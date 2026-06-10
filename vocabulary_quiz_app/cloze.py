from __future__ import annotations

import random

from vocabulary_quiz_app.quiz_logic import normalize_answer

BLANK = "_"


def mask_word(term: str, hidden: int, rng: random.Random | None = None) -> str:
    chooser = rng if rng is not None else random
    n = len(term)
    hidden = max(0, min(hidden, n))
    if hidden == 0:
        return term
    positions = set(chooser.sample(range(n), hidden))
    return "".join(BLANK if i in positions else ch for i, ch in enumerate(term))


def default_hidden(term: str) -> int:
    return max(1, len(term) // 2)


def is_correct(term: str, user_input: str) -> bool:
    return normalize_answer(user_input) == normalize_answer(term)
